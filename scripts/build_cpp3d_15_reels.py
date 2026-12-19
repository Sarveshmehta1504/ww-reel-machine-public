#!/usr/bin/env python3
"""Generate 15 vertical (1080x1920) Instagram Reels using cpp-3d-styles + edge-tts + kinetic UI overlays.

Each reel is mapped to one of the 15 target Instagram creators' viral ReelDNA patterns
and rendered natively in 9:16 from a distinct C++20 3D style in cpp-3d-styles/.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import os
import shutil
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from reelmachine import quality as qual_mod
from reelmachine import tts as tts_mod
from reelmachine.config import load_client, load_settings
from reelmachine.util import write_json
from scripts.build_ref15_reels import SPECS as REF15_SPECS

CPP_REPO = ROOT / "cpp-3d-styles"
OUT_ROOT = ROOT / "runs" / "cpp3d_15"

STYLE_MAP: dict[str, dict[str, Any]] = {
    "01_justmates_tv": {"style_id": 346, "voice": "hi-IN-MadhurNeural", "rate": "+6%"},
    "02_ashutoshwithclaude": {"style_id": 341, "voice": "hi-IN-MadhurNeural", "rate": "+4%"},
    "03_goatingai": {"style_id": 430, "voice": "hi-IN-MadhurNeural", "rate": "+10%"},
    "04_iamnamang": {"style_id": 166, "voice": "hi-IN-SwaraNeural", "rate": "+2%"},
    "05_thedarkvote": {"style_id": 532, "voice": "hi-IN-MadhurNeural", "rate": "+5%"},
    "06_jayantcreates_ai": {"style_id": 528, "voice": "hi-IN-MadhurNeural", "rate": "+6%"},
    "07_og_sabak": {"style_id": 174, "voice": "hi-IN-MadhurNeural", "rate": "+0%"},
    "08_lalajipromax": {"style_id": 586, "voice": "hi-IN-MadhurNeural", "rate": "+8%"},
    "09_backto2010story": {"style_id": 481, "voice": "hi-IN-MadhurNeural", "rate": "+2%"},
    "10_dilemmo_co": {"style_id": 340, "voice": "hi-IN-SwaraNeural", "rate": "+4%"},
    "11_digitazz01": {"style_id": 351, "voice": "hi-IN-SwaraNeural", "rate": "+10%"},
    "12_waitwhatdidyoudo": {"style_id": 510, "voice": "hi-IN-MadhurNeural", "rate": "+10%"},
    "13_palash_sharma_ai": {"style_id": 503, "voice": "hi-IN-MadhurNeural", "rate": "+2%"},
    "14_emilybennettfilm": {"style_id": 590, "voice": "hi-IN-SwaraNeural", "rate": "+8%"},
    "15_steamedstartup": {"style_id": 195, "voice": "hi-IN-MadhurNeural", "rate": "+8%"},
}


def _font(size: int, weight: str = "Bold") -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        f"/path/to/user/Library/Fonts/Inter-{weight}.otf",
        "/path/to/user/Library/Fonts/Inter-Bold.otf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for c in candidates:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _hex_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def _clean_text(s: str) -> str:
    return s.replace("\u2014", "-").replace("\u2013", "-")


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur: list[str] = []
    for w in words:
        cand = " ".join(cur + [w])
        bbox = draw.textbbox((0, 0), cand, font=font)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def _extract_and_render_cpp(style_id: int, work_dir: Path) -> Path:
    """Extract cpp-3d-styles study, build C++20 binary, and render 144 frames at 540x960 (9:16)."""
    base_mp4 = work_dir / "cpp_base_6s.mp4"
    if base_mp4.exists() and base_mp4.stat().st_size > 50_000:
        return base_mp4

    cpp_dir = work_dir / "cpp"
    if not (cpp_dir / "run.sh").exists():
        if cpp_dir.exists():
            shutil.rmtree(cpp_dir)
        subprocess.run(
            ["python3", str(CPP_REPO / "styles.py"), "extract", str(style_id), str(cpp_dir)],
            cwd=str(CPP_REPO),
            check=True,
        )

    run_sh = (cpp_dir / "run.sh").read_text(encoding="utf-8")
    # Extract study code e.g. '126c' from `exec python3 tools/print_study.py 126c "$@"`
    study_code = run_sh.strip().split()[-2]
    unit = study_code[:-1]
    letter = study_code[-1]
    src_folder = cpp_dir / "src" / unit

    subprocess.run(["bash", "build.sh"], cwd=str(src_folder), check=True)
    render_bin = src_folder / "render"

    W, H, FPS, FRAMES = 540, 960, 24, 144
    tmp_mp4 = work_dir / ".cpp_base_tmp.mp4"
    with subprocess.Popen(
        [str(render_bin), letter, str(W), str(H), "0", str(FRAMES)],
        stdout=subprocess.PIPE,
        cwd=str(src_folder),
    ) as renderer:
        try:
            ff = subprocess.run(
                [
                    "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(FPS),
                    "-i", "pipe:0",
                    "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "16",
                    "-movflags", "+faststart",
                    str(tmp_mp4),
                ],
                stdin=renderer.stdout,
                check=False,
            )
        finally:
            if renderer.stdout:
                renderer.stdout.close()
        rc = renderer.wait()
        if rc != 0 or ff.returncode != 0:
            raise RuntimeError(f"C++ render failed for style {style_id}: rc={rc}, ff={ff.returncode}")

    tmp_mp4.replace(base_mp4)
    return base_mp4


def _wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def _build_voiceover(spec: dict[str, Any], voice: str, rate: str, work_dir: Path) -> tuple[Path, list[dict[str, Any]], float]:
    """Generate per-beat edge-tts audio and concatenate with tight pacing + loudnorm."""
    audio_dir = work_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    beat_timings: list[dict[str, Any]] = []
    beat_wavs: list[Path] = []
    cursor = 0.0
    gap_sec = 0.14

    sr = 48000
    for i, beat in enumerate(spec["beats"]):
        if len(beat) == 11:
            layout, speaker, vo_text, cap_text, expr, pace, gesture, tag, title, sub, extra = beat
        else:
            layout, speaker, vo_text, cap_text, expr, pace, gesture, tag, title, extra = beat
            sub = ""
        raw_audio = audio_dir / f"beat_{i:02d}.mp3"
        wav_48 = audio_dir / f"beat_{i:02d}_48k.wav"
        if not wav_48.exists():
            if not raw_audio.exists():
                tts_mod.tts_edge(_clean_text(vo_text), raw_audio, {"tts": {"edge_voice": voice, "edge_rate": rate}})
            subprocess.run(
                [
                    "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw_audio),
                    "-af", "silenceremove=start_periods=1:start_threshold=-40dB:stop_periods=-1:stop_threshold=-40dB:stop_duration=0.05",
                    "-ar", str(sr), "-ac", "1", str(wav_48),
                ],
                check=True,
            )
        dur = _wav_duration(wav_48)
        beat_timings.append({
            "index": i,
            "layout": layout,
            "speaker": speaker,
            "vo": _clean_text(vo_text),
            "cap": _clean_text(cap_text),
            "tag": _clean_text(tag),
            "title": _clean_text(title),
            "sub": _clean_text(sub),
            "extra": extra,
            "start": cursor,
            "end": cursor + dur,
            "dur": dur,
        })
        beat_wavs.append(wav_48)
        cursor += dur + gap_sec

    end_hold = max(1.0, 25.6 - cursor)
    total_dur = cursor + end_hold

    # Concatenate with silence gaps + end hold, then loudnorm to -14 LUFS at 48000 Hz
    chunks: list[np.ndarray] = []
    for tmp_48 in beat_wavs:
        with wave.open(str(tmp_48), "rb") as wf:
            pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        chunks.append(pcm)
        chunks.append(np.zeros(int(gap_sec * sr), dtype=np.float32))
    chunks.append(np.zeros(int(end_hold * sr), dtype=np.float32))

    merged = np.concatenate(chunks)
    # Subtle warm ambient pad (-28 dB) so the reel has polished background atmosphere and no dead-air gaps
    t_arr = np.arange(len(merged), dtype=np.float32) / float(sr)
    pad = (
        0.45 * np.sin(2.0 * np.pi * 110.0 * t_arr)
        + 0.30 * np.sin(2.0 * np.pi * 164.81 * t_arr)
        + 0.25 * np.sin(2.0 * np.pi * 220.0 * t_arr)
    )
    # Gentle 2-second fade-in/out on the pad
    fade_n = min(sr * 2, len(pad) // 4)
    if fade_n > 0:
        pad[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
        pad[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
    merged = merged + 0.045 * pad

    raw_merged = audio_dir / "voice_raw.wav"
    with wave.open(str(raw_merged), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((np.clip(merged, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())

    final_wav = audio_dir / "voice_norm.wav"
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(raw_merged),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar", "48000", "-ac", "1",
            str(final_wav),
        ],
        check=True,
    )
    return final_wav, beat_timings, total_dur


def _draw_overlay_frame(
    t: float,
    total_dur: float,
    spec: dict[str, Any],
    style_id: int,
    beat_timings: list[dict[str, Any]],
) -> Image.Image:
    """Draw a 1080x1920 transparent RGBA overlay for timestamp t."""
    W, H = 1080, 1920
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    acc1 = _hex_rgba(spec["palette"][1], 255)
    acc2 = _hex_rgba(spec["palette"][2], 255)
    white = (255, 255, 255, 255)
    muted = (203, 213, 225, 235)
    card_bg = (10, 12, 20, 205)

    # Subtle top & bottom gradient scrims for legibility over 3D render
    for y in range(0, 340, 8):
        a = int(155 * (1.0 - y / 340.0))
        dr.rectangle([0, y, W, y + 8], fill=(6, 8, 14, a))
    for y in range(1260, H, 8):
        a = int(185 * ((y - 1260) / (H - 1260)))
        dr.rectangle([0, y, W, y + 8], fill=(6, 8, 14, a))

    # Top style pill
    f_badge = _font(26, "Bold")
    badge_txt = f"@{spec['creator']}  |  C++ 3D #{style_id}"
    dr.rounded_rectangle([64, 96, 560, 146], radius=24, fill=(15, 18, 28, 210), outline=acc1, width=2)
    dr.text((88, 108), badge_txt, font=f_badge, fill=acc1)

    # Find active beat
    active = beat_timings[-1]
    for b in beat_timings:
        if b["start"] <= t <= b["end"] + 0.14:
            active = b
            break

    # Hook banner (0..3.6s) in upper safe zone
    if t <= 3.6:
        f_hook = _font(44, "Bold")
        hook_lines = _wrap(dr, _clean_text(spec["hook"]), f_hook, 900)[:3]
        box_h = 36 + len(hook_lines) * 56
        dr.rounded_rectangle([64, 170, W - 64, 170 + box_h], radius=26, fill=card_bg, outline=acc1, width=3)
        yy = 188
        for ln in hook_lines:
            dr.text((92, yy), ln, font=f_hook, fill=white)
            yy += 56

    # Beat UI proof card (middle-upper or lower-middle, translucent so 3D scene breathes)
    card_y = 430 if t <= 3.6 else 220
    f_tag = _font(24, "Bold")
    f_title = _font(44, "Bold")
    f_sub = _font(30, "Medium")
    f_big = _font(68, "Bold")

    layout = active["layout"]
    extra = active["extra"]
    prog = min(1.0, max(0.0, (t - active["start"]) / max(0.4, active["dur"] * 0.45)))

    if layout == "stat_counter":
        dr.rounded_rectangle([64, card_y, W - 64, card_y + 270], radius=28, fill=card_bg, outline=acc2, width=3)
        dr.text((96, card_y + 26), active["tag"], font=f_tag, fill=acc1)
        dr.text((96, card_y + 66), str(extra.get("value", active["title"])), font=f_big, fill=acc2)
        dr.text((96, card_y + 154), _clean_text(str(extra.get("label", active["sub"]))), font=f_title, fill=white)
        dr.text((96, card_y + 212), _clean_text(str(extra.get("sub", ""))), font=f_sub, fill=muted)
    elif layout == "dashboard":
        dr.rounded_rectangle([64, card_y, W - 64, card_y + 300], radius=28, fill=card_bg, outline=acc2, width=3)
        dr.text((96, card_y + 24), active["tag"], font=f_tag, fill=acc1)
        dr.text((96, card_y + 60), active["title"], font=f_title, fill=white)
        bars = extra.get("bars", [20, 45, 70, 88, 98])
        bx = 96
        bw = 135
        for bi, val in enumerate(bars[:5]):
            bh = int((val / 100.0) * 120 * prog)
            by0 = card_y + 265 - bh
            col = acc2 if bi == len(bars[:5]) - 1 else acc1
            dr.rounded_rectangle([bx, by0, bx + bw - 20, card_y + 265], radius=10, fill=col)
            bx += bw
    elif layout == "chat":
        dr.rounded_rectangle([64, card_y, W - 64, card_y + 280], radius=28, fill=card_bg, outline=acc1, width=3)
        dr.text((96, card_y + 24), _clean_text(str(extra.get("chat_title", active["title"]))), font=f_tag, fill=acc1)
        msgs = extra.get("messages", [])
        my = card_y + 72
        for mi, m in enumerate(msgs[:2]):
            if mi == 1 and prog < 0.45:
                continue
            mcol = (30, 41, 59, 235) if mi == 0 else _hex_rgba(spec["palette"][2], 225)
            tcol = white if mi == 0 else (10, 14, 22, 255)
            dr.rounded_rectangle([96, my, W - 96, my + 78], radius=18, fill=mcol)
            dr.text((118, my + 20), _clean_text(str(m.get("text", "")))[:46], font=f_sub, fill=tcol)
            my += 94
    elif layout == "cta":
        dr.rounded_rectangle([64, card_y, W - 64, card_y + 250], radius=28, fill=card_bg, outline=acc1, width=4)
        dr.text((96, card_y + 28), active["tag"], font=f_tag, fill=acc1)
        dr.text((96, card_y + 70), active["title"], font=_font(54, "Bold"), fill=white)
        dr.rounded_rectangle([96, card_y + 150, 540, card_y + 216], radius=20, fill=acc1)
        dr.text((124, card_y + 165), f"COMMENT: {extra.get('keyword', 'START')}", font=_font(32, "Bold"), fill=(10, 12, 20, 255))
    else:
        # hook_question chips
        dr.rounded_rectangle([64, card_y, W - 64, card_y + 210], radius=28, fill=card_bg, outline=acc1, width=2)
        dr.text((96, card_y + 24), active["tag"], font=f_tag, fill=acc1)
        dr.text((96, card_y + 62), active["title"], font=f_title, fill=white)
        chips = extra.get("chips", [])
        cx = 96
        f_chip = _font(24, "Bold")
        for ch in chips[:3]:
            tw = dr.textbbox((0, 0), ch, font=f_chip)[2] + 36
            if cx + tw < W - 80:
                dr.rounded_rectangle([cx, card_y + 130, cx + tw, card_y + 178], radius=16, fill=(30, 41, 59, 230), outline=acc2, width=2)
                dr.text((cx + 18, card_y + 140), _clean_text(ch), font=f_chip, fill=white)
                cx += tw + 16

    # Word-by-word kinetic captions in lower-third safe zone (y=1380..1540)
    cap_words = active["cap"].split()
    if cap_words:
        rel = min(0.999, max(0.0, (t - active["start"]) / max(0.25, active["dur"])))
        active_idx = int(rel * len(cap_words))
        f_cap = _font(46, "Bold")
        # Group into chunks of 4 words
        chunk_idx = active_idx // 4
        chunk = cap_words[chunk_idx * 4 : (chunk_idx + 1) * 4]
        local_active = active_idx % 4
        line_str = " ".join(chunk)
        tw = dr.textbbox((0, 0), line_str, font=f_cap)[2]
        x_start = max(64, (W - tw) // 2)
        dr.rounded_rectangle([x_start - 28, 1390, x_start + tw + 28, 1476], radius=22, fill=(8, 10, 18, 220))
        cx = x_start
        for wi, w in enumerate(chunk):
            wcol = acc1 if wi == local_active else white
            dr.text((cx, 1406), w, font=f_cap, fill=wcol)
            cx += dr.textbbox((0, 0), w + " ", font=f_cap)[2]

    # Subtle progress bar at very bottom above IG safe margin
    bar_w = int((W - 128) * min(1.0, t / max(1.0, total_dur)))
    dr.rounded_rectangle([64, 1550, W - 64, 1558], radius=4, fill=(255, 255, 255, 60))
    if bar_w > 8:
        dr.rounded_rectangle([64, 1550, 64 + bar_w, 1558], radius=4, fill=acc1)

    return img


def _composite_final(
    base_mp4: Path,
    voice_wav: Path,
    beat_timings: list[dict[str, Any]],
    total_dur: float,
    spec: dict[str, Any],
    style_id: int,
    work_dir: Path,
) -> Path:
    """Loop/ping-pong C++ 3D base video + pipe RGBA overlay + mix voice -> final.mp4."""
    final_mp4 = work_dir / "final.mp4"
    fps = 24
    total_frames = int(math.ceil(total_dur * fps))

    # Build a ping-ponged 12s seamless C++ 3D loop first so there are zero hard cuts or frozen frames
    pingpong_mp4 = work_dir / "cpp_pingpong_12s.mp4"
    if not pingpong_mp4.exists():
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(base_mp4),
                "-filter_complex", "[0:v]reverse[r];[0:v][r]concat=n=2:v=1:a=0[v]",
                "-map", "[v]", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
                str(pingpong_mp4),
            ],
            check=True,
        )

    tmp_final = work_dir / ".final_tmp.mp4"
    cmd = [
        "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
        "-stream_loop", "-1", "-i", str(pingpong_mp4),
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-framerate", str(fps), "-i", "pipe:0",
        "-i", str(voice_wav),
        "-filter_complex", "[0:v]trim=duration={dur:.3f},setpts=PTS-STARTPTS[bg];[1:v]setpts=PTS-STARTPTS[ov];[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]".format(dur=total_dur),
        "-map", "[v]", "-map", "2:a",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-r", str(fps),
        "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(tmp_final),
    ]

    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        assert proc.stdin is not None
        for f_idx in range(total_frames):
            t = f_idx / float(fps)
            ov = _draw_overlay_frame(t, total_dur, spec, style_id, beat_timings)
            proc.stdin.write(ov.tobytes())
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg composite failed with rc={rc}")

    tmp_final.replace(final_mp4)
    return final_mp4


def _make_contact_sheet(final_mp4: Path, out_png: Path, dur: float) -> None:
    """Create a 4x2 contact sheet from final.mp4."""
    frames: list[Image.Image] = []
    for k in range(8):
        ts = min(dur - 0.2, 0.3 + k * (dur - 0.6) / 7.0)
        tmp_p = out_png.parent / f".cs_{k}.png"
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{ts:.2f}", "-i", str(final_mp4), "-frames:v", "1", str(tmp_p)],
            check=True,
        )
        im = Image.open(tmp_p).convert("RGB").resize((270, 480), Image.Resampling.LANCZOS)
        frames.append(im)
        tmp_p.unlink(missing_ok=True)
    sheet = Image.new("RGB", (270 * 4, 480 * 2), (10, 12, 18))
    for i, im in enumerate(frames):
        sheet.paste(im, ((i % 4) * 270, (i // 4) * 480))
    sheet.save(out_png)


def build_one(spec: dict[str, Any]) -> dict[str, Any]:
    slug = spec["slug"]
    meta = STYLE_MAP[slug]
    style_id = meta["style_id"]
    work_dir = OUT_ROOT / slug
    work_dir.mkdir(parents=True, exist_ok=True)

    base_mp4 = _extract_and_render_cpp(style_id, work_dir)
    voice_wav, beat_timings, total_dur = _build_voiceover(spec, meta["voice"], meta["rate"], work_dir)
    final_mp4 = _composite_final(base_mp4, voice_wav, beat_timings, total_dur, spec, style_id, work_dir)

    settings = load_settings()
    cfg = load_client("web-wizard")
    gate = qual_mod.run_gate(final_mp4, settings, cfg, script=None, placeholder_voice=False)
    check_path = work_dir / "check.json"
    write_json(check_path, gate)

    _make_contact_sheet(final_mp4, work_dir / "contact_sheet.png", total_dur)
    write_json(work_dir / "meta.json", {
        "slug": slug,
        "creator": spec["creator"],
        "cpp_style_id": style_id,
        "voice": meta["voice"],
        "duration_sec": round(total_dur, 2),
        "gate_pass": gate.get("pass"),
        "final_mp4": str(final_mp4),
    })
    return {"slug": slug, "style_id": style_id, "duration": round(total_dur, 2), "pass": gate.get("pass")}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="Build only a single slug, e.g. 01_justmates_tv")
    ap.add_argument("--workers", type=int, default=4, help="Parallel workers")
    args = ap.parse_args()

    targets = [s for s in REF15_SPECS if not args.only or s["slug"] == args.only]
    if not targets:
        print(f"No matching slug for --only {args.only}", file=sys.stderr)
        return 1

    results: list[dict[str, Any]] = []
    if len(targets) == 1 or args.workers <= 1:
        for s in targets:
            res = build_one(s)
            print(json.dumps(res), flush=True)
            results.append(res)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {ex.submit(build_one, s): s["slug"] for s in targets}
            for fut in concurrent.futures.as_completed(futs):
                res = fut.result()
                print(json.dumps(res), flush=True)
                results.append(res)

    passed = sum(1 for r in results if r["pass"])
    print(f"DONE: {passed}/{len(results)} passed quality gate.")
    return 0 if passed == len(results) else 2


if __name__ == "__main__":
    raise SystemExit(main())
