"""Generalised Client Motion-Graphic & Story-Skit Reel Renderer (9:16, 1080x1920).
Supports any client defined under clients/<slug>/client.json:
- Dual or single original brand logos in top bar + closing CTA
- Mixed Gujarati/Devanagari + Latin/digit/punctuation rendering (zero missing glyphs)
- Animated story-skit character scenes + real product photo Ken Burns cards
- Diagonal gold light-sweep transitions & segmented progress bar
"""
import math, os, pathlib, random, re, subprocess
import numpy as np
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
_BASE = pathlib.Path(__file__).resolve().parent


def clamp(x): return max(0.0, min(1.0, x))
def eo(t): t = clamp(t); return 1 - (1 - t) ** 3
def eb(t): t = clamp(t); c = 1.70158; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def layer(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im, 'RGBA')


def fade(im, a):
    if a >= 0.999:
        return im
    r, g, b, al = im.split()
    return Image.merge('RGBA', (r, g, b, al.point(lambda v: int(v * a))))


def put(b, im, x, y, a=1.0):
    if a <= 0.003:
        return
    im = fade(im, a)
    b.paste(im, (int(x), int(y)), im)


@lru_cache(None)
def _render_text_pango(text, sz, rgba_tuple, font_family='Kohinoor Gujarati'):
    import tempfile
    r, g, b, a = rgba_tuple
    hex_col = f'#{r:02x}{g:02x}{b:02x}'
    # pango-view expects pt size (~0.75 * px at 96dpi)
    pt = max(8, int(round(sz * 0.72)))
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tf:
        tmp = tf.name
    try:
        subprocess.run([
            '/opt/homebrew/bin/pango-view',
            '--no-display', '-q',
            '--background=transparent',
            f'--foreground={hex_col}',
            f'--font={font_family} Bold {pt}',
            f'--text={text}',
            '--output', tmp,
        ], check=True)
        im = Image.open(tmp).convert('RGBA')
        if a < 255:
            im = fade(im, a / 255.0)
        return im
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def measure_mixed(text, sz, f_prim, f_fall):
    if not text:
        return 0
    return _render_text_pango(text, sz, (255, 255, 255, 255)).width


def draw_mixed(draw, xy, text, sz, fill, f_prim, f_fall, anchor='lm', target_im=None):
    if not text:
        return
    r, g, b = fill[:3]
    a = fill[3] if len(fill) > 3 else 255
    if a <= 2:
        return
    txt_im = _render_text_pango(text, sz, (r, g, b, a))
    x, y = xy
    if anchor.startswith('m'):
        x -= txt_im.width / 2
    elif anchor.startswith('r'):
        x -= txt_im.width
    if anchor.endswith('m'):
        y -= txt_im.height / 2
    elif anchor.endswith('b'):
        y -= txt_im.height
    if target_im is not None:
        target_im.paste(txt_im, (int(x), int(y)), txt_im)
    else:
        draw._image.paste(txt_im, (int(x), int(y)), txt_im)


def make_bg(c1, c2, gold):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = yy / float(H)
    arr = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        arr[..., i] = c1[i] * (1 - t) + c2[i] * t
    for cx, cy, r, a in [(240, 480, 680, 0.16), (860, 1480, 720, 0.14)]:
        g = np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1) ** 2 * a
        arr += g[..., None] * np.array(gold, np.float32) * 0.45
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')


def _load_logo_rgba(path, target_h):
    im = Image.open(_BASE / path).convert('RGBA')
    # Crop transparent or white margins cleanly
    bg_white = im.getpixel((0, 0))[:3] == (255, 255, 255) and im.getpixel((0, 0))[3] > 200
    if bg_white:
        arr = np.array(im)
        mask = (arr[..., 0] > 240) & (arr[..., 1] > 240) & (arr[..., 2] > 240)
        arr[mask, 3] = 0
        im = Image.fromarray(arr)
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    w = max(1, int(im.width * (target_h / im.height)))
    return im.resize((w, target_h), Image.LANCZOS)


def _crop_product(path, box_w, box_h):
    im = Image.open(_BASE / path).convert('RGB')
    # Trim bright white margins slightly if studio shot, keeping 100% of jewellery
    iw, ih = im.size
    scale = max(box_w / iw, box_h / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - box_w) // 2
    y0 = (nh - box_h) // 2
    return im.crop((x0, y0, x0 + box_w, y0 + box_h))


