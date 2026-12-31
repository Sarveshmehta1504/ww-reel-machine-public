#!/usr/bin/env python3
"""Generate crisp signage, UI, tile, money, clock, and math-card textures for Blender 5.3.1."""
import math
import pathlib
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "assets" / "tex"
OUT.mkdir(parents=True, exist_ok=True)


def font(size: int, heavy: bool = True):
    hn = pathlib.Path("/System/Library/Fonts/HelveticaNeue.ttc")
    if hn.exists():
        # index 9 = Condensed Black, index 1 = Bold (both contain crisp native ₹ glyph!)
        return ImageFont.truetype(str(hn), size, index=9 if heavy else 1)
    kh = pathlib.Path("/System/Library/Fonts/Kohinoor.ttc")
    if kh.exists():
        return ImageFont.truetype(str(kh), size, index=3)
    return ImageFont.load_default()


def center_text(d, box, text, f, fill, stroke_w=0, stroke_fill=(0, 0, 0)):
    x0, y0, x1, y1 = box
    bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke_w)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = (x0 + x1 - tw) / 2 - bb[0]
    ty = (y0 + y1 - th) / 2 - bb[1]
    d.text((tx, ty), text, font=f, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)


def make_sign_suresh():
    im = Image.new("RGB", (1024, 320), (20, 68, 52))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 1008, 304], outline=(238, 194, 92), width=10)
    center_text(d, (30, 32, 994, 210), "SURESH", font(118), (252, 240, 200), 6, (10, 32, 24))
    center_text(d, (30, 194, 994, 286), "ELECTRONICS & MOBILES", font(48, False), (238, 194, 92), 3, (10, 32, 24))
    im.save(OUT / "sign_suresh.png")


def make_sign_karan():
    im = Image.new("RGB", (1024, 320), (14, 16, 38))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, 1010, 306], outline=(0, 232, 255), width=12)
    d.rectangle([32, 32, 992, 288], outline=(255, 62, 182), width=6)
    center_text(d, (40, 42, 984, 208), "KARAN DIGITAL", font(94), (240, 252, 255), 5, (0, 160, 220))
    center_text(d, (40, 204, 984, 282), "PREMIUM SHOWROOM", font(42, False), (255, 112, 204))
    im.save(OUT / "sign_karan.png")


def make_sign_discount():
    im = Image.new("RGB", (1024, 420), (18, 18, 28))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 1008, 404], outline=(255, 212, 48), width=14)
    center_text(d, (30, 42, 994, 248), "FLAT ₹2,000 OFF", font(96), (255, 228, 66), 6, (180, 40, 20))
    center_text(d, (30, 258, 994, 368), "ON EVERY SMARTPHONE", font(50, False), (255, 255, 255))
    im.save(OUT / "sign_discount.png")


def make_tray_card():
    im = Image.new("RGB", (800, 460), (248, 240, 218))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, 782, 442], outline=(146, 86, 36), width=16)
    d.rectangle([42, 42, 758, 418], outline=(218, 168, 64), width=6)
    center_text(d, (48, 62, 752, 210), "TRY IT", font(118), (36, 28, 22))
    center_text(d, (48, 198, 752, 326), "60 SEC.", font(102), (176, 34, 44))
    center_text(d, (48, 330, 752, 408), "NO LOCK. NO PRESSURE.", font(36, False), (88, 62, 38))
    im.save(OUT / "card_try60.png")


def make_tag_600():
    im = Image.new("RGB", (600, 400), (252, 248, 236))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, 588, 388], outline=(196, 46, 42), width=14)
    center_text(d, (24, 34, 576, 246), "₹600", font(156), (196, 42, 38))
    center_text(d, (24, 246, 576, 356), "3 trays + stand", font(52, False), (42, 38, 34))
    im.save(OUT / "card_600.png")


def make_math_card(fname, top_txt, sub_txt, bg=(252, 248, 236), fg=(196, 42, 38), border=(186, 134, 54)):
    im = Image.new("RGB", (760, 420), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, 746, 406], outline=border, width=16)
    center_text(d, (30, 34, 730, 270), top_txt, font(112), fg)
    if sub_txt:
        center_text(d, (30, 266, 730, 376), sub_txt, font(54, False), (40, 38, 36))
    im.save(OUT / fname)


def make_bill_book():
    im = Image.new("RGB", (900, 640), (250, 244, 224))
    d = ImageDraw.Draw(im)
    d.line([450, 0, 450, 640], fill=(120, 96, 68), width=8)
    f_h = font(34, True)
    f_b = font(28, False)
    for page_x in (24, 474):
        d.text((page_x, 26), "BILL BOOK", font=f_h, fill=(44, 36, 28))
        d.line([page_x, 76, page_x + 396, 76], fill=(140, 128, 108), width=3)
        rows = [
            ("Item:", "5G Phone"),
            ("MRP:", "₹20,000"),
            ("Safe-Kit:", "₹1,000"),
            ("Discount:", "₹0  (NONE)"),
            ("Total:", "₹21,000"),
        ]
        y = 112
        for k, v in rows:
            col = (204, 38, 36) if "Discount" in k else (44, 42, 38)
            d.text((page_x, y), k, font=f_b, fill=(84, 74, 62))
            d.text((page_x + 168, y), v, font=font(30, True), fill=col)
            d.line([page_x, y + 54, page_x + 396, y + 54], fill=(196, 188, 166), width=2)
            y += 90
    im.save(OUT / "bill_book.png")


