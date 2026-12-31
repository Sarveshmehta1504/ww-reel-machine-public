#!/usr/bin/env python3
"""Upscale EEVEE frames to 1080x1920, burn crisp DhmzwdPOrpg-style captions, encode MP4, and run QC."""
import json
import pathlib
import shutil
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT_DIR = REPO / "animations" / "electronics-600"
OUT_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO))

from reelmachine.quality import run_gate  # noqa: E402

FINAL_MP4 = OUT_DIR / "Electronics-600-Tray.mp4"
COVER_JPG = OUT_DIR / "Cover.jpg"
SHEET_JPG = OUT_DIR / "Contact-Sheet.jpg"
SRT_FILE = OUT_DIR / "Subtitles.srt"
CAPTION_TXT = OUT_DIR / "Caption.txt"
CHECKS_JSON = OUT_DIR / "checks.json"


def load_font(size: int):
    hn = pathlib.Path("/System/Library/Fonts/HelveticaNeue.ttc")
    if hn.exists():
        # index 1 = Helvetica Neue Bold (has crisp native ₹ glyph!)
        return ImageFont.truetype(str(hn), size, index=1)
    kh = pathlib.Path("/System/Library/Fonts/Kohinoor.ttc")
    if kh.exists():
        return ImageFont.truetype(str(kh), size, index=3)
    return ImageFont.load_default()


def format_srt_ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    return f"{ms // 3600000:02d}:{(ms % 3600000) // 60000:02d}:{(ms % 60000) // 1000:02d},{ms % 1000:03d}"


def build_caption_chunks(timeline: list) -> list:
    """Split each line's pipe-separated short phrases evenly across its spoken window."""
    chunks = []
    for entry in timeline:
        parts = [p.strip() for p in entry["cap"].split("|") if p.strip()]
        dur = entry["end"] - entry["start"]
        weights = [max(1, len(p.replace("*", ""))) for p in parts]
        wsum = float(sum(weights))
        t0 = entry["start"]
        for p, w in zip(parts, weights):
            pd = dur * (w / wsum)
            chunks.append({"start": t0, "end": t0 + pd, "text": p, "speaker": entry["speaker"]})
            t0 += pd
    return chunks


def draw_rich_caption(img_rgb: np.ndarray, text: str, f_main, f_tag) -> np.ndarray:
    """Draw bold crisp white caption with thin dark outline & warm gold highlights (*word*)."""
    pil = Image.fromarray(img_rgb)
    d = ImageDraw.Draw(pil)

    # Parse *highlight* segments cleanly
    segs = []
    cur = ""
    hi = False
    for ch in text:
        if ch == "*":
            if cur:
                segs.append((cur, hi))
                cur = ""
            hi = not hi
        else:
            cur += ch
    if cur:
        segs.append((cur, hi))

    # Measure total width
    total_w = 0
    widths = []
    for s, _ in segs:
        bb = d.textbbox((0, 0), s, font=f_main, stroke_width=7)
        w = bb[2] - bb[0]
        widths.append(w)
        total_w += w

    # Subtle bottom-third placement matching DhmzwdPOrpg (y ~ 1180 on 1920 tall frame!)
    x = (1080 - total_w) / 2
    y = 1175
    for (s, is_hi), w in zip(segs, widths):
        fill = (255, 224, 72) if is_hi else (255, 255, 255)
        # Soft drop shadow
        d.text((x + 3, y + 5), s, font=f_main, fill=(10, 10, 14), stroke_width=8, stroke_fill=(10, 10, 14))
        # Crisp foreground text
        d.text((x, y), s, font=f_main, fill=fill, stroke_width=7, stroke_fill=(18, 18, 22))
        x += w

    # Tiny subtle top-left handle badge (like @business_economist in DhmzwdPOrpg)
    d.text((44, 62), "@electronics.economics", font=f_tag, fill=(245, 245, 245), stroke_width=3, stroke_fill=(14, 14, 18))
    return np.asarray(pil)


