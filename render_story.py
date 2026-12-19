"""Web Wizard Story-First Viral Motion-Graphic Renderer (--style story).
Inspired by top Hindi & AI storytelling reels:
- Illustrated vector characters (people!) reacting in real-life business scenes
- Bold yellow + white top hook typography (like Ref 0 & Ref 1)
- Cream/white rounded pill captions with yellow active-word highlight
- Also supports reconstructed UI scenes (WhatsApp threads, drop-off curves, split comparisons)
"""
import math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BG = (16, 19, 28)
CARD = (24, 29, 42)
CARD2 = (34, 41, 58)
BORDER = (58, 68, 92)
CREAM = (248, 249, 252)
MUTED = (155, 165, 185)
ACCENT = (56, 189, 248)
GREEN = (52, 211, 153)
RED = (248, 113, 113)
GOLD = (250, 204, 21)     # punchy viral yellow-gold
INK = (18, 20, 28)
SKIN = (224, 172, 130)
SKIN_SH = (196, 142, 102)

FONT_DIR = '/System/Library/Fonts/Supplemental'
_F = {}


def F(sz, style='Bold'):
    k = (sz, style)
    if k not in _F:
        for name in (f'Arial {style}.ttf', f'HelveticaNeue.ttc', 'Arial.ttf'):
            p = f'{FONT_DIR}/{name}'
            try:
                _F[k] = ImageFont.truetype(p, sz)
                return _F[k]
            except Exception:
                pass
        _F[k] = ImageFont.load_default()
    return _F[k]


def F_CAP(sz):
    k = ('cap', sz)
    if k not in _F:
        for p in ('/System/Library/Fonts/Kohinoor.ttc', '/System/Library/Fonts/Supplemental/DevanagariMT.ttc', f'{FONT_DIR}/Arial Bold.ttf'):
            try:
                _F[k] = ImageFont.truetype(p, sz)
                return _F[k]
            except Exception:
                pass
        _F[k] = ImageFont.load_default()
    return _F[k]


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(t): t = clamp(t); return 1 - (1 - t) ** 3
def eb(t):
    t = clamp(t)
    if t == 0 or t == 1: return t
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def layer(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def put(base, ov, x, y, a=1.0):
    a = clamp(a)
    if a <= 0.01: return
    if a < 0.999:
        r, g, b, al = ov.split()
        ov = Image.merge('RGBA', (r, g, b, al.point(lambda p: int(p * a))))
    base.paste(ov, (int(x), int(y)), ov)


def make_bg(top_col=(26, 22, 52), bot_col=(14, 17, 26)):
    im = Image.new('RGB', (W, H), bot_col)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 12):
        u = y / H
        c = tuple(int(top_col[i] * (1 - u) + bot_col[i] * u) for i in range(3))
        d.rectangle((0, y, W, y + 12), fill=c)
    return im


BASE_BG = make_bg()


