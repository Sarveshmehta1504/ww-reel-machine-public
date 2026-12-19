"""Web Wizard v2 Viral Motion-Graphic Renderer.
Dark luxury charcoal + champagne-gold UI explainer aesthetic:
- Diagonal gold light-sweep transitions
- 4-segment top progress bar
- Oversized faint section numbers (01-04)
- Floating dark-gold UI mockup cards, network hub, wireframe->site, animated checkmarks
- Bottom-center dark pill word-by-word captions
"""
import math, os, platform, subprocess, numpy as np
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG = (11, 11, 14)
CARD = (22, 21, 27)
CARD2 = (30, 28, 36)
GOLD = (222, 178, 92)
GOLD_DIM = (120, 96, 48)
CREAM = (248, 244, 236)
MUTED = (155, 152, 162)
INK = (14, 14, 18)

_BASE = os.path.dirname(os.path.abspath(__file__))
LOGO = Image.open(os.path.join(_BASE, 'assets', 'tm_logo_white.jpg')).convert('RGBA')
_l = LOGO.convert('L').crop((40, 420, 1045, 670)).point(lambda v: 0 if v < 40 else min(255, int((v - 40) * 255 / 170)))
WM = Image.new('RGBA', _l.size, (*GOLD, 0))
WM.putalpha(_l)
WM = WM.resize((300, int(300 * _l.height / _l.width)), Image.LANCZOS)


@lru_cache(None)
def F(sz, w='Bold'):
    if platform.system() == 'Darwin':
        p = os.path.expanduser(f'~/Library/Fonts/Inter-{w}.otf')
    else:
        p = f'/usr/share/fonts/opentype/inter/Inter-{w}.otf'
    return ImageFont.truetype(p, sz)


def clamp(x): return max(0.0, min(1.0, x))
def eo(t): t = clamp(t); return 1 - (1 - t) ** 3
def eb(t): t = clamp(t); c = 1.70158; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def make_bg():
    yy, xx = np.mgrid[0:2200, 0:1400].astype(np.float32)
    S = np.zeros((2200, 1400, 3), np.float32) + np.array(BG, np.float32)
    for cx, cy, r, a in [(320, 520, 760, 0.24), (1050, 1550, 820, 0.20)]:
        g = np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1) ** 2 * a
        S += g[..., None] * np.array([210, 155, 65], np.float32) * 0.55
    return Image.fromarray(np.clip(S, 0, 255).astype(np.uint8))


BGI = make_bg()


def fade(im, a):
    if a >= 0.999: return im
    r, g, b, al = im.split()
    return Image.merge('RGBA', (r, g, b, al.point(lambda v: int(v * a))))


def put(b, im, x, y, a=1.0):
    if a <= 0.003: return
    im = fade(im, a)
    b.paste(im, (int(x), int(y)), im)


def layer(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im, 'RGBA')


def gold_card(w, h, r=28, fill=CARD, border=GOLD_DIM, bw=2):
    im, d = layer(w, h)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=border, width=bw)
    return im, d


def sweep(b, lt):
    """Diagonal golden light-sweep transition in the first 0.28s of a beat."""
    if lt > 0.28:
        return
    p = lt / 0.28
    x = int(-400 + p * (W + 800))
    im, d = layer(W, H)
    d.polygon([(x, 0), (x + 220, 0), (x - 180, H), (x - 400, H)], fill=(222, 178, 92, int(65 * (1 - p))))
    b.paste(im, (0, 0), im)


def watermark_num(b, num, lt, ga):
    a = eo(lt / 0.22) * ga * 0.14
    if a <= 0.005: return
    im, d = layer(420, 320)
    d.text((210, 160), num, font=F(240, 'Black'), fill=(*GOLD, int(255 * a)), anchor='mm')
    b.paste(im, (W - 440, H - 520), im)


# ---------- Bottom-center pill captions ----------
def layout_captions(lines):
    flat = []
    for ln in lines:
        for txt, st in ln:
            flat.append((txt, st))
    return flat


