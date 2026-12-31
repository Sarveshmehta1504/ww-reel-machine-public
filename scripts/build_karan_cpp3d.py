#!/usr/bin/env python3
"""Render the 66s C++20 3D Karan Showroom reel + ElevenLabs Account 2 voiceover ONLY
+ dark-glass yellow/white word-by-word captions & shot headline pills -> web-wizard_reel_2_r3.mp4.
"""
from __future__ import annotations

import json
import pathlib
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "runs" / "cpp3d_karan"
OUT = WORK / "out"
OUT.mkdir(parents=True, exist_ok=True)

CPP_BIN = WORK / "karan_showroom"
VO_WAV = ROOT / "runs" / "boris-3d" / "web-wizard-reel-2" / "audio" / "voice_el2.wav"
WORDS_JSON = ROOT / "runs" / "boris-3d" / "web-wizard-reel-2" / "audio" / "aligned_words_el2.json"
FONT_PATH = "/path/to/user/Library/Fonts/Inter-Bold.otf"

SHOT_BADGES = [
    (0.0, 7.9, "KARAN SHOWROOM", "NO STOCK • 200 PARCELS/DAY"),
    (7.9, 17.1, "KHAALI DUKAAN?", '"NAUKRI DHOONDH LE!"'),
    (17.1, 28.1, "THE EPIPHANY", "12 SHOPS • ONE NETWORK"),
    (28.1, 39.6, "AUTOMATED SYSTEM", "APP + WHATSAPP AI + CRM"),
    (39.6, 54.2, "LIVE PROOF", "RS 12,000 / DAY PROFIT"),
    (54.2, 66.5, "WEB WIZARD | @web_wizard.in", 'COMMENT "SCALE" FOR DEMO'),
]


def make_badge_rgba(title: str, sub: str, f_t: ImageFont.FreeTypeFont, f_s: ImageFont.FreeTypeFont) -> Image.Image:
    im = Image.new("RGBA", (1080, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([140, 26, 940, 118], radius=28, fill=(15, 23, 42, 225), outline=(255, 214, 10, 255), width=3)
    d.text((540, 72), title, font=f_t, fill=(255, 214, 10, 255), anchor="mm")
    if sub:
        d.rounded_rectangle([180, 134, 900, 222], radius=22, fill=(255, 214, 10, 240))
        d.text((540, 178), sub, font=f_s, fill=(15, 23, 42, 255), anchor="mm")
    return im


def make_caption_rgba(chunk: list[dict], active_i: int, font: ImageFont.FreeTypeFont) -> Image.Image:
    im = Image.new("RGBA", (1080, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    space = 20
    widths = [d.textlength(w["w"], font=font) for w in chunk]
    total_w = sum(widths) + space * (len(chunk) - 1)
    pad_x = 38
    bx0 = max(36, int((1080 - total_w) / 2 - pad_x))
    bx1 = min(1044, int((1080 + total_w) / 2 + pad_x))
    d.rounded_rectangle([bx0, 42, bx1, 158], radius=26, fill=(12, 18, 30, 215), outline=(255, 255, 255, 50), width=2)
    x = (1080 - total_w) / 2.0
    for i, w in enumerate(chunk):
        col = (255, 214, 10, 255) if i == active_i else (255, 255, 255, 255)
        d.text((x, 100), w["w"], font=font, fill=col, anchor="lm")
        x += widths[i] + space
    return im


def main() -> None:
    fps_cpp = 24
    dur = 66.0
    n_frames = int(round(dur * fps_cpp))
    out_mp4 = OUT / "web-wizard_reel_2_r3.mp4"

    words = json.loads(WORDS_JSON.read_text(encoding="utf-8"))
    f_title = ImageFont.truetype(FONT_PATH, 38)
    f_sub = ImageFont.truetype(FONT_PATH, 36)
    f_cap = ImageFont.truetype(FONT_PATH, 50)

    badge_cache = [make_badge_rgba(t, s, f_title, f_sub) for (_, _, t, s) in SHOT_BADGES]
    cap_cache: dict[tuple[int, int], Image.Image] = {}
    for g in range(0, len(words), 3):
        ch = words[g : g + 3]
        for ai in range(len(ch)):
            cap_cache[(g, ai)] = make_caption_rgba(ch, ai, f_cap)

    cpp_proc = subprocess.Popen(
        [str(CPP_BIN), "540", "960", "0", str(n_frames)],
        stdout=subprocess.PIPE,
    )
    ff_proc = subprocess.Popen(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(fps_cpp), "-i", "pipe:0",
            "-i", str(VO_WAV),
            "-filter_complex", f"[1:a]apad=whole_dur={dur},loudnorm=I=-14:TP=-1.5:LRA=11[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-vf", "fps=30",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
            "-t", str(dur),
            str(out_mp4),
        ],
        stdin=subprocess.PIPE,
    )

    frame_bytes = 540 * 960 * 3
    w_idx = 0
    assert cpp_proc.stdout is not None and ff_proc.stdin is not None
    for f in range(n_frames):
        raw = cpp_proc.stdout.read(frame_bytes)
        if len(raw) < frame_bytes:
            break
        t = f / float(fps_cpp)
        im = Image.frombytes("RGB", (540, 960), raw).resize((1080, 1920), Image.Resampling.LANCZOS)

        # Badge overlay
        for bi, (s0, s1, _, _) in enumerate(SHOT_BADGES):
            if s0 <= t < s1:
                b = badge_cache[bi]
                im.paste(b, (0, 75), b)
                break

        # Caption overlay
        while w_idx + 1 < len(words) and words[w_idx]["e"] < t:
            w_idx += 1
        if w_idx < len(words) and words[w_idx]["s"] <= t <= words[w_idx]["e"] + 0.18:
            g = (w_idx // 3) * 3
            ai = w_idx - g
            cp = cap_cache[(g, ai)]
            im.paste(cp, (0, 1460), cp)

        ff_proc.stdin.write(im.tobytes())
        if f % 240 == 0:
            print(f"frame {f}/{n_frames} ({t:.1f}s)", flush=True)

    ff_proc.stdin.close()
    cpp_proc.wait()
    ff_proc.wait()
    if ff_proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {ff_proc.returncode}")
    print("DONE:", out_mp4)


if __name__ == "__main__":
    main()
