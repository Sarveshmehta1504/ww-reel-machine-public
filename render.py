import math, sys, subprocess, numpy as np
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG = (23, 12, 10); BLUE = (0, 87, 255); WHITE = (255, 255, 255)
GREY = (150, 150, 160); LIGHT = (205, 205, 210); INK = (20, 20, 28)
import os
LOGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'tm_logo_white.jpg')).convert('RGBA')
_l = LOGO.convert('L').crop((40, 420, 1045, 670)).point(lambda v: 0 if v < 40 else min(255, int((v - 40) * 255 / 170)))
WM = Image.new('RGBA', _l.size, (255, 255, 255, 0)); WM.putalpha(_l)
WM = WM.resize((340, int(340 * _l.height / _l.width)), Image.LANCZOS)


@lru_cache(None)
def F(sz, w='Bold'):
    import platform
    if platform.system() == 'Darwin':
        p = os.path.expanduser(f'~/Library/Fonts/Inter-{w}.otf')
    else:
        p = f'/usr/share/fonts/opentype/inter/Inter-{w}.otf'
    return ImageFont.truetype(p, sz)

def clamp(x): return max(0.0, min(1.0, x))
def eo(t): t = clamp(t); return 1 - (1 - t) ** 3
def eb(t): t = clamp(t); c = 1.70158; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def make_bg():
    yy, xx = np.mgrid[0:2400, 0:1500].astype(np.float32)
    S = np.zeros((2400, 1500, 3), np.float32) + np.array(BG, np.float32)
    for cx, cy, r, a in [(350, 600, 750, 0.5), (1150, 1750, 850, 0.42)]:
        g = np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1) ** 2 * a
        S += g[..., None] * np.array([0, 70, 200], np.float32) * 0.6
    return Image.fromarray(np.clip(S, 0, 255).astype(np.uint8))
BGI = make_bg()

def fade(im, a):
    if a >= 0.999: return im
    r, g, b, al = im.split()
    return Image.merge('RGBA', (r, g, b, al.point(lambda v: int(v * a))))

def put(b, im, x, y, a=1.0):
    if a <= 0.003: return
    im = fade(im, a); b.paste(im, (int(x), int(y)), im)

def layer(w, h): 
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im, 'RGBA')

# ---------- caption system ----------
ST = {'sm': (F(48, 'Medium'), LIGHT, None, 48), 'ser': (F(46, 'Italic'), GREY, None, 46),
      'md': (F(66, 'ExtraBold'), WHITE, None, 66), 'big': (F(96, 'Black'), WHITE, None, 96),
      'hi': (F(90, 'Black'), WHITE, BLUE, 90), 'him': (F(64, 'Black'), WHITE, BLUE, 64)}
X0 = 80

def layout(lines, y0=300):
    out = []; y = y0
    for line in lines:
        mx = max(ST[s][3] for _, s in line); x = X0; base = y + mx
        for txt, s in line:
            f, col, hi, sz = ST[s]; w = int(f.getlength(txt))
            if hi: x += 20
            out.append((txt, s, x, base, w)); x += w + int(sz * 0.3) + (20 if hi else 0)
        y = base + int(mx * 0.42) + (24 if any(ST[s][2] for _, s in line) else 0)
    return out, y

def caption(b, lay, lt, du, go):
    n = len(lay); span = min(du * 0.45, 1.4)
    for i, (txt, s, x, bl, w) in enumerate(lay):
        a = eo((lt - (0.03 + span * i / max(n, 1))) / 0.12) * go
        if a <= 0: continue
        f, col, hi, sz = ST[s]; lb = int(sz * 1.15) + 20
        im, d = layer(w + 80, int(sz * 1.6) + 40)
        if hi: d.rounded_rectangle((10, lb - int(sz * 0.95) - 8, 30 + w + 20, lb + int(sz * 0.25) + 8), 16, fill=BLUE)
        d.text((30, lb), txt, font=f, fill=col, anchor='ls')
        put(b, im, x - 30, bl - lb + (1 - a) * 18, a)

