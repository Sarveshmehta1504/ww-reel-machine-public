"""Pure-code 2D flat-vector cartoon scene & character renderer (ig_Df6i_ZyT_eT style).

Draws 1080x1920 layered cartoon frames with:
- Shop/office studio set (tiled wall, night window, spinning fan, whiteboard, calendar, counter)
- Expressive Aarav & Priya characters (thick outlines, eyebrows, blinking, 5-shape lip-sync, sweat/tears)
- Reference camera compositions: two_shot, right_focus, left_focus, whiteboard_zoom, laptop_zoom, prop_plate_chat, poll_end
- Speaker badge pill above bottom-third kinetic captions
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
OUTLINE = (20, 24, 34, 255)


def _font(size: int, weight: str = "Black") -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        f"/path/to/user/Library/Fonts/Inter-{weight}.otf",
        "/path/to/user/Library/Fonts/Inter-Bold.otf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for c in candidates:
        if Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _ease_out(t: float) -> float:
    x = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - x) ** 3


def draw_character(
    canvas: Image.Image,
    name: str,
    cx: int,
    cy: int,
    scale: float,
    emotion: str,
    mouth: str,
    blink: bool,
    lt: float,
    t: float,
    prop: str = "",
    squash_y: float = 1.0,
) -> None:
    """Draw expressive 2D flat-vector Aarav or Priya with thick outlines."""
    is_priya = name.upper() == "PRIYA"
    pw, ph = int(460 * scale), int(680 * scale * squash_y)
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")

    mx = pw // 2
    head_y = int(ph * 0.34)
    r = int(min(pw, ph) * 0.23)
    bob = int(round(4.0 * math.sin(t * 3.5))) if emotion in ("excited", "happy") else 0
    head_y += bob

    skin = (232, 174, 134, 255)
    shirt = (16, 152, 118, 255) if is_priya else (220, 48, 48, 255)
    hair = (22, 26, 36, 255)

    # Torso / Hoodie / Sweater
    tx0, ty0 = int(mx - r * 1.15), int(head_y + r * 0.82)
    tx1, ty1 = int(mx + r * 1.15), int(ph * 0.98)
    d.rounded_rectangle((tx0, ty0, tx1, ty1), radius=int(46 * scale), fill=shirt, outline=OUTLINE, width=max(4, int(6 * scale)))

    # Shirt detail (apron/badge for Aarav, collar for Priya)
    if not is_priya:
        ax0, ax1 = int(mx - r * 0.72), int(mx + r * 0.72)
        d.rounded_rectangle((ax0, ty0 + int(30 * scale), ax1, ty1), radius=int(20 * scale), fill=(248, 250, 252, 255), outline=OUTLINE, width=max(3, int(5 * scale)))
        d.text((mx - int(32 * scale), ty0 + int(56 * scale)), "WW", font=_font(max(18, int(34 * scale))), fill=(220, 48, 48, 255))
    else:
        d.arc((mx - int(42 * scale), ty0 - int(10 * scale), mx + int(42 * scale), ty0 + int(36 * scale)), start=0, end=180, fill=OUTLINE, width=max(3, int(5 * scale)))

    # Arms & Props
    if not is_priya and prop == "phone_200":
        # Raised arm holding green phone showing 200 DM
        arm_x, arm_y = tx1 - int(18 * scale), ty0 + int(45 * scale)
        hx, hy = int(mx + r * 1.45), int(head_y - r * 0.1)
        d.line((arm_x, arm_y, hx, hy), fill=shirt, width=max(14, int(28 * scale)))
        d.ellipse((hx - int(20 * scale), hy - int(20 * scale), hx + int(20 * scale), hy + int(20 * scale)), fill=skin, outline=OUTLINE, width=max(3, int(5 * scale)))
        # Phone
        pw_p, ph_p = int(96 * scale), int(162 * scale)
        px0, py0 = hx - pw_p // 2, hy - ph_p + int(16 * scale)
        d.rounded_rectangle((px0, py0, px0 + pw_p, py0 + ph_p), radius=int(16 * scale), fill=(22, 163, 74, 255), outline=OUTLINE, width=max(3, int(5 * scale)))
        d.text((px0 + int(14 * scale), py0 + int(34 * scale)), "200", font=_font(max(14, int(30 * scale))), fill=(255, 255, 255, 255))
        d.text((px0 + int(18 * scale), py0 + int(72 * scale)), "DMs", font=_font(max(12, int(22 * scale))), fill=(240, 253, 244, 255))
    elif emotion in ("excited", "happy"):
        # Fist pump
        for sx in (-1, 1):
            ax0 = mx + sx * int(r * 1.0)
            ay0 = ty0 + int(40 * scale)
            hx = mx + sx * int(r * 1.35)
            hy = ty0 - int(24 * scale) + int(round(10 * math.sin(t * 7.0)))
            d.line((ax0, ay0, hx, hy), fill=shirt, width=max(14, int(26 * scale)))
            d.ellipse((hx - int(20 * scale), hy - int(20 * scale), hx + int(20 * scale), hy + int(20 * scale)), fill=skin, outline=OUTLINE, width=max(3, int(5 * scale)))

    # Priya's back hair bun + yellow pencil
    if is_priya:
        bun_r = int(r * 0.48)
        bx, by = mx, head_y - r - int(bun_r * 0.35)
        # Yellow pencil through bun
        d.line((bx - int(85 * scale), by - int(35 * scale), bx + int(85 * scale), by + int(25 * scale)), fill=(250, 204, 21, 255), width=max(6, int(12 * scale)))
        d.ellipse((bx - bun_r, by - bun_r, bx + bun_r, by + bun_r), fill=hair, outline=OUTLINE, width=max(3, int(5 * scale)))

    # Ears
    er = int(r * 0.22)
    for sx in (-1, 1):
        ex = mx + sx * r
        d.ellipse((ex - er, head_y - er, ex + er, head_y + er), fill=skin, outline=OUTLINE, width=max(3, int(5 * scale)))

    # Head
    d.ellipse((mx - r, head_y - r, mx + r, head_y + r), fill=skin, outline=OUTLINE, width=max(4, int(6 * scale)))

    # Hair
    if is_priya:
        d.chord((mx - r - int(6 * scale), head_y - r - int(8 * scale), mx + r + int(6 * scale), head_y + int(r * 0.35)), start=185, end=355, fill=hair, outline=OUTLINE, width=max(3, int(5 * scale)))
    else:
        # Spiky hair + blue headband (like Rohan in reference)
        d.chord((mx - r - int(4 * scale), head_y - r - int(6 * scale), mx + r + int(4 * scale), head_y + int(r * 0.15)), start=190, end=350, fill=hair)
        for sp_x in (-0.65, -0.32, 0.0, 0.32, 0.65):
            sx_p = mx + int(r * sp_x)
            pts = [(sx_p - int(22 * scale), head_y - int(r * 0.72)), (sx_p, head_y - int(r * 1.32)), (sx_p + int(22 * scale), head_y - int(r * 0.72))]
            d.polygon(pts, fill=hair, outline=OUTLINE)
        # Blue headband
        hb_y0, hb_y1 = head_y - int(r * 0.72), head_y - int(r * 0.44)
        d.rounded_rectangle((mx - r + int(4 * scale), hb_y0, mx + r - int(4 * scale), hb_y1), radius=int(8 * scale), fill=(37, 99, 235, 255), outline=OUTLINE, width=max(2, int(4 * scale)))

    # Blush cheeks
    bl_w, bl_h = int(r * 0.26), int(r * 0.14)
    for sx in (-1, 1):
        bx = mx + sx * int(r * 0.56)
        by = head_y + int(r * 0.24)
        d.ellipse((bx - bl_w, by - bl_h, bx + bl_w, by + bl_h), fill=(239, 122, 110, 145))

    # Eyes & Eyebrows
    ex_off, ey = int(r * 0.38), head_y - int(r * 0.04)
    ew = int(r * 0.22)
    eh = int(r * 0.26) if emotion == "shock" else int(r * 0.21)
    for sx in (-1, 1):
        ex = mx + sx * ex_off
        # Eyebrow
        brow_y = ey - eh - int(16 * scale)
        if emotion == "angry":
            d.line((ex - ew, brow_y - (8 * sx), ex + ew, brow_y + (8 * sx)), fill=OUTLINE, width=max(4, int(6 * scale)))
        elif emotion == "shock":
            d.arc((ex - ew, brow_y - int(16 * scale), ex + ew, brow_y + int(6 * scale)), start=190, end=350, fill=OUTLINE, width=max(4, int(6 * scale)))
        elif emotion == "sad":
            d.line((ex - ew, brow_y + (6 * sx), ex + ew, brow_y - (6 * sx)), fill=OUTLINE, width=max(4, int(6 * scale)))
        else:
            d.line((ex - ew, brow_y, ex + ew, brow_y), fill=OUTLINE, width=max(4, int(6 * scale)))

        if blink:
            d.line((ex - ew, ey, ex + ew, ey), fill=OUTLINE, width=max(4, int(6 * scale)))
        elif emotion == "happy" and mouth == "smile":
            d.arc((ex - ew, ey - int(10 * scale), ex + ew, ey + int(14 * scale)), start=190, end=350, fill=OUTLINE, width=max(4, int(6 * scale)))
        else:
            d.ellipse((ex - ew, ey - eh, ex + ew, ey + eh), fill=(255, 255, 255, 255), outline=OUTLINE, width=max(3, int(4 * scale)))
            pr = int(ew * (0.45 if emotion == "shock" else 0.56))
            d.ellipse((ex - pr, ey - pr, ex + pr, ey + pr), fill=OUTLINE)
            cr = max(2, int(pr * 0.35))
            d.ellipse((ex - pr + 2, ey - pr + 2, ex - pr + 2 + cr * 2, ey - pr + 2 + cr * 2), fill=(255, 255, 255, 255))

        # Priya's round glasses
        if is_priya:
            gr = int(r * 0.31)
            d.ellipse((ex - gr, ey - gr, ex + gr, ey + gr), outline=OUTLINE, width=max(3, int(5 * scale)))
    if is_priya:
        d.line((mx - int(r * 0.08), ey, mx + int(r * 0.08), ey), fill=OUTLINE, width=max(3, int(5 * scale)))

    # Nose
    d.arc((mx - int(6 * scale), head_y + int(r * 0.08), mx + int(10 * scale), head_y + int(r * 0.28)), start=280, end=90, fill=OUTLINE, width=max(3, int(4 * scale)))

    # Mouth (5 shapes)
    my = head_y + int(r * 0.48)
    if mouth == "closed":
        d.line((mx - int(22 * scale), my, mx + int(22 * scale), my), fill=OUTLINE, width=max(4, int(5 * scale)))
    elif mouth == "smile":
        d.arc((mx - int(28 * scale), my - int(14 * scale), mx + int(28 * scale), my + int(18 * scale)), start=10, end=170, fill=OUTLINE, width=max(4, int(5 * scale)))
    elif mouth == "O":
        mr = int(18 * scale)
        d.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(153, 27, 27, 255), outline=OUTLINE, width=max(3, int(4 * scale)))
    elif mouth == "wide":
        mw, mh = int(32 * scale), int(18 * scale)
        d.rounded_rectangle((mx - mw, my - mh, mx + mw, my + mh), radius=int(10 * scale), fill=(153, 27, 27, 255), outline=OUTLINE, width=max(3, int(4 * scale)))
        d.chord((mx - mw + 6, my, mx + mw - 6, my + mh), start=0, end=180, fill=(244, 114, 182, 255))
    else:  # open
        mw, mh = int(24 * scale), int(15 * scale)
        d.ellipse((mx - mw, my - mh, mx + mw, my + mh), fill=(153, 27, 27, 255), outline=OUTLINE, width=max(3, int(4 * scale)))

    # Sweat drop on shock/sad
    if emotion in ("shock", "sad"):
        sdx, sdy = mx + int(r * 0.82), head_y - int(r * 0.2) + int((t * 40) % 18)
        d.polygon([(sdx, sdy - int(14 * scale)), (sdx - int(10 * scale), sdy + int(8 * scale)), (sdx + int(10 * scale), sdy + int(8 * scale))], fill=(96, 165, 250, 230), outline=OUTLINE)

    canvas.alpha_composite(im, (cx - pw // 2, cy - ph // 2))


def draw_shop_background(canvas: Image.Image, t: float, dx: int = 0) -> None:
    """Draw tiled office/shop wall, night window, spinning fan, whiteboard, calendar."""
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle((0, 0, W, H), fill=(100, 116, 139, 255))
    # Subtle tile grid
    for gx in range(-60 + (dx % 120), W + 60, 120):
        d.line((gx, 0, gx, 1240), fill=(84, 98, 120, 130), width=3)
    for gy in range(0, 1240, 120):
        d.line((0, gy, W, gy), fill=(84, 98, 120, 130), width=3)

    # Night window on left
    wx, wy = 36 - dx // 2, 160
    d.rounded_rectangle((wx, wy, wx + 220, wy + 310), radius=12, fill=(15, 23, 42, 255), outline=OUTLINE, width=6)
    for sx, sy in ((wx + 45, wy + 48), (wx + 160, wy + 72), (wx + 110, wy + 34)):
        d.ellipse((sx - 3, sy - 3, sx + 3, sy + 3), fill=(250, 204, 21, 220))
    d.rectangle((wx + 18, wy + 180, wx + 76, wy + 304), fill=(30, 41, 59, 255))
    d.rectangle((wx + 92, wy + 140, wx + 150, wy + 304), fill=(30, 41, 59, 255))
    d.rectangle((wx + 162, wy + 195, wx + 206, wy + 304), fill=(30, 41, 59, 255))
    d.line((wx + 110, wy, wx + 110, wy + 310), fill=OUTLINE, width=5)
    d.line((wx, wy + 155, wx + 220, wy + 155), fill=OUTLINE, width=5)

    # Whiteboard center
    wbx, wby = 290 - dx // 2, 170
    d.rounded_rectangle((wbx, wby, wbx + 500, wby + 320), radius=14, fill=(248, 250, 252, 255), outline=(71, 85, 105, 255), width=8)
    d.text((wbx + 32, wby + 24), "WW MISSION", font=_font(34, "Black"), fill=(30, 41, 59, 255))
    d.text((wbx + 32, wby + 84), "TARGET: 15 DM/din", font=_font(36, "Bold"), fill=(220, 38, 38, 255))
    for ti in range(3):
        tx = wbx + 42 + ti * 80
        for b_i in range(4):
            d.line((tx + b_i * 12, wby + 160, tx + b_i * 12, wby + 210), fill=(22, 163, 74, 255), width=5)
        d.line((tx - 6, wby + 202, tx + 44, wby + 168), fill=(22, 163, 74, 255), width=5)

    # Calendar on right
    cx0, cy0 = 840 - dx // 2, 180
    d.rounded_rectangle((cx0, cy0, cx0 + 180, cy0 + 220), radius=12, fill=(248, 250, 252, 255), outline=OUTLINE, width=5)
    d.rounded_rectangle((cx0, cy0, cx0 + 180, cy0 + 58), radius=10, fill=(220, 38, 38, 255), outline=OUTLINE, width=5)
    d.text((cx0 + 46, cy0 + 10), "DEC", font=_font(32, "Black"), fill=(255, 255, 255, 255))
    d.text((cx0 + 54, cy0 + 94), "16", font=_font(64, "Black"), fill=(30, 41, 59, 255))

    # Spinning ceiling fan
    fx, fy = W // 2 - dx // 2, 72
    ang = t * 5.5
    for k in range(3):
        a = ang + k * (2 * math.pi / 3)
        bx = fx + int(120 * math.cos(a))
        by = fy + int(22 * math.sin(a))
        d.line((fx, fy, bx, by), fill=(51, 65, 85, 255), width=14)
    d.ellipse((fx - 20, fy - 14, fx + 20, fy + 14), fill=(30, 41, 59, 255), outline=OUTLINE, width=4)


def draw_counter_foreground(canvas: Image.Image, dx: int = 0) -> None:
    """Draw foreground shop counter, laptop back, and coffee mug."""
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle((0, 1220, W, H), fill=(203, 213, 225, 255))
    d.line((0, 1220, W, 1220), fill=OUTLINE, width=7)
    # Laptop on left side of counter
    lx = 160 - dx
    d.rounded_rectangle((lx, 1080, lx + 230, 1220), radius=12, fill=(30, 41, 59, 255), outline=OUTLINE, width=6)
    d.ellipse((lx + 100, 1135, lx + 130, 1165), fill=(250, 204, 21, 255))
    # Coffee mug
    mx = 440 - dx
    d.rounded_rectangle((mx, 1155, mx + 56, 1220), radius=8, fill=(248, 250, 252, 255), outline=OUTLINE, width=5)


def draw_speaker_and_captions(
    canvas: Image.Image,
    speaker: str,
    t: float,
    word_items: list[tuple[str, float, float]],
    cap_y: int = 1390,
) -> None:
    """Draw reference-style speaker badge pill above crisp bottom-third captions."""
    d = ImageDraw.Draw(canvas, "RGBA")
    spk = (speaker or "AARAV").upper()
    pill_col = (74, 222, 128, 255) if spk == "PRIYA" else (250, 204, 21, 255)
    f_spk = _font(28, "Black")
    sw = int(d.textlength(spk, font=f_spk)) + 44
    sx0 = (W - sw) // 2
    sy0 = cap_y - 68
    d.rounded_rectangle((sx0, sy0, sx0 + sw, sy0 + 46), radius=14, fill=pill_col, outline=OUTLINE, width=3)
    d.text((sx0 + 22, sy0 + 8), spk, font=f_spk, fill=OUTLINE)

    active_idx = -1
    for idx, (_, t0, t1) in enumerate(word_items):
        if t0 <= t <= t1:
            active_idx = idx
            break
    if active_idx < 0:
        return
    win_start = (active_idx // 4) * 4
    chunk = word_items[win_start:win_start + 4]
    f_cap = _font(54, "Black")
    widths = [d.textlength(w + " ", font=f_cap) for w, _, _ in chunk]
    total_w = sum(widths)
    pad_x, pad_y = 28, 16
    x0 = max(60, int((W - total_w) / 2 - pad_x))
    x1 = min(W - 60, int((W + total_w) / 2 + pad_x))
    d.rounded_rectangle((x0, cap_y - pad_y, x1, cap_y + 68 + pad_y), radius=20, fill=(14, 14, 18, 225))
    cx = (W - total_w) / 2
    for idx, (w, _, _) in enumerate(chunk):
        col = (250, 204, 21, 255) if (win_start + idx) == active_idx else (248, 248, 246, 255)
        d.text((cx, cap_y), w, font=f_cap, fill=col)
        cx += widths[idx]


def render_cartoon_frame(
    bt: dict[str, Any],
    comp: str,
    move: str,
    lt: float,
    prog: float,
    t: float,
    mouth: str,
    blink: bool,
    word_items: list[tuple[str, float, float]],
    logo: Image.Image | None = None,
) -> Image.Image:
    """Render one 1080x1920 2D cartoon frame matching ig_Df6i_ZyT_eT grammar."""
    canvas = Image.new("RGBA", (W, H), (100, 116, 139, 255))
    dx = int((_ease_out(prog) - 0.5) * (60 if move == "whip_pan" else 28)) + int(round(4.0 * math.sin(t * 2.0)))
    spk = str(bt.get("speaker") or "AARAV").upper()
    emotion = str(bt.get("emotion") or "neutral")
    prop = str(bt.get("prop") or "")
    squash = 1.0 + 0.04 * math.exp(-7.0 * lt) * math.cos(14.0 * lt)
    data = bt.get("data") or {}

    if comp == "whiteboard_zoom":
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rectangle((0, 0, W, H), fill=(148, 163, 184, 255))
        # Huge whiteboard filling upper 65%
        d.rounded_rectangle((56, 150, W - 56, 980), radius=24, fill=(248, 250, 252, 255), outline=(51, 65, 85, 255), width=12)
        d.text((110, 210), "WW MISSION", font=_font(64, "Black"), fill=(30, 41, 59, 255))
        d.text((110, 330), "TARGET:", font=_font(56, "Bold"), fill=(51, 65, 85, 255))
        d.text((380, 315), "15 / din", font=_font(76, "Black"), fill=(220, 38, 38, 255))
        if lt > 0.25:
            d.ellipse((355, 290, 720, 435), outline=(220, 38, 38, 255), width=10)
        for ti in range(3):
            tx = 130 + ti * 180
            for b_i in range(4):
                d.line((tx + b_i * 26, 520, tx + b_i * 26, 630), fill=(22, 163, 74, 255), width=10)
            d.line((tx - 12, 615, tx + 92, 535), fill=(22, 163, 74, 255), width=10)
        # Characters peeking at bottom of frame like reference
        draw_character(canvas, "PRIYA", 300, 1260, 0.9, emotion if spk == "PRIYA" else "shock", mouth if spk == "PRIYA" else "closed", blink, lt, t)
        draw_character(canvas, "AARAV", 770, 1260, 0.9, emotion if spk == "AARAV" else "shock", mouth if spk == "AARAV" else "closed", (t % 4.1) < 0.14, lt, t)
    elif comp == "laptop_zoom":
        draw_shop_background(canvas, t, dx)
        draw_character(canvas, "PRIYA", 540, 620, 1.05, emotion, mouth, blink, lt, t, squash_y=squash)
        d = ImageDraw.Draw(canvas, "RGBA")
        # Huge laptop screen foreground
        d.rounded_rectangle((70, 720, W - 70, 1260), radius=28, fill=(15, 23, 42, 255), outline=OUTLINE, width=10)
        d.text((120, 780), str(bt.get("h1") or "DATA"), font=_font(68, "Black"), fill=(250, 204, 21, 255))
        sub_line = str(data.get("text") or data.get("value") or data.get("dash_title") or bt.get("h2") or "")
        d.text((120, 910), sub_line[:24], font=_font(54, "Black"), fill=(74, 222, 128, 255))
        d.text((120, 1020), str(bt.get("h2") or "")[:32], font=_font(38, "Bold"), fill=(203, 213, 225, 255))
    elif comp == "prop_plate_chat":
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rectangle((0, 0, W, H), fill=(203, 213, 225, 255))
        draw_character(canvas, "PRIYA", 540, 480, 1.0, emotion, mouth, blink, lt, t)
        # Big phone/chat card on counter
        d.rounded_rectangle((90, 660, W - 90, 1220), radius=32, fill=(15, 23, 42, 255), outline=OUTLINE, width=10)
        d.text((140, 710), str(data.get("chat_title") or "Customer DM"), font=_font(42, "Black"), fill=(250, 204, 21, 255))
        for idx, m in enumerate((data.get("messages") or [])[:2]):
            y0 = 810 + idx * 170
            bg = (220, 38, 38, 255) if idx == 1 else (51, 65, 85, 255)
            d.rounded_rectangle((130, y0, W - 130, y0 + 130), radius=22, fill=bg, outline=OUTLINE, width=4)
            d.text((165, y0 + 38), str(m.get("text", ""))[:34], font=_font(38, "Bold"), fill=(255, 255, 255, 255))
    elif comp == "poll_end":
        draw_shop_background(canvas, t, dx)
        draw_character(canvas, "PRIYA", 300, 980, 0.88, "neutral", "closed", blink, lt, t)
        draw_character(canvas, "AARAV", 770, 960, 0.90, "happy", mouth, (t % 4.0) < 0.14, lt, t)
        draw_counter_foreground(canvas, dx)
        dim = Image.new("RGBA", (W, H), (10, 14, 22, 165))
        canvas.alpha_composite(dim, (0, 0))
        d = ImageDraw.Draw(canvas, "RGBA")
        left_c = str(data.get("left_choice") or "OPTION A")[:18]
        right_c = str(data.get("right_choice") or "OPTION B")[:18]
        d.rounded_rectangle((60, 460, 515, 590), radius=22, fill=(34, 197, 94, 255), outline=OUTLINE, width=6)
        d.text((92, 504), left_c, font=_font(36, "Black"), fill=(255, 255, 255, 255))
        d.rounded_rectangle((565, 460, W - 60, 590), radius=22, fill=(245, 158, 11, 255), outline=OUTLINE, width=6)
        d.text((602, 504), right_c, font=_font(36, "Black"), fill=(255, 255, 255, 255))
        # Downward arrow + prompt
        ay = 640 + int(round(12 * math.sin(t * 5.0)))
        d.line((W // 2, ay, W // 2, ay + 90), fill=(250, 204, 21, 255), width=12)
        d.polygon([(W // 2 - 26, ay + 74), (W // 2 + 26, ay + 74), (W // 2, ay + 114)], fill=(250, 204, 21, 255))
        d.text((160, 810), str(data.get("line") or "Comment 'AUTO'!")[:34], font=_font(42, "Black"), fill=(248, 250, 252, 255))
    elif comp == "right_focus":
        draw_shop_background(canvas, t, dx)
        sc = 1.28 + 0.05 * _ease_out(prog)
        draw_character(canvas, "AARAV", 540, 960, sc, emotion, mouth, blink, lt, t, prop=prop, squash_y=squash)
        draw_counter_foreground(canvas, dx)
    elif comp == "left_focus":
        draw_shop_background(canvas, t, dx)
        sc = 1.28 + 0.05 * _ease_out(prog)
        draw_character(canvas, "PRIYA", 540, 960, sc, emotion, mouth, blink, lt, t, squash_y=squash)
        draw_counter_foreground(canvas, dx)
    else:  # two_shot
        draw_shop_background(canvas, t, dx)
        draw_character(canvas, "PRIYA", 300, 980, 0.92, emotion if spk == "PRIYA" else "neutral", mouth if spk == "PRIYA" else "closed", blink, lt, t, squash_y=squash if spk == "PRIYA" else 1.0)
        draw_character(canvas, "AARAV", 770, 960, 0.95, emotion if spk == "AARAV" else "neutral", mouth if spk == "AARAV" else "closed", (t % 4.1) < 0.14, lt, t, prop=prop, squash_y=squash if spk == "AARAV" else 1.0)
        draw_counter_foreground(canvas, dx)

    if logo is not None:
        canvas.alpha_composite(logo, (48, 56))
    draw_speaker_and_captions(canvas, spk, t, word_items)
    return canvas

