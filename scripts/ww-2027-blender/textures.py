#!/usr/bin/env python3
"""Generate crisp 2D textures for police station boards, props, phone/laptop screens, and currency."""
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent
TEX = ROOT / "assets" / "tex"
TEX.mkdir(parents=True, exist_ok=True)
WW_LOGO_BLACK = ROOT.parents[1] / "clients" / "web-wizard" / "brand" / "tm_logo_black.png"
WW_LOGO_WHITE = ROOT.parents[1] / "clients" / "web-wizard" / "brand" / "tm_logo.png"


def font(size: int, bold: bool = True):
    cands = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for c in cands:
        if pathlib.Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def make_chalkboard():
    im = Image.new("RGB", (1024, 680), (24, 54, 38))
    d = ImageDraw.Draw(im)
    # Subtle chalk dust streaks
    for y in range(0, 680, 6):
        d.line((20, y, 1004, y), fill=(26 + (y % 5), 58 + (y % 4), 41), width=2)
    d.rectangle((16, 16, 1008, 664), outline=(110, 72, 42), width=18)
    d.text((64, 56), "IS HAFTE KE CASE:", fill=(246, 214, 108), font=font(56))
    d.line((64, 128, 640, 128), fill=(246, 214, 108), width=4)
    rows = [
        ("Slow Website", "||||  ||||  ||"),
        ("Missed WhatsApp", "||||  ||||  |||"),
        ("Ad Budget Barbaad", "||||  ||||  ||||"),
        ("4 Vendors Chaos", "||||  |||"),
    ]
    for i, (label, tally) in enumerate(rows):
        y = 175 + i * 112
        d.text((68, y), label, fill=(238, 240, 232), font=font(46, False))
        d.text((590, y), tally, fill=(255, 130, 120), font=font(46))
    im.save(TEX / "chalkboard.png")


def make_corkboard():
    im = Image.new("RGB", (1024, 680), (168, 124, 78))
    d = ImageDraw.Draw(im)
    d.rectangle((16, 16, 1008, 664), outline=(92, 56, 30), width=18)
    # Left notice: Gumshuda Order
    d.rectangle((64, 70, 460, 590), fill=(246, 240, 224), outline=(60, 50, 40), width=3)
    d.ellipse((248, 84, 276, 112), fill=(205, 36, 36))
    d.text((112, 134), "GUMSHUDA", fill=(195, 28, 28), font=font(52))
    d.text((100, 198), "Rs. 50,000 ORDER", fill=(28, 26, 24), font=font(36))
    d.rectangle((128, 262, 396, 440), outline=(45, 45, 45), width=4)
    d.text((168, 325), "WhatsApp", fill=(32, 138, 72), font=font(42))
    d.text((152, 378), "47 Unread!", fill=(200, 35, 35), font=font(36))
    d.text((98, 480), "Aakhri baar 11:55 PM", fill=(55, 55, 55), font=font(30, False))
    d.text((112, 520), "par dekha gaya tha", fill=(55, 55, 55), font=font(30, False))

    # Right notice: Yellow warning
    d.rectangle((530, 80, 955, 440), fill=(250, 214, 92), outline=(90, 70, 20), width=3)
    d.ellipse((728, 94, 756, 122), fill=(24, 96, 188))
    d.text((665, 145), "ALERT!", fill=(185, 22, 22), font=font(56))
    d.text((575, 232), "SLOW WEBSITE =", fill=(26, 22, 18), font=font(42))
    d.text((575, 290), "ZERO ORDERS!", fill=(26, 22, 18), font=font(42))
    d.text((575, 360), "Reply Kal Subah? NO!", fill=(155, 24, 24), font=font(34))

    # Sticky note bottom right
    d.rectangle((580, 475, 895, 615), fill=(255, 244, 152), outline=(140, 130, 70), width=2)
    d.text((608, 505), "2027 GOAL:", fill=(20, 20, 20), font=font(34))
    d.text((608, 552), "1 Smart System", fill=(18, 98, 65), font=font(34))
    im.save(TEX / "corkboard.png")


