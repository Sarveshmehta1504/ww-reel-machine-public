#!/usr/bin/env python3
"""Composite cleaned Google Flow 9:16 Pixar 3D clips + ElevenLabs Account 2 voiceover
+ Whisper-aligned yellow/white word-by-word PIL captions -> web-wizard_reel_2_r1.mp4.
"""
from __future__ import annotations

import json
import pathlib
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJ = ROOT / "runs" / "boris-3d" / "web-wizard-reel-2"
CLIPS_DIR = PROJ / "flow_clips"
OUT_DIR = PROJ / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def build_cta_overlay(out_png: pathlib.Path) -> Image.Image:
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    font_path = "/path/to/user/Library/Fonts/Inter-Bold.otf"
    f_big = ImageFont.truetype(font_path, 46)
    f_sub = ImageFont.truetype(font_path, 38)
    d.rounded_rectangle([90, 140, 990, 275], radius=32, fill=(15, 23, 42, 230), outline=(255, 214, 10, 255), width=4)
    d.text((540, 208), "WEB WIZARD   |   @web_wizard.in", font=f_sub, fill=(255, 214, 10, 255), anchor="mm")
    d.rounded_rectangle([160, 305, 920, 425], radius=28, fill=(255, 214, 10, 245))
    d.text((540, 365), 'COMMENT "SCALE" FOR DEMO', font=f_big, fill=(15, 23, 42, 255), anchor="mm")
    im.save(out_png)
    return im


def render_caption_rgba(chunk: list[dict], active_idx: int, font: ImageFont.FreeTypeFont) -> Image.Image:
    im = Image.new("RGBA", (1080, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    space = 22
    widths = [d.textlength(w["w"], font=font) for w in chunk]
    total_w = sum(widths) + space * (len(chunk) - 1)
    x = (1080 - total_w) / 2.0
    y = 110
    for i, w in enumerate(chunk):
        fill = (255, 214, 10, 255) if i == active_idx else (255, 255, 255, 255)
        d.text(
            (x, y),
            w["w"],
            font=font,
            fill=fill,
            anchor="lm",
            stroke_width=8,
            stroke_fill=(0, 0, 0, 240),
        )
        x += widths[i] + space
    return im


def main() -> None:
    vo_wav = PROJ / "audio" / "voice_el2.wav"
    words_json = PROJ / "audio" / "aligned_words_el2.json"
    words = json.loads(words_json.read_text(encoding="utf-8"))
    cta_png = OUT_DIR / "cta_overlay.png"
    build_cta_overlay(cta_png)

    vo_dur = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(vo_wav)],
            text=True,
        ).strip()
    )
    total_dur = round(vo_dur + 0.6, 2)

    c1 = CLIPS_DIR / "clip1_clean.mp4"
    c2 = CLIPS_DIR / "clip2_clean.mp4"
    c3 = CLIPS_DIR / "clip3_clean.mp4"
    c4 = CLIPS_DIR / "clip4_clean.mp4"

    base_mp4 = OUT_DIR / "base_stitched.mp4"
    out_mp4 = OUT_DIR / "web-wizard_reel_2_r1.mp4"

    # Step 1: Stitch 4 cleaned Flow clips + finale with CTA banner + normalized audio
    filter_complex = (
        "[0:v]split=2[v0in][v4in];"
        "[v0in]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setpts=1.10*(PTS-STARTPTS),fps=30[v0];"
        "[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setpts=1.10*(PTS-STARTPTS),fps=30[v1];"
        "[2:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setpts=1.10*(PTS-STARTPTS),fps=30[v2];"
        "[3:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setpts=1.10*(PTS-STARTPTS),fps=30[v3];"
        "[v4in]trim=start=0.5:end=11.0,setpts=PTS-STARTPTS,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30[v4base];"
        "[v4base][5:v]overlay=0:0:shortest=1[v4];"
        "[v0][v1][v2][v3][v4]concat=n=5:v=1:a=0[vcat];"
        f"[vcat]trim=duration={total_dur},setpts=PTS-STARTPTS[vout];"
        "[0:a]atrim=duration=12,asetpts=PTS-STARTPTS[a0];"
        "[1:a]atrim=duration=12,asetpts=PTS-STARTPTS[a1];"
        "[2:a]atrim=duration=12,asetpts=PTS-STARTPTS[a2];"
        "[3:a]atrim=duration=15,asetpts=PTS-STARTPTS[a3];"
        "[a0][a1][a2][a3]concat=n=4:v=0:a=1,volume=0.12[amb];"
        f"[4:a]apad=whole_dur={total_dur}[vo];"
        "[vo][amb]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
    )

    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-y",
            "-i", str(c1), "-i", str(c2), "-i", str(c3), "-i", str(c4), "-i", str(vo_wav), "-loop", "1", "-i", str(cta_png),
            "-filter_complex", filter_complex,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-t", str(total_dur),
            str(base_mp4),
        ],
        check=True,
    )

    # Step 2: Pre-render unique caption overlays and composite onto base_stitched.mp4
    font = ImageFont.truetype("/path/to/user/Library/Fonts/Inter-Bold.otf", 64)
    cap_cache: dict[tuple[int, int], tuple[np.ndarray, np.ndarray]] = {}
    for g in range(0, len(words), 3):
        chunk = words[g : g + 3]
        for ai in range(len(chunk)):
            rgba = np.array(render_caption_rgba(chunk, ai, font))
            alpha = (rgba[:, :, 3:4].astype(np.float32)) / 255.0
            bgr = cv2.cvtColor(rgba[:, :, :3], cv2.COLOR_RGB2BGR).astype(np.float32)
            cap_cache[(g, ai)] = (bgr, alpha)

    cap = cv2.VideoCapture(str(base_mp4))
    enc = subprocess.Popen(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "pipe:0",
            "-i", str(base_mp4),
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-movflags", "+faststart",
            str(out_mp4),
        ],
        stdin=subprocess.PIPE,
    )

    frame_idx = 0
    w_idx = 0
    y0, y1 = 1390, 1610
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t = frame_idx / 30.0
        while w_idx + 1 < len(words) and words[w_idx]["e"] < t:
            w_idx += 1
        if w_idx < len(words) and words[w_idx]["s"] <= t <= words[w_idx]["e"] + 0.15:
            g = (w_idx // 3) * 3
            ai = w_idx - g
            bgr, alpha = cap_cache[(g, ai)]
            roi = frame[y0:y1, :, :].astype(np.float32)
            frame[y0:y1, :, :] = (bgr * alpha + roi * (1.0 - alpha)).astype(np.uint8)
        enc.stdin.write(frame.tobytes())
        frame_idx += 1

    enc.stdin.close()
    enc.wait()
    cap.release()
    if enc.returncode != 0:
        raise RuntimeError(f"ffmpeg caption encode failed with {enc.returncode}")
    base_mp4.unlink(missing_ok=True)
    print(f"DONE: {out_mp4} ({frame_idx} frames)")


if __name__ == "__main__":
    main()
