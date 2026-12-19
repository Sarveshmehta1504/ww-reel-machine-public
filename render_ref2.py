#!/usr/bin/env python3
"""'Swipe-to-Try' & Lotus End-Card Luxury Jewellery Reel (1080x1920, 9:16, 28.0s).
Modeled directly on ref_2.mp4:
- 0.0-9.0s: Bare-neck model with horizontal swipe-to-try carousel of 3 REAL Krishna Jewellers necklaces
- 9.0-17.5s: Model wearing hero necklace + macro earring & necklace close-up pans
- 17.5-28.0s: Luxury lotus pond end card with both original logos, collection title, trust badges & Sanand CTA
- Uses ref_2.mp4's exact soundtrack
"""
import datetime, json, math, os, pathlib, subprocess
import numpy as np
import soundfile as sf
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter

import render_client as rc

W, H, FPS = 1080, 1920, 30
ROOT = pathlib.Path(__file__).resolve().parent


def _extract_necklace_rgba(img_path, target_w=500, rotate_deg=0, dark_bg=False):
    """Extract necklace cleanly onto transparent RGBA for floating swipe carousel."""
    im = Image.open(ROOT / img_path).convert('RGBA')
    if rotate_deg:
        im = im.rotate(rotate_deg, expand=True, resample=Image.BICUBIC)
    arr = np.array(im, dtype=np.float32)
    rgb = arr[..., :3]
    if dark_bg:
        # Remove dark/black bust & cream wall cleanly -> keep warm gold/red/green pixels
        lum = np.mean(rgb, axis=2)
        sat = np.max(rgb, axis=2) - np.min(rgb, axis=2)
        # Keep saturated or warm-gold pixels (red > blue + 12)
        keep = (sat > 26) | ((rgb[..., 0] - rgb[..., 2]) > 22)
        alpha = np.where(keep, 255.0, 0.0).astype(np.float32)
    else:
        # White studio background: knock out bright neutral gray/white pixels
        lum = np.mean(rgb, axis=2)
        sat = np.max(rgb, axis=2) - np.min(rgb, axis=2)
        keep = (sat > 20) | (lum < 155)
        alpha = np.where(keep, 255.0, 0.0).astype(np.float32)

    # Smooth alpha slightly to avoid jagged edges
    a_im = Image.fromarray(alpha.astype(np.uint8), mode='L').filter(ImageFilter.GaussianBlur(1.2))
    arr[..., 3] = np.array(a_im, dtype=np.float32)
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode='RGBA')
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    tw = target_w
    th = max(1, int(out.height * (tw / out.width)))
    out = out.resize((tw, th), Image.LANCZOS)
    return out


_G = {}


def _init_worker(client_cfg):
    _G['client'] = client_cfg
    _G['pal'] = {k: tuple(v) for k, v in client_cfg['palette'].items()}
    pdir = ROOT / 'assets' / 'krishna jewellers' / 'ref2_plates'
    _G['swipe_base'] = Image.open(pdir / 'model_swipe_base.jpg').convert('RGBA').resize((W, H), Image.LANCZOS)
    _G['swipe_hand'] = Image.open(pdir / 'model_swipe_hand.jpg').convert('RGBA').resize((W, H), Image.LANCZOS)
    _G['hero_a'] = Image.open(pdir / 'hero_pose_a.jpg').convert('RGBA').resize((W, H), Image.LANCZOS)
    _G['hero_b'] = Image.open(pdir / 'hero_pose_b.jpg').convert('RGBA').resize((W, H), Image.LANCZOS)
    _G['hero_c'] = Image.open(pdir / 'hero_pose_c.jpg').convert('RGBA').resize((W, H), Image.LANCZOS)
    _G['lotus_bg'] = Image.open(pdir / 'endcard_lotus.jpg').convert('RGBA').resize((W, H), Image.LANCZOS)

    # 3 real Krishna Jewellers necklaces pre-extracted cleanly via rembg for swipe carousel
    # Ending on nk_0_clean.png (c756f4fe.jpg) which is the EXACT set worn in Scene 2!
    nk_specs = [('nk_295275ad_clean.png', 295), ('nk_1_clean.png', 280), ('nk_0_clean.png', 290)]
    _G['necklaces'] = []
    for fn, tw in nk_specs:
        nk = Image.open(pdir / fn).convert('RGBA')
        th = max(1, int(nk.height * (tw / nk.width)))
        _G['necklaces'].append(nk.resize((tw, th), Image.LANCZOS))
    _G['logos_sm'] = [rc._load_logo_rgba(lp, 68) for lp in client_cfg['logos']]
    _G['logos_lg'] = [rc._load_logo_rgba(lp, 130) for lp in client_cfg['logos']]


