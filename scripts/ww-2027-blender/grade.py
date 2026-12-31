#!/usr/bin/env python3
"""Composite cinema grade, reference-style hooks, highlighted captions, and verified Web Wizard TM branding."""
import json
import re
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(4)
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
WW_DARK = REPO / "clients" / "web-wizard" / "brand" / "tm_logo.png"
WW_LIGHT = REPO / "clients" / "web-wizard" / "brand" / "tm_logo_black.png"

W, H = 1080, 1920

# Subtle photochemical edge vignette
gx, gy = np.meshgrid(np.linspace(-1, 1, 270, dtype="f"), np.linspace(-1, 1, 480, dtype="f"))
VIG = cv2.resize((1.0 - 0.08 * gx * gx - 0.09 * gy * gy), (W, H))[:, :, None]


@lru_cache(None)
def get_font(pt: int, bold: bool = True):
    cands = [
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/Kohinoor.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, pt)
    return ImageFont.load_default()


def crop_alpha(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    bb = im.getbbox()
    return im.crop(bb) if bb else im


LOGO_WHITE_CROP = crop_alpha(WW_DARK)
LOGO_BLACK_CROP = crop_alpha(WW_LIGHT)


def paste_rgba(bgr: np.ndarray, rgba: Image.Image, x: int, y: int, alpha: float = 1.0):
    arr = np.asarray(rgba)
    h, w = arr.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = arr[y0 - y : y1 - y, x0 - x : x1 - x]
    a = (sub[:, :, 3:4].astype("f") / 255.0) * alpha
    roi = bgr[y0:y1, x0:x1].astype("f")
    bgr[y0:y1, x0:x1] = np.clip(roi * (1.0 - a) + sub[:, :, 2::-1].astype("f") * a, 0, 255).astype("uint8")


def draw_rounded_box(d: ImageDraw.ImageDraw, xy, r, fill, outline=None, width=0):
    d.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=width)


