"""Web Wizard v3 renderer: every scene is DATA-DRIVEN (no text hard-coded to one reel).
Reuses render_v2's look (charcoal + champagne gold), logo and primitives. Word-by-word captions are timed from each beat's `cap` line
and sit above Instagram's bottom UI zone.  Scene types: hook_question stat_counter checklist before_after chat dashboard timeline compare phone zoom_text cta"""
import math, os, re, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw
import render_v2 as R
from render_v2 import W, H, FPS, BG, CARD, CARD2, GOLD, GOLD_DIM, CREAM, MUTED, INK, F, clamp, eo, eb, layer, put, gold_card, sweep, BGI, WM, LOGO

RED = (226, 96, 84)
CAP_Y = 1390          # captions: inside the safe area (Instagram UI covers roughly y > 1560 and the right edge)
BEATS, TOTAL, BRAND, CUR = [], 1.0, {}, {}


# ---------- helpers ----------
def fit(text, weight, max_w, start, min_sz=40):
    sz = start
    while sz > min_sz and F(sz, weight).getlength(text) > max_w: sz -= 2
    return F(sz, weight)


def wrap(text, font, max_w):
    out, cur = [], ""
    for w in str(text).split():
        t = (cur + " " + w).strip()
        if font.getlength(t) <= max_w or not cur: cur = t
        else: out.append(cur); cur = w
    return out + ([cur] if cur else [])


def indian(n):
    s = str(int(n))
    if len(s) <= 3: return s
    last, rest = s[-3:], s[:-3]; parts = []
    while len(rest) > 2: parts.insert(0, rest[-2:]); rest = rest[:-2]
    if rest: parts.insert(0, rest)
    return ",".join(parts + [last])


def head(b, bt, lt, ga, y=230):
    d0 = bt.get("data", {}); tag, h1, h2 = bt.get("tag") or d0.get("tag", ""), bt.get("h1") or d0.get("h1", ""), bt.get("h2") or d0.get("h2", "")
    a = eo(lt / 0.18) * ga
    if a <= 0.005: return
    im, d = layer(960, 300)
    if tag: d.text((480, 26), str(tag).upper(), font=F(26, "Bold"), fill=GOLD, anchor="mm")
    if h1: d.text((480, 108), h1, font=fit(h1, "Black", 930, 74), fill=CREAM, anchor="mm")
    if h2: d.text((480, 198), h2, font=fit(h2, "Black", 930, 74), fill=GOLD, anchor="mm")
    put(b, im, 60, y + (1 - a) * 20, a)