def draw_person(d, cx, cy, scale=1.0, shirt=(58, 66, 94), mood='shock', glasses=False, cap=False):
    """Draw an expressive vector character (like Ref 0 & Ref 1)."""
    s = scale
    # Shoulders / hoodie
    d.rounded_rectangle((cx - 125*s, cy + 55*s, cx + 125*s, cy + 290*s), int(52*s), fill=shirt, outline=INK, width=max(2, int(5*s)))
    # Hoodie strings
    d.line((cx - 28*s, cy + 75*s, cx - 28*s, cy + 165*s), fill=CREAM, width=max(2, int(5*s)))
    d.line((cx + 28*s, cy + 75*s, cx + 28*s, cy + 165*s), fill=CREAM, width=max(2, int(5*s)))
    # Neck
    d.rectangle((cx - 24*s, cy + 25*s, cx + 24*s, cy + 70*s), fill=SKIN_SH)
    # Head
    d.ellipse((cx - 82*s, cy - 110*s, cx + 82*s, cy + 54*s), fill=SKIN, outline=INK, width=max(2, int(5*s)))
    # Hair or Cap
    if cap:
        d.chord((cx - 88*s, cy - 125*s, cx + 88*s, cy - 15*s), 180, 360, fill=(45, 48, 56), outline=INK, width=max(2, int(5*s)))
        d.rounded_rectangle((cx - 95*s, cy - 72*s, cx + 95*s, cy - 50*s), int(10*s), fill=(35, 38, 46), outline=INK, width=max(2, int(4*s)))
    else:
        d.chord((cx - 84*s, cy - 118*s, cx + 84*s, cy - 28*s), 175, 365, fill=(32, 28, 36))
    # Eyes
    if glasses:
        d.rounded_rectangle((cx - 64*s, cy - 52*s, cx - 8*s, cy - 16*s), int(10*s), fill=INK)
        d.rounded_rectangle((cx + 8*s, cy - 52*s, cx + 64*s, cy - 16*s), int(10*s), fill=INK)
        d.line((cx - 8*s, cy - 36*s, cx + 8*s, cy - 36*s), fill=INK, width=max(2, int(4*s)))
    else:
        for ex in (cx - 32*s, cx + 32*s):
            d.ellipse((ex - 16*s, cy - 52*s, ex + 16*s, cy - 18*s), fill=CREAM, outline=INK, width=max(1, int(3*s)))
            d.ellipse((ex - 7*s, cy - 42*s, ex + 7*s, cy - 26*s), fill=INK)
    # Mouth by mood
    if mood == 'shock':
        d.ellipse((cx - 18*s, cy - 4*s, cx + 18*s, cy + 32*s), fill=(160, 55, 65), outline=INK, width=max(1, int(3*s)))
    elif mood == 'happy':
        d.chord((cx - 34*s, cy - 12*s, cx + 34*s, cy + 34*s), 0, 180, fill=CREAM, outline=INK, width=max(1, int(4*s)))
    elif mood == 'sad':
        d.arc((cx - 28*s, cy + 6*s, cx + 28*s, cy + 36*s), 190, 350, fill=INK, width=max(2, int(5*s)))
    else:
        d.line((cx - 22*s, cy + 16*s, cx + 22*s, cy + 16*s), fill=INK, width=max(2, int(5*s)))


def draw_topbar(b, tag, progress):
    im, d = layer(W, 110)
    d.rounded_rectangle((60, 44, W - 60, 52), 4, fill=(38, 44, 62))
    pw = max(12, int((W - 120) * clamp(progress)))
    d.rounded_rectangle((60, 44, 60 + pw, 52), 4, fill=GOLD)
    d.text((60, 82), tag[:24], font=F(22, 'Bold'), fill=GOLD, anchor='lm')
    d.text((W - 60, 82), '@web_wizard.in', font=F(22, 'Bold'), fill=MUTED, anchor='rm')
    put(b, im, 0, 0, 1.0)


