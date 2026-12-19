#!/usr/bin/env python3
"""'PRESS FOR JEWELLERY' Photorealistic Brass Photo-Booth Strip Reel (1080x1920, 9:16).
Uses photorealistic generated brass button & dispenser plates + REAL uploaded Krishna Jewellers
product photographs composited into the animated photo strip with tray occlusion & macro zoom.
"""
import datetime, json, math, os, pathlib, subprocess
import numpy as np
import soundfile as sf
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageOps

import render_client as rc

W, H, FPS = 1080, 1920, 30
ROOT = pathlib.Path(__file__).resolve().parent


def _build_photo_strip(img_paths, strip_w=152, frame_w=122, frame_h=200):
    pad_x = (strip_w - frame_w) // 2
    pad_top = 14
    gap = 10
    n = len(img_paths)
    strip_h = pad_top * 2 + n * frame_h + (n - 1) * gap
    strip = Image.new('RGBA', (strip_w, strip_h), (246, 240, 228, 255))
    d = ImageDraw.Draw(strip, 'RGBA')
    d.rectangle((0, 0, strip_w - 1, strip_h - 1), outline=(210, 200, 182, 255), width=2)
    for i, p in enumerate(img_paths):
        raw = Image.open(ROOT / p).convert('RGB')
        # Match portrait frame dimensions (122x200) so ImageOps.fit preserves 100% of jewellery with zero white space
        prod = ImageOps.fit(raw, (frame_w, frame_h), Image.LANCZOS).convert('RGBA')
        y = pad_top + i * (frame_h + gap)
        strip.paste(prod, (pad_x, y))
        d.rectangle((pad_x, y, pad_x + frame_w - 1, y + frame_h - 1), outline=(188, 176, 156, 255), width=2)
    return strip


_G = {}


def _init_worker(client_cfg, img_paths):
    _G['client'] = client_cfg
    _G['pal'] = {k: tuple(v) for k, v in client_cfg['palette'].items()}
    plates_dir = ROOT / 'assets' / 'krishna jewellers' / 'photobooth_plates'
    _G['btn'] = Image.open(plates_dir / 'plate_button.jpg').convert('RGBA').resize((W, H), Image.LANCZOS)
    disp = Image.open(plates_dir / 'plate_dispenser.jpg').convert('RGBA').resize((W, H), Image.LANCZOS)
    _G['disp'] = disp
    # Front tray lip patch (x=250..830, y=1355..1520) to occlude bottom of strip inside catch tray
    _G['tray_lip'] = disp.crop((250, 1355, 830, 1520))
    # Top roller lip patch (x=270..810, y=635..735) so strip emerges from under upper roller
    _G['roller_lip'] = disp.crop((270, 635, 810, 735))
    # Full 3-photo strip sized to fit cleanly from roller (y=720) above catch tray lip (y=1355) -> 625px tall
    _G['strip'] = _build_photo_strip(img_paths, strip_w=152, frame_w=122, frame_h=200)
    _G['logos_sm'] = [rc._load_logo_rgba(lp, 74) for lp in client_cfg['logos']]
    _G['logos_lg'] = [rc._load_logo_rgba(lp, 160) for lp in client_cfg['logos']]


def _compose_dispenser_with_strip(feed_frac):
    """Feed_frac in [0..1]: 0 = hidden in roller, 1 = full strip resting in brass tray."""
    b = _G['disp'].copy()
    strip = _G['strip']
    # Strip height is ~880px; we scale it slightly or let it feed from y=720 down to y=1405 (685px span)
    # Fit strip to 625px tall so all 3 uncut photos sit clearly visible above the tray lip (y=1355)
    target_h = 625
    target_w = max(1, int(strip.width * (target_h / strip.height)))
    s_img = strip.resize((target_w, target_h), Image.LANCZOS)

    vis_h = max(6, int(target_h * rc.clamp(feed_frac)))
    crop = s_img.crop((0, target_h - vis_h, target_w, target_h))
    sx = (W - target_w) // 2
    sy = 715

    # Soft drop shadow behind strip
    sh_im = Image.new('RGBA', (target_w + 24, vis_h + 24), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh_im, 'RGBA')
    ds.rectangle((12, 8, target_w + 12, vis_h + 14), fill=(15, 10, 4, 115))
    sh_im = sh_im.filter(ImageFilter.GaussianBlur(7))
    b.paste(sh_im, (sx - 12, sy - 8), sh_im)

    b.paste(crop, (sx, sy), crop)
    # Re-paste top roller lip over strip top edge & bottom tray lip over strip bottom if it reaches tray
    b.paste(_G['roller_lip'], (270, 635), _G['roller_lip'])
    if sy + vis_h > 1355:
        b.paste(_G['tray_lip'], (250, 1355), _G['tray_lip'])
    return b