def make_clock_dial():
    im = Image.new("RGB", (1024, 1024), (248, 246, 240))
    d = ImageDraw.Draw(im)
    cx, cy = 512, 512
    # Red danger wedge from 8 to 12 o'clock
    d.pieslice((56, 56, 968, 968), start=150, end=270, fill=(224, 48, 48))
    d.ellipse((120, 120, 904, 904), fill=(248, 246, 240))
    d.pieslice((120, 120, 904, 904), start=150, end=270, fill=(235, 76, 68))
    d.ellipse((195, 195, 829, 829), fill=(248, 246, 240))
    import math
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        r0 = 385 if i % 5 == 0 else 415
        r1 = 448
        w = 8 if i % 5 == 0 else 3
        d.line((cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)), fill=(25, 25, 28), width=w)
    for num in range(1, 13):
        ang = math.radians(num * 30 - 90)
        r = 325
        txt = str(num)
        f = font(66)
        bb = d.textbbox((0, 0), txt, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text((cx + r * math.cos(ang) - tw / 2, cy + r * math.sin(ang) - th / 2 - 8), txt, fill=(20, 20, 24), font=f)
    d.text((cx - 88, cy + 120), "SECOND", fill=(70, 70, 78), font=font(40))
    im.save(TEX / "clock_dial.png")


def make_note_tex():
    # Stylized geometric ₹500 note artwork (original vector graphic)
    im = Image.new("RGB", (512, 256), (178, 192, 162))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 502, 246), outline=(92, 112, 82), width=6)
    d.rectangle((26, 26, 200, 230), fill=(154, 174, 140))
    d.text((225, 42), "Rs.500", fill=(42, 62, 40), font=font(72))
    d.text((225, 140), "AD BUDGET", fill=(58, 76, 52), font=font(34))
    d.ellipse((55, 58, 170, 173), outline=(72, 92, 64), width=5)
    d.text((74, 96), "500", fill=(52, 72, 46), font=font(52))
    im.save(TEX / "note500.png")


def make_phone_screens():
    # 1. Loading screen (sharma-store.in)
    im = Image.new("RGB", (540, 1140), (250, 249, 246))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 540, 115), fill=(240, 240, 244))
    d.rounded_rectangle((40, 32, 500, 92), radius=20, fill=(255, 255, 255), outline=(210, 210, 218), width=2)
    d.text((92, 46), "sharma-store.in", fill=(40, 42, 50), font=font(32, False))
    d.rectangle((0, 115, 195, 124), fill=(238, 108, 48))
    # Spinner ring
    import math
    cx, cy = 270, 500
    for k in range(12):
        ang = math.radians(k * 30)
        x0, y0 = cx + 52 * math.cos(ang), cy + 52 * math.sin(ang)
        x1, y1 = cx + 92 * math.cos(ang), cy + 92 * math.sin(ang)
        v = int(40 + 185 * (k / 11))
        d.line((x0, y0, x1, y1), fill=(v, v, v), width=14)
    d.text((146, 650), "Loading...", fill=(34, 34, 38), font=font(48))
    d.text((126, 720), "8 seconds...", fill=(208, 36, 36), font=font(44))
    im.save(TEX / "phone_loading.png")

    # 2. Confirmed order screen with Web Wizard
    im2 = Image.new("RGB", (540, 1140), (14, 24, 42))
    d2 = ImageDraw.Draw(im2)
    d2.rectangle((0, 0, 540, 150), fill=(22, 36, 62))
    logo = Image.open(WW_LOGO_WHITE).convert("RGBA")
    logo.thumbnail((320, 110))
    im2.paste(logo, (110, 24), logo)
    d2.rounded_rectangle((36, 200, 504, 520), radius=28, fill=(22, 138, 86))
    d2.text((130, 250), "ORDER CONFIRMED!", fill=(255, 255, 255), font=font(32))
    d2.text((92, 325), "Rs. 50,000 PAID", fill=(255, 224, 102), font=font(50))
    d2.text((88, 420), "AI Chatbot Reply: 0.4s", fill=(225, 255, 238), font=font(32))
    d2.rounded_rectangle((36, 565, 504, 820), radius=24, fill=(26, 42, 72), outline=(64, 136, 220), width=3)
    d2.text((70, 600), "WhatsApp Auto-Booked", fill=(242, 246, 255), font=font(34))
    d2.text((70, 660), "Site Load Speed: 0.8s", fill=(116, 242, 178), font=font(34))
    d2.text((70, 720), "Status: 2027 LIVE!", fill=(255, 204, 72), font=font(36))
    im2.save(TEX / "phone_confirmed.png")


