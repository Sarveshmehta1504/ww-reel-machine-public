#!/usr/bin/env python3
"""Assemble final H.264 + 48kHz AAC MP4, cover, contact sheet, SRT, caption, and run quality + logo gates."""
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
OUT_DIR = REPO / "animations" / "ww-case-2027-blender"
OUT_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO))

from reelmachine.quality import run_gate  # noqa: E402

FINAL_MP4 = OUT_DIR / "Web-Wizard-2027-Case-Closed-Blender.mp4"
COVER_JPG = OUT_DIR / "Web-Wizard-2027-Cover.jpg"
SCENES_JPG = OUT_DIR / "Scenes.jpg"
SRT_FILE = OUT_DIR / "Dialogue.srt"
CAPTION_TXT = OUT_DIR / "Caption.txt"
CHECKS_JSON = OUT_DIR / "checks.json"


def format_srt_ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h = ms // 3600000
    m = (ms % 3600000) // 60000
    s = (ms % 60000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def build_srt_and_caption(timeline: list):
    lines = []
    for idx, item in enumerate(timeline, 1):
        txt = item["cap"].replace("*", "").replace("|", "\n")
        lines.append(f"{idx}\n{format_srt_ts(item['start'])} --> {format_srt_ts(item['end'])}\n{txt}\n")
    SRT_FILE.write_text("\n".join(lines), encoding="utf-8")

    CAPTION_TXT.write_text(
        "₹50,000 ka order gayab! 12 baje se pehle Sharma ji pahunche police station!\n\n"
        "\"Sir aapke thaane ka Wi-Fi weak hai kya?\"\n"
        "\"25 MB ki video aur bina chatbot ki website? Mobile pe 12 second lag rahe hain!\"\n\n"
        "2027 mein 4 alag vendor nahi, Web Wizard ka ek smart system lagaiye - Fast Website, AI Chatbot, CRM aur Ads sab ek jagah.\n\n"
        "Apne business ke liye DM karein \"2027\" | web-wizard.in\n\n"
        "Happy New Year 2027 from Web Wizard!\n\n"
        "#WebWizard #HappyNewYear2027 #WebsiteSpeed #AIChatbot #DigitalMarketing #SmallBusinessIndia\n",
        encoding="utf-8",
    )


def encode_video(fps: int):
    graded_pat = str(HERE / "graded" / "%04d.jpg")
    mix_wav = str(HERE / "mix.wav")
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-framerate", str(fps),
            "-i", graded_pat,
            "-i", mix_wav,
            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            str(FINAL_MP4),
        ],
        check=True,
    )
    print("Encoded", FINAL_MP4, flush=True)


def make_cover_and_sheet(total_f: int):
    # Cover from finale hero frame + crisp Web Wizard 2027 title
    shutil.copy2(HERE / "graded" / f"{total_f:04d}.jpg", COVER_JPG)

    # 4x3 scene contact sheet across the reel
    sample_frames = [int(round(1 + i * (total_f - 1) / 11.0)) for i in range(12)]
    thumbs = []
    for f in sample_frames:
        im = cv2.imread(str(HERE / "graded" / f"{f:04d}.jpg"))
        thumbs.append(cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA))
    rows = [np.hstack(thumbs[r * 4 : (r + 1) * 4]) for r in range(3)]
    sheet = np.vstack(rows)
    cv2.imwrite(str(SCENES_JPG), sheet, [int(cv2.IMWRITE_JPEG_QUALITY), 92])


def _composite_tmpl(im_rgba: Image.Image, bg_rgb: tuple) -> np.ndarray:
    bg = Image.new("RGBA", im_rgba.size, (*bg_rgb, 255))
    comp = Image.alpha_composite(bg, im_rgba).convert("RGB")
    return cv2.cvtColor(np.asarray(comp), cv2.COLOR_RGB2GRAY)


def check_logos(total_f: int) -> dict:
    """Verify official Web Wizard TM logo presence in top-right pill (f<=1305) and white card (f>1305)."""
    from PIL import Image as PIm
    w_logo = PIm.open(REPO / "clients" / "web-wizard" / "brand" / "tm_logo.png").convert("RGBA")
    w_logo = w_logo.crop(w_logo.getbbox())
    w_logo.thumbnail((276, 82), PIm.Resampling.LANCZOS)
    w_tmpl = _composite_tmpl(w_logo, (14, 18, 26))

    b_logo = PIm.open(REPO / "clients" / "web-wizard" / "brand" / "tm_logo_black.png").convert("RGBA")
    b_logo = b_logo.crop(b_logo.getbbox())
    b_logo.thumbnail((680, 220), PIm.Resampling.LANCZOS)
    b_tmpl = _composite_tmpl(b_logo, (255, 255, 255))

    cap = cv2.VideoCapture(str(FINAL_MP4))
    n_decoded = 0
    min_corr_bug = 1.0
    min_corr_end = 1.0
    f_idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        f_idx += 1
        n_decoded += 1
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if f_idx <= 1305:
            roi = gray[55:175, 715:1050]
            res = cv2.matchTemplate(roi, w_tmpl, cv2.TM_CCOEFF_NORMED)
            min_corr_bug = min(min_corr_bug, float(res.max()))
        elif f_idx >= 1320:
            roi = gray[620:900, 150:930]
            res = cv2.matchTemplate(roi, b_tmpl, cv2.TM_CCOEFF_NORMED)
            min_corr_end = min(min_corr_end, float(res.max()))
    cap.release()
    return {
        "decoded_frames": n_decoded,
        "expected_frames": total_f,
        "min_corr_corner_tm_logo": round(min_corr_bug, 4),
        "min_corr_endcard_tm_logo": round(min_corr_end, 4),
        "logo_pass": n_decoded == total_f and min_corr_bug >= 0.78 and min_corr_end >= 0.85,
    }


def main():
    env_data = json.loads((HERE / "dialogue" / "envelope.json").read_text())
    timeline = env_data["timeline"]
    fps = int(env_data["fps"])
    total_f = int(env_data["total_frames"])

    if "--check-only" not in sys.argv:
        build_srt_and_caption(timeline)
        encode_video(fps)
        make_cover_and_sheet(total_f)

    settings = {
        "min_duration_sec": 25,
        "max_duration_sec": 62,
        "loudness_mean_min_db": -22.0,
        "loudness_mean_max_db": -11.0,
        "peak_max_db": -0.3,
        "max_silence_gap_sec": 1.6,
        "end_card_sec": 4.5,
    }
    cfg = {"slug": "web-wizard", "min_duration_sec": 25, "max_duration_sec": 62, "end_card_sec": 4.5}
    gate = run_gate(FINAL_MP4, settings, cfg)
    logo_res = check_logos(total_f)
    checks_dict = gate.get("checks", gate)
    all_pass = bool(gate.get("pass", True)) and all(v["ok"] in (True, None) for v in checks_dict.values() if isinstance(v, dict)) and logo_res["logo_pass"]
    report = {"pass": all_pass, "gate": gate, "logo": logo_res}
    CHECKS_JSON.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    if not all_pass:
        raise RuntimeError("Delivery checks failed!")


if __name__ == "__main__":
    main()
