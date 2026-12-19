#!/usr/bin/env python3
"""Generate a crisp 1080x1920 Reel cover image with dual logos and bold title."""
import argparse, json, pathlib, sys
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import render_client as rc


def build_cover(title, out_path, client_slug='krishna-jewellers', bg_image=None):
    cfg = json.loads((ROOT / 'clients' / client_slug / 'client.json').read_text())
    pal = {k: tuple(v) for k, v in cfg['palette'].items()}
    f_prim, f_fall = cfg['fonts']['primary'], cfg['fonts']['fallback']

    b = rc.make_bg(pal['ivory'], (235, 225, 205), pal['gold'])
    if bg_image and pathlib.Path(bg_image).exists():
        im = Image.open(bg_image).convert('RGBA')
        im.thumbnail((880, 880), Image.LANCZOS)
        b.paste(im, ((1080 - im.width) // 2, 760), im)

    d = ImageDraw.Draw(b)
    # Prominent dual logos at top
    lgs = [rc._load_logo_rgba(lp, 120) for lp in cfg['logos']]
    if len(lgs) >= 2:
        d.rounded_rectangle((70, 90, 1010, 260), 28, fill=(255, 253, 248, 250), outline=(*pal['gold'], 255), width=4)
        d.line((540, 110, 540, 240), fill=(*pal['gold'], 220), width=3)
        b.paste(lgs[0], (290 - lgs[0].width // 2, 175 - lgs[0].height // 2), lgs[0])
        b.paste(lgs[1], (790 - lgs[1].width // 2, 175 - lgs[1].height // 2), lgs[1])

    # Bold center title pill
    d.rounded_rectangle((80, 340, 1000, 680), 32, fill=(*pal['maroon'], 248), outline=(*pal['gold'], 255), width=5)
    rc.draw_mixed(d, (540, 510), title, 64, (255, 248, 232, 255), f_prim, f_fall, anchor='mm')

    out = pathlib.Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    b.convert('RGB').save(out, quality=92)
    return str(out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('title')
    ap.add_argument('output')
    ap.add_argument('--client', default='krishna-jewellers')
    ap.add_argument('--bg', default='')
    a = ap.parse_args()
    print(build_cover(a.title, a.output, a.client, a.bg or None))