def main():
    meta = json.loads((HERE / "timeline.json").read_text())
    fps = int(meta["fps"])
    total_f = int(meta["total_frames"])
    timeline = meta["timeline"]
    chunks = build_caption_chunks(timeline)

    # Write SRT
    srt_lines = []
    for i, c in enumerate(chunks, 1):
        srt_lines.append(f"{i}\n{format_srt_ts(c['start'])} --> {format_srt_ts(c['end'])}\n{c['text'].replace('*', '')}\n")
    SRT_FILE.write_text("\n".join(srt_lines), encoding="utf-8")

    # Write Instagram post caption
    CAPTION_TXT.write_text(
        "He spent ₹600 and tripled his electronics shop income 🤯\n\n"
        "Two mobile shops on the same street. Same phones. Same MRP.\n"
        "Karan spent ₹8 lakh on neon lights, locked glass towers and a FLAT ₹2,000 OFF board.\n"
        "Suresh spent just ₹600 on 3 velvet trays and one tiny sign: \"TRY IT 60 SEC.\"\n\n"
        "As long as a phone sits behind locked glass, it belongs to the shop. "
        "The moment you hold it for 60 seconds with zero pressure, your brain treats it as yours. "
        "That is the Endowment Effect.\n\n"
        "Simple maths (illustrative story):\n"
        "- Before: 3 buyers a day\n"
        "- After: 9 buyers a day (plus high-margin accessories!)\n"
        "- 9 x ₹20,000 avg bill = ₹1,80,000/day sales\n"
        "- Blended profit ~₹1,000/buyer = ₹9,000/day\n"
        "- About ₹2,70,000/month gross profit (before rent, staff, and EMI costs)\n\n"
        "Would you try this in your business? Comment \"TRAY\" below!\n\n"
        "#BusinessStory #ElectronicsBusiness #RetailPsychology #MarketingTips #SmallBusinessIndia #EndowmentEffect\n",
        encoding="utf-8",
    )

    f_main = load_font(62)
    f_tag = load_font(28)

    raw_dir = HERE / "frames"
    # Stream directly into FFmpeg libx264 pipe (fast, zero disk waste for graded PNGs!)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(fps), "-i", "-",
        "-i", str(HERE / "mix.wav"),
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(FINAL_MP4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    # Precompute sample frames for Contact Sheet
    sample_indices = set(int(round(1 + i * (total_f - 1) / 15.0)) for i in range(16))
    samples = {}
    cover_frame = min(total_f, int(round(timeline[0]["start"] * fps + 48)))

    chunk_i = 0
    last_bgr = None
    for f in range(1, total_f + 1):
        p = raw_dir / f"{f:04d}.jpg"
        if not p.exists():
            # Frame rendered on twos: reuse odd frame cleanly
            odd = raw_dir / f"{max(1, f - 1):04d}.jpg"
            p = odd
        bgr = cv2.imread(str(p)) if p.exists() else last_bgr
        if bgr is None:
            raise RuntimeError(f"Missing frame {f} and no prior frame")
        last_bgr = bgr
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        if rgb.shape[1] != 1080 or rgb.shape[0] != 1920:
            rgb = cv2.resize(rgb, (1080, 1920), interpolation=cv2.INTER_CUBIC)
            # Gentle crisp sharpen after upscale
            blur = cv2.GaussianBlur(rgb, (0, 0), 1.0)
            rgb = cv2.addWeighted(rgb, 1.18, blur, -0.18, 0)

        t_sec = (f - 1) / fps
        while chunk_i < len(chunks) and t_sec > chunks[chunk_i]["end"]:
            chunk_i += 1
        active_txt = ""
        if chunk_i < len(chunks) and chunks[chunk_i]["start"] <= t_sec <= chunks[chunk_i]["end"]:
            active_txt = chunks[chunk_i]["text"]

        if active_txt:
            rgb = draw_rich_caption(rgb, active_txt, f_main, f_tag)
        else:
            rgb = draw_rich_caption(rgb, "", f_main, f_tag)

        proc.stdin.write(rgb.tobytes())
        if f in sample_indices:
            samples[f] = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), (270, 480), interpolation=cv2.INTER_AREA)
        if f == cover_frame:
            cv2.imwrite(str(COVER_JPG), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), [int(cv2.IMWRITE_JPEG_QUALITY), 94])

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg encode failed with code {rc}")

    # Save 4x4 contact sheet
    keys = sorted(samples.keys())[:16]
    rows = [np.hstack([samples[keys[r * 4 + c]] for c in range(4)]) for r in range(4)]
    cv2.imwrite(str(SHEET_JPG), np.vstack(rows), [int(cv2.IMWRITE_JPEG_QUALITY), 92])

    # Run full decode check
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(FINAL_MP4), "-f", "null", "-"], check=True)

    # Probe media details + Reel Machine quality gate with episode duration window
    dur = meta["duration"]
    settings = {"min_duration_sec": max(10, int(dur - 5)), "max_duration_sec": int(dur + 10)}
    gate = run_gate(FINAL_MP4, settings=settings)
    CHECKS_JSON.write_text(json.dumps(gate, indent=2))
    print(f"FINAL: {FINAL_MP4}")
    print(f"QC pass={gate.get('pass')} failed={gate.get('failed', [])}")


if __name__ == "__main__":
    main()