def _render_frame(fidx):
    t = fidx / FPS
    pal = _G['pal']
    client = _G['client']
    f_prim = client['fonts']['primary']
    f_fall = client['fonts']['fallback']

    # Scene 1 (0.0 - 2.0s): Photorealistic PRESS FOR JEWELLERY button with subtle zoom + warm press glow
    if t < 2.0:
        zoom = 1.0 + 0.06 * (t / 2.0)
        zw, zh = int(W * zoom), int(H * zoom)
        b = _G['btn'].resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw + W) // 2, (zh + H) // 2))
        if 0.75 <= t <= 1.50:
            gp = math.sin(math.pi * (t - 0.75) / 0.75)
            glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            dg = ImageDraw.Draw(glow, 'RGBA')
            dg.ellipse((350, 790, 590, 1030), fill=(255, 240, 185, int(65 * gp)))
            glow = glow.filter(ImageFilter.GaussianBlur(28))
            b.paste(glow, (0, 0), glow)

    # Scene 2 (2.0 - 4.0s): Dispenser wakes up, strip begins emerging from rollers
    elif t < 4.0:
        lt = t - 2.0
        feed = rc.eo(lt / 2.0) * 0.34
        b = _compose_dispenser_with_strip(feed)
        zoom = 1.0 + 0.04 * (lt / 2.0)
        zw, zh = int(W * zoom), int(H * zoom)
        b = b.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw + W) // 2, (zh + H) // 2))

    # Scene 3 (4.0 - 6.6s): Macro zoom on emerging strip (Frames 1 & 2)
    elif t < 6.6:
        lt = t - 4.0
        feed = 0.34 + 0.38 * (lt / 2.6)
        full = _compose_dispenser_with_strip(feed)
        cw, ch = int(W / 2.05), int(H / 2.05)
        cx, cy = W // 2, int(920 + (lt / 2.6) * 90)
        x0 = max(0, min(W - cw, cx - cw // 2))
        y0 = max(0, min(H - ch, cy - ch // 2))
        b = full.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)

    # Scene 4 (6.6 - 9.2s): Macro zoom on lower strip & brass tray (Frames 2 & 3)
    elif t < 9.2:
        lt = t - 6.6
        feed = 0.72 + 0.28 * rc.eo(lt / 2.0)
        full = _compose_dispenser_with_strip(feed)
        cw, ch = int(W / 1.95), int(H / 1.95)
        cx, cy = W // 2, int(1080 + (lt / 2.6) * 110)
        x0 = max(0, min(W - cw, cx - cw // 2))
        y0 = max(0, min(H - ch, cy - ch // 2))
        b = full.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)

    # Scene 5 (9.2 - 13.0s): Full 3-photo strip resting above tray + Krishna Jewellers & Hare Krishna Jewellers Brand Reveal
    else:
        lt = t - 9.2
        b = _compose_dispenser_with_strip(1.0)
        p = rc.eo(lt / 0.4)

        cw, ch = 880, 224
        lcard, dl = rc.layer(cw, ch)
        dl.rounded_rectangle((0, 0, cw - 1, ch - 1), 30, fill=(255, 255, 255, int(252 * p)), outline=(*pal['gold'], 240), width=4)
        lgs = _G['logos_lg']
        if len(lgs) >= 2:
            dl.line((cw // 2, 28, cw // 2, ch - 28), fill=(*pal['gold'], 200), width=3)
            lcard.paste(lgs[0], (cw // 4 - lgs[0].width // 2, (ch - lgs[0].height) // 2), lgs[0])
            lcard.paste(lgs[1], (3 * cw // 4 - lgs[1].width // 2, (ch - lgs[1].height) // 2), lgs[1])
        rc.put(b, lcard, (W - cw) // 2, 110, a=p)

        cta, dc = rc.layer(W, 270)
        dc.rounded_rectangle((110, 10, W - 110, 246), 30, fill=(8, 32, 16, int(245 * p)), outline=(*pal['gold'], 235), width=4)
        rc.draw_mixed(dc, (W // 2, 72), client['address_gu'], 54, (*pal['ivory'], int(255 * p)), f_prim, f_fall, anchor='mm')
        rc.draw_mixed(dc, (W // 2, 146), 'આજે જ પધારો!', 48, (*pal['gold_soft'], int(255 * p)), f_prim, f_fall, anchor='mm')
        rc.draw_mixed(dc, (W // 2, 208), client['phone'], 42, (*pal['ivory'], int(255 * p)), f_prim, f_fall, anchor='mm')
        rc.put(b, cta, 0, 1575, a=p)

    # Compact dual-logo badge at top during Scenes 1-4 so both logos are visible throughout
    if t < 9.2:
        bw, bh = 520, 96
        badge, db = rc.layer(bw, bh)
        db.rounded_rectangle((0, 0, bw - 1, bh - 1), 22, fill=(255, 255, 255, 232), outline=(*pal['gold'], 210), width=3)
        lgs = _G['logos_sm']
        if len(lgs) >= 2:
            db.line((bw // 2, 16, bw // 2, bh - 16), fill=(*pal['gold'], 180), width=2)
            badge.paste(lgs[0], (bw // 4 - lgs[0].width // 2, (bh - lgs[0].height) // 2), lgs[0])
            badge.paste(lgs[1], (3 * bw // 4 - lgs[1].width // 2, (bh - lgs[1].height) // 2), lgs[1])
        b.paste(badge, ((W - bw) // 2, 54), badge)

    return b.convert('RGB').tobytes()


def main():
    client_cfg = json.loads((ROOT / 'clients/krishna-jewellers/client.json').read_text())
    img_paths = [
        'assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400178_1223b8c1.jpg',
        'assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400173_6d674743.jpg',
        'assets/krishna jewellers/PRODUCTS IMAGES/uploaded_nov26/media_1795636400173_c756f4fe.jpg',
    ]
    today = datetime.date.today().isoformat()
    out_dir = ROOT / 'output' / 'krishna-jewellers' / today
    work = out_dir / 'work_photobooth'
    work.mkdir(parents=True, exist_ok=True)

    total_dur = 13.0
    n_frames = int(total_dur * FPS)

    ref_mp4 = ROOT / 'assets/krishna jewellers/REFERANCE VIDEO/AQOqHJtTy-vtBGvxcLdrCEWvokGUI0nj6vUUJbvuL4YJ4pnMZGL5e7aS5bZEw5uki0pXLfhYpVviagq49Z_zflQKLttYM6YaX7cBJaU.mp4'
    ref_wav = work / 'ref_bgm.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(ref_mp4), '-ar', '44100', '-ac', '1', str(ref_wav)], check=True)
    a, sr = sf.read(ref_wav, dtype='float32')
    need = int(total_dur * sr)
    if len(a) < need:
        a = np.tile(a, (need // len(a)) + 1)[:need]
    else:
        a = a[:need]
    click_t = np.linspace(0, 0.04, int(0.04 * sr), endpoint=False, dtype=np.float32)
    click = np.exp(-click_t * 140.0) * np.sin(2 * np.pi * 1400 * click_t) * 0.35
    idx0 = int(1.0 * sr)
    a[idx0:idx0 + len(click)] = np.clip(a[idx0:idx0 + len(click)] + click, -0.98, 0.98)
    fade_n = int(0.6 * sr)
    a[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
    audio_wav = work / 'audio.wav'
    sf.write(audio_wav, a, sr)

    out_mp4 = out_dir / 'krishna-jewellers_press_for_jewellery_9x16.mp4'
    cmd = [
        'ffmpeg', '-y', '-v', 'error',
        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-i', str(audio_wav),
        '-map', '0:v', '-map', '1:a',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '192k', '-t', f'{total_dur:.2f}', str(out_mp4)
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(processes=min(6, os.cpu_count() or 4), initializer=_init_worker, initargs=(client_cfg, img_paths)) as pool:
        for raw in pool.imap(_render_frame, range(n_frames), chunksize=12):
            proc.stdin.write(raw)
    proc.stdin.close()
    rc_code = proc.wait()
    if rc_code != 0:
        raise RuntimeError(f'ffmpeg exited {rc_code}')
    print('OUTPUT:', out_mp4)


if __name__ == '__main__':
    main()
