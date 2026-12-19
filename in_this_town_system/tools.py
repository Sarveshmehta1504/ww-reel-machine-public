"""Environment, renderer, and voice helpers for the In This Town 3D cartoon system."""
from __future__ import annotations

import asyncio
import json
import os
import pathlib
import shutil
import subprocess
import sys
from typing import Optional

ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT_DIR = ROOT / "in-this-town"
RUNS_DIR = ROOT / "runs" / "in-this-town"


def find_chrome() -> Optional[str]:
    env = os.environ.get("CHROME_PATH")
    cands = [env] if env else []
    cands += [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    return next((c for c in cands if c and os.path.exists(c)), None)


def _cmd_ok(cmd: list[str]) -> bool:
    try:
        return subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    except Exception:
        return False


def doctor() -> dict[str, object]:
    node_ok = _cmd_ok(["node", "--version"])
    ffmpeg_ok = _cmd_ok(["ffmpeg", "-version"])
    ffprobe_ok = _cmd_ok(["ffprobe", "-version"])
    chrome = find_chrome()
    nm = KIT_DIR / "node_modules"
    nm_ok = (nm / "puppeteer-core").exists() and (nm / "three").exists()
    edge_ok = _cmd_ok([sys.executable, "-m", "edge_tts", "--help"])
    eleven_web_ok = (ROOT / "eleven_web.py").exists() and ((ROOT / ".eleven_session.json").exists() or (ROOT / ".eleven_chrome_profile").exists())
    return {
        "kit_present": (KIT_DIR / "scripts" / "make.mjs").exists(),
        "node_ok": node_ok,
        "node_modules_installed": nm_ok,
        "chrome_ok": bool(chrome),
        "chrome_path": chrome,
        "ffmpeg": ffmpeg_ok,
        "ffprobe": ffprobe_ok,
        "edge_tts_ok": edge_ok,
        "eleven_web_session": eleven_web_ok,
    }


def ffprobe_summary(video_path: pathlib.Path) -> dict[str, object]:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(r.stdout)
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    return {
        "file": str(video_path),
        "size_mb": round(int(fmt.get("size", 0)) / (1024 * 1024), 2),
        "duration_sec": round(float(fmt.get("duration", 0)), 2),
        "width": v.get("width"),
        "height": v.get("height"),
        "has_audio": a is not None,
    }


def synth_narration_track(story: dict, work_dir: pathlib.Path, provider: str = "edge", voice: Optional[str] = None) -> tuple[pathlib.Path, list]:
    """Synthesize story['lines'] into a single WAV track aligned to each line's start second, returning (wav_path, words)."""
    work_dir.mkdir(parents=True, exist_ok=True)
    dur = float(story["duration"])
    lines = story.get("lines") or []
    if not lines:
        silent_wav = work_dir / "narration.wav"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(dur), str(silent_wav)],
            check=True,
        )
        return silent_wav, []

    clips = []
    words = []
    sys.path.insert(0, str(ROOT))
    import voices
    lang = story.get("lang", "en")

    try:
        for idx, (start_sec, text) in enumerate(lines):
            start_f = float(start_sec)
            next_start = float(lines[idx + 1][0]) if idx + 1 < len(lines) else dur
            gap = max(0.3, next_start - start_f)
            raw = work_dir / f"line_{idx:02d}.mp3"
            wav = work_dir / f"line_{idx:02d}.wav"
            voices.tts(text, raw, voice=voice, lang=lang, backend=provider, web_voice=voice, edge_voice=voice)

            if raw.exists():
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-ar", "44100", "-ac", "1", str(wav)], check=True)

            # Probe line duration and estimate per-word timestamps
            pr = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(wav)],
                capture_output=True, text=True, check=True,
            )
            clip_dur = float(pr.stdout.strip() or 0.5)
            used_dur = min(clip_dur, gap)
            toks = [w.strip(".,!?;:\"'") for w in text.split() if w.strip(".,!?;:\"'")]
            if toks:
                step = used_dur / len(toks)
                for j, w in enumerate(toks):
                    words.append([round(start_f + j * step, 3), round(start_f + (j + 1) * step, 3), w.lower()])
            clips.append((start_f, wav))
    finally:
        if "eleven_web" in sys.modules:
            sys.modules["eleven_web"].close_session()

    out_wav = work_dir / "narration.wav"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono:d={dur}"]
    filter_parts = []
    mix_inputs = ["[0:a]"]
    for i, (st, wpath) in enumerate(clips, start=1):
        cmd += ["-i", str(wpath)]
        delay_ms = int(round(st * 1000))
        filter_parts.append(f"[{i}:a]adelay={delay_ms}|{delay_ms}[d{i}]")
        mix_inputs.append(f"[d{i}]")
    filter_parts.append(f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    cmd += ["-filter_complex", ";".join(filter_parts), "-map", "[out]", "-t", str(dur), "-ar", "44100", "-ac", "1", str(out_wav)]
    subprocess.run(cmd, check=True)
    return out_wav, words