def _draw_person(d, cx, cy, scale, skin, outfit, hair, expr='neutral', wave=0.0):
    s = scale
    # Shoulders / torso
    d.rounded_rectangle((cx - 88 * s, cy + 40 * s, cx + 88 * s, cy + 230 * s), int(42 * s), fill=outfit)
    # Collar / shawl accent
    d.polygon([(cx - 42 * s, cy + 40 * s), (cx + 42 * s, cy + 40 * s), (cx, cy + 120 * s)], fill=(212, 175, 55, 230))
    # Neck
    d.rounded_rectangle((cx - 22 * s, cy + 5 * s, cx + 22 * s, cy + 58 * s), int(10 * s), fill=skin)
    # Head
    d.ellipse((cx - 56 * s, cy - 102 * s, cx + 56 * s, cy + 14 * s), fill=skin)
    # Hair
    d.arc((cx - 58 * s, cy - 106 * s, cx + 58 * s, cy - 10 * s), 180, 360, fill=hair, width=int(24 * s))
    d.ellipse((cx - 54 * s, cy - 108 * s, cx + 54 * s, cy - 48 * s), fill=hair)
    # Eyes
    ey = cy - 46 * s
    d.ellipse((cx - 26 * s, ey - 7 * s, cx - 12 * s, ey + 7 * s), fill=(25, 22, 20))
    d.ellipse((cx + 12 * s, ey - 7 * s, cx + 26 * s, ey + 7 * s), fill=(25, 22, 20))
    # Eyebrows
    if expr == 'shock':
        d.arc((cx - 32 * s, ey - 26 * s, cx - 6 * s, ey - 8 * s), 190, 350, fill=hair, width=int(4 * s))
        d.arc((cx + 6 * s, ey - 26 * s, cx + 32 * s, ey - 8 * s), 190, 350, fill=hair, width=int(4 * s))
        d.ellipse((cx - 12 * s, cy - 18 * s, cx + 12 * s, cy + 2 * s), fill=(90, 25, 25))
    elif expr == 'smirk':
        d.line((cx - 30 * s, ey - 16 * s, cx - 8 * s, ey - 12 * s), fill=hair, width=int(4 * s))
        d.line((cx + 8 * s, ey - 12 * s, cx + 30 * s, ey - 18 * s), fill=hair, width=int(4 * s))
        d.arc((cx - 18 * s, cy - 22 * s, cx + 18 * s, cy - 4 * s), 10, 170, fill=(60, 20, 20), width=int(4 * s))
    else:
        d.line((cx - 30 * s, ey - 16 * s, cx - 8 * s, ey - 16 * s), fill=hair, width=int(4 * s))
        d.line((cx + 8 * s, ey - 16 * s, cx + 30 * s, ey - 16 * s), fill=hair, width=int(4 * s))
        d.arc((cx - 18 * s, cy - 24 * s, cx + 18 * s, cy - 6 * s), 10, 170, fill=(60, 20, 20), width=int(4 * s))
    # Raised hand if waving
    if wave > 0.1:
        hy = cy + 60 * s - 45 * s * wave
        d.rounded_rectangle((cx + 74 * s, hy, cx + 114 * s, cy + 160 * s), int(18 * s), fill=outfit)
        d.ellipse((cx + 76 * s, hy - 22 * s, cx + 112 * s, hy + 14 * s), fill=skin)


