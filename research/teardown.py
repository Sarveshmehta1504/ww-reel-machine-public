#!/usr/bin/env python3
"""Local Mac deep teardown for downloaded reels & references.

For each .mp4 in research/inbox/reels/ and references/:
- ffprobe metadata (duration, width, height, fps)
- ffmpeg scene-cut detection -> cuts_count, cuts_per_min
- ffmpeg 1 frame/sec contact sheet -> research/teardowns/sheets/<shortcode>_sheet.jpg
- faster-whisper (small model, CPU) local transcription -> transcript, WPM, hook (first 3s), CTA (last 5s)
- Stores structure card in research/research.db
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
ROOT = RESEARCH_DIR.parent
if str(RESEARCH_DIR) not in sys.path:
    sys.path.insert(0, str(RESEARCH_DIR))

import db

_WHISPER_MODEL = None


def _get_whisper(model_size: str = "small"):
    global _WHISPER_MODEL
    if _WHISPER_MODEL is None:
        from faster_whisper import WhisperModel
        _WHISPER_MODEL = WhisperModel(model_size, device="cpu", compute_type="int8")
    return _WHISPER_MODEL


def _ffprobe_info(mp4: Path) -> dict[str, float | int]:
    r = subprocess.run(
        [
            "ffprobe", "-v", "error", "-print_format", "json",
            "-show_format", "-show_streams", str(mp4),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(r.stdout)
    vs = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    dur = float(data.get("format", {}).get("duration") or vs.get("duration") or 0.0)
    fps_str = vs.get("r_frame_rate") or "30/1"
    if "/" in fps_str:
        num, den = fps_str.split("/", 1)
        fps = float(num) / max(1.0, float(den))
    else:
        fps = float(fps_str)
    return {
        "duration_sec": round(dur, 2),
        "width": int(vs.get("width") or 0),
        "height": int(vs.get("height") or 0),
        "fps": round(fps, 2),
    }


def _count_scene_cuts(mp4: Path) -> int:
    r = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(mp4),
            "-vf", "select='gt(scene,0.30)',metadata=print",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    )
    return len(re.findall(r"pts_time:", r.stderr))


def _make_contact_sheet(mp4: Path, out_jpg: Path) -> Path:
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(mp4),
            "-vf", "fps=1,scale=270:-1,tile=5x6",
            "-frames:v", "1",
            str(out_jpg),
        ],
        check=True,
    )
    return out_jpg


def _transcribe_local(mp4: Path, model_size: str = "small") -> dict[str, object]:
    import wave
    import numpy as np

    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "audio.wav"
        r = subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(mp4), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav),
            ],
            capture_output=True,
            text=True,
        )
        if r.returncode != 0 or not wav.exists() or wav.stat().st_size < 4000:
            return {"text": "", "segments": []}
        with wave.open(str(wav), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
        audio_np = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if audio_np.size < 1600:
            return {"text": "", "segments": []}
        model = _get_whisper(model_size)
        segs_iter, _info = model.transcribe(audio_np, beam_size=1, vad_filter=True)
        segments = []
        full = []
        for s in segs_iter:
            txt = (s.text or "").strip()
            if txt:
                segments.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": txt})
                full.append(txt)
        return {"text": " ".join(full), "segments": segments}


def _infer_visual_style(w: int, h: int, cuts_per_min: float) -> str:
    aspect = "9:16 vertical" if h > w else ("16:9 landscape" if w > h else "square")
    pace = "fast-cut" if cuts_per_min >= 20 else ("medium-cut" if cuts_per_min >= 8 else "slow-cut")
    return f"{aspect}, {pace}"


def _infer_caption_style(wpm: float) -> str:
    if wpm >= 150:
        return "rapid kinetic narration"
    if wpm >= 95:
        return "conversational paced narration"
    if wpm > 0:
        return "sparse / atmospheric narration"
    return "visual-only / music-driven"


def _seed_local_references(conn) -> None:
    manifest_path = ROOT / "references" / "manifest.json"
    manifest_map: dict[str, dict] = {}
    if manifest_path.exists():
        try:
            for item in json.loads(manifest_path.read_text(encoding="utf-8")):
                if item.get("file"):
                    manifest_map[item["file"]] = item
        except Exception:
            pass

    refs_dir = ROOT / "references"
    if not refs_dir.exists():
        return
    for mp4 in sorted(refs_dir.glob("*.mp4")):
        code = mp4.stem
        m = manifest_map.get(mp4.name, {})
        platform = "instagram" if code.startswith("ig_") else ("youtube" if m.get("url", "").startswith("https://www.youtube") else "other")
        db.upsert_post(
            conn,
            source="local_reference",
            platform=platform,
            url=m.get("url"),
            shortcode=code,
            creator_handle=m.get("channel") or None,
            title=m.get("title") or mp4.stem,
            post_type="reel" if platform == "instagram" else "short",
            view_count=m.get("view_count"),
            like_count=m.get("like_count"),
            niche=m.get("query") or "reference",
            video_path=str(mp4),
            status="downloaded",
        )


def run_teardowns(limit: int = 25, model_size: str = "small", force: bool = False) -> dict[str, object]:
    conn = db.get_conn()
    _seed_local_references(conn)

    # Also register any orphaned .mp4 files in research/inbox/reels/
    if db.INBOX_REELS_DIR.exists():
        for mp4 in sorted(db.INBOX_REELS_DIR.glob("*.mp4")):
            db.upsert_post(
                conn,
                source="inbox_reel",
                platform="instagram" if mp4.stem.startswith("ig_") else "youtube",
                shortcode=mp4.stem,
                title=mp4.stem,
                post_type="reel",
                video_path=str(mp4),
                status="downloaded",
            )

    rows = conn.execute(
        """
        SELECT p.id, p.shortcode, p.video_path
        FROM posts p
        LEFT JOIN teardowns t ON t.post_id = p.id
        WHERE p.video_path IS NOT NULL
          AND (? = 1 OR t.id IS NULL)
        ORDER BY p.id ASC
        LIMIT ?
        """,
        (1 if force else 0, limit),
    ).fetchall()

    analyzed = 0
    errors: list[str] = []
    for row in rows:
        mp4 = Path(row["video_path"])
        if not mp4.exists():
            continue
        code = row["shortcode"]
        try:
            probe = _ffprobe_info(mp4)
            dur = float(probe["duration_sec"] or 0.0)
            cuts = _count_scene_cuts(mp4)
            cuts_pm = round((cuts / dur) * 60.0, 2) if dur > 0 else 0.0

            sheet_path = _make_contact_sheet(mp4, db.SHEETS_DIR / f"{code}_sheet.jpg")
            tr = _transcribe_local(mp4, model_size=model_size)
            db.TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
            tr_path = db.TRANSCRIPTS_DIR / f"{code}.json"
            tr_path.write_text(json.dumps(tr, indent=2, ensure_ascii=False), encoding="utf-8")

            text = str(tr.get("text") or "")
            words = text.split()
            wpm = round((len(words) / dur) * 60.0, 2) if dur > 0 else 0.0

            segs = tr.get("segments") or []
            hook_parts = [s["text"] for s in segs if s["start"] < 3.5]
            cta_parts = [s["text"] for s in segs if dur > 0 and s["end"] >= max(0.0, dur - 5.5)]
            hook_text = " ".join(hook_parts)[:220] or (" ".join(words[:10]))
            cta_text = " ".join(cta_parts)[:220] or (" ".join(words[-10:]) if len(words) > 10 else "")

            db.upsert_post(
                conn,
                shortcode=code,
                contact_sheet_path=str(sheet_path),
                transcript_path=str(tr_path),
                status="analyzed",
            )
            db.upsert_teardown(
                conn,
                int(row["id"]),
                duration_sec=dur,
                width=int(probe["width"]),
                height=int(probe["height"]),
                fps=float(probe["fps"]),
                cuts_count=cuts,
                cuts_per_min=cuts_pm,
                word_count=len(words),
                words_per_min=wpm,
                hook_text=hook_text,
                cta_text=cta_text,
                visual_style=_infer_visual_style(int(probe["width"]), int(probe["height"]), cuts_pm),
                caption_style=_infer_caption_style(wpm),
                transcript_text=text,
            )
            analyzed += 1
        except Exception as e:
            errors.append(f"{code}: {e}")

    return {"ok": True, "analyzed": analyzed, "errors": errors}


def main() -> None:
    p = argparse.ArgumentParser(description="Local Mac ffprobe + ffmpeg + faster-whisper teardown")
    p.add_argument("--limit", type=int, default=25)
    p.add_argument("--model", default="small")
    p.add_argument("--force", action="store_true")
    args = p.parse_args()
    res = run_teardowns(limit=args.limit, model_size=args.model, force=args.force)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