def item_card(b, i, lt, ga, y, text, icon="✓", w=900, h=130, sub=None, col=GOLD, base=0.06, step=0.1):
    a = eb((lt - base - i * step) / 0.24)
    if a <= 0: return
    im, d = gold_card(w, h, 24, CARD2, GOLD_DIM, 2)
    d.rounded_rectangle((24, (h - 80) // 2, 104, (h - 80) // 2 + 80), 18, fill=col)
    d.text((64, h // 2), icon, font=F(42, "Black"), fill=INK, anchor="mm")
    f = fit(str(text), "Black", w - 170, 36, 26)
    d.text((136, h // 2 - (16 if sub else 0)), str(text), font=f, fill=CREAM, anchor="lm")
    if sub: d.text((136, h // 2 + 26), str(sub), font=fit(str(sub), "Medium", w - 170, 26, 20), fill=GOLD, anchor="lm")
    put(b, im, (W - w) // 2, y + (1 - clamp(a)) * 30, ga * clamp(a))


# ---------- scenes ----------
def s_hook_question(b, bt, lt, du, ga):
    head(b, bt, lt, ga)
    for i, t in enumerate(bt["data"].get("chips", [])[:3]): item_card(b, i, lt, ga, 580 + i * 170, t, "×", h=140, col=RED)


def s_checklist(b, bt, lt, du, ga):
    head(b, bt, lt, ga)
    for i, t in enumerate(bt["data"].get("items", [])[:5]): item_card(b, i, lt, ga, 560 + i * 148, t, h=128)


def s_stat(b, bt, lt, du, ga):
    d0 = bt["data"]; head(b, bt, lt, ga)
    m = re.match(r"^(\D*?)(\d[\d,\.]*)(.*)$", str(d0.get("value", "0")))
    pre, num, suf = m.groups() if m else ("", "0", "")
    dec = len(num.split(".")[1]) if "." in num else 0
    tgt = float(num.replace(",", "")); cur = tgt * eo(lt / 0.9)
    shown = f"{cur:.{dec}f}" if dec else (indian(round(cur)) if "," in num else str(round(cur)))
    im, d = gold_card(900, 520, 34, CARD, GOLD, 3)
    d.text((450, 90), str(d0.get("label", "")).upper(), font=fit(str(d0.get("label", "")).upper(), "Bold", 820, 34, 24), fill=MUTED, anchor="mm")
    big = f"{pre}{shown}{suf}"; d.text((450, 265), big, font=fit(big, "Black", 840, 175, 70), fill=GOLD, anchor="mm")
    d.text((450, 420), str(d0.get("sub", "")), font=fit(str(d0.get("sub", "")), "Bold", 840, 32, 22), fill=CREAM, anchor="mm")
    a = eb(lt / 0.3); put(b, im, 90, 580 + (1 - clamp(a)) * 45, ga * clamp(a))


def s_before_after(b, bt, lt, du, ga):
    d0 = bt["data"]; head(b, bt, lt, ga)
    for k, (key, col, ic, x) in enumerate((("before", RED, "×", 60), ("after", GOLD, "✓", 560))):
        blk = d0.get(key, {}); a = eb((lt - 0.05 - k * 0.25) / 0.3)
        if a <= 0: continue
        n_it = len(blk.get("items", [])[:4]); im, d = gold_card(460, min(720, 150 + 118 * n_it), 30, CARD, col, 3)
        d.text((230, 56), str(blk.get("title", key)).upper(), font=fit(str(blk.get("title", key)).upper(), "Black", 400, 38, 26), fill=col, anchor="mm")
        y = 120
        for t in blk.get("items", [])[:4]:
            d.text((36, y + 6), ic, font=F(34, "Black"), fill=col, anchor="lm")
            for ln in wrap(t, F(30, "Bold"), 330)[:3]:
                d.text((84, y + 6), ln, font=F(30, "Bold"), fill=CREAM, anchor="lm"); y += 38
            y += 34
        put(b, im, x, 580 + (1 - clamp(a)) * 40, ga * clamp(a))


def s_chat(b, bt, lt, du, ga):
    d0 = bt["data"]; head(b, bt, lt, ga)
    im, d = gold_card(900, 70, 24, CARD2, GOLD_DIM, 2)
    d.ellipse((20, 12, 62, 54), fill=GOLD); d.text((130, 35), str(d0.get("chat_title", "WhatsApp")), font=F(30, "Black"), fill=CREAM, anchor="lm")
    put(b, im, 90, 560, ga * eo(lt / 0.2)); y = 660
    for i, m in enumerate(d0.get("messages", [])[:4]):
        a = eb((lt - 0.1 - i * 0.28) / 0.24)
        if a <= 0: continue
        bot = m.get("from") == "bot"; f = F(32, "Bold"); lines = wrap(m.get("text", ""), f, 560); w = max(f.getlength(l) for l in lines) + 56; h = 36 * len(lines) + 40
        im, d = layer(int(w), h); d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=GOLD if bot else CARD2, outline=None if bot else GOLD_DIM, width=2)
        for j, l in enumerate(lines): d.text((28, 22 + j * 36 + 16), l, font=f, fill=INK if bot else CREAM, anchor="lm")
        put(b, im, (990 - w) if bot else 90, y + (1 - clamp(a)) * 24, ga * clamp(a)); y += h + 22


def s_dashboard(b, bt, lt, du, ga):
    d0 = bt["data"]; head(b, bt, lt, ga)
    im, d = gold_card(920, 700, 30, CARD, GOLD, 3)
    for k, c in enumerate(((226, 96, 84), (222, 178, 92), (120, 200, 120))): d.ellipse((28 + k * 34, 24, 48 + k * 34, 44), fill=c)
    d.text((460, 34), str(d0.get("dash_title", "DASHBOARD")).upper(), font=F(26, "Bold"), fill=MUTED, anchor="mm")
    for i, k in enumerate(d0.get("kpis", [])[:3]):
        a = eb((lt - 0.08 - i * 0.1) / 0.25)
        d.rounded_rectangle((30 + i * 295, 80, 300 + i * 295, 250), 22, fill=CARD2, outline=GOLD_DIM, width=2)
        d.text((165 + i * 295, 118), str(k.get("label", "")).upper(), font=fit(str(k.get("label", "")).upper(), "Bold", 240, 22, 16), fill=MUTED, anchor="mm")
        d.text((165 + i * 295, 192), str(k.get("value", "")), font=fit(str(k.get("value", "")), "Black", 240, 56, 30), fill=GOLD, anchor="mm")
    bars = [float(x) for x in d0.get("bars", [3, 5, 4, 7, 9, 12])][:8] or [1]; mx = max(bars)
    for i, v in enumerate(bars):
        g = eo((lt - 0.3 - i * 0.07) / 0.5); bw = 880 // len(bars); hgt = int(300 * v / mx * g)
        x0 = 30 + i * bw + 8; d.rounded_rectangle((x0, 640 - hgt, x0 + bw - 20, 640), 10, fill=GOLD if i == len(bars) - 1 else GOLD_DIM)
    put(b, im, 80, 560, ga * eb(lt / 0.3))


def s_timeline(b, bt, lt, du, ga):
    d0 = bt["data"]; head(b, bt, lt, ga); steps = d0.get("steps", [])[:4]
    prog = clamp((lt - 0.1) / (0.3 * max(len(steps), 1)))
    im, d = layer(60, 700); d.rounded_rectangle((26, 0, 34, int(640 * prog)), 4, fill=GOLD_DIM); put(b, im, 100, 600, ga)
    for i, s in enumerate(steps):
        t, sub = (s.get("t"), s.get("s")) if isinstance(s, dict) else (s, None)
        a = eb((lt - 0.12 - i * 0.28) / 0.25)
        if a <= 0: continue
        im, d = layer(820, 150); d.ellipse((0, 40, 52, 92), fill=GOLD); d.text((26, 66), str(i + 1), font=F(30, "Black"), fill=INK, anchor="mm")
        d.text((84, 56 if sub else 66), str(t), font=fit(str(t), "Black", 720, 40, 26), fill=CREAM, anchor="lm")
        if sub: d.text((84, 104), str(sub), font=fit(str(sub), "Medium", 720, 28, 20), fill=GOLD, anchor="lm")
        put(b, im, 100, 590 + i * 170 + (1 - clamp(a)) * 30, ga * clamp(a))


def s_compare(b, bt, lt, du, ga):
    d0 = bt["data"]; head(b, bt, lt, ga); rows = d0.get("rows", [])[:4]
    im, d = gold_card(940, 120 + 140 * len(rows), 30, CARD, GOLD, 3)
    d.text((560, 56), str(d0.get("left_title", "Old way")).upper(), font=F(30, "Black"), fill=RED, anchor="mm")
    d.text((810, 56), str(d0.get("right_title", "Web Wizard")).upper(), font=fit(str(d0.get("right_title", "Web Wizard")).upper(), "Black", 220, 30, 20), fill=GOLD, anchor="mm")
    for i, r in enumerate(rows):
        a = eb((lt - 0.1 - i * 0.12) / 0.25)
        if a <= 0: continue
        y = 130 + i * 140; d.line((30, y - 10, 910, y - 10), fill=GOLD_DIM, width=2)
        for j, ln in enumerate(wrap(r[0], F(30, "Bold"), 290)[:2]): d.text((34, y + 40 + j * 36 - 18 * (len(wrap(r[0], F(30, "Bold"), 290)[:2]) - 1)), ln, font=F(30, "Bold"), fill=CREAM, anchor="lm")
        d.text((560, y + 40), "×  " + str(r[1]), font=fit("×  " + str(r[1]), "Bold", 210, 26, 18), fill=RED, anchor="mm")
        d.text((810, y + 40), "✓  " + str(r[2]), font=fit("✓  " + str(r[2]), "Bold", 210, 26, 18), fill=GOLD, anchor="mm")
    put(b, im, 70, 570 + (1 - clamp(eb(lt / 0.3))) * 40, ga * clamp(eb(lt / 0.3)))


def s_phone(b, bt, lt, du, ga):
    d0 = bt["data"]; head(b, bt, lt, ga)
    im, d = layer(460, 740); d.rounded_rectangle((0, 0, 459, 739), 56, fill=(30, 28, 36), outline=GOLD, width=5); d.rounded_rectangle((16, 16, 443, 723), 44, fill=BG)
    d.rounded_rectangle((160, 24, 300, 44), 10, fill=(30, 28, 36)); d.text((230, 92), str(d0.get("screen_title", "")).upper(), font=fit(str(d0.get("screen_title", "")).upper(), "Black", 380, 30, 18), fill=GOLD, anchor="mm")
    for i, t in enumerate(d0.get("items", [])[:4]):
        a = eb((lt - 0.2 - i * 0.18) / 0.25)
        if a <= 0: continue
        d.rounded_rectangle((34, 140 + i * 132, 426, 250 + i * 132), 20, fill=CARD2, outline=GOLD_DIM, width=2)
        d.ellipse((50, 168 + i * 132, 94, 212 + i * 132), fill=GOLD); d.text((72, 190 + i * 132), "✓", font=F(26, "Black"), fill=INK, anchor="mm")
        for j, ln in enumerate(wrap(t, F(26, "Bold"), 290)[:2]): d.text((112, 188 + i * 132 + j * 32 - 16 * (len(wrap(t, F(26, "Bold"), 290)[:2]) - 1)), ln, font=F(26, "Bold"), fill=CREAM, anchor="lm")
    put(b, im, 310, 560 + (1 - clamp(eb(lt / 0.3))) * 50, ga * clamp(eb(lt / 0.3)))


def s_zoom(b, bt, lt, du, ga):
    d0 = bt["data"]; text = str(d0.get("text", "")); hi = {w.lower().strip(".,!?") for w in d0.get("highlight", [])}
    f = fit(max(text.split(" "), key=len), "Black", 900, 120, 60); lines = wrap(text, f, 900)[:5]
    sc = 0.86 + 0.14 * eo(lt / 0.5) + 0.03 * (lt / max(du, 0.1))
    im, d = layer(960, 130 * len(lines) + 20); y = 70
    for ln in lines:
        words = ln.split(" "); tot = f.getlength(ln); x = (960 - tot) / 2
        for w in words:
            d.text((x, y), w, font=f, fill=GOLD if w.lower().strip(".,!?") in hi else CREAM, anchor="lm"); x += f.getlength(w + " ")
        y += 130
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    put(b, im, (W - im.width) // 2, 640 + (560 - im.height) // 2, ga * eo(lt / 0.2))


def s_cta(b, bt, lt, du, ga):
    d0 = bt.get("data", {}); kw = d0.get("keyword", bt.get("keyword", "SCALE")); head(b, {"data": {"tag": d0.get("tag", "Ready to start?"), "h1": d0.get("h1", "SEND"), "h2": f"“{kw}” ↓"}}, lt, ga)
    im, d = gold_card(900, 460, 34, CARD, GOLD, 3)
    d.text((450, 84), str(d0.get("where", "ON WHATSAPP OR DM")).upper(), font=F(30, "Bold"), fill=MUTED, anchor="mm")
    line = str(d0.get("line", BRAND.get("tagline", "")))
    d.text((450, 152), line, font=fit(line, "Black", 840, 40, 24), fill=CREAM, anchor="mm")
    d.rounded_rectangle((110, 220, 790, 336), 58, fill=GOLD); d.text((450, 278), f'SEND  "{kw}"   →', font=F(48, "Black"), fill=INK, anchor="mm")
    sv = " • ".join(BRAND.get("services", [])[:4]); d.text((450, 400), sv, font=fit(sv, "Bold", 840, 26, 16), fill=GOLD, anchor="mm")
    a = eb(lt / 0.28); put(b, im, 90, 580 + (1 - clamp(a)) * 40 + math.sin(lt * 8) * 5, ga * clamp(a))


SCENES = {"hook_question": s_hook_question, "stat_counter": s_stat, "checklist": s_checklist, "before_after": s_before_after, "chat": s_chat,
          "dashboard": s_dashboard, "timeline": s_timeline, "compare": s_compare, "phone": s_phone, "zoom_text": s_zoom, "cta": s_cta}


def end_frame(lt):
    b = Image.new("RGB", (W, H), BG); R.put(b, LOGO, 0, 180, eo(lt / 0.45))
    r = eo((lt - 0.3) / 0.35)
    if r > 0:
        im, d = layer(900, 200); d.text((450, 36), str(BRAND.get("end_tagline", "WEB WIZARD")).upper(), font=fit(str(BRAND.get("end_tagline", "WEB WIZARD")).upper(), "Bold", 880, 32, 20), fill=GOLD, anchor="mm")
        d.rounded_rectangle((120, 86, 780, 180), 47, fill=GOLD); d.text((450, 133), str(BRAND.get("end_cta", 'DM / WHATSAPP  ↓')), font=F(42, "Black"), fill=INK, anchor="mm"); put(b, im, 90, 1070, r)
    for i, (lab, val) in enumerate(BRAND.get("rows", [])[:3]):
        a = eo((lt - 0.55 - i * 0.15) / 0.22)
        if a <= 0: continue
        im, d = layer(900, 68); d.text((10, 34), lab, font=F(26, "Bold"), fill=GOLD, anchor="lm"); d.text((190, 34), val, font=F(44, "Bold"), fill=CREAM, anchor="lm"); put(b, im, 110, 1320 + i * 80, a)
    return b


# ---------- captions: word-by-word, timed from the beat's `cap` line ----------
def caption_words(bt):
    from reelmachine.timing import word_times
    text = bt.get("cap") or " ".join(t for ln in bt.get("lines", []) for t, _ in ln)
    return word_times(text, 0.0, bt["dur"])


def draw_caps(b, bt, lt, go):
    ws = bt["_cw"]
    if not ws: return
    cur = max([i for i, w in enumerate(ws) if w[1] <= lt] or [0])
    chunks, c, n = [], [], 0
    for i, w in enumerate(ws):
        if c and (len(c) >= 4 or n + len(w[0]) > 26): chunks.append(c); c, n = [], 0
        c.append(i); n += len(ws[i][0]) + 1
    chunks.append(c); ch = next(c for c in chunks if cur in c)
    f = F(48, "Black"); parts = [(ws[i][0], f.getlength(ws[i][0] + " "), i) for i in ch]; tw = int(sum(p[1] for p in parts))
    im, d = layer(tw + 64, 84); d.rounded_rectangle((0, 0, tw + 63, 83), 26, fill=(14, 14, 18, 230), outline=(*GOLD_DIM, 170), width=2)
    x = 32
    for w, wl, i in parts:
        d.text((x, 42), w, font=f, fill=GOLD if i == cur else (CREAM if i < cur else MUTED), anchor="lm"); x += wl
    put(b, im, (W - tw - 64) // 2, CAP_Y, go * eo(lt / 0.12))


# ---------- engine ----------
def load(script):
    global BEATS, TOTAL, BRAND
    BEATS = []; BRAND = script.get("_brand", {})
    for bt in script["beats"]:
        bt.setdefault("data", {}); bt["_cw"] = caption_words(bt) if bt.get("vis") != "end" else []; BEATS.append(bt)
    TOTAL = BEATS[-1]["start"] + BEATS[-1]["dur"]


def frame(i):
    t = i / FPS
    bt = next(x for x in BEATS if x["start"] <= t < x["start"] + x["dur"]) if t < TOTAL else BEATS[-1]
    lt, du = t - bt["start"], bt["dur"]
    if bt["vis"] == "end": return end_frame(lt).tobytes()
    ox, oy = int(80 + 50 * math.sin(t * 0.45)), int(120 + 60 * math.cos(t * 0.35))
    b = BGI.crop((ox, oy, ox + W, oy + H)).convert("RGB"); go = 1 - clamp((lt - (du - 0.10)) / 0.10); ga = eo(lt / 0.16) * go
    SCENES.get(bt["vis"], s_zoom)(b, bt, lt, du, ga); draw_caps(b, bt, lt, go); sweep(b, lt)
    d = ImageDraw.Draw(b, "RGBA"); seg_w = (W - 150) // 4; prog = t / TOTAL
    for k in range(4):
        sx = 60 + k * (seg_w + 10); d.rounded_rectangle((sx, 94, sx + seg_w, 102), 4, fill=(255, 255, 255, 35)); fl = clamp((prog - k * 0.25) / 0.25)
        if fl > 0: d.rounded_rectangle((sx, 94, sx + int(seg_w * fl), 102), 4, fill=GOLD)
    b.paste(WM, (W - 60 - WM.width, 122), WM); d.ellipse((60, 134, 74, 148), fill=GOLD); d.text((88, 141), BRAND.get("handle", "@web_wizard.in"), font=F(26, "Bold"), fill=CREAM, anchor="lm")
    return b.tobytes()


def render_video(script, audio, out):
    load(script)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(audio),
                           "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    with Pool(initializer=load, initargs=(script,)) as p:
        for fb in p.imap(frame, range(int(TOTAL * FPS)), chunksize=6): ff.stdin.write(fb)
    ff.stdin.close()
    if ff.wait() != 0: raise RuntimeError("ffmpeg failed while encoding")