def draw_captions(b, lines, lt, du, go):
    if not lines:
        return
    # Flatten words/phrases into 1-2 crisp bottom pill rows
    y_base = 1520
    all_items = [(t, s) for ln in lines for t, s in ln]
    n = len(all_items)
    span = min(du * 0.55, 1.35)
    row_y = y_base
    for r_idx, ln in enumerate(lines[:3]):
        # measure line width
        parts = []
        total_w = 0
        for txt, st in ln:
            f = F(44 if st in ('hi', 'him', 'big') else 40, 'Black' if st in ('hi', 'him', 'big') else 'Bold')
            w = int(f.getlength(txt))
            parts.append((txt, st, f, w))
            total_w += w + 24
        total_w -= 24
        x = (W - total_w) // 2
        # Dark pill backdrop
        pill_im, pd = layer(total_w + 56, 72)
        pd.rounded_rectangle((0, 0, total_w + 55, 71), 22, fill=(14, 14, 18, 225), outline=(*GOLD_DIM, 160), width=2)
        put(b, pill_im, x - 28, row_y - 14, go * eo(lt / 0.15))

        for txt, st, f, w in parts:
            idx = sum(len(x_) for x_ in lines[:r_idx]) + ln.index((txt, st))
            a = eo((lt - (0.02 + span * idx / max(n, 1))) / 0.12) * go
            if a > 0.01:
                col = GOLD if st in ('hi', 'him') else CREAM
                im, d = layer(w + 20, 64)
                d.text((10, 32), txt, font=f, fill=col, anchor='lm')
                put(b, im, x - 10, row_y - 10 + (1 - a) * 10, a)
            x += w + 24
        row_y += 82


# ---------- Headline helper ----------
def headline(b, tag, big1, big2, lt, ga):
    a = eo(lt / 0.18) * ga
    if a <= 0.005: return
    im, d = layer(960, 300)
    if tag:
        d.text((480, 26), tag.upper(), font=F(26, 'Bold'), fill=GOLD, anchor='mm')
    d.text((480, 108), big1, font=F(74, 'Black'), fill=CREAM, anchor='mm')
    if big2:
        d.text((480, 198), big2, font=F(74, 'Black'), fill=GOLD, anchor='mm')
    put(b, im, 60, 230 + (1 - a) * 20, a)