def draw_hook_banner(overlay: Image.Image, f: int):
    d = ImageDraw.Draw(overlay)
    # 1. Melting money clock hook (f1..86) — white box with bold black text (exact ref style!)
    if 1 <= f <= 86:
        draw_rounded_box(d, (165, 195, 915, 375), 26, (252, 252, 252, 245), outline=(22, 24, 30, 255), width=4)
        ft = get_font(58)
        for j, (txt, col) in enumerate([("12 baje =", (18, 20, 26, 255)), ("₹50,000 barbaad?", (204, 24, 28, 255))]):
            bb = d.textbbox((0, 0), txt, font=ft)
            d.text((540 - (bb[2] - bb[0]) / 2, 222 + j * 70), txt, font=ft, fill=col)

    # 2. Chalkboard stat overlay (f157..260) — exact ref frame 3 look!
    elif 157 <= f <= 260:
        draw_rounded_box(d, (215, 195, 865, 425), 22, (16, 20, 26, 230), outline=(255, 255, 255, 90), width=3)
        ft = get_font(48)
        rows = [
            ("|  10,000 click", (245, 248, 252, 255)),
            ("|  6,000 visit", (102, 236, 255, 255)),
            ("|  4,000 gayab", (255, 96, 88, 255)),
        ]
        for j, (txt, col) in enumerate(rows):
            d.text((280, 222 + j * 64), txt, font=ft, fill=col)

    # 3. Episode tag pill top-left (f261..375)
    elif 261 <= f <= 375:
        draw_rounded_box(d, (54, 190, 560, 310), 18, (16, 18, 24, 225), outline=(255, 208, 72, 180), width=2)
        d.text((80, 205), "WEB WIZARD  •  2027 CASE", font=get_font(28), fill=(255, 208, 72, 255))
        d.text((80, 248), "₹50,000 Barbaad Kisne Kiye?", font=get_font(34), fill=(255, 255, 255, 255))

    # 4. Phone slow loading box (f503..540) — yellow box exact ref frame 13 look!
    elif 503 <= f <= 540:
        draw_rounded_box(d, (210, 195, 870, 365), 22, (255, 220, 62, 248), outline=(20, 20, 24, 255), width=4)
        ft = get_font(54)
        for j, txt in enumerate(["Website itni", "slow kyun?"]):
            bb = d.textbbox((0, 0), txt, font=ft)
            d.text((540 - (bb[2] - bb[0]) / 2, 215 + j * 68), txt, font=ft, fill=(18, 18, 22, 255))

    # 5. Laptop 25 MB / 12 seconds warning (f721..812)
    elif 721 <= f <= 812:
        draw_rounded_box(d, (165, 195, 915, 365), 22, (252, 252, 252, 245), outline=(214, 34, 38, 255), width=5)
        ft = get_font(50)
        for j, (txt, col) in enumerate([("25 MB ki video!", (210, 28, 32, 255)), ("Mobile pe: 12 second", (20, 22, 28, 255))]):
            bb = d.textbbox((0, 0), txt, font=ft)
            d.text((540 - (bb[2] - bb[0]) / 2, 218 + j * 66), txt, font=ft, fill=col)

    # 6. CLICK != VISIT split badge (f885..950)
    elif 885 <= f <= 950:
        draw_rounded_box(d, (130, 195, 950, 355), 22, (16, 22, 34, 238), outline=(255, 204, 62, 255), width=4)
        ft = get_font(48)
        t1 = "CLICK  ≠  VISIT  ≠  SALE"
        bb1 = d.textbbox((0, 0), t1, font=ft)
        d.text((540 - (bb1[2] - bb1[0]) / 2, 215), t1, font=ft, fill=(255, 208, 68, 255))
        t2 = "Slow site = Customer 3s mein gayab!"
        ft2 = get_font(36)
        bb2 = d.textbbox((0, 0), t2, font=ft2)
        d.text((540 - (bb2[2] - bb2[0]) / 2, 285), t2, font=ft2, fill=(242, 246, 255, 255))

    # 7. Web Wizard Smart System badge (f951..1100)
    elif 951 <= f <= 1100:
        draw_rounded_box(d, (135, 195, 945, 355), 22, (18, 30, 48, 238), outline=(56, 220, 146, 255), width=4)
        ft = get_font(44)
        t1 = "Web Wizard Smart System"
        bb1 = d.textbbox((0, 0), t1, font=ft)
        d.text((540 - (bb1[2] - bb1[0]) / 2, 215), t1, font=ft, fill=(76, 242, 166, 255))
        t2 = "0.8s Website  •  AI Bot  •  CRM  •  Ads"
        ft2 = get_font(36)
        bb2 = d.textbbox((0, 0), t2, font=ft2)
        d.text((540 - (bb2[2] - bb2[0]) / 2, 285), t2, font=ft2, fill=(255, 255, 255, 255))


def parse_tokens(line: str):
    """Split text with *highlighted* spans into [(word, is_gold), ...]."""
    out = []
    for part in re.split(r"(\*[^*]+\*)", line):
        if not part:
            continue
        is_hl = part.startswith("*") and part.endswith("*")
        clean = part[1:-1] if is_hl else part
        for w in clean.split(" "):
            if w:
                out.append((w, is_hl))
    return out


def draw_captions(overlay: Image.Image, f: int, timeline: list):
    d = ImageDraw.Draw(overlay)
    active = next((t for t in timeline if t["start_frame"] <= f <= t["end_frame"]), None)
    if not active:
        return
    raw_lines = active["cap"].split("|")
    ft = get_font(52)
    y0 = 1525 if len(raw_lines) == 1 else 1475
    for row_idx, ln in enumerate(raw_lines):
        tokens = parse_tokens(ln)
        widths = [d.textbbox((0, 0), w, font=ft)[2] for w, _ in tokens]
        space_w = 14
        total_w = sum(widths) + space_w * max(0, len(tokens) - 1)
        x = 540 - total_w / 2.0
        y = y0 + row_idx * 74
        for (w, is_hl), ww in zip(tokens, widths):
            col = (255, 218, 54, 255) if is_hl else (255, 255, 255, 255)
            d.text((x, y), w, font=ft, fill=col, stroke_width=8, stroke_fill=(10, 12, 18, 255))
            x += ww + space_w


