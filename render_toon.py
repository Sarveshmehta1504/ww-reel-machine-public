#!/usr/bin/env python3
"""Adapter for reelmachine/renderers.py ('toon' renderer) using steamed_cartoon_reel."""
import json, os, pathlib, subprocess, time, wave
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent
TOON_DIR = ROOT / 'steamed_cartoon_reel'
ASSETS_TOON = ROOT / 'assets' / 'toon'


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


def _build_art_manifest() -> dict:
    link = TOON_DIR / 'assets'
    if (ROOT / 'assets').exists() and not link.exists():
        os.symlink(str(ROOT / 'assets'), str(link))
    chars = {}
    if ASSETS_TOON.exists():
        for cdir in sorted(ASSETS_TOON.iterdir()):
            if not cdir.is_dir():
                continue
            rig = {}
            rig_p = cdir / 'rig.json'
            if rig_p.exists():
                try:
                    rig = json.loads(rig_p.read_text())
                except Exception:
                    rig = {}
            files = {}
            for f in sorted(cdir.glob('*.png')):
                files[f.stem] = f'./assets/toon/{cdir.name}/{f.name}'
            if files:
                chars[cdir.name] = {'rig': rig, 'files': files}
    return {'characters': chars}


def render_video(script: dict, vo_wav: str, out_mp4: str, port: int = 5189):
    t0 = time.time()
    beats = script.get('beats', [])
    dur = sum(float(b.get('dur', 0)) for b in beats)
    if dur <= 0:
        dur = 25.0
    fps = 30
    n_frames = int(dur * fps)

    timing_doc = {
        'duration': round(dur, 3),
        'id': script.get('topic', 'ww-series'),
        'beats': beats,
        'rms': _compute_rms_30fps(vo_wav, dur, fps),
    }
    (TOON_DIR / 'src' / 'narrationTiming.json').write_text(json.dumps(timing_doc, ensure_ascii=False, indent=2))
    (TOON_DIR / 'src' / 'artPacks.json').write_text(json.dumps(_build_art_manifest(), ensure_ascii=False, indent=2))

    srv = subprocess.Popen(
        ['python3', '-m', 'http.server', str(port), '--directory', str(TOON_DIR)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(1.0)
    try:
        cmd = [
            'ffmpeg', '-y', '-v', 'error',
            '-f', 'image2pipe', '-vcodec', 'mjpeg', '-r', str(fps), '-i', '-',
            '-i', str(vo_wav),
            '-map', '0:v', '-map', '1:a',
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', '192k', '-t', f'{dur:.3f}', str(out_mp4)
        ]
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
            page.goto(f'http://localhost:{port}/index.html', wait_until='networkidle')
            page.wait_for_function("typeof window.__renderAtTime === 'function'", timeout=15000)
            page.evaluate('window.__headlessStepping = true;')
            page.evaluate('window.__renderAtTime(0);')
            time.sleep(0.2)
            for fidx in range(n_frames):
                page.evaluate(f'window.__renderAtTime({fidx / fps:.4f});')
                ff.stdin.write(page.screenshot(type='jpeg', quality=90))
            browser.close()
        ff.stdin.close()
        rc = ff.wait()
        if rc != 0:
            raise RuntimeError(f'ffmpeg exited {rc}')
    finally:
        if 'ff' in locals() and ff.poll() is None:
            try:
                ff.stdin.close()
            except Exception:
                pass
            ff.terminate()
            ff.wait()
        srv.terminate()
        srv.wait()
    print(f'[toon] Rendered {n_frames} frames ({dur:.2f}s) in {time.time() - t0:.1f}s -> {out_mp4}')
    return out_mp4