def _draw_top_logos(b, logos, a=1.0):
    bw, bh = 420, 86
    badge, db = rc.layer(bw, bh)
    db.rounded_rectangle((0, 0, bw - 1, bh - 1), 20, fill=(255, 255, 255, int(225 * a)), outline=(212, 175, 55, int(200 * a)), width=2)
    if len(logos) >= 2:
        db.line((bw // 2, 14, bw // 2, bh - 14), fill=(212, 175, 55, int(180 * a)), width=2)
        badge.paste(logos[0], (bw // 4 - logos[0].width // 2, (bh - logos[0].height) // 2), logos[0])
        badge.paste(logos[1], (3 * bw // 4 - logos[1].width // 2, (bh - logos[1].height) // 2), logos[1])
    rc.put(b, badge, W - bw - 44, 52, a=a)


def _render_frame(fidx):
    t = fidx / FPS
    client = _G['client']
    f_prim = client['fonts']['primary']
    f_fall = client['fonts']['fallback']

    # Scene 1 (0.0 - 7.0s): Swipe-to-Try Necklace Carousel with Model Hand Movement
    if t < 7.0:
        # Smooth hand-raise blend during each swipe: peaks around t=1.95 and t=4.45
        h1 = math.exp(-((t - 1.95) / 0.55) ** 2)
        h2 = math.exp(-((t - 4.45) / 0.55) ** 2)
        hand_mix = rc.clamp(max(h1, h2))

        zoom = 1.0 + 0.03 * (t / 7.0)
        zw, zh = int(W * zoom), int(H * zoom)
        crop_box = ((zw - W) // 2, (zh - H) // 2, (zw + W) // 2, (zh + H) // 2)
        b_base = _G['swipe_base'].resize((zw, zh), Image.BILINEAR).crop(crop_box)
        if hand_mix > 0.02:
            b_hand = _G['swipe_hand'].resize((zw, zh), Image.BILINEAR).crop(crop_box)
            b = Image.blend(b_base, b_hand, hand_mix)
        else:
            b = b_base

        # 3 real Krishna Jewellers necklaces:
        # [0..1.5 hold 0], [1.5..2.4 swipe 0->1], [2.4..4.0 hold 1], [4.0..4.9 swipe 1->2], [4.9..7.0 hold 2]
        if t < 1.5:
            pos = 0.0
        elif t < 2.4:
            pos = rc.eo((t - 1.5) / 0.9)
        elif t < 4.0:
            pos = 1.0
        elif t < 4.9:
            pos = 1.0 + rc.eo((t - 4.0) / 0.9)
        else:
            pos = 2.0

        cx_center = 518
        cy_center = 572
        cy_offs = [0, -24, 2]
        spacing = 540
        for idx, nk in enumerate(_G['necklaces']):
            x_off = (idx - pos) * spacing
            if abs(x_off) > 740:
                continue
            dist_frac = rc.clamp(abs(x_off) / spacing)
            sc = (1.0 - 0.16 * dist_frac) * zoom
            al = 1.0 - 0.45 * dist_frac
            nw = max(1, int(nk.width * sc))
            nh = max(1, int(nk.height * sc))
            nk_s = nk.resize((nw, nh), Image.BILINEAR)
            rc.put(b, nk_s, cx_center + x_off - nw // 2, cy_center + cy_offs[idx] - nh // 2, a=al)

        # Warm pink-gold light-leak flash into Scene 2 (6.65 - 7.0s)
        if t > 6.65:
            fl = rc.clamp((t - 6.65) / 0.35)
            flare = Image.new('RGBA', (W, H), (255, 226, 232, int(190 * fl)))
            b = Image.alpha_composite(b, flare)

        _draw_top_logos(b, _G['logos_sm'])

    # Scene 2 (7.0 - 17.5s): Model Wearing Exact Hero Necklace (c756f4fe.jpg) + Macro Pans
    elif t < 17.5:
        lt = t - 7.0
        if lt < 2.0:
            # 7.0-9.0s: Seated 3/4 turn wearing real c756f4fe.jpg necklace
            p = lt / 2.0
            z = 1.0 + 0.07 * p
            zw, zh = int(W * z), int(H * z)
            b = _G['hero_a'].resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw + W) // 2, (zh + H) // 2))
            if lt < 0.45:
                fl = 1.0 - rc.clamp(lt / 0.45)
                flare = Image.new('RGBA', (W, H), (255, 226, 232, int(190 * fl)))
                b = Image.alpha_composite(b, flare)
        elif lt < 4.2:
            # 9.0-11.2s: Macro close-up of the REAL c756f4fe.jpg necklace on hero_c
            p = (lt - 2.0) / 2.2
            cw, ch = 560, 995
            cx = int(500 + p * 45)
            cy = int(1120 + p * 35)
            x0 = max(0, min(W - cw, cx - cw // 2))
            y0 = max(0, min(H - ch, cy - ch // 2))
            b = _G['hero_c'].crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
        elif lt < 6.0:
            # 11.2-13.0s: Demure downward gaze portrait wearing real c756f4fe.jpg necklace
            p = (lt - 4.2) / 1.8
            z = 1.0 + 0.06 * p
            zw, zh = int(W * z), int(H * z)
            b = _G['hero_b'].resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw + W) // 2, (zh + H) // 2))
        elif lt < 7.8:
            # 13.0-14.8s: Macro close-up of matching earring + collar on hero_c
            p = (lt - 6.0) / 1.8
            cw, ch = 460, 818
            cx = int(420 + p * 40)
            cy = int(780 + p * 90)
            x0 = max(0, min(W - cw, cx - cw // 2))
            y0 = max(0, min(H - ch, cy - ch // 2))
            b = _G['hero_c'].crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
        else:
            # 14.8-17.5s: Close-up beauty portrait hand near chin wearing real c756f4fe.jpg necklace
            p = (lt - 7.8) / 2.7
            z = 1.0 + 0.06 * p
            zw, zh = int(W * z), int(H * z)
            b = _G['hero_c'].resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw + W) // 2, (zh + H) // 2))
            if lt > 10.2:
                cf = rc.clamp((lt - 10.2) / 0.3)
                b = Image.alpha_composite(b, Image.new('RGBA', (W, H), (249, 245, 238, int(220 * cf))))
        _draw_top_logos(b, _G['logos_sm'])

    # Scene 3 (17.5 - 28.0s): Luxury Lotus Pond End Card with Both Logos & Sanand CTA
    else:
        lt = t - 17.5
        b = _G['lotus_bg'].copy()

        # 1. Both original logos at top center (fade in 0.0-0.6s)
        p1 = rc.eo(lt / 0.6)
        lgs = _G['logos_lg']
        ov, dov = rc.layer(W, H)
        if len(lgs) >= 2:
            dov.line((W // 2, 185, W // 2, 295), fill=(180, 148, 65, int(200 * p1)), width=3)
            ov.paste(lgs[0], (W // 2 - 48 - lgs[0].width, 240 - lgs[0].height // 2), rc.fade(lgs[0], p1))
            ov.paste(lgs[1], (W // 2 + 48, 240 - lgs[1].height // 2), rc.fade(lgs[1], p1))

        # 2. Presents + Collection Title (0.6-1.5s)
        p2 = rc.eo((lt - 0.6) / 0.7)
        if p2 > 0.01:
            rc.draw_mixed(dov, (W // 2, 370), 'PRESENTS', 30, (110, 82, 52, int(230 * p2)), f_prim, f_fall, anchor='mm')
            rc.draw_mixed(dov, (W // 2, 465), 'લગ્નસરા કલેક્શન', 74, (84, 22, 30, int(255 * p2)), f_prim, f_fall, anchor='mm')
            rc.draw_mixed(dov, (W // 2, 545), '૧૯૯૮ થી સાણંદનો અતૂટ વિશ્વાસ', 36, (72, 62, 52, int(240 * p2)), f_prim, f_fall, anchor='mm')

        # 3. Trust Badges (1.6-2.5s)
        p3 = rc.eo((lt - 1.5) / 0.7)
        if p3 > 0.01:
            dov.line((220, 625, W - 220, 625), fill=(180, 148, 65, int(180 * p3)), width=2)
            rc.draw_mixed(dov, (340, 700), '100%', 66, (84, 22, 30, int(255 * p3)), f_prim, f_fall, anchor='mm')
            rc.draw_mixed(dov, (340, 760), 'BIS હોલમાર્ક', 34, (65, 55, 48, int(240 * p3)), f_prim, f_fall, anchor='mm')
            dov.line((W // 2, 660, W // 2, 790), fill=(180, 148, 65, int(180 * p3)), width=2)
            rc.draw_mixed(dov, (740, 700), '1998', 66, (84, 22, 30, int(255 * p3)), f_prim, f_fall, anchor='mm')
            rc.draw_mixed(dov, (740, 760), 'થી સાણંદમાં', 34, (65, 55, 48, int(240 * p3)), f_prim, f_fall, anchor='mm')
            dov.line((220, 825, W - 220, 825), fill=(180, 148, 65, int(180 * p3)), width=2)

        # 4. Maroon CTA Pill + Address + Phone (2.5-3.4s)
        p4 = rc.eo((lt - 2.4) / 0.7)
        if p4 > 0.01:
            dov.rounded_rectangle((220, 910, W - 220, 1020), 22, fill=(96, 22, 54, int(245 * p4)))
            rc.draw_mixed(dov, (W // 2, 965), 'Visit Our Showroom', 46, (252, 248, 242, int(255 * p4)), f_prim, f_fall, anchor='mm')
            rc.draw_mixed(dov, (W // 2, 1095), client['address_gu'], 48, (40, 34, 28, int(250 * p4)), f_prim, f_fall, anchor='mm')
            rc.draw_mixed(dov, (W // 2, 1165), f"{client['address_en']}  •  {client['phone']}", 34, (84, 22, 30, int(245 * p4)), f_prim, f_fall, anchor='mm')

        b.paste(ov, (0, 0), ov)

    return b.convert('RGB').tobytes()


def main():
    client_cfg = json.loads((ROOT / 'clients/krishna-jewellers/client.json').read_text())
    today = datetime.date.today().isoformat()
    out_dir = ROOT / 'output' / 'krishna-jewellers' / today
    work = out_dir / 'work_ref2'
    work.mkdir(parents=True, exist_ok=True)

    ref_mp4 = ROOT / 'assets/krishna jewellers/REFERANCE VIDEO/ref_2.mp4'
    ref_wav = work / 'ref2_bgm.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(ref_mp4), '-ar', '44100', '-ac', '1', str(ref_wav)], check=True)
    a, sr = sf.read(ref_wav, dtype='float32')
    total_dur = 28.0
    need = int(total_dur * sr)
    if len(a) < need:
        a = np.tile(a, (need // len(a)) + 1)[:need]
    else:
        a = a[:need]
    fade_n = int(0.6 * sr)
    a[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
    audio_wav = work / 'audio.wav'
    sf.write(audio_wav, a, sr)

    n_frames = int(total_dur * FPS)
    out_mp4 = out_dir / 'krishna-jewellers_swipe_to_try_ref2_9x16.mp4'
    cmd = [
        'ffmpeg', '-y', '-v', 'error',
        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-i', str(audio_wav),
        '-map', '0:v', '-map', '1:a',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '192k', '-t', f'{total_dur:.2f}', str(out_mp4)
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(processes=min(6, os.cpu_count() or 4), initializer=_init_worker, initargs=(client_cfg,)) as pool:
        for raw in pool.imap(_render_frame, range(n_frames), chunksize=12):
            proc.stdin.write(raw)
    proc.stdin.close()
    rc_code = proc.wait()
    if rc_code != 0:
        raise RuntimeError(f'ffmpeg exited {rc_code}')
    print('OUTPUT:', out_mp4)


if __name__ == '__main__':
    main()
