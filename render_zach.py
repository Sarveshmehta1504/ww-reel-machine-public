#!/usr/bin/env python3
"""Adapter for reelmachine/renderers.py ('zach' 3D Zach-D-Films renderer) using zach_chai_reel."""
import json, pathlib, subprocess, tempfile, time, wave
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent
ZACH_DIR = ROOT / 'zach_chai_reel'


def _compute_rms_30fps(vo_wav: str, dur: float, fps: int = 30) -> list[float]:
    n_frames = max(1, int(dur * fps))
    if not vo_wav or not pathlib.Path(vo_wav).exists():
        return [0.0] * n_frames
    try:
        with wave.open(str(vo_wav), 'rb') as wf:
            sr = wf.getframerate()
            ch = wf.getnchannels()
            raw = wf.readframes(wf.getnframes())
        samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if ch > 1:
            samples = samples.reshape(-1, ch).mean(axis=1)
        step = max(1, sr // fps)
        rms = []
        for i in range(n_frames):
            seg = samples[i * step:(i + 1) * step]
            val = float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0
            rms.append(round(min(1.0, val * 5.0), 3))
        return rms
    except Exception:
        return [0.0] * n_frames


def write_timing(script: dict, vo_wav: str) -> float:
    beats = script.get('beats', [])
    dur = sum(float(b.get('dur', 0)) for b in beats) or 25.0
    doc = {
        'duration': round(dur, 3),
        'id': script.get('topic', 'ww-series-zach'),
        'beats': beats,
        'rms': _compute_rms_30fps(vo_wav, dur, 30),
    }
    (ZACH_DIR / 'src' / 'episodeTiming.json').write_text(json.dumps(doc, ensure_ascii=False, indent=2))
    return dur


def render_video(script: dict, vo_wav: str, out_mp4: str):
    t0 = time.time()
    dur = write_timing(script, vo_wav)
    with tempfile.TemporaryDirectory() as td:
        silent = pathlib.Path(td) / 'silent.mp4'
        subprocess.run(['node', 'render.mjs', 'video', str(silent), '30'], cwd=str(ZACH_DIR), check=True)
        subprocess.run([
            'ffmpeg', '-y', '-v', 'error',
            '-i', str(silent), '-i', str(vo_wav),
            '-map', '0:v', '-map', '1:a',
            '-vf', 'scale=1080:1920:flags=lanczos',
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', '192k', '-t', f'{dur:.3f}', str(out_mp4),
        ], check=True)
    print(f'[zach] Rendered {dur:.2f}s 3D episode in {time.time() - t0:.1f}s -> {out_mp4}')
    return out_mp4