# ---------- mascot ----------
@lru_cache(None)
def mascot(mood):
    k = 2; w, h = 460, 760
    im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im, 'RGBA')
    S = lambda *v: [c * k for c in v]
    ell = lambda x0, y0, x1, y1, f: d.ellipse(S(x0, y0, x1, y1), fill=f)
    rect = lambda x0, y0, x1, y1, r, f: d.rounded_rectangle(S(x0, y0, x1, y1), r * k, fill=f)
    def limb(pts, wd, f):
        d.line([(x * k, y * k) for x, y in pts], fill=f, width=wd * k, joint='curve')
        for x, y in pts: ell(x - wd / 2, y - wd / 2, x + wd / 2, y + wd / 2, f)
    SKIN = (214, 158, 120); HAIR = (30, 22, 22); PANT = (30, 34, 70)
    ell(90, 715, 370, 755, (0, 0, 0, 70))
    rect(155, 520, 215, 715, 10, PANT); rect(245, 520, 305, 715, 10, PANT)
    rect(140, 700, 225, 738, 16, WHITE); rect(235, 700, 320, 738, 16, WHITE)
    rect(128, 300, 332, 545, 40, BLUE)
    if mood == 'puzzled':
        limb([(145, 335), (105, 430), (100, 520)], 40, BLUE); ell(78, 500, 122, 544, SKIN)
        limb([(315, 335), (395, 410), (350, 235)], 40, BLUE); ell(328, 212, 372, 256, SKIN)
    elif mood == 'shocked':
        limb([(145, 335), (65, 410), (112, 225)], 40, BLUE); ell(90, 203, 134, 247, SKIN)
        limb([(315, 335), (395, 410), (348, 225)], 40, BLUE); ell(326, 203, 370, 247, SKIN)
    else:
        limb([(145, 335), (105, 430), (100, 520)], 40, BLUE); ell(78, 500, 122, 544, SKIN)
        limb([(315, 335), (405, 450), (395, 590)], 40, BLUE); ell(373, 580, 417, 624, SKIN)
    rect(205, 262, 255, 315, 10, SKIN)
    ell(145, 175, 168, 225, SKIN); ell(292, 175, 315, 225, SKIN)
    ell(155, 110, 305, 285, SKIN); ell(150, 70, 310, 175, HAIR)
    if mood == 'puzzled':
        for ex in (200, 262): ell(ex - 13, 195, ex + 13, 223, WHITE); ell(ex - 6, 196, ex + 6, 210, INK)
        d.line(S(182, 178, 218, 170), fill=HAIR, width=5 * k); d.line(S(246, 158, 282, 172), fill=HAIR, width=5 * k)
        d.arc(S(205, 242, 255, 272), 200, 340, fill=INK, width=5 * k)
    elif mood == 'shocked':
        for ex in (200, 262): ell(ex - 19, 188, ex + 19, 228, WHITE); ell(ex - 6, 200, ex + 6, 214, INK)
        d.line(S(178, 170, 218, 160), fill=HAIR, width=5 * k); d.line(S(246, 160, 286, 170), fill=HAIR, width=5 * k)
        ell(215, 242, 247, 284, (60, 20, 25))
    else:
        for ex in (200, 262): d.arc(S(ex - 15, 195, ex + 15, 225), 200, 340, fill=INK, width=5 * k)
        d.chord(S(195, 232, 265, 285), 0, 180, fill=(60, 20, 25))
    return im.resize((w, h), Image.LANCZOS)

def put_mascot(b, mood, cx, top, sc, lt, ga):
    m = mascot(mood); m = m.resize((int(460 * sc), int(760 * sc)), Image.LANCZOS)
    a = eo(lt / 0.4); put(b, m, cx - m.width // 2, top + math.sin(lt * 3) * 6 + (1 - a) * 40, ga * a)

# ---------- cards ----------
def card(w, h, r=36, fill=WHITE):
    im, d = layer(w, h); d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill); return im, d

def browser(w, h, url):
    im, d = card(w, h, 30)
    d.rounded_rectangle((0, 0, w - 1, 70), 30, fill=(235, 236, 242)); d.rectangle((0, 40, w, 70), fill=(235, 236, 242))
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))): d.ellipse((28 + i * 34, 26, 48 + i * 34, 46), fill=c)
    d.rounded_rectangle((170, 18, w - 40, 54), 18, fill=WHITE); d.text((194, 36), url, font=F(24, 'Medium'), fill=(110, 110, 120), anchor='lm')
    return im, d

