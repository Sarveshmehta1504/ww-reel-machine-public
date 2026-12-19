#!/usr/bin/env python3
"""Render Instagram Reels / TikTok / YouTube Shorts safe-zone UI overlay check."""
import argparse, pathlib, subprocess
from PIL import Image, ImageDraw


def check_safezone(mp4_or_img, out_img, at_sec=2.0):
    p = pathlib.Path(mp4_or_img)
    out = pathlib.Path(out_img)
    out.parent.mkdir(parents=True, exist_ok=True)
    if p.suffix.lower() in ('.mp4', '.mov', '.webm'):
        subprocess.run([
            'ffmpeg', '-y', '-v', 'error', '-ss', str(at_sec), '-i', str(p), '-frames:v', '1', str(out)
        ], check=True)
        im = Image.open(out).convert('RGBA')
    else:
        im = Image.open(p).convert('RGBA')

    im = im.resize((1080, 1920), Image.LANCZOS)
    ov = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Danger zones: top bar (0..220), right action column (920..1080, 950..1620), bottom IG caption UI (1560..1920)
    d.rectangle((0, 0, 1080, 210), fill=(255, 60, 60, 55), outline=(255, 60, 60, 200), width=3)
    d.rectangle((910, 950, 1080, 1620), fill=(255, 60, 60, 55), outline=(255, 60, 60, 200), width=3)
    d.rectangle((0, 1580, 1080, 1920), fill=(255, 60, 60, 55), outline=(255, 60, 60, 200), width=3)
    # Safe center box
    d.rectangle((48, 220, 900, 1560), outline=(40, 220, 110, 220), width=4)
    Image.alpha_composite(im, ov).convert('RGB').save(out, quality=90)
    return str(out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('input')
    ap.add_argument('output')
    ap.add_argument('--sec', type=float, default=2.0)
    a = ap.parse_args()
    print(check_safezone(a.input, a.output, a.sec))