def _draw_header(b, logos, pal, f_prim, f_fall, beats, cur_idx, lt):
    # Prominent gold-highlighted dual-logo header pill
    pill_w, pill_h = 940, 132
    px, py = (W - pill_w) // 2, 42
    # Subtle outer gold glow
    glow, dg = layer(pill_w + 20, pill_h + 20)
    dg.rounded_rectangle((4, 4, pill_w + 15, pill_h + 15), 30, fill=(*pal['gold'], 75))
    glow = glow.filter(ImageFilter.GaussianBlur(8))
    b.paste(glow, (px - 10, py - 10), glow)

    im, d = layer(pill_w, pill_h)
    d.rounded_rectangle((0, 0, pill_w - 1, pill_h - 1), 26, fill=(*pal['ivory'], 252), outline=(*pal['gold'], 255), width=4)
    if len(logos) >= 2:
        l1, l2 = logos[0], logos[1]
        d.line((pill_w // 2, 16, pill_w // 2, pill_h - 16), fill=(*pal['gold'], 220), width=3)
        im.paste(l1, (54, (pill_h - l1.height) // 2), l1)
        draw_mixed(d, (54 + l1.width + 18, pill_h // 2 - 14), 'KRISHNA', 22, (*pal['maroon'], 255), f_prim, f_fall, anchor='lm')
        draw_mixed(d, (54 + l1.width + 18, pill_h // 2 + 14), 'JEWELLERS', 22, (*pal['maroon'], 255), f_prim, f_fall, anchor='lm')

        x2 = pill_w // 2 + 34
        im.paste(l2, (x2, (pill_h - l2.height) // 2), l2)
        draw_mixed(d, (x2 + l2.width + 18, pill_h // 2 - 14), 'HARE KRISHNA', 22, (*pal['maroon'], 255), f_prim, f_fall, anchor='lm')
        draw_mixed(d, (x2 + l2.width + 18, pill_h // 2 + 14), 'JEWELLERS', 22, (*pal['maroon'], 255), f_prim, f_fall, anchor='lm')
    elif len(logos) == 1:
        l1 = logos[0]
        im.paste(l1, ((pill_w - l1.width) // 2, (pill_h - l1.height) // 2), l1)
    b.paste(im, (px, py), im)

    # Segmented progress bar
    n = len(beats)
    bar_w, gap = 940, 10
    seg_w = (bar_w - gap * (n - 1)) / n
    bx, by = (W - bar_w) // 2, py + pill_h + 16
    im2, d2 = layer(bar_w, 10)
    for i in range(n):
        x0 = int(i * (seg_w + gap))
        x1 = int(x0 + seg_w)
        if i < cur_idx:
            col = (*pal['gold'], 235)
        elif i == cur_idx:
            col = (*pal['gold_soft'], 255)
        else:
            col = (255, 255, 255, 55)
        d2.rounded_rectangle((x0, 0, x1, 7), 4, fill=col)
    b.paste(im2, (bx, by), im2)


def _draw_headline(b, lines, pal, f_prim, f_fall, lt, y_top=265, dark_text=False):
    im, d = layer(W, 380)
    y = 70
    for idx, (txt, sty) in enumerate(lines):
        p = eo((lt - idx * 0.12) / 0.35)
        if p <= 0.01:
            continue
        dy = int((1 - p) * 28)
        base_col = pal['ink'] if (dark_text or sty == 'dark') else pal['ivory']
        col = (*pal['gold_soft'], int(255 * p)) if sty == 'gold' else (*base_col, int(255 * p))
        if sty == 'gold':
            tw = measure_mixed(txt, 74, f_prim, f_fall)
            pad_x = 34
            d.rounded_rectangle((W // 2 - tw / 2 - pad_x, y + dy - 48, W // 2 + tw / 2 + pad_x, y + dy + 48), 22, fill=(*pal['gold'], int(235 * p)))
            draw_mixed(d, (W // 2, y + dy), txt, 74, (*pal['ink'], int(255 * p)), f_prim, f_fall, anchor='mm')
        else:
            draw_mixed(d, (W // 2, y + dy), txt, 74, col, f_prim, f_fall, anchor='mm')
        y += 112
    b.paste(im, (0, y_top), im)


def _draw_caption_pill(b, vo_text, pal, f_prim, f_fall, lt, du):
    # Split VO into <= 2 crisp lines at bottom
    words = vo_text.split()
    mid = max(1, len(words) // 2)
    if len(vo_text) <= 28:
        rows = [vo_text]
    else:
        rows = [' '.join(words[:mid]), ' '.join(words[mid:])]
    im, d = layer(W, 220)
    p = eo(lt / 0.25)
    box_h = 74 * len(rows) + 34
    max_w = max(measure_mixed(r, 42, f_prim, f_fall) for r in rows) + 70
    x0 = int(W // 2 - max_w / 2)
    x1 = int(W // 2 + max_w / 2)
    d.rounded_rectangle((x0, 10, x1, 10 + box_h), 26, fill=(10, 16, 13, int(215 * p)), outline=(*pal['gold'], int(160 * p)), width=2)
    for i, r in enumerate(rows):
        draw_mixed(d, (W // 2, 10 + 48 + i * 70), r, 42, (*pal['ivory'], int(255 * p)), f_prim, f_fall, anchor='mm')
    b.paste(im, (0, H - 300), im)


def _torn_paper_box(w, h, fill, seed=1):
    rng = random.Random(seed)
    pts = []
    step = 18
    for x in range(0, w, step):
        pts.append((x, rng.randint(0, 10)))
    for y in range(0, h, step):
        pts.append((w - rng.randint(0, 10), y))
    for x in range(w, 0, -step):
        pts.append((x, h - rng.randint(0, 12)))
    for y in range(h, 0, -step):
        pts.append((rng.randint(0, 10), y))
    im, d = layer(w, h)
    d.polygon(pts, fill=fill)
    return im


def _draw_collage_headline(b, lines, hi_col, f_prim, f_fall, lt, sub=''):
    im, d = layer(W, 410)
    y = 74
    for idx, (txt, sty) in enumerate(lines):
        p = eo((lt - idx * 0.1) / 0.32)
        if p <= 0.01:
            continue
        dy = int((1 - p) * 24)
        if sty in ('sage', 'gold', 'hi'):
            tw = measure_mixed(txt, 68, f_prim, f_fall) + 54
            d.rectangle((W // 2 - tw / 2, y + dy - 46, W // 2 + tw / 2, y + dy + 46), fill=(*hi_col, int(245 * p)))
            draw_mixed(d, (W // 2, y + dy), txt, 68, (17, 18, 15, int(255 * p)), f_prim, f_fall, anchor='mm')
        else:
            draw_mixed(d, (W // 2, y + dy), txt, 68, (242, 237, 226, int(255 * p)), f_prim, f_fall, anchor='mm')
        y += 104
    if sub:
        sp = eo((lt - 0.25) / 0.3)
        draw_mixed(d, (W // 2, y + 18), sub, 36, (195, 192, 182, int(255 * sp)), f_prim, f_fall, anchor='mm')
    b.paste(im, (0, 235), im)


def _sweep(b, lt, gold):
    if lt > 0.28:
        return
    p = lt / 0.28
    x = int(-400 + p * (W + 800))
    im, d = layer(W, H)
    d.polygon([(x, 0), (x + 220, 0), (x - 180, H), (x - 400, H)], fill=(*gold, int(65 * (1 - p))))
    b.paste(im, (0, 0), im)


_G = {}


def _init_worker(client_cfg, script_cfg):
    _G['client'] = client_cfg
    _G['script'] = script_cfg
    pal = {k: tuple(v) for k, v in client_cfg['palette'].items()}
    _G['pal'] = pal
    _G['bg_main'] = make_bg(pal['bg'], pal['bg2'], pal['gold'])
    _G['bg_maroon'] = make_bg(pal['maroon'], (36, 10, 14), pal['gold'])
    _G['bg_ivory'] = make_bg(pal['ivory'], (236, 229, 214), pal['gold'])
    _G['logos_sm'] = [_load_logo_rgba(lp, 94) for lp in client_cfg['logos']]
    _G['logos_lg'] = [_load_logo_rgba(lp, 190) for lp in client_cfg['logos']]
    # Pre-load product images referenced in beats
    prods = {}
    for bt in script_cfg['beats']:
        for img_p in bt.get('images', []):
            if img_p not in prods:
                prods[img_p] = _crop_product(img_p, 760, 760)
    _G['prods'] = prods


def _render_frame(fidx):
    t = fidx / FPS
    client = _G['client']
    script = _G['script']
    pal = _G['pal']
    f_prim = client['fonts']['primary']
    f_fall = client['fonts']['fallback']
    beats = script['beats']

    cur_idx = len(beats) - 1
    for i, bt in enumerate(beats):
        if bt['start'] <= t < bt['start'] + bt['dur']:
            cur_idx = i
            break
    bt = beats[cur_idx]
    lt = max(0.0, t - bt['start'])
    du = bt['dur']
    vis = bt['vis']

    b = (Image.new('RGBA', (W, H), (17, 18, 15, 255)) if vis.startswith('collage_')
         else (_G['bg_maroon'] if (vis == 'story_conflict' or bt.get('bg') == 'maroon')
               else _G['bg_ivory'] if bt.get('bg') == 'ivory'
               else _G['bg_main']).copy())

    if vis not in ('brand_cta', 'collage_cta'):
        _draw_header(b, _G['logos_sm'], pal, f_prim, f_fall, beats, cur_idx, lt)

    if vis == 'kinetic_hook':
        is_ivory = bt.get('bg') == 'ivory'
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=240, dark_text=is_ivory)
        imgs = bt.get('images', [])
        if imgs and imgs[0] in _G['prods']:
            p = eb(lt / 0.4)
            fw, fh = 740, 740
            frame, df = layer(fw, fh)
            df.rounded_rectangle((0, 0, fw - 1, fh - 1), 34, fill=(255, 255, 255, 255), outline=(*pal['gold'], 255), width=6)
            pimg = _G['prods'][imgs[0]].resize((700, 700), Image.LANCZOS)
            if bt.get('grayscale'):
                pimg = pimg.convert('L').convert('RGBA')
            else:
                pimg = pimg.convert('RGBA')
            frame.paste(pimg, (20, 20))
            rot = frame.rotate(-3.0 * (1 - 0.3 * math.sin(lt * 2)), resample=Image.BICUBIC, expand=True)
            put(b, rot, (W - rot.width) // 2, 650 + int((1 - p) * 40), a=eo(lt / 0.25))

    elif vis == 'kinetic_statement':
        is_ivory = bt.get('bg') == 'ivory'
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=560, dark_text=is_ivory)
        if bt.get('sub'):
            sp = eo((lt - 0.35) / 0.3)
            sub_im, ds = layer(W, 110)
            tw = measure_mixed(bt['sub'], 46, f_prim, f_fall) + 90
            ds.rounded_rectangle((W // 2 - tw / 2, 10, W // 2 + tw / 2, 92), 26, fill=(*pal['gold'], int(245 * sp)))
            draw_mixed(ds, (W // 2, 51), bt['sub'], 46, (*pal['ink'], int(255 * sp)), f_prim, f_fall, anchor='mm')
            put(b, sub_im, 0, 1020, a=sp)

    elif vis == 'single_jewellery':
        is_ivory = bt.get('bg') == 'ivory'
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=245, dark_text=is_ivory)
        imgs = bt.get('images', [])
        if imgs and imgs[0] in _G['prods']:
            zoom = 1.0 + 0.08 * clamp(lt / max(0.1, du))
            src = _G['prods'][imgs[0]]
            zw, zh = int(780 * zoom), int(780 * zoom)
            zimg = src.resize((zw, zh), Image.BILINEAR)
            crop = zimg.crop(((zw - 780) // 2, (zh - 780) // 2, (zw + 780) // 2, (zh + 780) // 2)).convert('RGBA')
            fw, fh = 820, 820
            frame, df = layer(fw, fh)
            df.rounded_rectangle((0, 0, fw - 1, fh - 1), 36, fill=(255, 255, 255, 255), outline=(*pal['gold'], 255), width=6)
            frame.paste(crop, (20, 20))
            put(b, frame, (W - fw) // 2, 550, a=eo(lt / 0.22))

    elif vis == 'trust_statement':
        is_ivory = bt.get('bg') == 'ivory'
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=480, dark_text=is_ivory)
        sp = eb((lt - 0.35) / 0.35)
        if sp > 0.01:
            badge_im, db = layer(W, 140)
            txt = bt.get('badge', '✓ ૧૦૦% ભરોસો')
            tw = measure_mixed(txt, 54, f_prim, f_fall) + 120
            db.rounded_rectangle((W // 2 - tw / 2, 14, W // 2 + tw / 2, 122), 34, fill=(*pal['bg'], int(250 * clamp(sp))), outline=(*pal['gold'], 240), width=4)
            draw_mixed(db, (W // 2, 68), txt, 54, (*pal['gold_soft'], int(255 * clamp(sp))), f_prim, f_fall, anchor='mm')
            put(b, badge_im, 0, 920, a=clamp(sp))

    elif vis == 'story_hook':
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=240)
        # Illustrated story scene card: father + daughter entering arch
        cw, ch = 840, 740
        card, dc = layer(cw, ch)
        p = eb(lt / 0.45)
        dc.rounded_rectangle((0, 0, cw - 1, ch - 1), 36, fill=(14, 48, 32, 235), outline=(*pal['gold'], 220), width=4)
        # Golden arch
        dc.arc((180, 60, cw - 180, 640), 180, 360, fill=(*pal['gold'], 140), width=12)
        _draw_person(dc, 310, 370, 1.15, (198, 146, 112), (242, 234, 214), (35, 30, 28), expr='neutral', wave=0.4 * math.sin(lt * 3))
        _draw_person(dc, 540, 410, 0.95, (210, 158, 124), (140, 34, 48), (28, 22, 22), expr='neutral', wave=0.0)
        put(b, card, (W - cw) // 2, 560 + int((1 - p) * 40), a=eo(lt / 0.25))
        if bt.get('sub'):
            sub_im, ds = layer(W, 90)
            sp = eo((lt - 0.35) / 0.3)
            tw = measure_mixed(bt['sub'], 44, f_prim, f_fall) + 70
            ds.rounded_rectangle((W // 2 - tw / 2, 8, W // 2 + tw / 2, 80), 22, fill=(*pal['ivory'], int(245 * sp)))
            draw_mixed(ds, (W // 2, 44), bt['sub'], 44, (*pal['ink'], int(255 * sp)), f_prim, f_fall, anchor='mm')
            put(b, sub_im, 0, 1345, a=sp)

    elif vis == 'story_conflict':
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=240)
        cw, ch = 840, 560
        card, dc = layer(cw, ch)
        dc.rounded_rectangle((0, 0, cw - 1, ch - 1), 36, fill=(58, 16, 22, 235), outline=(*pal['gold'], 200), width=4)
        _draw_person(dc, 270, 330, 1.15, (192, 140, 106), (48, 52, 68), (28, 24, 24), expr='smirk', wave=0.6 + 0.3 * math.sin(lt * 5))
        # Speech bubble
        bp = eb((lt - 0.25) / 0.35)
        if bp > 0.01:
            dc.rounded_rectangle((430, 120, 780, 260), 28, fill=(*pal['ivory'], int(250 * clamp(bp))), outline=(*pal['gold'], 240), width=3)
            draw_mixed(dc, (605, 190), bt.get('bubble', 'બિલ પછી?!'), 54, (*pal['maroon'], int(255 * clamp(bp))), f_prim, f_fall, anchor='mm')
        put(b, card, (W - cw) // 2, 550, a=eo(lt / 0.25))
        # Warning tags
        tags = bt.get('tags', [])
        tag_im, dt = layer(W, 240)
        for i, tg in enumerate(tags[:3]):
            tp = eb((lt - 0.5 - i * 0.28) / 0.32)
            if tp <= 0.01:
                continue
            tx = 200 + i * 340
            dt.rounded_rectangle((tx - 135, 30, tx + 135, 130), 22, fill=(*pal['gold'], int(245 * clamp(tp))))
            draw_mixed(dt, (tx, 80), tg, 48, (*pal['ink'], int(255 * clamp(tp))), f_prim, f_fall, anchor='mm')
        b.paste(tag_im, (0, 1170), tag_im)

    elif vis == 'story_twist':
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=240)
        cw, ch = 840, 680
        card, dc = layer(cw, ch)
        dc.rounded_rectangle((0, 0, cw - 1, ch - 1), 36, fill=(14, 48, 32, 235), outline=(*pal['gold'], 220), width=4)
        _draw_person(dc, cw // 2, 360, 1.35, (198, 146, 112), (242, 234, 214), (35, 30, 28), expr='shock', wave=0.0)
        put(b, card, (W - cw) // 2, 560, a=eo(lt / 0.25))
        if bt.get('sub'):
            sp = eo((lt - 0.35) / 0.3)
            sub_im, ds = layer(W, 100)
            tw = measure_mixed(bt['sub'], 46, f_prim, f_fall) + 80
            ds.rounded_rectangle((W // 2 - tw / 2, 8, W // 2 + tw / 2, 86), 24, fill=(*pal['gold'], int(245 * sp)))
            draw_mixed(ds, (W // 2, 47), bt['sub'], 46, (*pal['ink'], int(255 * sp)), f_prim, f_fall, anchor='mm')
            put(b, sub_im, 0, 1310, a=sp)

    elif vis == 'story_charge_card':
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=240)
        cw, ch = 860, 620
        card, dc = layer(cw, ch)
        dc.rounded_rectangle((0, 0, cw - 1, ch - 1), 36, fill=(58, 16, 22, 235), outline=(*pal['gold'], 210), width=4)
        _draw_person(dc, 260, 360, 1.2, (192, 140, 106), (48, 52, 68), (28, 24, 24), expr='smirk', wave=0.6 + 0.3 * math.sin(lt * 5))
        # Floating white charge card (ChaipterStories style)
        cp = eb((lt - 0.25) / 0.35)
        if cp > 0.01:
            dc.rounded_rectangle((420, 110, 810, 310), 26, fill=(252, 250, 246, int(255 * clamp(cp))), outline=(210, 50, 45, 230), width=4)
            draw_mixed(dc, (615, 168), bt.get('card_label', 'મેકિંગ ચાર્જ'), 38, (60, 60, 65, int(255 * clamp(cp))), f_prim, f_fall, anchor='mm')
            draw_mixed(dc, (615, 242), bt.get('card_value', '+ ૨૦% ?!'), 64, (200, 38, 34, int(255 * clamp(cp))), f_prim, f_fall, anchor='mm')
        put(b, card, (W - cw) // 2, 560, a=eo(lt / 0.25))

    elif vis == 'phone_mockup':
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=240)
        pw, ph = 520, 820
        phone, dp = layer(pw, ph)
        p = eb(lt / 0.4)
        # Phone body
        dp.rounded_rectangle((0, 0, pw - 1, ph - 1), 54, fill=(20, 24, 22, 255), outline=(*pal['gold'], 230), width=6)
        # Screen
        dp.rounded_rectangle((22, 26, pw - 22, ph - 26), 38, fill=(*pal['ivory'], 255))
        # Notch
        dp.rounded_rectangle((pw // 2 - 70, 34, pw // 2 + 70, 58), 12, fill=(20, 24, 22, 255))
        # Mini IG header inside phone
        draw_mixed(dp, (pw // 2, 98), bt.get('handle', '@krishnajewellers'), 32, (*pal['ink'], 255), f_prim, f_fall, anchor='mm')
        # Real product photo inside phone screen
        imgs = bt.get('images', [])
        if imgs and imgs[0] in _G['prods']:
            pimg = _G['prods'][imgs[0]].resize((430, 430), Image.LANCZOS).convert('RGBA')
            phone.paste(pimg, (45, 140))
        draw_mixed(dp, (pw // 2, 625), bt.get('phone_badge', '૧૯૯૮ થી ભરોસો ✓'), 40, (*pal['bg'], 255), f_prim, f_fall, anchor='mm')
        dp.rounded_rectangle((70, 680, pw - 70, 754), 22, fill=(*pal['gold'], 245))
        draw_mixed(dp, (pw // 2, 717), bt.get('phone_cta', 'લાઈવ રેટ + પાકું બિલ'), 34, (*pal['ink'], 255), f_prim, f_fall, anchor='mm')
        put(b, phone, (W - pw) // 2, 550 + int((1 - p) * 50), a=eo(lt / 0.25))

    elif vis == 'proof_comparison':
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=240)
        cw, ch = 900, 660
        card, dc = layer(cw, ch)
        # Left: Bad / Outside
        p1 = eo((lt - 0.15) / 0.35)
        dc.rounded_rectangle((0, 0, 430, ch - 1), 30, fill=(68, 22, 28, int(240 * p1)), outline=(210, 75, 70, 200), width=3)
        draw_mixed(dc, (215, 76), bt.get('left_title', 'બહાર શોરૂમ'), 44, (255, 200, 200, int(255 * p1)), f_prim, f_fall, anchor='mm')
        for i, it in enumerate(bt.get('left_items', [])[:3]):
            draw_mixed(dc, (215, 210 + i * 145), f'✕  {it}', 38, (255, 235, 235, int(255 * p1)), f_prim, f_fall, anchor='mm')
        # Right: Krishna Jewellers
        p2 = eo((lt - 0.45) / 0.35)
        dc.rounded_rectangle((465, 0, cw - 1, ch - 1), 30, fill=(*pal['ivory'], int(252 * p2)), outline=(*pal['gold'], 250), width=5)
        draw_mixed(dc, (682, 76), bt.get('right_title', 'કૃષ્ણા જ્વેલર્સ'), 44, (*pal['bg'], int(255 * p2)), f_prim, f_fall, anchor='mm')
        for i, it in enumerate(bt.get('right_items', [])[:3]):
            draw_mixed(dc, (682, 210 + i * 145), f'✓  {it}', 38, (*pal['ink'], int(255 * p2)), f_prim, f_fall, anchor='mm')
        put(b, card, (W - cw) // 2, 560, a=1.0)

    elif vis == 'trust_stats':
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=240)
        stats = bt.get('stats', [])
        cw, ch = 880, 680
        card, dc = layer(cw, ch)
        for i, st in enumerate(stats[:3]):
            sp = eb((lt - 0.15 - i * 0.35) / 0.35)
            if sp <= 0.01:
                continue
            y0 = i * 225
            dc.rounded_rectangle((0, y0, cw - 1, y0 + 195), 30, fill=(14, 48, 32, int(245 * clamp(sp))), outline=(*pal['gold'], 230), width=4)
            draw_mixed(dc, (210, y0 + 98), st['num'], 72, (*pal['gold_soft'], int(255 * clamp(sp))), f_prim, f_fall, anchor='mm')
            draw_mixed(dc, (400, y0 + 98), st['label'], 46, (*pal['ivory'], int(255 * clamp(sp))), f_prim, f_fall, anchor='lm')
        put(b, card, (W - cw) // 2, 560, a=1.0)

    elif vis == 'transparency_card':
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=240)
        items = bt.get('items', [])
        cw, ch = 880, 680
        card, dc = layer(cw, ch)
        dc.rounded_rectangle((0, 0, cw - 1, ch - 1), 34, fill=(*pal['ivory'], 248), outline=(*pal['gold'], 240), width=4)
        for i, it in enumerate(items[:4]):
            ip = eo((lt - 0.25 - i * 0.42) / 0.35)
            if ip <= 0.01:
                continue
            ry = 110 + i * 175
            dc.ellipse((64, ry - 36, 136, ry + 36), fill=(*pal['bg'], int(255 * ip)))
            draw_mixed(dc, (100, ry), '✓', 44, (*pal['gold_soft'], int(255 * ip)), f_prim, f_fall, anchor='mm')
            draw_mixed(dc, (170, ry), it, 52, (*pal['ink'], int(255 * ip)), f_prim, f_fall, anchor='lm')
        put(b, card, (W - cw) // 2, 570, a=eo(lt / 0.25))

    elif vis == 'jewellery_showcase':
        _draw_headline(b, bt['headline'], pal, f_prim, f_fall, lt, y_top=240)
        imgs = bt.get('images', [])
        if imgs:
            slot_dur = du / len(imgs)
            idx = min(len(imgs) - 1, int(lt / slot_dur))
            slt = lt - idx * slot_dur
            zoom = 1.0 + 0.07 * (slt / max(0.1, slot_dur))
            src = _G['prods'][imgs[idx]]
            zw, zh = int(760 * zoom), int(760 * zoom)
            zimg = src.resize((zw, zh), Image.BILINEAR)
            crop = zimg.crop(((zw - 760) // 2, (zh - 760) // 2, (zw + 760) // 2, (zh + 760) // 2)).convert('RGBA')
            # Gold luxury frame
            fw, fh = 800, 800
            frame, df = layer(fw, fh)
            df.rounded_rectangle((0, 0, fw - 1, fh - 1), 36, fill=(*pal['ivory'], 255), outline=(*pal['gold'], 255), width=6)
            frame.paste(crop, (20, 20))
            put(b, frame, (W - fw) // 2, 560, a=eo(slt / 0.18))

    elif vis == 'brand_cta':
        p = eo(lt / 0.35)
        # Top large logos on ivory card
        cw, ch = 900, 320
        lcard, dl = layer(cw, ch)
        dl.rounded_rectangle((0, 0, cw - 1, ch - 1), 36, fill=(*pal['ivory'], int(252 * p)), outline=(*pal['gold'], 240), width=4)
        lgs = _G['logos_lg']
        if len(lgs) >= 2:
            dl.line((cw // 2, 40, cw // 2, ch - 40), fill=(*pal['gold'], 200), width=3)
            lcard.paste(lgs[0], (cw // 4 - lgs[0].width // 2, (ch - lgs[0].height) // 2), lgs[0])
            lcard.paste(lgs[1], (3 * cw // 4 - lgs[1].width // 2, (ch - lgs[1].height) // 2), lgs[1])
        put(b, lcard, (W - cw) // 2, 230, a=p)

        # Brand names + Address + Gold CTA Pill + Phone
        info, di = layer(W, 950)
        draw_mixed(di, (W // 2, 90), client['name_gu'], 46, (*pal['gold_soft'], int(255 * p)), f_prim, f_fall, anchor='mm')
        draw_mixed(di, (W // 2, 210), client['address_gu'], 68, (*pal['ivory'], int(255 * p)), f_prim, f_fall, anchor='mm')
        # Gold CTA pill
        cta_txt = bt.get('headline', 'આજે જ પધારો!')
        tw = measure_mixed(cta_txt, 66, f_prim, f_fall) + 110
        di.rounded_rectangle((W // 2 - tw / 2, 310, W // 2 + tw / 2, 440), 34, fill=(*pal['gold'], int(250 * p)))
        draw_mixed(di, (W // 2, 375), cta_txt, 66, (*pal['ink'], int(255 * p)), f_prim, f_fall, anchor='mm')
        # Phone / contact pill
        contact_txt = client.get('cta_contact') or client.get('phone', '')
        pw = measure_mixed(contact_txt, 54, f_prim, f_fall) + 100
        di.rounded_rectangle((W // 2 - pw / 2, 515, W // 2 + pw / 2, 625), 28, fill=(14, 48, 32, int(240 * p)), outline=(*pal['gold'], 220), width=3)
        draw_mixed(di, (W // 2, 570), contact_txt, 54, (*pal['ivory'], int(255 * p)), f_prim, f_fall, anchor='mm')
        put(b, info, 0, 620, a=p)

    elif vis == 'collage_clock':
        _draw_collage_headline(b, bt['headline'], (143, 163, 130), f_prim, f_fall, lt, bt.get('sub', ''))
        p = eb(lt / 0.42)
        patch = _torn_paper_box(620, 380, (143, 163, 130, 255), seed=11)
        put(b, patch, (W - 620) // 2, 730 + int((1 - p) * 40), a=eo(lt / 0.25))
        # Retro digital alarm clock showing 02:47 with white sticker border
        cw, ch = 480, 260
        clk, dc = layer(cw, ch)
        dc.rounded_rectangle((0, 0, cw - 1, ch - 1), 36, fill=(242, 237, 226, 255))
        dc.rounded_rectangle((12, 12, cw - 13, ch - 13), 28, fill=(145, 148, 142, 255), outline=(60, 62, 58), width=4)
        dc.rounded_rectangle((46, 54, cw - 46, ch - 44), 16, fill=(24, 24, 22, 255))
        draw_mixed(dc, (cw // 2, ch // 2 + 6), bt.get('clock_text', '02:47'), 108, (238, 58, 42, 255), f_prim, f_fall, anchor='mm')
        # Little moon + sparkles
        dc.ellipse((14, 10, 42, 38), fill=(242, 237, 226, 255))
        put(b, clk, (W - cw) // 2, 790 + int((1 - p) * 40), a=eo(lt / 0.25))

    elif vis == 'collage_pain':
        _draw_collage_headline(b, bt['headline'], (184, 74, 39), f_prim, f_fall, lt, bt.get('sub', ''))
        p = eb(lt / 0.42)
        p1 = _torn_paper_box(430, 320, (184, 74, 39, 255), seed=21)
        p2 = _torn_paper_box(430, 320, (146, 126, 184, 255), seed=22)
        put(b, p1, 85, 760 + int((1 - p) * 35), a=eo(lt / 0.25))
        put(b, p2, 565, 760 + int((1 - p) * 35), a=eo((lt - 0.12) / 0.25))
        # Left card: Swollen wardrobe / water drop icon
        c1, d1 = layer(380, 280)
        d1.rounded_rectangle((10, 10, 370, 270), 24, fill=(242, 237, 226, 255))
        d1.rounded_rectangle((65, 45, 315, 195), 14, fill=(92, 54, 36, 255), outline=(40, 24, 16), width=4)
        d1.line((190, 45, 190, 195), fill=(40, 24, 16), width=4)
        draw_mixed(d1, (190, 232), bt.get('left_tag', 'પાણીથી ફૂલી જાય'), 34, (184, 42, 32, 255), f_prim, f_fall, anchor='mm')
        put(b, c1, 110, 780 + int((1 - p) * 35), a=eo(lt / 0.25))
        # Right card: Termite / cost loss
        c2, d2 = layer(380, 280)
        d2.rounded_rectangle((10, 10, 370, 270), 24, fill=(242, 237, 226, 255))
        draw_mixed(d2, (190, 118), bt.get('right_big', '✕ ₹₹₹'), 72, (184, 42, 32, 255), f_prim, f_fall, anchor='mm')
        draw_mixed(d2, (190, 224), bt.get('right_tag', 'ઉધઈ અને નુકસાન'), 34, (30, 30, 28, 255), f_prim, f_fall, anchor='mm')
        put(b, c2, 590, 780 + int((1 - p) * 35), a=eo((lt - 0.12) / 0.25))

    elif vis == 'collage_chart':
        _draw_collage_headline(b, bt['headline'], (143, 163, 130), f_prim, f_fall, lt, bt.get('sub', ''))
        cols = bt.get('bars', [])
        base_cols = [(146, 126, 184, 255), (209, 123, 48, 255), (184, 74, 39, 255)]
        heights = [200, 310, 480]
        xs = [165, 435, 705]
        y_base = 1290
        for i, bar in enumerate(cols[:3]):
            bp = eb((lt - i * 0.18) / 0.4)
            if bp <= 0.01:
                continue
            bh = int(heights[i] * clamp(bp))
            bw = 185
            # Stacked paper column
            col_im, dc = layer(bw, max(20, bh))
            dc.rectangle((0, 0, bw - 1, bh - 1), fill=(242, 237, 226, 255), outline=(210, 204, 192), width=2)
            for sy in range(14, bh, 14):
                dc.line((6, sy, bw - 6, sy), fill=(195, 188, 176, 200), width=2)
            dc.rectangle((0, 0, bw - 1, 14), fill=(250, 246, 238, 255))
            put(b, col_im, xs[i], y_base - bh - 55, a=1.0)
            # Torn paper base
            tp = _torn_paper_box(210, 125, base_cols[i], seed=30 + i)
            put(b, tp, xs[i] - 12, y_base - 115, a=1.0)
            draw_mixed(b.getchannel('R') and ImageDraw.Draw(b, 'RGBA'), (xs[i] + bw // 2, y_base + 55), bar['label'], 30, (235, 230, 220, 255), f_prim, f_fall, anchor='mm')

    elif vis == 'collage_product':
        _draw_collage_headline(b, bt['headline'], (143, 163, 130), f_prim, f_fall, lt, bt.get('sub', ''))
        p = eb(lt / 0.4)
        # Torn terracotta backing + cream spiral notebook card
        back = _torn_paper_box(820, 740, (184, 74, 39, 255), seed=41)
        put(b, back, (W - 820) // 2 + 12, 650 + int((1 - p) * 35), a=eo(lt / 0.25))
        note = _torn_paper_box(800, 720, (242, 237, 226, 255), seed=42)
        dn = ImageDraw.Draw(note, 'RGBA')
        for hx in range(55, 760, 56):
            dn.ellipse((hx - 10, 22, hx + 10, 42), fill=(17, 18, 15, 255))
        imgs = bt.get('images', [])
        if imgs and imgs[0] in _G['prods']:
            pimg = _G['prods'][imgs[0]].resize((500, 500), Image.LANCZOS).convert('RGBA')
            note.paste(pimg, (150, 70))
        draw_mixed(dn, (400, 625), bt.get('badge', 'IS:710 મરીન પ્લાય • ૩૦ વર્ષ વોરંટી'), 36, (20, 20, 18, 255), f_prim, f_fall, anchor='mm')
        put(b, note, (W - 800) // 2, 635 + int((1 - p) * 35), a=eo(lt / 0.25))

    elif vis == 'collage_cta':
        p = eo(lt / 0.35)
        back = _torn_paper_box(880, 960, (184, 74, 39, 255), seed=51)
        put(b, back, (W - 880) // 2 + 14, 415, a=p)
        card = _torn_paper_box(860, 940, (242, 237, 226, 255), seed=52)
        dc = ImageDraw.Draw(card, 'RGBA')
        for hx in range(60, 810, 58):
            dc.ellipse((hx - 10, 26, hx + 10, 46), fill=(17, 18, 15, 255))
        lgs = _G['logos_lg']
        if len(lgs) >= 2:
            dc.line((430, 100, 430, 320), fill=(194, 154, 91, 200), width=3)
            card.paste(lgs[0], (215 - lgs[0].width // 2, 210 - lgs[0].height // 2), lgs[0])
            card.paste(lgs[1], (645 - lgs[1].width // 2, 210 - lgs[1].height // 2), lgs[1])
        draw_mixed(dc, (430, 410), client['name_gu'], 40, (25, 24, 22, 255), f_prim, f_fall, anchor='mm')
        draw_mixed(dc, (430, 510), client['address_gu'], 58, (184, 74, 39, 255), f_prim, f_fall, anchor='mm')
        cta_txt = bt.get('headline', 'આજે જ સંપર્ક કરો!')
        tw = measure_mixed(cta_txt, 58, f_prim, f_fall) + 100
        dc.rounded_rectangle((430 - tw / 2, 595, 430 + tw / 2, 705), 24, fill=(143, 163, 130, 255))
        draw_mixed(dc, (430, 650), cta_txt, 58, (17, 18, 15, 255), f_prim, f_fall, anchor='mm')
        draw_mixed(dc, (430, 800), client.get('cta_contact') or client.get('phone', ''), 46, (25, 24, 22, 255), f_prim, f_fall, anchor='mm')
        put(b, card, (W - 860) // 2, 400, a=p)

    if vis not in ('brand_cta', 'collage_cta'):
        _draw_caption_pill(b, bt['vo'], pal, f_prim, f_fall, lt, du)

    _sweep(b, lt, pal['gold'])
    return b.convert('RGB').tobytes()


def render_client_video(client_cfg, script_cfg, vo_wav_path, out_mp4_path, bgm_wav_path=None):
    total_dur = sum(b['dur'] for b in script_cfg['beats'])
    n_frames = max(1, int(math.ceil(total_dur * FPS)))

    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(vo_wav_path)]
    if bgm_wav_path and os.path.exists(bgm_wav_path):
        cmd += ['-i', str(bgm_wav_path), '-filter_complex', '[1:a]volume=1.0[vo];[2:a]volume=0.12,aloop=loop=-1:size=2e+09[bgm];[vo][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]', '-map', '0:v', '-map', '[aout]']
    else:
        cmd += ['-map', '0:v', '-map', '1:a']
    cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', f'{total_dur:.3f}', str(out_mp4_path)]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(processes=min(6, os.cpu_count() or 4), initializer=_init_worker, initargs=(client_cfg, script_cfg)) as pool:
        for raw in pool.imap(_render_frame, range(n_frames), chunksize=12):
            proc.stdin.write(raw)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f'ffmpeg exited with {rc}')
    return out_mp4_path