def draw_brand_and_endcard(bgr: np.ndarray, f: int, total_f: int):
    # Top-right official Web Wizard tm_logo.png bug on subtle dark glass pill (f1..1305)
    if f <= 1305:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        draw_rounded_box(d, (728, 66, 1038, 166), 20, (12, 16, 24, 175), outline=(255, 255, 255, 65), width=2)
        paste_rgba(bgr, ov, 0, 0, 1.0)
        logo = LOGO_WHITE_CROP.copy()
        logo.thumbnail((276, 82), Image.Resampling.LANCZOS)
        lx = 728 + (310 - logo.width) // 2
        ly = 66 + (100 - logo.height) // 2
        paste_rgba(bgr, logo, lx, ly, 0.98)
        return

    # Grand New Year 2027 White-Framed Finale Card (f1306..1416) — mirrors Reference closing card + 2027!
    t_fade = min(1.0, (f - 1305) / 10.0)
    dark_bg = bgr.astype("f") * (1.0 - 0.55 * t_fade)
    bgr[:] = np.clip(dark_bg, 0, 255).astype("uint8")

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Crisp bright white card with signature orange-gold accent border (exact ref_part3 style!)
    draw_rounded_box(d, (110, 560, 970, 1180), 34, (255, 255, 255, int(252 * t_fade)), outline=(238, 108, 42, int(255 * t_fade)), width=8)
    # Official Web Wizard black logo (with full TM mark) centered on white card
    logo_b = LOGO_BLACK_CROP.copy()
    logo_b.thumbnail((680, 220), Image.Resampling.LANCZOS)
    # CTA pill button matching reference
    draw_rounded_box(d, (215, 920, 865, 1030), 22, (238, 96, 36, int(255 * t_fade)))
    ft_cta = get_font(46)
    cta = 'DM "2027"  •  FREE DEMO'
    bb = d.textbbox((0, 0), cta, font=ft_cta)
    d.text((540 - (bb[2] - bb[0]) / 2, 948), cta, font=ft_cta, fill=(255, 255, 255, int(255 * t_fade)))

    ft_sub = get_font(34, bold=False)
    sub = "Website  •  AI Chatbot  •  CRM  •  Ads"
    bb2 = d.textbbox((0, 0), sub, font=ft_sub)
    d.text((540 - (bb2[2] - bb2[0]) / 2, 1072), sub, font=ft_sub, fill=(40, 44, 54, int(255 * t_fade)))

    # Golden Happy New Year header above card
    ft_ny = get_font(62)
    ny = "Happy New Year 2027!"
    bb3 = d.textbbox((0, 0), ny, font=ft_ny)
    d.text((540 - (bb3[2] - bb3[0]) / 2, 435), ny, font=ft_ny, fill=(255, 214, 72, int(255 * t_fade)), stroke_width=6, stroke_fill=(10, 12, 18, int(255 * t_fade)))

    paste_rgba(bgr, ov, 0, 0, 1.0)
    paste_rgba(bgr, logo_b, 540 - logo_b.width // 2, 650, t_fade)


def grade_frame(raw: np.ndarray, f: int, timeline: list, total_f: int) -> np.ndarray:
    if raw.shape[:2] != (H, W):
        img = cv2.resize(raw, (W, H), interpolation=cv2.INTER_LANCZOS4)
    else:
        img = raw.copy()
    # Gentle cinema vignette
    img = np.clip(img.astype("f") * VIG, 0, 255).astype("uint8")

    # Web Wizard TM logo + Finale Card (draw background card before captions so captions stay crisp!)
    draw_brand_and_endcard(img, f, total_f)

    # HUD + Captions
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_hook_banner(ov, f)
    draw_captions(ov, f, timeline)
    paste_rgba(img, ov, 0, 0, 1.0)
    return img


def main():
    env_data = json.loads((HERE / "dialogue" / "envelope.json").read_text())
    timeline = env_data["timeline"]
    total_f = int(env_data["total_frames"])
    frames_dir = HERE / "frames"
    graded_dir = HERE / "graded"
    graded_dir.mkdir(exist_ok=True)

    for f in range(1, total_f + 1):
        src = frames_dir / f"{f:04d}.jpg"
        dst = graded_dir / f"{f:04d}.jpg"
        if not src.exists():
            raise FileNotFoundError(f"Missing rendered frame {src}")
        raw = cv2.imread(str(src))
        out = grade_frame(raw, f, timeline, total_f)
        cv2.imwrite(str(dst), out, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
        if f % 200 == 0 or f == total_f:
            print(f"[grade] {f}/{total_f}", flush=True)


if __name__ == "__main__":
    main()
