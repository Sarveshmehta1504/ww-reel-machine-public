#!/usr/bin/env python3
"""Luxury Jewellery 'Sketch-to-Gold' Reveal Reel (1080x1920, 9:16, 15.0s).
Modeled directly on the Tanishq 'Kundan Stories' reference video:
- Warm ivory drafting-paper canvas with subtle texture
- 1:1 pixel-aligned pencil sketch of the exact real Krishna Jewellers necklace & earrings
- Smooth sweeping/rotating diagonal reveal line with soft cast shadow
- Both original logos (Krishna Jewellers & Hare Krishna Jewellers) at top
- Clean luxury callouts + Sanand address & phone at bottom
- Uses the reference video's luxury instrumental soundtrack
"""
import datetime, json, math, os, pathlib, subprocess
import numpy as np
import soundfile as sf
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageOps

import render_client as rc

W, H, FPS = 1080, 1920, 30
ROOT = pathlib.Path(__file__).resolve().parent


def _prepare_jewellery_and_sketch(img_path):
    """Load real jewellery photo, clean white studio background, and build 1:1 pencil sketch."""
    raw = Image.open(ROOT / img_path).convert('RGB')
    # Crop out any outer tag/margin slightly if needed; for c756f4fe, paint out top-left price tag cleanly
    arr = np.array(raw)
    h0, w0 = arr.shape[:2]
    # Sample clean studio background color from right margin
    bg_col = np.median(arr[int(h0 * 0.15):int(h0 * 0.35), int(w0 * 0.85):int(w0 * 0.95)], axis=(0, 1)).astype(np.uint8)
    if 'c756f4fe' in str(img_path):
        # Cleanly mask out the small paper tag in top-left (x: 50..135, y: 210..330 on 576x1024)
        x1, y1, x2, y2 = int(w0 * 0.09), int(h0 * 0.21), int(w0 * 0.24), int(h0 * 0.32)
        arr[y1:y2, x1:x2] = bg_col
    raw_clean = Image.fromarray(arr)

    # Fit onto 1080x1920 warm ivory drafting paper canvas (centered in lower-middle y=520..1650)
    target_w, target_h = 940, 1140
    fitted = ImageOps.contain(raw_clean, (target_w, target_h), Image.LANCZOS)

    # Create warm ivory drafting paper background
    rng = np.random.default_rng(1998)
    paper = np.full((H, W, 3), (242, 239, 233), dtype=np.float32)
    grain = rng.normal(0, 2.5, (H, W, 1)).astype(np.float32)
    paper = np.clip(paper + grain, 0, 255).astype(np.uint8)

    # Blend fitted photo smoothly onto paper using luminance/distance mask for studio background
    f_arr = np.array(fitted, dtype=np.float32)
    fh, fw = f_arr.shape[:2]
    px, py = (W - fw) // 2, 540 + (target_h - fh) // 2

    # Soft rectangular edge feathering so studio background melts seamlessly into paper
    alpha = np.ones((fh, fw), dtype=np.float32)
    edge = 40
    for k in range(edge):
        v = (k + 1) / edge
        alpha[k, :] = np.minimum(alpha[k, :], v)
        alpha[fh - 1 - k, :] = np.minimum(alpha[fh - 1 - k, :], v)
        alpha[:, k] = np.minimum(alpha[:, k], v)
        alpha[:, fw - 1 - k] = np.minimum(alpha[:, fw - 1 - k], v)

    # Smoothly lift neutral studio background (including light gray table shadow) to warm ivory paper
    bg_diff = np.array([242, 239, 233], dtype=np.float32) - bg_col.astype(np.float32)
    sat = np.std(f_arr, axis=2)
    lum = np.mean(f_arr, axis=2)
    is_bg = (sat < 22) & (lum > 145)
    f_arr[is_bg] = np.clip(f_arr[is_bg] + bg_diff * 0.95, 228, 255)

    real_canvas = paper.copy().astype(np.float32)
    a3 = alpha[..., None]
    real_canvas[py:py + fh, px:px + fw] = real_canvas[py:py + fh, px:px + fw] * (1 - a3) + f_arr * a3
    real_im = Image.fromarray(np.clip(real_canvas, 0, 255).astype(np.uint8)).convert('RGBA')

    # Generate 1:1 pixel-aligned pencil sketch from the exact fitted jewellery (pure PIL + NumPy)
    f_u8 = Image.fromarray(np.clip(f_arr, 0, 255).astype(np.uint8))
    gray_im = f_u8.convert('L')
    gray = np.array(gray_im, dtype=np.float32)
    inv_im = Image.fromarray((255 - gray).astype(np.uint8))
    blur = np.array(inv_im.filter(ImageFilter.GaussianBlur(12)), dtype=np.float32)
    denom = np.maximum(1.0, 255.0 - blur)
    sketch = np.minimum(255.0, gray * 256.0 / denom)
    # Fine pencil outline detail via FIND_EDGES
    edges = np.array(gray_im.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(1)), dtype=np.float32)
    sketch_f = np.clip(sketch - edges * 0.45, 25, 255)
    # Map sketch onto warm ivory paper tone
    sketch_rgb = np.stack([
        np.clip(sketch_f * 0.95, 0, 242),
        np.clip(sketch_f * 0.94, 0, 239),
        np.clip(sketch_f * 0.91, 0, 233),
    ], axis=2)

    sketch_canvas = paper.copy().astype(np.float32)
    sketch_canvas[py:py + fh, px:px + fw] = sketch_canvas[py:py + fh, px:px + fw] * (1 - a3) + sketch_rgb * a3
    sketch_im = Image.fromarray(np.clip(sketch_canvas, 0, 255).astype(np.uint8)).convert('RGBA')

    return real_im, sketch_im