# ---------- visuals: f(b, lt, du, ga, by) ----------
def v_tag(b, lt, du, ga, by):
    im, d = layer(700, 640)
    d.line((350, 0, 350, 250), fill=(255, 255, 255, 210), width=6)
    d.rounded_rectangle((220, 250, 480, 570), 32, fill=WHITE); d.ellipse((335, 268, 365, 298), fill=BG)
    d.text((350, 350), 'PRICE', font=F(34, 'Bold'), fill=(120, 120, 130), anchor='mm')
    d.text((350, 440), '₹????', font=F(78, 'Black'), fill=BLUE, anchor='mm')
    d.text((350, 520), 'ESTIMATE', font=F(26, 'Medium'), fill=GREY, anchor='mm')
    ang = math.sin(lt * 4.2) * 9 * math.exp(-lt * 0.25)
    put(b, im.rotate(ang, center=(350, 0), resample=Image.BICUBIC), 190, by + 20 - (1 - eb(lt / 0.5)) * 90, ga)

def v_under(b, lt, du, ga, by):
    w = int(700 * eo((lt - 0.5) / 0.6))
    if w > 0: ImageDraw.Draw(b).rectangle((80, by + 6, 80 + w, by + 20), fill=BLUE)
    im, d = browser(900, 400, 'yourbrand.com')
    d.text((450, 220), '404', font=F(150, 'Black'), fill=BLUE, anchor='mm')
    d.text((450, 330), 'Page not found', font=F(40, 'Bold'), fill=INK, anchor='mm')
    a = eo((lt - 0.7) / 0.5); put(b, im, 90, by + 90 + (1 - a) * 60, ga * a)

def v_bars(b, lt, du, ga, by):
    im, d = card(900, 520, 36, (255, 255, 255, 245))
    d.text((50, 60), 'Customers lost every month', font=F(40, 'ExtraBold'), fill=INK, anchor='lm')
    hs = [120, 190, 250, 330, 400]
    for i, hh in enumerate(hs):
        g = eo((lt - 0.4 - i * 0.25) / 0.5); bh = int(hh * g)
        x = 70 + i * 160; d.rounded_rectangle((x, 470 - bh, x + 110, 470), 14, fill=BLUE if i % 2 == 0 else (30, 30, 50))
    a = eo(lt / 0.4); put(b, im, 90, by + 60 + (1 - a) * 60, ga * a)

def v_search(b, lt, du, ga, by):
    im, d = card(920, 130, 65)
    d.ellipse((50, 38, 92, 80), outline=BLUE, width=7); d.line((86, 76, 106, 98), fill=BLUE, width=7)
    n = int(max(0, lt - 1.0) / 0.12); txt = 'yourbrand'[:n]
    d.text((140, 65), txt + ('|' if int(lt * 3) % 2 == 0 else ''), font=F(46, 'Medium'), fill=INK, anchor='lm')
    a = eo(lt / 0.4); put(b, im, 80, by + 70 + (1 - a) * 50, ga * a)
    r = eo((lt - 2.4) / 0.4)
    if r > 0:
        im2, d2 = card(920, 230, 36, (255, 255, 255, 235))
        d2.text((50, 75), 'No results found', font=F(46, 'ExtraBold'), fill=INK, anchor='lm')
        d2.text((50, 150), 'Did you mean: competitor.com ?', font=F(36, 'Medium'), fill=(120, 120, 130), anchor='lm')
        put(b, im2, 80, by + 250 + (1 - r) * 40, ga * r)

def v_profile(b, lt, du, ga, by):
    im, d = card(920, 600, 40)
    d.ellipse((50, 50, 150, 150), fill=BLUE); d.text((175, 80), 'yourbrand', font=F(44, 'ExtraBold'), fill=INK, anchor='lm')
    d.ellipse((176, 118, 192, 134), fill=BLUE); d.text((204, 126), 'Active now', font=F(28, 'Medium'), fill=(120, 120, 130), anchor='lm')
    for i in range(3):
        for j in range(3):
            d.rounded_rectangle((50 + j * 280, 200 + i * 125, 50 + j * 280 + 250, 200 + i * 125 + 100), 16, fill=(232, 234, 242))
    d.text((460, 560), 'no website link in bio', font=F(30, 'Italic'), fill=(130, 130, 140), anchor='mm')
    a = eo(lt / 0.4); put(b, im, 80, by + 60 + (1 - a) * 60, ga * a)

