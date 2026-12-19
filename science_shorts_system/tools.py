"""Environment, voice, and verification helpers for 3d-science-shorts inside ww-reel-machine."""
from __future__ import annotations

import importlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
from typing import Optional

ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT_DIR = ROOT / "3d-science-shorts"
RUNS_DIR = ROOT / "runs" / "3d-science-shorts"
CACHE_DIR = pathlib.Path.home() / ".cache" / "portrait-voice"


def find_chrome() -> Optional[str]:
    env = os.environ.get("CHROME_PATH")
    cands = [env] if env else []
    cands += [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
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


def _mod_ok(mod: str) -> bool:
    try:
        importlib.import_module(mod)
        return True
    except Exception:
        return False


def doctor() -> dict[str, object]:
    chrome = find_chrome()
    kokoro_model = (CACHE_DIR / "kokoro-v1.0.onnx").is_file() and (CACHE_DIR / "kokoro-v1.0.onnx").stat().st_size > 1_000_000
    kokoro_voices = (CACHE_DIR / "voices-v1.0.bin").is_file() and (CACHE_DIR / "voices-v1.0.bin").stat().st_size > 1_000_000
    eleven_web_ok = (ROOT / "eleven_web.py").exists() and (
        (ROOT / ".eleven_session.json").exists() or (ROOT / ".eleven_chrome_profile").exists()
    )
    return {
        "kit_present": (KIT_DIR / "SKILL.md").exists() and (KIT_DIR / "scripts" / "edit.py").exists(),
        "python": sys.executable,
        "python_ok": sys.version_info >= (3, 10),
        "chrome_ok": bool(chrome),
        "chrome_path": chrome,
        "ffmpeg": _cmd_ok(["ffmpeg", "-version"]),
        "ffprobe": _cmd_ok(["ffprobe", "-version"]),
        "numpy": _mod_ok("numpy"),
        "pillow": _mod_ok("PIL"),
        "cv2": _mod_ok("cv2"),
        "websockets": _mod_ok("websockets"),
        "imageio_ffmpeg": _mod_ok("imageio_ffmpeg"),
        "kokoro_onnx": _mod_ok("kokoro_onnx"),
        "soundfile": _mod_ok("soundfile"),
        "faster_whisper": _mod_ok("faster_whisper"),
        "kokoro_models": kokoro_model and kokoro_voices,
        "edge_tts_ok": _cmd_ok([sys.executable, "-m", "edge_tts", "--help"]),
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
    fps_raw = v.get("r_frame_rate", "0/1")
    num, den = (int(x) for x in fps_raw.split("/")) if "/" in fps_raw else (int(fps_raw or 0), 1)
    fps = round(num / den, 2) if den else 0.0
    return {
        "file": str(video_path),
        "size_mb": round(int(fmt.get("size", 0)) / (1024 * 1024), 2),
        "duration_sec": round(float(fmt.get("duration", 0)), 2),
        "width": v.get("width"),
        "height": v.get("height"),
        "fps": fps,
        "has_audio": a is not None,
    }


def synth_external_narration(
    script_lines: list[str],
    out_wav: pathlib.Path,
    out_words_json: pathlib.Path,
    provider: str = "edge",
    voice: Optional[str] = None,
    lang: str = "en",
) -> tuple[pathlib.Path, pathlib.Path]:
    """Synthesize script_lines using ww-reel-machine voices (edge / elevenlabs_web / say) and time words via faster-whisper."""
    import wave
    import numpy as np

    sys.path.insert(0, str(ROOT))
    import voices
    from faster_whisper import WhisperModel

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    clips_dir = out_wav.parent / "ext_clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    pcm_parts = []
    sr = 24000
    word_rows: list[list[object]] = []
    cursor_sec = 0.0
    gap_sec = 0.22

    model = WhisperModel("tiny.en", device="cpu", compute_type="int8", download_root=str(CACHE_DIR), local_files_only=True)

    for i, line in enumerate(script_lines, 1):
        line = line.strip()
        if not line:
            continue
        raw_mp3 = clips_dir / f"line_{i:02d}.mp3"
        wav_24k = clips_dir / f"line_{i:02d}.wav"
        voices.synth_clip(
            line,
            raw_mp3,
            backend=provider,
            voice_id=voice or ("Vikram" if provider == "elevenlabs_web" else ""),
            lang=lang,
        )
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(raw_mp3), "-ar", str(sr), "-ac", "1", "-c:a", "pcm_s16le", str(wav_24k)],
            check=True,
        )
        with wave.open(str(wav_24k), "rb") as wf:
            frames = wf.readframes(wf.getnframes())
            arr = np.frombuffer(frames, dtype=np.int16)
        dur_line = len(arr) / sr

        # Word timestamps inside this line
        segs, _ = model.transcribe(str(wav_24k), word_timestamps=True, language="en")
        heard = []
        for s in segs:
            for w in getattr(s, "words", []) or []:
                heard.append((float(w.start), float(w.end), w.word.strip()))

        expected_words = line.split()
        if len(heard) == len(expected_words):
            for (ws, we, _), ew in zip(heard, expected_words):
                word_rows.append([round(cursor_sec + ws, 3), round(cursor_sec + max(ws + 0.05, we), 3), ew])
        else:
            # Proportional fallback preserving exact script words
            step = dur_line / max(1, len(expected_words))
            for idx, ew in enumerate(expected_words):
                ws = cursor_sec + idx * step
                we = cursor_sec + (idx + 1) * step
                word_rows.append([round(ws, 3), round(we, 3), ew])

        pcm_parts.append(arr)
        pcm_parts.append(np.zeros(int(gap_sec * sr), dtype=np.int16))
        cursor_sec += dur_line + gap_sec

    # 0.6s tail for final shot motion
    pcm_parts.append(np.zeros(int(0.6 * sr), dtype=np.int16))
    full_pcm = np.concatenate(pcm_parts)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(full_pcm.tobytes())

    out_words_json.write_text(json.dumps(word_rows, indent=2), encoding="utf-8")
    return out_wav, out_words_json