_G = {}


def _init_worker(client_cfg, img_path):
    _G['client'] = client_cfg
    _G['pal'] = {k: tuple(v) for k, v in client_cfg['palette'].items()}
    real_im, sketch_im = _prepare_jewellery_and_sketch(img_path)

    # Add subtle architectural drafting lines + handwritten-style callout annotations to sketch_im
    ds = ImageDraw.Draw(sketch_im, 'RGBA')
    f_prim = client_cfg['fonts']['primary']
    f_fall = client_cfg['fonts']['fallback']
    # Subtle circular construction guides behind sketch
    ds.ellipse((190, 680, 890, 1380), outline=(140, 134, 124, 55), width=2)
    ds.ellipse((250, 740, 830, 1320), outline=(140, 134, 124, 45), width=2)
    rc.draw_mixed(ds, (235, 1460), '22K Craftsmanship', 28, (115, 108, 98, 200), f_prim, f_fall, anchor='mm')
    rc.draw_mixed(ds, (830, 1420), 'Handcrafted Detail', 28, (115, 108, 98, 200), f_prim, f_fall, anchor='mm')

    _G['real_im'] = real_im
    _G['sketch_im'] = sketch_im
    _G['logos_top'] = [rc._load_logo_rgba(lp, 108) for lp in client_cfg['logos']]

    # Pre-render static top brand header + bottom contact footer overlay
    ov, dov = rc.layer(W, H)
    lgs = _G['logos_top']
    if len(lgs) >= 2:
        dov.line((W // 2, 72, W // 2, 168), fill=(180, 148, 65, 190), width=2)
        ov.paste(lgs[0], (W // 2 - 42 - lgs[0].width, 120 - lgs[0].height // 2), lgs[0])
        ov.paste(lgs[1], (W // 2 + 42, 120 - lgs[1].height // 2), lgs[1])
    rc.draw_mixed(dov, (W // 2, 222), 'PRESENTS', 24, (115, 104, 86, 220), f_prim, f_fall, anchor='mm')
    rc.draw_mixed(dov, (W // 2, 290), 'Heritage Stories', 62, (38, 34, 28, 255), f_prim, f_fall, anchor='mm')
    rc.draw_mixed(dov, (W // 2, 354), 'Intricately crafted for you', 32, (98, 90, 78, 235), f_prim, f_fall, anchor='mm')

    # Clean bottom address & phone bar
    rc.draw_mixed(dov, (W // 2, 1745), client_cfg['address_gu'], 42, (28, 34, 30, 245), f_prim, f_fall, anchor='mm')
    rc.draw_mixed(dov, (W // 2, 1808), f"{client_cfg['address_en']}  •  {client_cfg['phone']}", 30, (98, 86, 62, 235), f_prim, f_fall, anchor='mm')
    _G['overlay'] = ov


def _render_frame(fidx):
    t = fidx / FPS
    total = 15.0

    # Keyframe motion matching Tanishq 'Kundan Stories' sweeping diagonal wipe:
    # 0-3s: angle sweeps -22deg -> +25deg, offset moves left -> center
    # 3-7s: angle rotates +25deg -> +115deg, revealing right -> bottom
    # 7-11.5s: full real gold reveal (offset pushes far out so 100% real gold is visible!)
    # 11.5-15s: diagonal sweeps gently back across for luxury craftsmanship loop
    if t < 3.5:
        p = t / 3.5
        ang = math.radians(-22 + p * 45)
        offset = -240 + p * 260
    elif t < 7.5:
        p = (t - 3.5) / 4.0
        ang = math.radians(23 + p * 95)
        offset = 20 + p * 180
    elif t < 11.5:
        p = (t - 7.5) / 4.0
        ang = math.radians(118 + p * 40)
        # Negative offset makes dist > 0 everywhere -> 100% REAL GOLD necklace revealed!
        offset = 120 - math.sin(p * math.pi) * 1100
    else:
        p = (t - 11.5) / 3.5
        ang = math.radians(158 + p * 35)
        offset = 200 - p * 260

    # Compute signed distance to rotating line through center (W/2, 1080)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = math.cos(ang), math.sin(ang)
    dist = (xx - W * 0.5) * nx + (yy - 1080.0) * ny - offset

    # Smooth 4px anti-aliased edge for crisp paper-cut diagonal wipe
    mask = np.clip(0.5 + dist / 4.0, 0.0, 1.0)[..., None]

    # Subtle cast shadow along the diagonal wipe edge onto the sketch side
    shadow_band = np.exp(-np.maximum(0.0, -dist) / 28.0) * (dist < 0) * 0.16
    shadow_3 = (1.0 - shadow_band)[..., None]

    real_arr = np.array(_G['real_im'], dtype=np.float32)
    sketch_arr = np.array(_G['sketch_im'], dtype=np.float32) * shadow_3

    comp = real_arr * mask + sketch_arr * (1.0 - mask)
    # Crisp subtle white highlight line right on the diagonal cut
    edge_line = np.exp(-(dist ** 2) / 6.0)[..., None] * 28.0
    comp = np.clip(comp + edge_line, 0, 255).astype(np.uint8)

    out = Image.fromarray(comp, mode='RGBA')
    out.paste(_G['overlay'], (0, 0), _G['overlay'])
    return out.convert('RGB').tobytes()


def main():
    client_cfg = json.loads((ROOT / 'clients/krishna-jewellers/client.json').read_text())
    img_path = 'assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400173_c756f4fe.jpg'

    today = datetime.date.today().isoformat()
    out_dir = ROOT / 'output' / 'krishna-jewellers' / today
    work = out_dir / 'work_sketch'
    work.mkdir(parents=True, exist_ok=True)

    total_dur = 15.0
    n_frames = int(total_dur * FPS)

    ref_mp4 = ROOT / 'assets/krishna jewellers/REFERANCE VIDEO/608758eee3ae876de0cd444577141423_720w.mp4'
    ref_wav = work / 'ref_bgm.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(ref_mp4), '-ar', '44100', '-ac', '1', str(ref_wav)], check=True)
    a, sr = sf.read(ref_wav, dtype='float32')
    need = int(total_dur * sr)
    if len(a) < need:
        a = np.tile(a, (need // len(a)) + 1)[:need]
    else:
        a = a[:need]
    fade_n = int(0.6 * sr)
    a[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
    audio_wav = work / 'audio.wav'
    sf.write(audio_wav, a, sr)

    out_mp4 = out_dir / 'krishna-jewellers_sketch_to_gold_9x16.mp4'
    cmd = [
        'ffmpeg', '-y', '-v', 'error',
        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-i', str(audio_wav),
        '-map', '0:v', '-map', '1:a',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '192k', '-t', f'{total_dur:.2f}', str(out_mp4)
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(processes=min(6, os.cpu_count() or 4), initializer=_init_worker, initargs=(client_cfg, img_path)) as pool:
        for raw in pool.imap(_render_frame, range(n_frames), chunksize=12):
            proc.stdin.write(raw)
    proc.stdin.close()
    rc_code = proc.wait()
    if rc_code != 0:
        raise RuntimeError(f'ffmpeg exited {rc_code}')
    print('OUTPUT:', out_mp4)


if __name__ == '__main__':
    main()
