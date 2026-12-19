"""Web Wizard 3D WebGL Motion-Graphic Renderer (--style 3d).
Uses Three.js (web3d/scene.html) inside headless Chromium + local HTTP server,
capturing deterministic 1080x1920 frames and piping directly to FFmpeg with audio.
"""
import math, json, threading, subprocess, pathlib
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

W, H, FPS = 1080, 1920, 30
ROOT = pathlib.Path(__file__).resolve().parent


def _serve_web3d():
    class QuietHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(ROOT / 'web3d'), **kwargs)
        def log_message(self, *args): pass

    srv = ThreadingHTTPServer(('127.0.0.1', 0), QuietHandler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, srv.server_address[1]


def render_video(script, audio, out):
    from playwright.sync_api import sync_playwright
    srv, port = _serve_web3d()
    total = int(math.ceil((script['beats'][-1]['start'] + script['beats'][-1]['dur']) * FPS))
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-vcodec', 'png', '-r', str(FPS),
           '-i', '-', '-i', str(audio), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'],
            )
            page = browser.new_page(viewport={'width': W, 'height': H})
            page.goto(f'http://127.0.0.1:{port}/scene.html', wait_until='networkidle')
            page.evaluate('s => window.setScript(s)', script)
            for fi in range(total):
                page.evaluate('t => window.renderAt(t)', fi / FPS)
                proc.stdin.write(page.screenshot(type='png'))
            browser.close()
    finally:
        proc.stdin.close()
        srv.shutdown()
    if proc.wait() != 0:
        raise RuntimeError('ffmpeg failed')
