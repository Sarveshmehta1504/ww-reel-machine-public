#!/usr/bin/env python3
"""Generate crisp 2D bold-ink sticker-cutout cartoon characters for the 2.5D Blender electronics reel.

Supersampled 2x via Pillow for ultra-clean vector-like outlines, soft cel shading,
expressive faces, Indian outfits, stick limbs, and a bright white sticker cutout halo.
"""
import math
import pathlib
import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "assets" / "chars"
OUT.mkdir(parents=True, exist_ok=True)

# Base logical canvas (drawn at 2x = 1024x1536, saved at 768x1152 for razor-sharp Blender billboards)
W, H = 512, 768
S = 2
CW, CH = W * S, H * S
INK = (18, 18, 22, 255)
WHITE = (255, 255, 255, 255)


def add_sticker_halo(img: Image.Image, radius: int = 16) -> Image.Image:
    """Add a clean solid white sticker outline using fast OpenCV circular dilation."""
    arr = np.asarray(img)
    alpha = arr[:, :, 3]
    k = radius * 2 + 1
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    halo_a = cv2.dilate(alpha, kernel)
    halo_a = np.where(halo_a > 60, 255, 0).astype(np.uint8)
    halo = np.zeros_like(arr)
    halo[:, :, 0] = 250
    halo[:, :, 1] = 248
    halo[:, :, 2] = 242
    halo[:, :, 3] = halo_a
    halo_im = Image.fromarray(halo, "RGBA")
    return Image.alpha_composite(halo_im, img)