# ---------- 10 Brand-New Scenes ----------
def v_hook_split(b, lt, du, ga):
    headline(b, 'THE REAL PROBLEM', '1 BRAND?', '4 ALAG TEAMS?', lt, ga)
    cards = [('INSTAGRAM', 'TEAM 01'), ('WEBSITE', 'TEAM 02'), ('SEO / SEARCH', 'TEAM 03'), ('CRM & AI BOT', 'TEAM 04')]
    for i, (t1, t2) in enumerate(cards):
        a = eb((lt - 0.08 - i * 0.10) / 0.28)
        if a <= 0: continue
        im, d = gold_card(430, 250, 28, CARD, GOLD, 2)
        d.text((34, 48), t2, font=F(24, 'Bold'), fill=GOLD, anchor='lm')
        d.text((34, 125), t1, font=F(44, 'Black'), fill=CREAM, anchor='lm')
        d.text((34, 195), 'Disconnected strategy', font=F(24, 'Medium'), fill=MUTED, anchor='lm')
        put(b, im, 85 + (i % 2) * 480, 560 + (i // 2) * 290 + (1 - clamp(a)) * 40, ga * clamp(a))


def v_hub(b, lt, du, ga):
    headline(b, 'COMPLETE DIGITAL PRESENCE', 'ONE CONNECTED', 'STRATEGY.', lt, ga)
    # Connector lines
    prog = eo((lt - 0.12) / 0.35)
    if prog > 0:
        im, d = layer(W, 820)
        cx, cy = 540, 360
        for tx, ty in [(270, 120), (810, 120), (270, 600), (810, 600)]:
            ex = int(cx + (tx - cx) * prog)
            ey = int(cy + (ty - cy) * prog)
            d.line((cx, cy, ex, ey), fill=(*GOLD, 210), width=4)
        b.paste(im, (0, 520), im)
    # 4 corner nodes
    nodes = ['INSTAGRAM', 'WEBSITE', 'SEO + AI', 'CRM + BOT']
    pos = [(90, 560), (610, 560), (90, 1040), (610, 1040)]
    for i, (lab, (px, py)) in enumerate(zip(nodes, pos)):
        a = eo((lt - 0.15 - i * 0.08) / 0.22)
        if a <= 0: continue
        im, d = gold_card(380, 150, 24, CARD2, GOLD_DIM, 2)
        d.text((190, 75), lab, font=F(36, 'Black'), fill=CREAM, anchor='mm')
        put(b, im, px, py, ga * a)
    # Center Web Wizard hub
    ca = eb((lt - 0.05) / 0.30)
    if ca > 0:
        im, d = gold_card(420, 180, 32, GOLD, CREAM, 3)
        d.text((210, 72), 'WEB WIZARD', font=F(44, 'Black'), fill=INK, anchor='mm')
        d.text((210, 128), 'ALL-IN-ONE HUB', font=F(24, 'Bold'), fill=INK, anchor='mm')
        put(b, im, 330, 790, ga * clamp(ca))


def v_pillar_ig(b, lt, du, ga):
    watermark_num(b, '01', lt, ga)
    headline(b, '01 / INSTAGRAM GROWTH', 'REELS. STRATEGY.', 'DAILY POSTING.', lt, ga)
    im, d = gold_card(900, 620, 32, CARD, GOLD_DIM, 2)
    d.text((48, 56), 'WEEKLY CONTENT ENGINE', font=F(28, 'Bold'), fill=GOLD, anchor='lm')
    days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
    for i, dy in enumerate(days):
        col = GOLD if i % 2 == 0 else CARD2
        txt_col = INK if i % 2 == 0 else CREAM
        x = 46 + i * 116
        a = eo((lt - 0.15 - i * 0.06) / 0.2)
        if a > 0:
            d.rounded_rectangle((x, 120, x + 98, 260), 16, fill=col, outline=GOLD_DIM, width=1)
            d.text((x + 49, 190), dy, font=F(24, 'Black'), fill=txt_col, anchor='mm')
    pillars = [('HOOKS', 'Stop-scroll 3s open'), ('REELS', 'Motion + Hindi VO'), ('LEADS', 'Comment -> DM funnel')]
    for i, (t, sub) in enumerate(pillars):
        d.rounded_rectangle((46, 310 + i * 94, 854, 386 + i * 94), 18, fill=CARD2, outline=GOLD_DIM, width=1)
        d.text((76, 348 + i * 94), t, font=F(28, 'Black'), fill=GOLD, anchor='lm')
        d.text((260, 348 + i * 94), sub, font=F(28, 'Medium'), fill=CREAM, anchor='lm')
    put(b, im, 90, 560 + (1 - eo(lt / 0.25)) * 40, ga * eo(lt / 0.25))


def v_pillar_web(b, lt, du, ga):
    watermark_num(b, '02', lt, ga)
    headline(b, '02 / PREMIUM WEBSITE', 'DESIGN. BUILD.', 'CONVERT.', lt, ga)
    im, d = gold_card(900, 620, 32, CARD, GOLD_DIM, 2)
    d.rounded_rectangle((0, 0, 900, 68), 32, fill=CARD2)
    for i in range(3):
        d.ellipse((30 + i * 32, 24, 48 + i * 32, 42), fill=GOLD if i == 0 else MUTED)
    d.text((160, 34), 'https://yourbrand.in', font=F(24, 'Medium'), fill=CREAM, anchor='lm')
    d.rounded_rectangle((44, 108, 856, 360), 24, fill=GOLD)
    d.text((84, 195), 'Turn scrolls into sales.', font=F(54, 'Black'), fill=INK, anchor='lm')
    d.text((84, 275), 'Fast  •  Mobile-Ready  •  WhatsApp Leads', font=F(28, 'Bold'), fill=INK, anchor='lm')
    steps = ['VISIT', 'EXPLORE', 'ENQUIRE']
    for i, st in enumerate(steps):
        x = 44 + i * 280
        d.rounded_rectangle((x, 405, x + 250, 560), 22, fill=CARD2, outline=GOLD, width=2)
        d.text((x + 125, 482), st, font=F(32, 'Black'), fill=GOLD, anchor='mm')
    put(b, im, 90, 560 + (1 - eo(lt / 0.25)) * 40, ga * eo(lt / 0.25))


def v_pillar_seo(b, lt, du, ga):
    watermark_num(b, '03', lt, ga)
    headline(b, '03 / SEARCH & AI', 'SEO + GEO + AEO', 'VISIBILITY.', lt, ga)
    for i, (tag, desc) in enumerate([('SEO', 'Google Top Rank'), ('GEO', 'AI Search Ready'), ('AEO', 'Direct Answers')]):
        a = eb((lt - 0.08 - i * 0.1) / 0.25)
        if a <= 0: continue
        im, d = gold_card(280, 210, 26, CARD2, GOLD, 2)
        d.text((140, 76), tag, font=F(52, 'Black'), fill=GOLD, anchor='mm')
        d.text((140, 150), desc, font=F(24, 'Bold'), fill=CREAM, anchor='mm')
        put(b, im, 85 + i * 315, 560 + (1 - clamp(a)) * 30, ga * clamp(a))
    # Checklist card
    im2, d2 = gold_card(900, 370, 28, CARD, GOLD_DIM, 2)
    checks = ['Keywords & local Google Maps', 'Technical speed & mobile score', 'Schema + AI-ready FAQ answers', '24x7 organic lead capture']
    for i, txt in enumerate(checks):
        y = 55 + i * 78
        tick = eo((lt - 0.22 - i * 0.12) / 0.18)
        d2.rounded_rectangle((42, y, 86, y + 44), 10, fill=GOLD if tick > 0.5 else CARD2, outline=GOLD, width=2)
        if tick > 0.5:
            d2.text((64, y + 22), '✓', font=F(28, 'Black'), fill=INK, anchor='mm')
        d2.text((116, y + 22), txt, font=F(30, 'Bold'), fill=CREAM, anchor='lm')
    put(b, im2, 90, 815, ga * eo(lt / 0.25))


def v_pillar_crm(b, lt, du, ga):
    watermark_num(b, '04', lt, ga)
    headline(b, '04 / CUSTOM CRM + AI', 'ONE APP.', 'ZERO CHAOS.', lt, ga)
    items = [('3-SEC REPLY', '24x7 WhatsApp AI Bot'), ('FAST BILLING', 'POS + GST + Inventory'), ('AUTO FOLLOW-UP', 'Zero missed leads')]
    for i, (t, s) in enumerate(items):
        a = eb((lt - 0.08 - i * 0.12) / 0.25)
        if a <= 0: continue
        im, d = gold_card(900, 175, 26, CARD, GOLD_DIM, 2)
        d.rounded_rectangle((28, 32, 132, 142), 20, fill=GOLD)
        d.text((80, 87), f'0{i + 1}', font=F(42, 'Black'), fill=INK, anchor='mm')
        d.text((168, 62), t, font=F(38, 'Black'), fill=CREAM, anchor='lm')
        d.text((168, 118), s, font=F(28, 'Medium'), fill=GOLD, anchor='lm')
        put(b, im, 90, 560 + i * 205 + (1 - clamp(a)) * 35, ga * clamp(a))


def v_proof(b, lt, du, ga):
    d0 = CUR.get('data', {})
    val = str(d0.get('value', '-70%'))
    lab = str(d0.get('label', 'COST PER LEAD'))
    sub = str(d0.get('sub', '25+ brands • One connected team'))
    headline(b, 'PROVEN RESULT', 'REAL', 'NUMBERS.', lt, ga)
    im, d = gold_card(900, 520, 34, CARD, GOLD, 3)
    d.text((450, 95), lab, font=F(34, 'Bold'), fill=MUTED, anchor='mm')
    d.text((450, 265), val, font=F(175, 'Black'), fill=GOLD, anchor='mm')
    d.text((450, 420), sub, font=F(32, 'Bold'), fill=CREAM, anchor='mm')
    a = eb(lt / 0.3)
    put(b, im, 90, 580 + (1 - clamp(a)) * 45, ga * clamp(a))


def v_checklist(b, lt, du, ga):
    d0 = CUR.get('data', {})
    items = d0.get('items', ['Instagram Reels', 'Premium Website', 'SEO + AI Search', 'Custom CRM + AI Bot'])[:4]
    headline(b, 'ALL IN ONE PACKAGE', '4 SERVICES.', '1 TEAM.', lt, ga)
    for i, t in enumerate(items):
        a = eb((lt - 0.06 - i * 0.1) / 0.24)
        if a <= 0: continue
        im, d = gold_card(900, 138, 24, CARD2, GOLD, 2)
        d.rounded_rectangle((26, 26, 112, 112), 18, fill=GOLD)
        d.text((69, 69), '✓', font=F(44, 'Black'), fill=INK, anchor='mm')
        d.text((146, 69), str(t), font=F(36, 'Black'), fill=CREAM, anchor='lm')
        put(b, im, 90, 560 + i * 162 + (1 - clamp(a)) * 30, ga * clamp(a))


def v_cta_v2(b, lt, du, ga):
    kw = CUR.get('keyword', CUR.get('data', {}).get('keyword', 'SCALE'))
    headline(b, 'READY TO SCALE?', 'SEND', f'“{kw}” ↓', lt, ga)
    im, d = gold_card(900, 460, 34, CARD, GOLD, 3)
    d.text((450, 84), 'ON WHATSAPP OR DM', font=F(30, 'Bold'), fill=MUTED, anchor='mm')
    d.text((450, 152), 'ONE TEAM. ZERO CHAOS.', font=F(40, 'Black'), fill=CREAM, anchor='mm')
    d.rounded_rectangle((110, 220, 790, 336), 58, fill=GOLD)
    pulse = math.sin(lt * 8) * 5
    d.text((450, 278), f'SEND  "{kw}"   →', font=F(48, 'Black'), fill=INK, anchor='mm')
    d.text((450, 400), 'Website  •  CRM  •  AI Bot  •  Reels', font=F(26, 'Bold'), fill=GOLD, anchor='mm')
    a = eb(lt / 0.28)
    put(b, im, 90, 580 + (1 - clamp(a)) * 40 + pulse, ga * clamp(a))


def end_frame(lt):
    b = Image.new('RGB', (W, H), BG)
    put(b, LOGO, 0, 180, eo(lt / 0.45))
    r = eo((lt - 0.3) / 0.35)
    if r > 0:
        im, d = layer(900, 200)
        d.text((450, 36), 'WEB WIZARD  •  ONE CONNECTED SYSTEM', font=F(32, 'Bold'), fill=GOLD, anchor='mm')
        d.rounded_rectangle((120, 86, 780, 180), 47, fill=GOLD)
        kw = next((b.get('keyword') or (b.get('data') or {}).get('keyword') for b in DATA if b.get('keyword') or (b.get('data') or {}).get('keyword')), 'SCALE')
        d.text((450, 133), f'DM / COMMENT  "{kw}"  ↓', font=F(40, 'Black'), fill=INK, anchor='mm')
        put(b, im, 90, 1070, r)
    rows = [('CALL', '+91 00000 00000'), ('WEB', 'www.web-wizard.in'), ('IG', '@web_wizard.in')]
    for i, (lab, val) in enumerate(rows):
        a = eo((lt - 0.55 - i * 0.15) / 0.22)
        if a <= 0: continue
        im, d = layer(900, 68)
        d.text((10, 34), lab, font=F(26, 'Bold'), fill=GOLD, anchor='lm')
        d.text((190, 34), val, font=F(44, 'Bold'), fill=CREAM, anchor='lm')
        put(b, im, 110, 1320 + i * 80, a)
    return b


VIS = {
    'hook_split': v_hook_split, 'puzzle': v_hook_split, 'shock': v_hook_split,
    'hub': v_hub, 'grid': v_hub,
    'pillar_ig': v_pillar_ig, 'profile': v_pillar_ig,
    'pillar_web': v_pillar_web, 'comp': v_pillar_web, 'under': v_pillar_web,
    'pillar_seo': v_pillar_seo, 'search': v_pillar_seo,
    'pillar_crm': v_pillar_crm, 'stack': v_pillar_crm, 'chat': v_pillar_crm, 'calc': v_pillar_crm, 'tag': v_pillar_crm,
    'proof': v_proof, 'stat': v_proof, 'bars': v_proof,
    'checklist': v_checklist, 'list': v_checklist,
    'cta_v2': v_cta_v2, 'cta': v_cta_v2,
}

BEATS = []; DATA = []; TOTAL = 1; CUR = {}


def load(script):
    global BEATS, DATA, TOTAL
    BEATS = []; DATA = []
    for bt in script['beats']:
        lines = [[(t, s_) for t, s_ in ln] for ln in bt.get('lines', [])]
        BEATS.append((bt['start'], bt['dur'], lines, bt['vis']))
        DATA.append(bt)
    TOTAL = BEATS[-1][0] + BEATS[-1][1]


def frame(i):
    global CUR
    t = i / FPS
    idx = next(k for k, bt in enumerate(BEATS) if bt[0] <= t < bt[0] + bt[1])
    st, du, lines, vis = BEATS[idx]
    lt = t - st
    CUR = DATA[idx]
    if vis == 'end':
        return end_frame(lt).tobytes()
    ox = int(80 + 50 * math.sin(t * 0.45))
    oy = int(120 + 60 * math.cos(t * 0.35))
    b = BGI.crop((ox, oy, ox + W, oy + H)).convert('RGB')
    go = 1 - clamp((lt - (du - 0.10)) / 0.10)
    ga = eo(lt / 0.16) * go
    VIS.get(vis, v_hub)(b, lt, du, ga)
    draw_captions(b, lines, lt, du, go)
    sweep(b, lt)
    # 4-segment top progress bar + watermark
    d = ImageDraw.Draw(b, 'RGBA')
    seg_w = (W - 150) // 4
    progress = t / TOTAL
    for s_i in range(4):
        sx = 60 + s_i * (seg_w + 10)
        d.rounded_rectangle((sx, 94, sx + seg_w, 102), 4, fill=(255, 255, 255, 35))
        seg_fill = clamp((progress - s_i * 0.25) / 0.25)
        if seg_fill > 0:
            d.rounded_rectangle((sx, 94, sx + int(seg_w * seg_fill), 102), 4, fill=GOLD)
    b.paste(WM, (W - 60 - WM.width, 122), WM)
    d.ellipse((60, 134, 74, 148), fill=GOLD)
    d.text((88, 141), '@web_wizard.in', font=F(26, 'Bold'), fill=CREAM, anchor='lm')
    return b.tobytes()


def render_video(script, audio, out):
    load(script)
    ff = subprocess.Popen(
        ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
         '-i', str(audio), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL:.2f}', '-movflags', '+faststart', str(out)],
        stdin=subprocess.PIPE,
    )
    with Pool(initializer=load, initargs=(script,)) as p:
        for fb in p.imap(frame, range(int(TOTAL * FPS)), chunksize=6):
            ff.stdin.write(fb)
    ff.stdin.close()
    ff.wait()