def v_chat(b, lt, du, ga, by):
    im, d = card(920, 680, 40)
    d.ellipse((40, 36, 100, 96), fill=BLUE); d.text((120, 50), 'yourbrand', font=F(38, 'ExtraBold'), fill=INK, anchor='lm')
    d.text((120, 84), 'Active now', font=F(26, 'Medium'), fill=(130, 130, 140), anchor='lm')
    d.line((0, 120, 920, 120), fill=(230, 230, 238), width=3)
    a1 = eo((lt - 0.8) / 0.35)
    if a1 > 0:
        d.rounded_rectangle((520 + (1 - a1) * 80, 160, 880 + (1 - a1) * 80, 250), 40, fill=BLUE)
        d.text((700 + (1 - a1) * 80, 205), 'Price kya hai?', font=F(36, 'Bold'), fill=WHITE, anchor='mm')
    if lt > 1.8:
        a2 = eo((lt - 1.8) / 0.35)
        d.rounded_rectangle((40 - (1 - a2) * 80, 290, 600 - (1 - a2) * 80, 380), 40, fill=(236, 238, 245))
        d.text((320 - (1 - a2) * 80, 335), '₹4,500. Order karein?', font=F(36, 'Bold'), fill=INK, anchor='mm')
    if lt > 3.3:
        for i in range(3):
            s = 10 + 4 * math.sin(lt * 7 + i); d.ellipse((530 + i * 55 - s, 480 - s, 530 + i * 55 + s, 480 + s), fill=GREY)
        d.text((640, 560), 'customer left on read...', font=F(30, 'Italic'), fill=(130, 130, 140), anchor='mm')
    a = eo(lt / 0.4); put(b, im, 80, by + 50 + (1 - a) * 60, ga * a)

def v_comp(b, lt, du, ga, by):
    im, d = browser(920, 600, 'competitor.com')
    d.rounded_rectangle((40, 110, 880, 330), 28, fill=BLUE)
    d.text((80, 190), 'New Season', font=F(64, 'Black'), fill=WHITE, anchor='lm'); d.text((80, 265), 'Order online. Free delivery.', font=F(32, 'Medium'), fill=(210, 225, 255), anchor='lm')
    d.ellipse((690, 150, 840, 300), fill=(255, 255, 255, 60))
    for i in range(3): d.rounded_rectangle((40 + i * 290, 370, 40 + i * 290 + 260, 560), 22, fill=(232, 234, 242))
    a = eo((lt - 0.8) / 0.5); put(b, im, 80, by + 40 + (1 - a) * 70, ga * a)

def qbubble(b, x, y, lt, i, ga):
    a = eb((lt - 0.4 - i * 0.3) / 0.4); im, d = layer(110, 110)
    d.ellipse((5, 5, 105, 105), fill=BLUE); d.text((55, 55), '?', font=F(70, 'Black'), fill=WHITE, anchor='mm')
    put(b, im, x, y + math.sin(lt * 4 + i) * 6, ga * clamp(a))

def v_puzzle(b, lt, du, ga, by):
    put_mascot(b, 'puzzled', 540, by + 30, 0.85, lt, ga)
    qbubble(b, 270, by + 120, lt, 0, ga); qbubble(b, 700, by + 70, lt, 1, ga)