def p(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def draw_shadow_ellipse(d, x0, y0, x1, y1, fill):
    d.ellipse(box(x0, y0, x1, y1), fill=fill)


def thick_line(d, pts, fill=INK, width=7, cap=True):
    spts = [p(x, y) for x, y in pts]
    w = width * S
    d.line(spts, fill=fill, width=w, joint="curve")
    if cap:
        r = w / 2
        for x, y in (spts[0], spts[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def draw_rounded_rect(d, xy, r, fill, outline=INK, width=7):
    d.rounded_rectangle(box(*xy), radius=r * S, fill=fill, outline=outline, width=width * S)


def draw_phone_prop(d, cx, cy, angle=0, glow=True):
    """Cute chunky cartoon smartphone held in hand."""
    w, h = 44, 78
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    # Subtle opaque soft cyan glow ring behind phone
    if glow:
        d.ellipse(box(cx - 38, cy - 48, cx + 38, cy + 48), fill=(156, 238, 255, 255))
    draw_rounded_rect(d, (x0, y0, x1, y1), 10, (34, 42, 58, 255), INK, 5)
    draw_rounded_rect(d, (x0 + 5, y0 + 8, x1 - 5, y1 - 12), 5, (86, 204, 242, 255), INK, 2)
    # Screen shine
    d.polygon([p(x0 + 7, y0 + 12), p(x0 + 22, y0 + 12), p(x0 + 10, y0 + 48)], fill=(210, 248, 255, 190))
    # Home pill
    d.rounded_rectangle(box(cx - 8, y1 - 8, cx + 8, y1 - 5), radius=2 * S, fill=(220, 230, 240, 255))


def draw_tray_prop(d, cx, cy):
    """Velvet display tray with glowing smartphone."""
    draw_rounded_rect(d, (cx - 64, cy - 16, cx + 64, cy + 20), 8, (152, 92, 42, 255), INK, 5)
    draw_rounded_rect(d, (cx - 56, cy - 10, cx + 56, cy + 12), 5, (148, 26, 48, 255), INK, 3)
    draw_phone_prop(d, cx, cy - 28, glow=True)
    # Tiny gold tag "60s"
    draw_rounded_rect(d, (cx - 32, cy + 2, cx + 32, cy + 22), 4, (246, 204, 72, 255), INK, 3)


def draw_ledger_prop(d, cx, cy):
    """Open bill book ledger showing ₹0 discount."""
    draw_rounded_rect(d, (cx - 56, cy - 32, cx + 56, cy + 32), 6, (250, 244, 224, 255), INK, 5)
    d.line([p(cx, cy - 30), p(cx, cy + 30)], fill=INK, width=4 * S)
    for dy in (-16, -4, 8, 19):
        d.line([p(cx - 44, cy + dy), p(cx - 10, cy + dy)], fill=(120, 128, 140, 255), width=3 * S)
        d.line([p(cx + 10, cy + dy), p(cx + 44, cy + dy)], fill=(210, 62, 52, 255) if dy == 8 else (120, 128, 140, 255), width=4 * S)


def draw_cash_prop(d, cx, cy):
    """Thick crisp green Indian ₹500 cash bundle with red strap."""
    draw_rounded_rect(d, (cx - 48, cy - 24, cx + 48, cy + 24), 6, (88, 182, 118, 255), INK, 5)
    draw_rounded_rect(d, (cx - 12, cy - 24, cx + 12, cy + 24), 2, (218, 64, 58, 255), INK, 3)
    d.ellipse(box(cx - 29, cy - 10, cx - 19, cy + 10), outline=(42, 112, 68, 255), width=3 * S)


def draw_face(d, cx, cy, r, skin, expr="smile", style="suresh"):
    """Expressive DhmzwdPOrpg-style round cartoon face with crisp thick ink."""
    # Ears
    er = 20
    d.ellipse(box(cx - r - er * 0.65, cy - 16, cx - r + er * 0.55, cy + 24), fill=skin, outline=INK, width=7 * S)
    d.ellipse(box(cx + r - er * 0.55, cy - 16, cx + r + er * 0.65, cy + 24), fill=skin, outline=INK, width=7 * S)
    # Main head circle (slightly squished wide for cute charm)
    rx, ry = r * 1.07, r * 0.96
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=skin, outline=INK, width=8 * S)

    # Cute opaque rosy blush cheeks (100% solid alpha so face stays clean!)
    blush = (
        min(255, int(skin[0] * 0.98 + 8)),
        max(0, int(skin[1] * 0.80)),
        max(0, int(skin[2] * 0.78)),
        255,
    )
    d.ellipse(box(cx - 72, cy + 12, cx - 34, cy + 36), fill=blush)
    d.ellipse(box(cx + 34, cy + 12, cx + 72, cy + 36), fill=blush)

    # Hair back / top by character style
    if style == "suresh":
        # Classic dark parted Indian hair with side temple grey streaks
        d.chord(box(cx - rx - 4, cy - ry - 14, cx + rx + 4, cy + 8), 175, 365, fill=(38, 34, 36, 255), outline=INK, width=7 * S)
        # Part wave
        d.arc(box(cx - 60, cy - ry - 6, cx + 22, cy - 20), 195, 345, fill=(82, 78, 86, 255), width=5 * S)
        # Tilak dot
        d.ellipse(box(cx - 7, cy - 58, cx + 7, cy - 38), fill=(198, 42, 36, 255))
    elif style == "sunita":
        # Warm bun on top + forehead parting
        d.ellipse(box(cx - 46, cy - ry - 52, cx + 46, cy - ry + 18), fill=(34, 28, 30, 255), outline=INK, width=7 * S)
        d.arc(box(cx - 42, cy - ry - 36, cx + 42, cy - ry + 8), 20, 160, fill=(246, 204, 72, 255), width=6 * S)  # gold pin
        d.chord(box(cx - rx - 4, cy - ry - 10, cx + rx + 4, cy + 4), 175, 365, fill=(34, 28, 30, 255), outline=INK, width=7 * S)
        # Red bindi
        d.ellipse(box(cx - 9, cy - 46, cx + 9, cy - 28), fill=(214, 38, 48, 255), outline=INK, width=2 * S)
        # Gold earrings
        d.ellipse(box(cx - r - 18, cy + 16, cx - r + 2, cy + 36), fill=(248, 202, 62, 255), outline=INK, width=4 * S)
        d.ellipse(box(cx + r - 2, cy + 16, cx + r + 18, cy + 36), fill=(248, 202, 62, 255), outline=INK, width=4 * S)
    elif style == "karan":
        # Glossy slicked-back modern hair
        d.pieslice(box(cx - rx - 6, cy - ry - 22, cx + rx + 6, cy + 14), 182, 358, fill=(28, 28, 36, 255), outline=INK, width=7 * S)
        d.arc(box(cx - 58, cy - ry - 14, cx + 62, cy - 18), 205, 330, fill=(108, 114, 148, 255), width=6 * S)
    elif style == "rahul":
        # Trendy wavy young hair
        d.pieslice(box(cx - rx - 8, cy - ry - 18, cx + rx + 8, cy + 10), 178, 362, fill=(44, 34, 30, 255), outline=INK, width=7 * S)
        d.ellipse(box(cx - 48, cy - ry - 24, cx + 28, cy - ry + 26), fill=(44, 34, 30, 255), outline=INK, width=6 * S)
    elif style == "priya":
        # Cute rounded hair + side braid peeking down right
        d.chord(box(cx - rx - 6, cy - ry - 14, cx + rx + 6, cy + 10), 175, 365, fill=(42, 28, 24, 255), outline=INK, width=7 * S)
        d.ellipse(box(cx - 7, cy - 42, cx + 7, cy - 28), fill=(214, 38, 48, 255))
        # Braid
        for by in range(42, 140, 24):
            d.ellipse(box(cx + 66, cy + by - 14, cx + 98, cy + by + 18), fill=(42, 28, 24, 255), outline=INK, width=5 * S)
    elif style == "uncle":
        # Crisp white Nehru cap!
        d.chord(box(cx - rx - 4, cy - ry - 8, cx + rx + 4, cy + 6), 182, 358, fill=(218, 218, 222, 255), outline=INK, width=6 * S)
        d.rounded_rectangle(box(cx - rx * 0.78, cy - ry - 52, cx + rx * 0.78, cy - ry + 22), radius=14 * S,
                            fill=(248, 246, 238, 255), outline=INK, width=7 * S)
    else:
        # Generic crowd hair
        d.chord(box(cx - rx - 4, cy - ry - 10, cx + rx + 4, cy + 4), 178, 362, fill=(42, 34, 32, 255), outline=INK, width=6 * S)

    # Eyes (cute wide rounded cartoons!)
    ex_off = 38
    ey = cy - 10
    if expr == "blink":
        thick_line(d, [(cx - ex_off - 16, ey), (cx - ex_off + 16, ey)], INK, 6)
        thick_line(d, [(cx + ex_off - 16, ey), (cx + ex_off + 16, ey)], INK, 6)
    elif expr == "happy":
        d.arc(box(cx - ex_off - 16, ey - 10, cx - ex_off + 16, ey + 20), 190, 350, fill=INK, width=7 * S)
        d.arc(box(cx + ex_off - 16, ey - 10, cx + ex_off + 16, ey + 20), 190, 350, fill=INK, width=7 * S)
    else:
        er_x, er_y = (18, 22) if expr != "shock" else (21, 26)
        for sx in (-1, 1):
            ex = cx + sx * ex_off
            d.ellipse(box(ex - er_x, ey - er_y, ex + er_x, ey + er_y), fill=WHITE, outline=INK, width=5 * S)
            pr = 7 if expr == "shock" else 9
            py_off = 0 if expr != "smirk" else 2
            px_off = 2 if expr == "smirk" else 0
            d.ellipse(box(ex - pr + px_off, ey - pr + py_off, ex + pr + px_off, ey + pr + py_off), fill=INK)
            d.ellipse(box(ex - 3 + px_off, ey - 7 + py_off, ex + 3 + px_off, ey - 1 + py_off), fill=WHITE)

    # Glasses for Priya & Uncle (and subtle option for Rahul? No, keep Priya & Uncle iconic!)
    if style in ("priya", "uncle"):
        for sx in (-1, 1):
            ex = cx + sx * ex_off
            d.ellipse(box(ex - 26, ey - 26, ex + 26, ey + 26), outline=INK, width=5 * S)
        d.line([p(cx - 12, ey), p(cx + 12, ey)], fill=INK, width=5 * S)

    # Expressive eyebrows
    by = ey - 32
    if expr in ("angry", "mock"):
        thick_line(d, [(cx - ex_off - 18, by - 6), (cx - ex_off + 16, by + 6)], INK, 7)
        thick_line(d, [(cx + ex_off - 16, by + 6), (cx + ex_off + 18, by - 6)], INK, 7)
    elif expr == "shock":
        thick_line(d, [(cx - ex_off - 18, by - 14), (cx - ex_off + 18, by - 10)], INK, 7)
        thick_line(d, [(cx + ex_off - 18, by - 10), (cx + ex_off + 18, by - 14)], INK, 7)
    elif expr == "worry":
        thick_line(d, [(cx - ex_off - 18, by + 6), (cx - ex_off + 16, by - 6)], INK, 7)
        thick_line(d, [(cx + ex_off - 16, by - 6), (cx + ex_off + 18, by + 6)], INK, 7)
    elif expr == "smirk":
        thick_line(d, [(cx - ex_off - 16, by + 2), (cx - ex_off + 16, by + 2)], INK, 7)
        thick_line(d, [(cx + ex_off - 16, by - 4), (cx + ex_off + 18, by - 10)], INK, 7)
    else:
        thick_line(d, [(cx - ex_off - 16, by), (cx - ex_off + 16, by - 4)], INK, 6)
        thick_line(d, [(cx + ex_off - 16, by - 4), (cx + ex_off + 16, by)], INK, 6)

    # Nose
    d.arc(box(cx - 8, cy + 4, cx + 10, cy + 26), 270, 95, fill=INK, width=5 * S)

    # Mustache for Suresh & Karan
    if style == "suresh":
        # Iconic thick classic curved mustache!
        mpts_l = [(cx, cy + 32), (cx - 28, cy + 28), (cx - 56, cy + 44), (cx - 46, cy + 56), (cx - 18, cy + 48), (cx, cy + 44)]
        mpts_r = [(cx, cy + 32), (cx + 28, cy + 28), (cx + 56, cy + 44), (cx + 46, cy + 56), (cx + 18, cy + 48), (cx, cy + 44)]
        d.polygon([p(*q) for q in mpts_l], fill=(32, 28, 30, 255), outline=INK, width=3 * S)
        d.polygon([p(*q) for q in mpts_r], fill=(32, 28, 30, 255), outline=INK, width=3 * S)
    elif style == "karan":
        # Sleek thin sharp mustache
        thick_line(d, [(cx - 32, cy + 42), (cx, cy + 35), (cx + 32, cy + 42)], (28, 26, 30, 255), 7)

    # Mouth by expression
    my = cy + 58 if style == "suresh" else cy + 52
    if expr in ("talk_open", "laugh", "mock"):
        d.pieslice(box(cx - 28, my - 18, cx + 28, my + 24), 0, 180, fill=(176, 44, 52, 255), outline=INK, width=5 * S)
        d.chord(box(cx - 22, my - 10, cx + 22, my + 4), 180, 360, fill=WHITE)
    elif expr == "talk_mid":
        d.ellipse(box(cx - 18, my - 8, cx + 18, my + 12), fill=(168, 44, 50, 255), outline=INK, width=5 * S)
    elif expr == "shock":
        d.ellipse(box(cx - 16, my - 14, cx + 16, my + 22), fill=(140, 36, 44, 255), outline=INK, width=5 * S)
    elif expr == "worry":
        d.arc(box(cx - 22, my + 2, cx + 22, my + 26), 190, 350, fill=INK, width=6 * S)
    elif expr == "smirk":
        d.arc(box(cx - 14, my - 10, cx + 28, my + 14), 10, 145, fill=INK, width=6 * S)
    else:
        d.arc(box(cx - 26, my - 14, cx + 26, my + 18), 15, 165, fill=INK, width=6 * S)


def build_character(spec: dict, pose: str = "idle", expr: str = "smile") -> Image.Image:
    img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    cx = W // 2
    head_cy = 185
    head_r = 98
    torso_top = 290
    torso_bot = 515
    hip_y = 510
    foot_y = 708

    skin = spec["skin"]
    shirt = spec["shirt"]
    accent = spec.get("accent")
    pants = spec.get("pants", (36, 38, 46, 255))
    style = spec["style"]

    # Legs (classic crisp stickman legs like DhmzwdPOrpg!)
    lx, rx = cx - 44, cx + 44
    if pose == "walk":
        thick_line(d, [(lx, hip_y), (lx - 26, foot_y - 4)], INK, 11)
        thick_line(d, [(rx, hip_y), (rx + 28, foot_y - 12)], INK, 11)
        d.ellipse(box(lx - 48, foot_y - 16, lx - 6, foot_y + 10), fill=pants, outline=INK, width=5 * S)
        d.ellipse(box(rx + 6, foot_y - 24, rx + 50, foot_y + 2), fill=pants, outline=INK, width=5 * S)
    else:
        thick_line(d, [(lx, hip_y), (lx, foot_y - 4)], INK, 11)
        thick_line(d, [(rx, hip_y), (rx, foot_y - 4)], INK, 11)
        d.ellipse(box(lx - 30, foot_y - 14, lx + 12, foot_y + 10), fill=pants, outline=INK, width=5 * S)
        d.ellipse(box(rx - 12, foot_y - 14, rx + 30, foot_y + 10), fill=pants, outline=INK, width=5 * S)

    # Neck
    d.rectangle(box(cx - 22, 260, cx + 22, 305), fill=skin, outline=INK, width=6 * S)

    # Back arm if pointing/holding
    sh_l = (cx - 88, torso_top + 28)
    sh_r = (cx + 88, torso_top + 28)

    # Torso silhouette
    if style == "suresh":
        # Wide rounded white kurta + maroon Nehru vest + checkered gamcha!
        d.polygon([p(cx - 88, torso_top + 10), p(cx + 88, torso_top + 10), p(cx + 124, torso_bot + 16), p(cx - 124, torso_bot + 16)],
                  fill=(248, 245, 236, 255), outline=INK, width=8 * S)
        # Maroon vest over kurta
        d.polygon([p(cx - 72, torso_top + 8), p(cx + 72, torso_top + 8), p(cx + 96, torso_bot - 14), p(cx - 96, torso_bot - 14)],
                  fill=shirt, outline=INK, width=7 * S)
        # Center buttons
        d.line([p(cx, torso_top + 22), p(cx, torso_bot - 22)], fill=INK, width=5 * S)
        for by in (346, 392, 438):
            d.ellipse(box(cx - 6, by - 6, cx + 6, by + 6), fill=(246, 212, 102, 255), outline=INK, width=3 * S)
        # Checkered red-white gamcha scarf draped left shoulder!
        gpts = [p(cx - 76, torso_top + 6), p(cx - 34, torso_top + 8), p(cx - 46, torso_bot + 12), p(cx - 98, torso_bot + 6)]
        d.polygon(gpts, fill=(248, 244, 238, 255), outline=INK, width=5 * S)
        for gy in range(torso_top + 24, torso_bot, 22):
            d.line([p(cx - 86, gy), p(cx - 44, gy)], fill=(198, 42, 48, 255), width=5 * S)
        for gx in (-74, -56):
            d.line([p(cx + gx, torso_top + 10), p(cx + gx - 10, torso_bot + 6)], fill=(198, 42, 48, 255), width=4 * S)
    elif style == "sunita":
        # Teal saree/kurti with warm peach/coral pallu drape
        d.polygon([p(cx - 82, torso_top + 10), p(cx + 82, torso_top + 10), p(cx + 114, torso_bot + 18), p(cx - 114, torso_bot + 18)],
                  fill=shirt, outline=INK, width=8 * S)
        d.polygon([p(cx - 78, torso_top + 10), p(cx - 12, torso_top + 12), p(cx + 96, torso_bot - 6), p(cx + 36, torso_bot + 14)],
                  fill=accent, outline=INK, width=6 * S)
        d.line([p(cx - 78, torso_top + 10), p(cx + 96, torso_bot - 6)], fill=(246, 204, 72, 255), width=6 * S)
    elif style == "karan":
        # Purple velvet blazer + gold chain + white V-tee
        d.polygon([p(cx - 90, torso_top + 10), p(cx + 90, torso_top + 10), p(cx + 104, torso_bot + 8), p(cx - 104, torso_bot + 8)],
                  fill=shirt, outline=INK, width=8 * S)
        # White tee V
        d.polygon([p(cx - 34, torso_top + 8), p(cx + 34, torso_top + 8), p(cx, torso_top + 132)],
                  fill=(248, 248, 252, 255), outline=INK, width=6 * S)
        # Blazer lapels
        d.polygon([p(cx - 48, torso_top + 10), p(cx - 34, torso_top + 8), p(cx, torso_top + 132), p(cx - 26, torso_top + 142)],
                  fill=(112, 46, 152, 255), outline=INK, width=5 * S)
        d.polygon([p(cx + 48, torso_top + 10), p(cx + 34, torso_top + 8), p(cx, torso_top + 132), p(cx + 26, torso_top + 142)],
                  fill=(112, 46, 152, 255), outline=INK, width=5 * S)
        # Bling gold chain
        d.arc(box(cx - 32, torso_top - 4, cx + 32, torso_top + 66), 15, 165, fill=(252, 206, 54, 255), width=6 * S)
    else:
        # Clean rounded kurta/shirt
        d.polygon([p(cx - 82, torso_top + 10), p(cx + 82, torso_top + 10), p(cx + 106, torso_bot + 10), p(cx - 106, torso_bot + 10)],
                  fill=shirt, outline=INK, width=8 * S)
        if style == "rahul":
            # Backpack straps!
            thick_line(d, [(cx - 56, torso_top + 12), (cx - 54, torso_bot - 16)], (48, 56, 74, 255), 11)
            thick_line(d, [(cx + 56, torso_top + 12), (cx + 54, torso_bot - 16)], (48, 56, 74, 255), 11)
        elif accent:
            d.line([p(cx, torso_top + 16), p(cx, torso_bot - 36)], fill=accent, width=6 * S)
            for by in (348, 386, 424):
                d.ellipse(box(cx - 5, by - 5, cx + 5, by + 5), fill=accent, outline=INK, width=2 * S)

    # Arms + hands + props
    def hand(hx, hy, hr=18):
        d.ellipse(box(hx - hr, hy - hr, hx + hr, hy + hr), fill=skin, outline=INK, width=6 * S)

    if pose == "point":
        thick_line(d, [sh_l, (cx - 118, 438)], INK, 11)
        hand(cx - 118, 444)
        thick_line(d, [sh_r, (cx + 150, 344), (cx + 190, 314)], INK, 11)
        hand(cx + 192, 312)
        thick_line(d, [(cx + 198, 304), (cx + 224, 290)], skin, 9)
    elif pose == "hold_tray":
        thick_line(d, [sh_l, (cx - 118, 412), (cx - 66, 426)], INK, 11)
        thick_line(d, [sh_r, (cx + 118, 412), (cx + 66, 426)], INK, 11)
        draw_tray_prop(d, cx, 426)
        hand(cx - 68, 432, 16)
        hand(cx + 68, 432, 16)
    elif pose == "hold_phone":
        thick_line(d, [sh_l, (cx - 116, 442)], INK, 11)
        hand(cx - 116, 446)
        thick_line(d, [sh_r, (cx + 124, 412), (cx + 96, 368)], INK, 11)
        draw_phone_prop(d, cx + 106, 336, glow=True)
        hand(cx + 92, 368, 16)
    elif pose == "hold_book":
        thick_line(d, [sh_l, (cx - 114, 420), (cx - 56, 420)], INK, 11)
        thick_line(d, [sh_r, (cx + 114, 420), (cx + 56, 420)], INK, 11)
        draw_ledger_prop(d, cx, 422)
        hand(cx - 60, 424, 15)
        hand(cx + 60, 424, 15)
    elif pose == "hold_cash":
        thick_line(d, [sh_l, (cx - 118, 444)], INK, 11)
        hand(cx - 118, 448)
        thick_line(d, [sh_r, (cx + 136, 396), (cx + 112, 354)], INK, 11)
        draw_cash_prop(d, cx + 114, 332)
        hand(cx + 108, 358, 15)
    elif pose == "cheer":
        thick_line(d, [sh_l, (cx - 148, 326), (cx - 166, 240)], INK, 11)
        thick_line(d, [sh_r, (cx + 148, 326), (cx + 166, 240)], INK, 11)
        hand(cx - 166, 234)
        hand(cx + 166, 234)
    elif pose == "shrug":
        thick_line(d, [sh_l, (cx - 150, 396), (cx - 166, 344)], INK, 11)
        thick_line(d, [sh_r, (cx + 150, 396), (cx + 166, 344)], INK, 11)
        hand(cx - 166, 338)
        hand(cx + 166, 338)
    else:
        thick_line(d, [sh_l, (cx - 118, 412), (cx - 104, 464)], INK, 11)
        thick_line(d, [sh_r, (cx + 118, 412), (cx + 104, 464)], INK, 11)
        hand(cx - 104, 466)
        hand(cx + 104, 466)

    # Head on top
    draw_face(d, cx, head_cy, head_r, skin, expr=expr, style=style)

    # Sticker white outer halo!
    out = add_sticker_halo(img, radius=14)
    return out.resize((768, 1152), Image.Resampling.LANCZOS)


SPECS = {
    "suresh": {"style": "suresh", "skin": (236, 198, 168, 255), "shirt": (182, 34, 42, 255), "pants": (46, 40, 38, 255)},
    "sunita": {"style": "sunita", "skin": (238, 200, 172, 255), "shirt": (24, 128, 118, 255), "accent": (238, 142, 112, 255), "pants": (146, 48, 56, 255)},
    "karan": {"style": "karan", "skin": (238, 204, 176, 255), "shirt": (132, 56, 174, 255), "pants": (32, 30, 44, 255)},
    "rahul": {"style": "rahul", "skin": (232, 192, 162, 255), "shirt": (72, 164, 218, 255), "pants": (42, 54, 78, 255)},
    "priya": {"style": "priya", "skin": (240, 204, 176, 255), "shirt": (236, 134, 48, 255), "accent": (252, 224, 142, 255), "pants": (142, 62, 42, 255)},
    "uncle": {"style": "uncle", "skin": (234, 198, 168, 255), "shirt": (136, 204, 172, 255), "accent": (248, 248, 242, 255), "pants": (62, 68, 66, 255)},
    "extra_1": {"style": "extra", "skin": (228, 186, 152, 255), "shirt": (226, 74, 82, 255), "accent": (252, 218, 92, 255)},
    "extra_2": {"style": "extra", "skin": (238, 202, 174, 255), "shirt": (62, 158, 108, 255), "accent": (238, 244, 232, 255)},
    "extra_3": {"style": "extra", "skin": (224, 182, 148, 255), "shirt": (238, 184, 58, 255), "accent": (64, 56, 48, 255)},
    "extra_4": {"style": "extra", "skin": (236, 198, 170, 255), "shirt": (82, 108, 196, 255), "accent": (248, 248, 252, 255)},
    "extra_5": {"style": "extra", "skin": (230, 190, 158, 255), "shirt": (208, 86, 148, 255), "accent": (250, 224, 238, 255)},
}

EXPORTS = [
    ("suresh", "idle", "smile"),
    ("suresh", "idle", "blink"),
    ("suresh", "hold_tray", "smile"),
    ("suresh", "hold_tray", "talk_open"),
    ("suresh", "hold_tray", "smirk"),
    ("suresh", "hold_book", "smile"),
    ("suresh", "hold_book", "talk_open"),
    ("suresh", "hold_cash", "happy"),
    ("suresh", "cheer", "happy"),
    ("sunita", "idle", "smile"),
    ("sunita", "idle", "worry"),
    ("sunita", "idle", "happy"),
    ("karan", "idle", "smirk"),
    ("karan", "point", "mock"),
    ("karan", "point", "talk_open"),
    ("karan", "shrug", "shock"),
    ("karan", "idle", "shock"),
    ("karan", "idle", "blink"),
    ("karan", "hold_tray", "smile"),
    ("rahul", "walk", "smile"),
    ("rahul", "idle", "worry"),
    ("rahul", "hold_phone", "happy"),
    ("rahul", "hold_phone", "talk_open"),
    ("priya", "walk", "smile"),
    ("priya", "idle", "worry"),
    ("priya", "idle", "talk_open"),
    ("priya", "cheer", "happy"),
    ("uncle", "hold_tray", "smile"),
    ("extra_1", "idle", "happy"),
    ("extra_2", "idle", "smile"),
    ("extra_3", "walk", "smile"),
    ("extra_4", "idle", "happy"),
    ("extra_5", "walk", "happy"),
]


def main():
    for name, pose, expr in EXPORTS:
        fn = OUT / f"{name}_{pose}_{expr}.png"
        im = build_character(SPECS[name], pose=pose, expr=expr)
        im.save(fn)
    print(f"Generated {len(EXPORTS)} character sprites in {OUT}")

    # Build quick visual proof sheet
    cols = 6
    rows = math.ceil(len(EXPORTS) / cols)
    sheet = Image.new("RGBA", (cols * 256, rows * 384), (42, 48, 58, 255))
    for i, (name, pose, expr) in enumerate(EXPORTS):
        im = Image.open(OUT / f"{name}_{pose}_{expr}.png").resize((256, 384), Image.Resampling.LANCZOS)
        sheet.paste(im, ((i % cols) * 256, (i // cols) * 384), im)
    sheet.convert("RGB").save(OUT.parent / "characters_sheet.jpg", quality=92)
    print("Saved", OUT.parent / "characters_sheet.jpg")


if __name__ == "__main__":
    main()
