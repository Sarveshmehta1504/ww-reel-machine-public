#!/usr/bin/env python3
"""Half-screen Reel Style: Top half = animated graphic/product acting out the line; Bottom half = footage/portrait."""
import argparse, json, pathlib, subprocess, sys
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
import render_client as rc


def render_halfscreen(top_img, bottom_mp4_or_img, title, out_mp4, duration=6.0, client_slug='krishna-jewellers'):
    cfg = json.loads((ROOT / 'clients' / client_slug / 'client.json').read_text())
    pal = {k: tuple(v) for k, v in cfg['palette'].items()}
    f_prim, f_fall = cfg['fonts']['primary'], cfg['fonts']['fallback']

    # Build top graphic plate (1080x960) with dual-logo header + title + product/graphic
    top = rc.make_bg(pal['ivory'], (235, 226, 208), pal['gold']).crop((0, 0, 1080, 960))
    lgs = [rc._load_logo_rgba(lp, 84) for lp in cfg['logos']]
    d = ImageDraw.Draw(top)
    if len(lgs) >= 2:
        d.rounded_rectangle((70, 30, 1010, 146), 24, fill=(255, 253, 248, 250), outline=(*pal['gold'], 255), width=4)
        d.line((540, 44, 540, 132), fill=(*pal['gold'], 220), width=2)
        top.paste(lgs[0], (290 - lgs[0].width // 2, 88 - lgs[0].height // 2), lgs[0])
        top.paste(lgs[1], (790 - lgs[1].width // 2, 88 - lgs[1].height // 2), lgs[1])
    rc.draw_mixed(d, (540, 200), title, 48, (*pal['maroon'], 255), f_prim, f_fall, anchor='mm')

    if top_img and pathlib.Path(top_img).exists():
        ti = Image.open(top_img).convert('RGBA')
        ti.thumbnail((660, 660), Image.LANCZOS)
        top.paste(ti, ((1080 - ti.width) // 2, 260), ti)

    top_png = pathlib.Path(out_mp4).with_suffix('.top.png')
    top_png.parent.mkdir(parents=True, exist_ok=True)
    top.convert('RGB').save(top_png)

    bp = pathlib.Path(bottom_mp4_or_img)
    is_vid = bp.suffix.lower() in ('.mp4', '.mov', '.webm')
    cmd = ['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', str(duration), '-i', str(top_png)]
    if is_vid:
        cmd += ['-stream_loop', '-1', '-t', str(duration), '-i', str(bp)]
    else:
        cmd += ['-loop', '1', '-t', str(duration), '-i', str(bp)]
    cmd += [
        '-filter_complex', '[1:v]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960[bot];[0:v][bot]vstack=inputs=2[v]',
        '-map', '[v]', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', str(out_mp4)
    ]
    subprocess.run(cmd, check=True)
    top_png.unlink(missing_ok=True)
    return str(out_mp4)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--top', required=True)
    ap.add_argument('--bottom', required=True)
    ap.add_argument('--title', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--dur', type=float, default=6.0)
    a = ap.parse_args()
    print(render_halfscreen(a.top, a.bottom, a.title, a.out, a.dur))