def make_clock():
    im = Image.new("RGB", (512, 512), (248, 242, 224))
    d = ImageDraw.Draw(im)
    d.ellipse([16, 16, 496, 496], fill=(252, 248, 236), outline=(146, 106, 42), width=22)
    for i in range(12):
        ang = math.radians(i * 30 - 90)
        x0, y0 = 256 + math.cos(ang) * 188, 256 + math.sin(ang) * 188
        x1, y1 = 256 + math.cos(ang) * 212, 256 + math.sin(ang) * 212
        d.line([x0, y0, x1, y1], fill=(42, 34, 24), width=10 if i % 3 == 0 else 5)
    f = font(56, True)
    center_text(d, (206, 62, 306, 128), "12", f, (32, 28, 22))
    center_text(d, (382, 206, 448, 306), "3", f, (32, 28, 22))
    center_text(d, (206, 384, 306, 448), "6", f, (32, 28, 22))
    center_text(d, (62, 206, 128, 306), "9", f, (32, 28, 22))
    # 6 PM hands!
    d.line([256, 256, 256, 104], fill=(24, 22, 20), width=10)
    d.line([256, 256, 256, 384], fill=(176, 38, 36), width=14)
    d.ellipse([240, 240, 272, 272], fill=(146, 106, 42))
    im.save(OUT / "clock.png")


def make_note_500():
    im = Image.new("RGB", (512, 240), (144, 168, 148))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, 502, 230], outline=(72, 98, 78), width=8)
    d.rectangle([28, 28, 186, 212], fill=(178, 198, 174), outline=(88, 114, 92), width=4)
    d.ellipse([66, 58, 148, 182], fill=(128, 152, 130))
    center_text(d, (198, 42, 480, 152), "₹500", font(88), (42, 66, 46))
    center_text(d, (198, 150, 480, 202), "PLAY MONEY PROP", font(24, False), (62, 86, 66))
    im.save(OUT / "note_500.png")


def make_floor_checker():
    im = Image.new("RGB", (512, 512), (242, 228, 202))
    d = ImageDraw.Draw(im)
    sz = 128
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([c * sz, r * sz, (c + 1) * sz, (r + 1) * sz], fill=(176, 76, 52))
            else:
                d.rectangle([c * sz, r * sz, (c + 1) * sz, (r + 1) * sz], fill=(244, 228, 198))
    im.save(OUT / "floor_warm.png")


def make_floor_marble():
    im = Image.new("RGB", (512, 512), (22, 24, 34))
    d = ImageDraw.Draw(im)
    sz = 128
    for r in range(4):
        for c in range(4):
            col = (232, 236, 244) if (r + c) % 2 == 0 else (26, 28, 40)
            d.rectangle([c * sz, r * sz, (c + 1) * sz, (r + 1) * sz], fill=col)
    im.save(OUT / "floor_rival.png")


def make_phone_screen():
    im = Image.new("RGB", (360, 720), (16, 24, 48))
    d = ImageDraw.Draw(im)
    for y in range(720):
        t = y / 720.0
        col = (int(28 + 110 * t), int(84 + 140 * (1 - t)), int(196 + 50 * t))
        d.line([(0, y), (360, y)], fill=col)
    center_text(d, (20, 120, 340, 260), "6:08", font(118), (255, 255, 255))
    # App icons grid
    colors = [(255, 92, 92), (82, 224, 152), (255, 204, 52), (112, 168, 255), (232, 96, 255), (255, 146, 56)]
    for i, c in enumerate(colors):
        cx = 76 + (i % 3) * 104
        cy = 430 + (i // 3) * 104
        d.rounded_rectangle([cx - 34, cy - 34, cx + 34, cy + 34], radius=16, fill=c)
    im.save(OUT / "phone_screen.png")


def main():
    make_sign_suresh()
    make_sign_karan()
    make_sign_discount()
    make_tray_card()
    make_tag_600()
    make_math_card("card_3x.png", "3x", "INCOME", (252, 214, 68), (28, 24, 20), (192, 128, 22))
    make_math_card("card_20k.png", "₹20,000", "avg phone bill")
    make_math_card("card_180k.png", "₹1,80,000", "sales / day", (244, 252, 246), (26, 126, 72), (38, 152, 86))
    make_math_card("card_9k.png", "₹9,000", "profit / day", (254, 246, 222), (192, 38, 34), (218, 156, 34))
    make_math_card("card_270k.png", "₹2,70,000", "per month!", (255, 242, 202), (176, 28, 28), (222, 164, 38))
    make_math_card("card_cal.png", "DAY 30", "1 MONTH", (252, 248, 236), (196, 42, 38), (44, 42, 38))
    make_bill_book()
    make_clock()
    make_note_500()
    make_floor_checker()
    make_floor_marble()
    make_phone_screen()
    print(f"Generated textures in {OUT}")


if __name__ == "__main__":
    main()