def v_calc(b, lt, du, ga, by):
    im, d = card(560, 700, 50, (255, 255, 255, 245))
    d.rounded_rectangle((36, 36, 524, 190), 24, fill=(20, 22, 40))
    txt = '5 × ₹10,000'[:int(max(0, lt - 0.5) / 0.1)]
    d.text((500, 113), txt, font=F(54, 'Black'), fill=WHITE, anchor='rm')
    for i in range(12):
        x = 36 + (i % 3) * 164; y = 225 + (i // 3) * 112
        d.rounded_rectangle((x, y, x + 150, y + 96), 24, fill=BLUE if i == 11 else (232, 234, 242))
    a = eo(lt / 0.4); put(b, im, 260, by + 50 + (1 - a) * 60, ga * a)

def v_stack(b, lt, du, ga, by):
    for i, n in enumerate('ABCDE'):
        a = eb((lt - 0.4 - i * 0.45) / 0.4)
        if a <= 0: continue
        im, d = card(840, 120, 30)
        d.ellipse((24, 24, 96, 96), fill=BLUE); d.text((60, 60), '₹', font=F(44, 'Black'), fill=WHITE, anchor='mm')
        d.text((130, 60), f'CUSTOMER {n}', font=F(34, 'Bold'), fill=(90, 90, 100), anchor='lm')
        d.text((810, 60), '₹10,000', font=F(46, 'Black'), fill=INK, anchor='rm')
        put(b, im, 120, by + 70 + i * 118 - (1 - clamp(a)) * 80, ga * clamp(a))

def v_shock(b, lt, du, ga, by):
    put_mascot(b, 'shocked', 540, by + 20, 0.85, lt, ga)
    for i in range(9):
        p = ((lt * 0.55 + i * 0.37) % 1.0); x = 120 + (i * 197) % 840; y = by + 20 + p * 760
        im, d = layer(90, 90); d.ellipse((4, 4, 86, 86), fill=BLUE); d.text((45, 45), '₹', font=F(48, 'Black'), fill=WHITE, anchor='mm')
        put(b, im, x, y, ga * eo(lt / 0.5) * (1 - abs(p - 0.5) * 0.8))

def v_grid(b, lt, du, ga, by):
    items = [('01', 'Custom Software', 'CRM · ERP · POS'), ('02', 'Website', 'Fast · Premium · SEO'),
             ('03', 'AI Automation', 'Chatbots · Workflows'), ('04', 'Marketing', 'Social · Ads · Influencers')]
    for i, (n, t, s) in enumerate(items):
        a = eb((lt - 0.5 - i * 0.35) / 0.45)
        if a <= 0: continue
        im, d = card(430, 260, 34, WHITE)
        d.rounded_rectangle((26, 26, 92, 76), 14, fill=BLUE); d.text((59, 51), n, font=F(30, 'Black'), fill=WHITE, anchor='mm')
        d.text((28, 140), t, font=F(42, 'Black'), fill=INK, anchor='lm'); d.text((28, 202), s, font=F(28, 'Medium'), fill=(110, 110, 120), anchor='lm')
        put(b, im, 80 + (i % 2) * 490, by + 70 + (i // 2) * 290 + (1 - clamp(a)) * 70, ga * clamp(a))

def v_cta(b, lt, du, ga, by):
    kw = CUR.get('keyword', 'SCALE')
    im, d = card(900, 420, 40, (255, 255, 255, 248))
    d.text((450, 75), 'ON WHATSAPP OR DM', font=F(32, 'Bold'), fill=(100, 105, 120), anchor='mm')
    d.text((450, 145), '4 SERVICES • 1 CONNECTED TEAM', font=F(38, 'ExtraBold'), fill=INK, anchor='mm')
    d.rounded_rectangle((110, 210, 790, 320), 55, fill=BLUE)
    pulse = int(math.sin(lt * 8) * 6)
    d.text((450, 265), f'SEND  "{kw}"   →', font=F(48, 'Black'), fill=WHITE, anchor='mm')
    d.text((450, 370), 'Website  •  CRM  •  AI Bot  •  Ads', font=F(28, 'Medium'), fill=(110, 115, 130), anchor='mm')
    a = eb(lt / 0.35); put(b, im, 90, by + 80 + (1 - clamp(a)) * 60 + pulse * 0.3, ga * clamp(a))

VIS = {'tag': v_tag, 'under': v_under, 'bars': v_bars, 'search': v_search, 'profile': v_profile, 'chat': v_chat,
       'comp': v_comp, 'puzzle': v_puzzle, 'calc': v_calc, 'stack': v_stack, 'shock': v_shock, 'grid': v_grid, 'cta': v_cta}

BEATS = []; DATA = []; LAYS = []; TOTAL = 1; CUR = {}

def end_frame(lt):
    b = Image.new('RGB', (W, H), BG)
    put(b, LOGO, 0, 180, eo(lt / 0.5))
    r = eo((lt - 0.35) / 0.35)
    if r > 0:
        im, d = layer(900, 190)
        d.text((450, 35), 'ONE TEAM. ONE CONNECTED SYSTEM.', font=F(36, 'ExtraBold'), fill=WHITE, anchor='mm')
        d.rounded_rectangle((130, 82, 770, 172), 45, fill=BLUE)
        d.text((450, 127), 'WHATSAPP / DM  "SCALE"  ↓', font=F(42, 'Black'), fill=WHITE, anchor='mm')
        put(b, im, 90, 1080, r)
    rows = [('CALL', '+91 00000 00000'), ('WEB', 'www.web-wizard.in'), ('IG', '@web_wizard.in')]
    for i, (lab, val) in enumerate(rows):
        a = eo((lt - 0.6 - i * 0.18) / 0.25)
        if a <= 0: continue
        im, d = layer(900, 68)
        d.text((10, 34), lab, font=F(26, 'Bold'), fill=BLUE, anchor='lm'); d.text((190, 34), val, font=F(44, 'Bold'), fill=WHITE, anchor='lm')
        put(b, im, 110, 1320 + i * 80, a)
    return b

def frame(i):
    global CUR
    t = i / FPS
    idx = next(k for k, bt in enumerate(BEATS) if bt[0] <= t < bt[0] + bt[1])
    st, du, lines, vis = BEATS[idx]; lt = t - st; CUR = DATA[idx]
    if vis == 'end': return end_frame(lt).tobytes()
    ox = int(100 + 60 * math.sin(t * 0.4)); oy = int(150 + 80 * math.cos(t * 0.3))
    b = BGI.crop((ox, oy, ox + W, oy + H)).convert('RGB')
    go = 1 - clamp((lt - (du - 0.10)) / 0.10); ga = eo(lt / 0.18) * go
    lay, by = LAYS[idx]
    caption(b, lay, lt, du, go)
    VIS[vis](b, lt, du, ga, by)
    d = ImageDraw.Draw(b, 'RGBA')
    d.rectangle((0, 100, W, 108), fill=(255, 255, 255, 28)); d.rectangle((0, 100, int(W * t / TOTAL), 108), fill=BLUE)
    b.paste(WM, (W - 60 - WM.width, 128), WM)
    d.ellipse((60, 140, 76, 156), fill=BLUE); d.text((92, 148), '@web_wizard.in', font=F(28, 'Bold'), fill=(235, 235, 240), anchor='lm')
    return b.tobytes()


def v_stat(b, lt, du, ga, by):
    d0 = CUR.get('data', {}); im, d = card(900, 520, 40)
    d.text((60, 90), str(d0.get('label', '')), font=F(40, 'Bold'), fill=(90, 90, 100), anchor='lm')
    d.text((60, 260), str(d0.get('value', '')), font=F(150, 'Black'), fill=BLUE, anchor='lm')
    d.text((60, 410), str(d0.get('sub', '')), font=F(38, 'Medium'), fill=INK, anchor='lm')
    a = eo(lt / 0.4); put(b, im, 90, by + 60 + (1 - a) * 60, ga * a)

def v_list(b, lt, du, ga, by):
    d0 = CUR.get('data', {}); items = d0.get('items', [])[:5]
    for i, t in enumerate(items):
        a = eb((lt - 0.4 - i * 0.4) / 0.4)
        if a <= 0: continue
        im, d = card(880, 120, 30)
        d.rounded_rectangle((24, 24, 96, 96), 20, fill=BLUE); d.text((60, 60), str(i + 1), font=F(44, 'Black'), fill=WHITE, anchor='mm')
        d.text((130, 60), str(t), font=F(40, 'Bold'), fill=INK, anchor='lm')
        put(b, im, 100, by + 60 + i * 140 - (1 - clamp(a)) * 70, ga * clamp(a))
VIS.update({'stat': v_stat, 'list': v_list})

def load(script):
    global BEATS, DATA, LAYS, TOTAL
    BEATS = []; DATA = []
    for bt in script['beats']:
        lines = [[(t, s_) for t, s_ in ln] for ln in bt.get('lines', [])]
        BEATS.append((bt['start'], bt['dur'], lines, bt['vis'])); DATA.append(bt)
    LAYS = [layout(b_[2]) if b_[2] else ([], 300) for b_ in BEATS]
    TOTAL = BEATS[-1][0] + BEATS[-1][1]

def render_video(script, audio, out):
    load(script)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', str(audio), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL:.2f}', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    with Pool(initializer=load, initargs=(script,)) as p:
        for fb in p.imap(frame, range(int(TOTAL * FPS)), chunksize=6): ff.stdin.write(fb)
    ff.stdin.close(); ff.wait()