def make_laptop_screens():
    # 1. Slow site exposed
    im = Image.new("RGB", (1024, 640), (245, 245, 248))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1024, 96), fill=(36, 38, 46))
    d.text((40, 26), "sharma-store.in  -  Homepage ki files", fill=(255, 255, 255), font=font(38))
    d.rounded_rectangle((40, 130, 944, 245), radius=16, fill=(255, 230, 230), outline=(218, 44, 44), width=4)
    d.text((70, 165), "showroom-video.mp4", fill=(30, 30, 34), font=font(40))
    d.text((735, 165), "25 MB!", fill=(215, 28, 28), font=font(44))
    d.rounded_rectangle((40, 275, 944, 385), radius=16, fill=(255, 240, 225), outline=(228, 120, 30), width=4)
    d.text((70, 310), "AI Chatbot / Auto Reply", fill=(30, 30, 34), font=font(38))
    d.text((740, 310), "OFF", fill=(215, 28, 28), font=font(42))
    d.rounded_rectangle((40, 420, 944, 570), radius=16, fill=(32, 34, 42))
    d.text((70, 452), "Mobile Load Time: 12 SECONDS!", fill=(255, 98, 92), font=font(42))
    d.text((70, 510), "Result: 4,000 Customers Gayab!", fill=(255, 220, 120), font=font(34))
    im.save(TEX / "laptop_slow.png")

    # 2. Web Wizard Smart System Dashboard (with official tm_logo.png)
    im2 = Image.new("RGB", (1024, 640), (14, 18, 28))
    d2 = ImageDraw.Draw(im2)
    d2.rectangle((0, 0, 1024, 120), fill=(20, 28, 44))
    logo = Image.open(WW_LOGO_WHITE).convert("RGBA")
    logo.thumbnail((340, 96))
    im2.paste(logo, (36, 14), logo)
    d2.text((430, 40), "SMART SYSTEM  •  2027 LIVE", fill=(255, 206, 74), font=font(36))
    cards = [
        ("Website Speed", "0.8 sec", (34, 198, 120)),
        ("AI Chatbot", "ONLINE", (72, 180, 255)),
        ("Live Visitors", "7 Active", (255, 190, 62)),
    ]
    for i, (title, val, col) in enumerate(cards):
        x0 = 40 + i * 320
        d2.rounded_rectangle((x0, 155, x0 + 296, 360), radius=18, fill=(24, 34, 52), outline=col, width=3)
        d2.text((x0 + 24, 185), title, fill=(195, 205, 224), font=font(30, False))
        d2.text((x0 + 24, 245), val, fill=col, font=font(52))
    d2.rounded_rectangle((40, 395, 984, 595), radius=18, fill=(18, 76, 52), outline=(48, 220, 142), width=3)
    d2.text((62, 425), "AUTO-BOOKED: Rs.50,000 Confirmed!", fill=(255, 255, 255), font=font(38))
    d2.text((70, 500), "Website + AI Bot + CRM + Ads = Ek Jagah", fill=(176, 255, 214), font=font(34))
    im2.save(TEX / "laptop_ww.png")


def make_badges():
    for name, bg, fg, txt in [
        ("tag_inspector.png", (24, 28, 34), (242, 242, 244), "INSPECTOR"),
        ("tag_vendor.png", (240, 242, 246), (26, 28, 36), "4 VENDORS"),
        ("register_cover.png", (162, 26, 34), (246, 214, 128), "SHIKAYAT\nREGISTER"),
        ("register_closed.png", (162, 26, 34), (112, 255, 162), "CASE\nCLOSED!"),
    ]:
        sz = (512, 512) if "register" in name else (512, 160)
        im = Image.new("RGB", sz, bg)
        d = ImageDraw.Draw(im)
        if "register" in name:
            d.rectangle((22, 22, 490, 490), outline=(228, 186, 92), width=10)
            d.multiline_text((90, 170), txt, fill=fg, font=font(68), align="center")
        else:
            d.rectangle((8, 8, 504, 152), outline=(210, 180, 90), width=6)
            d.text((64, 48), txt, fill=fg, font=font(64))
        im.save(TEX / name)


if __name__ == "__main__":
    make_chalkboard()
    make_corkboard()
    make_clock_dial()
    make_note_tex()
    make_phone_screens()
    make_laptop_screens()
    make_badges()
    print("Generated all textures in", TEX)