def draw_headline(b, lines, lt, ga):
    if not lines: return
    # Flatten [[("50,000 KE ADS", "md"), ("0 SALES?!", "hi")]] into separate stacked lines (white + gold)
    items = []
    for row in lines:
        for w, st in row:
            items.append((w, st))
    y = 165
    max_w = W - 120
    for idx, (txt, st) in enumerate(items):
        a = eo((lt - idx * 0.08) / 0.22) * ga
        if a <= 0.01: continue
        has_hi = (st == 'hi')
        sz = 72 if has_hi else 56
        im, d = layer(W - 80, 106)
        f = F(sz, 'Black' if has_hi else 'Bold')
        while sz > 32 and d.textlength(txt, font=f) > max_w:
            sz -= 4
            f = F(sz, 'Black' if has_hi else 'Bold')
        col = GOLD if has_hi else CREAM
        d.text(((W - 80) // 2 + 4, 54 + 4), txt, font=f, fill=(0, 0, 0, 195), anchor='mm')
        d.text(((W - 80) // 2, 54), txt, font=f, fill=col, anchor='mm')
        put(b, im, 40, y + (1 - clamp(a)) * 20, a)
        y += int(sz * 1.25)


def draw_caption(b, vo, lt, du, ga):
    if not vo: return
    words = vo.split()
    if not words: return
    p = clamp(lt / max(0.5, du))
    idx = min(len(words) - 1, int(p * len(words)))
    chunk_start = (idx // 5) * 5
    chunk = words[chunk_start:chunk_start + 5]
    active_in_chunk = idx - chunk_start

    im, d = layer(W - 60, 140)
    sz = 38
    f = F_CAP(sz)
    spaces = 12
    widths = [d.textlength(w, font=f) for w in chunk]
    total_w = sum(widths) + spaces * max(0, len(chunk) - 1)
    while sz > 24 and total_w > (W - 160):
        sz -= 2
        f = F_CAP(sz)
        widths = [d.textlength(w, font=f) for w in chunk]
        total_w = sum(widths) + spaces * max(0, len(chunk) - 1)
    pill_w = min(W - 80, int(total_w + 68))
    px0 = (W - 60 - pill_w) // 2
    # Cream pill like Ref 1 ("Mama Ke Momo")
    d.rounded_rectangle((px0, 24, px0 + pill_w, 110), 26, fill=(250, 246, 232, 245), outline=INK, width=4)
    cx = (W - 60 - total_w) / 2
    for i, w in enumerate(chunk):
        if i == active_in_chunk:
            d.rounded_rectangle((cx - 8, 36, cx + widths[i] + 8, 98), 12, fill=GOLD)
        d.text((cx, 68), w, font=f, fill=INK, anchor='lm')
        cx += widths[i] + spaces
    put(b, im, 30, H - 235, ga)


# ---- Story + Character Scenes ----

def v_char_shop(b, bt, lt, du, ga):
    """Owner behind showroom/shop counter looking shocked at 0 sales."""
    data = bt.get('data') or {}
    im, d = layer(960, 960)
    # Showroom backdrop + awning
    d.rounded_rectangle((40, 60, 920, 880), 36, fill=(28, 34, 52), outline=BORDER, width=3)
    for k in range(8):
        col = (195, 55, 65) if k % 2 == 0 else (245, 240, 225)
        d.rectangle((40 + k * 110, 60, 40 + (k + 1) * 110, 150), fill=col)
    # Character behind counter
    bob = math.sin(lt * 5) * 6
    draw_person(d, 480, 390 + bob, scale=1.25, shirt=(48, 72, 118), mood=data.get('mood', 'shock'), glasses=bool(data.get('glasses', False)))
    # Shop counter
    d.rounded_rectangle((40, 660, 920, 880), 24, fill=(135, 86, 52), outline=INK, width=5)
    # Stat badge on counter
    d.rounded_rectangle((220, 720, 740, 825), 24, fill=INK, outline=GOLD, width=3)
    d.text((480, 772), data.get('badge', 'ADS: Rs. 50,000  •  SALES: 0'), font=F(32, 'Black'), fill=GOLD, anchor='mm')
    put(b, im, 60, 410, ga * eo(lt / 0.25))


def v_char_phone(b, bt, lt, du, ga):
    """Character holding glowing phone at 2 AM with unread DM popups."""
    data = bt.get('data') or {}
    im, d = layer(960, 960)
    # Night window
    d.rounded_rectangle((40, 40, 920, 900), 36, fill=(18, 22, 38), outline=BORDER, width=3)
    d.ellipse((720, 90, 830, 200), fill=GOLD)  # moon
    d.ellipse((750, 85, 845, 180), fill=(18, 22, 38))
    # Character on left
    draw_person(d, 270, 470, scale=1.15, shirt=(72, 62, 108), mood=data.get('mood', 'shock'), cap=True)
    # Glowing phone on right
    d.rounded_rectangle((500, 170, 870, 820), 42, fill=CARD, outline=ACCENT, width=4)
    d.text((685, 235), data.get('clock', '2:00 AM'), font=F(44, 'Black'), fill=CREAM, anchor='mm')
    notifs = data.get('notifs', ['47 Unread DMs', '"Price kya hai?"', '"Reply karo bhai!"'])
    for i, msg in enumerate(notifs[:3]):
        a = eb((lt - 0.15 - i * 0.25) / 0.25)
        if a <= 0.01: continue
        y0 = 310 + i * 145
        d.rounded_rectangle((530, y0, 840, y0 + 115), 22, fill=CARD2, outline=RED if i < 2 else GOLD, width=2)
        d.text((685, y0 + 57), msg[:24], font=F(26, 'Bold'), fill=CREAM, anchor='mm')
    put(b, im, 60, 420, ga * eo(lt / 0.22))


def v_char_split(b, bt, lt, du, ga):
    """Two characters: sleepy seller vs fast competitor winning the buyer."""
    data = bt.get('data') or {}
    im, d = layer(960, 880)
    # Left card (lost)
    d.rounded_rectangle((20, 40, 460, 820), 30, fill=(52, 22, 28), outline=RED, width=3)
    draw_person(d, 240, 320, scale=0.95, shirt=(85, 45, 52), mood='sad')
    d.text((240, 650), data.get('left_title', '11:00 AM REPLY'), font=F(28, 'Bold'), fill=RED, anchor='mm')
    d.text((240, 725), data.get('left_val', '40 Buyers Lost'), font=F(36, 'Black'), fill=CREAM, anchor='mm')
    # Right card (won)
    a2 = eb((lt - 0.22) / 0.28)
    if a2 > 0.01:
        d.rounded_rectangle((500, 40, 940, 820), 30, fill=(20, 56, 46), outline=GREEN, width=3)
        draw_person(d, 720, 320, scale=0.95, shirt=(38, 112, 86), mood='happy', glasses=True)
        d.text((720, 650), data.get('right_title', '4-SECOND REPLY'), font=F(28, 'Bold'), fill=GREEN, anchor='mm')
        d.text((720, 725), data.get('right_val', 'Orders Closed'), font=F(36, 'Black'), fill=CREAM, anchor='mm')
    put(b, im, 60, 440, ga * eo(lt / 0.22))


def v_char_math(b, bt, lt, du, ga):
    """Character next to big business math board (like Ref 1!)."""
    data = bt.get('data') or {}
    im, d = layer(960, 880)
    # Math chalkboard
    d.rounded_rectangle((240, 40, 940, 620), 32, fill=(22, 42, 38), outline=GOLD, width=4)
    d.text((590, 125), data.get('board_title', 'ASLI HISAB'), font=F(32, 'Bold'), fill=GOLD, anchor='mm')
    d.text((590, 290), data.get('big_num', 'Rs. 10 LAKH'), font=F(74, 'Black'), fill=CREAM, anchor='mm')
    d.text((590, 415), data.get('sub1', '3 missed DMs / day'), font=F(34, 'Bold'), fill=ACCENT, anchor='mm')
    d.text((590, 505), data.get('sub2', '= Monthly Revenue Loss'), font=F(30, 'Bold'), fill=RED, anchor='mm')
    # Character pointing at board
    draw_person(d, 190, 520, scale=1.05, shirt=(54, 78, 128), mood='shock', cap=True)
    put(b, im, 60, 450, ga * eo(lt / 0.25))


def v_char_win(b, bt, lt, du, ga):
    """Happy founder + booming results card."""
    data = bt.get('data') or {}
    im, d = layer(940, 880)
    d.rounded_rectangle((20, 40, 920, 840), 34, fill=CARD, outline=GREEN, width=4)
    draw_person(d, 470, 260, scale=1.05, shirt=(38, 118, 92), mood='happy', glasses=True)
    d.rounded_rectangle((80, 530, 860, 790), 28, fill=CARD2, outline=GOLD, width=3)
    d.text((470, 610), data.get('big_num', '19 VISITS  •  Rs. 4.2L'), font=F(50, 'Black'), fill=GOLD, anchor='mm')
    d.text((470, 705), data.get('sub', 'Raat 10 PM se 2 AM ke beech orders!'), font=F(28, 'Bold'), fill=CREAM, anchor='mm')
    put(b, im, 70, 440, ga * eb(lt / 0.28))


def v_story_cta(b, bt, lt, du, ga):
    data = bt.get('data') or {}
    kw = data.get('keyword', 'FLOW')
    im, d = layer(880, 660)
    d.rounded_rectangle((0, 0, 880, 660), 34, fill=CARD, outline=GOLD, width=4)
    draw_person(d, 440, 175, scale=0.68, shirt=(54, 78, 128), mood='happy')
    d.rounded_rectangle((130, 390, 750, 515), 30, fill=GOLD)
    d.text((440, 452), f'COMMENT "{kw}"', font=F(52, 'Black'), fill=INK, anchor='mm')
    d.text((440, 580), data.get('sub', 'Apne business ka haal comment mein batao!'), font=F(26, 'Bold'), fill=CREAM, anchor='mm')
    put(b, im, 100, 540, ga * eb(lt / 0.28))


def end_frame(lt):
    b = BASE_BG.copy()
    im, d = layer(880, 620)
    d.rounded_rectangle((0, 0, 880, 620), 34, fill=CARD, outline=BORDER, width=2)
    d.text((440, 150), 'WEB WIZARD', font=F(56, 'Black'), fill=CREAM, anchor='mm')
    d.text((440, 220), 'BUSINESS STORIES  •  AI SYSTEMS', font=F(24, 'Bold'), fill=GOLD, anchor='mm')
    kw = next((b.get('keyword') or (b.get('data') or {}).get('keyword') for b in DATA if b.get('keyword') or (b.get('data') or {}).get('keyword')), 'FLOW')
    d.rounded_rectangle((170, 310, 710, 415), 28, fill=GOLD)
    d.text((440, 362), f'COMMENT "{kw}"  ↓', font=F(38, 'Black'), fill=INK, anchor='mm')
    d.text((440, 505), '@web_wizard.in  •  Follow for Part 2', font=F(28, 'Bold'), fill=MUTED, anchor='mm')
    put(b, im, 100, 620, eo(lt / 0.35))
    return b


VIS = {
    'char_shop': v_char_shop,
    'char_phone': v_char_phone,
    'char_split': v_char_split,
    'char_math': v_char_math,
    'char_win': v_char_win,
    'story_cta': v_story_cta,
}

BEATS, DATA = [], []


def load(script):
    global BEATS, DATA
    BEATS, DATA = [], []
    for bt in script['beats']:
        BEATS.append((bt['start'], bt['dur'], bt.get('lines', []), bt['vis']))
        DATA.append(bt)


def frame(fi):
    t = fi / FPS
    bi = len(BEATS) - 1
    for i, (s, d, _, _) in enumerate(BEATS):
        if t < s + d:
            bi = i
            break
    s, d, lines, vis = BEATS[bi]
    lt = t - s
    if vis == 'end':
        return end_frame(lt).tobytes()
    b = BASE_BG.copy()
    ga = clamp(lt / 0.14) * clamp((d - lt) / 0.12)
    total_dur = BEATS[-1][0] + BEATS[-1][1]
    tag = (DATA[bi].get('tag') or 'FOUNDER STORY').upper()
    draw_topbar(b, tag, t / max(1.0, total_dur))
    draw_headline(b, lines, lt, ga)
    VIS.get(vis, v_char_shop)(b, DATA[bi], lt, d, ga)
    draw_caption(b, DATA[bi].get('vo', ''), lt, d, ga)
    return b.tobytes()


def render_video(script, audio, out):
    load(script)
    total = int(math.ceil((BEATS[-1][0] + BEATS[-1][1]) * FPS))
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', str(audio), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    from multiprocessing import Pool, cpu_count
    with Pool(min(8, cpu_count()), initializer=load, initargs=(script,)) as pool:
        for bs in pool.imap(frame, range(total), chunksize=16):
            proc.stdin.write(bs)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError('ffmpeg failed')
