#!/usr/bin/env python3
"""Render the full 648-frame (27s @ 24fps) @steamedstartup C++20 3D episode + edge-tts + overlays."""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from reelmachine import quality as qual_mod
from reelmachine.config import load_client, load_settings
from reelmachine.util import write_json

WORK = ROOT / "runs" / "cpp3d_steamed"
CPP_BIN = WORK / "steamed_episode"

SCENES: list[dict[str, Any]] = [
    {
        "id": 1,
        "speaker": "ROHAN",
        "vo": "Chaar sau online orders aaye, par profit zero nikla, aur Sharma ji ne rent double kar diya!",
        "cap": "400 orders aaye... par profit ZERO, aur rent double!",
        "start": 0.0,
        "end": 5.5,
    },
    {
        "id": 2,
        "speaker": "ROHAN",
        "vo": "Pichle episode pe aapne comment kiya, delivery app chhodo aur khud ka QR store kholo!",
        "cap": "Delivery app chhodo, khud ka QR store kholo!",
        "start": 5.5,
        "end": 10.5,
    },
    {
        "id": 3,
        "speaker": "SHARMA JI",
        "vo": "Kyunki har order pe athais percent app commission aur double rent ke baad jeb mein kuch nahi bachta!",
        "cap": "28% app fee + double rent = jeb khali!",
        "start": 10.5,
        "end": 16.0,
    },
    {
        "id": 4,
        "speaker": "ROHAN",
        "vo": "Ab Web Wizard ke direct QR store se zero commission pe poore shehar mein seedhe orders aayenge!",
        "cap": "Zero commission! Seedhe direct orders!",
        "start": 16.0,
        "end": 21.5,
    },
    {
        "id": 5,
        "speaker": "ROHAN",
        "vo": "Agle episode mein Rohan kya kare? App pe ruke ya apna QR store khole? Comment mein vote karo!",
        "cap": "A: 28% App Fee  ya  B: Own QR Store? Vote karo!",
        "start": 21.5,
        "end": 27.0,
    },
]


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for c in [
        "/path/to/user/Library/Fonts/Inter-Bold.otf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def _render_cpp_648() -> Path:
    cpp_mp4 = WORK / "cpp_648.mp4"
    if cpp_mp4.exists() and cpp_mp4.stat().st_size > 200_000:
        return cpp_mp4
    tmp = WORK / ".cpp_648_tmp.mp4"
    with subprocess.Popen([str(CPP_BIN), "540", "960", "0", "648"], stdout=subprocess.PIPE, cwd=str(WORK)) as proc:
        assert proc.stdout is not None
        ff = subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "540x960", "-framerate", "24",
                "-i", "pipe:0",
                "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p",
                "-c:v", "libx264", "-preset", "fast", "-crf", "16",
                "-movflags", "+faststart", str(tmp),
            ],
            stdin=proc.stdout,
            check=False,
        )
        proc.stdout.close()
        rc = proc.wait()
        if rc != 0 or ff.returncode != 0:
            raise RuntimeError(f"C++ render failed rc={rc} ff={ff.returncode}")
    tmp.replace(cpp_mp4)
    return cpp_mp4


def _build_audio(voice: str = "Ayush M", account: int | None = None, force_audio: bool = False) -> tuple[Path, list[dict[str, Any]]]:
    """Generate per-scene voiceover using ElevenLabs Web (eleven_web.py) ONLY."""
    adir = WORK / "audio"
    if account is not None:
        adir /= f"account_{account}"
    adir.mkdir(parents=True, exist_ok=True)
    sr = 48000
    total_samples = int(27.0 * sr)
    track = np.zeros(total_samples, dtype=np.float32)

    timings: list[dict[str, Any]] = []
    for sc in SCENES:
        idx = sc["id"]
        mp3_p = adir / f"scene_{idx}_eleven.mp3"
        wav_p = adir / f"scene_{idx}_eleven_48k.wav"
        if force_audio or not wav_p.exists():
            if force_audio or not mp3_p.exists():
                cmd = [
                    "python3", str(ROOT / "eleven_web.py"),
                    "speak", sc["vo"], str(mp3_p),
                    "--voice", voice,
                ]
                if account is not None:
                    cmd.extend(["--account", str(account)])
                r = subprocess.run(cmd, cwd=str(ROOT), check=False)
                if r.returncode != 0 or not mp3_p.exists():
                    raise RuntimeError(f"eleven_web.py failed for scene {idx} (rc={r.returncode}). Check login via `python3 eleven_web.py check`.")
            subprocess.run(
                [
                    "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(mp3_p),
                    "-af", "silenceremove=start_periods=1:start_threshold=-40dB:stop_periods=-1:stop_threshold=-40dB:stop_duration=0.05",
                    "-ar", str(sr), "-ac", "1", str(wav_p),
                ],
                check=True,
            )
        with wave.open(str(wav_p), "rb") as wf:
            pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        # Fit cleanly inside scene window (max scene_dur - 0.25s) using slight atempo if needed
        scene_dur = sc["end"] - sc["start"]
        max_vo_dur = scene_dur - 0.25
        cur_dur = len(pcm) / float(sr)
        if cur_dur > max_vo_dur:
            tempo = min(1.35, cur_dur / max_vo_dur)
            fit_wav = adir / f"scene_{idx}_eleven_fit.wav"
            subprocess.run(
                ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav_p), "-af", f"atempo={tempo:.3f}", "-ar", str(sr), "-ac", "1", str(fit_wav)],
                check=True,
            )
            with wave.open(str(fit_wav), "rb") as wf:
                pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        start_idx = int((sc["start"] + 0.12) * sr)
        end_idx = min(total_samples, start_idx + len(pcm))
        track[start_idx:end_idx] += pcm[: end_idx - start_idx]
        timings.append({**sc, "vo_start": sc["start"] + 0.12, "vo_dur": len(pcm) / float(sr)})

    # Subtle -28 dB warm ambient bed
    t_arr = np.arange(total_samples, dtype=np.float32) / float(sr)
    pad = 0.45 * np.sin(2.0 * np.pi * 110.0 * t_arr) + 0.30 * np.sin(2.0 * np.pi * 164.81 * t_arr) + 0.25 * np.sin(2.0 * np.pi * 220.0 * t_arr)
    track = track + 0.045 * pad

    raw_wav = adir / "full_eleven_raw.wav"
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((np.clip(track, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())

    norm_wav = adir / "full_eleven_norm.wav"
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw_wav),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(sr), "-ac", "1", str(norm_wav),
        ],
        check=True,
    )
    return norm_wav, timings


def _draw_overlay(t: float, timings: list[dict[str, Any]]) -> Image.Image:
    W, H = 1080, 1920
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    sc = timings[-1]
    for s in timings:
        if s["start"] <= t < s["end"]:
            sc = s
            break

    sid = sc["id"]
    f_hook = _font(44)
    f_card = _font(32)
    f_badge = _font(34)
    f_spk = _font(24)
    f_cap = _font(44)

    # Scene 1: Top white hook text (like @steamedstartup)
    if sid == 1:
        lines = ["400 orders aaye... par profit ZERO,", "aur landlord ne rent double kar diya!"]
        yy = 135
        for ln in lines:
            tw = dr.textbbox((0, 0), ln, font=f_hook)[2]
            x = (W - tw) // 2
            dr.text((x + 3, yy + 3), ln, font=f_hook, fill=(0, 0, 0, 210))
            dr.text((x, yy), ln, font=f_hook, fill=(255, 255, 255, 255))
            yy += 56

    # Scene 2: Floating IG comment card (@steamedstartup signature)
    elif sid == 2:
        dr.rounded_rectangle([120, 230, W - 120, 420], radius=24, fill=(248, 250, 252, 240), outline=(226, 232, 240, 255), width=3)
        dr.ellipse([152, 258, 212, 318], fill=(245, 158, 11, 255))
        dr.text((170, 268), "P", font=_font(32), fill=(255, 255, 255, 255))
        dr.text((232, 264), "@pushkar_kumar19", font=_font(28), fill=(15, 23, 42, 255))
        dr.text((232, 304), "Delivery app hatao, khud ka", font=f_card, fill=(30, 41, 59, 255))
        dr.text((232, 344), "QR store lagao!", font=f_card, fill=(30, 41, 59, 255))

    # Scene 3: Commission drain badge above the 3D coin jar
    elif sid == 3:
        dr.rounded_rectangle([190, 240, W - 190, 340], radius=24, fill=(15, 23, 42, 225), outline=(239, 68, 68, 255), width=3)
        txt = "-28% APP FEE + 2x RENT"
        tw = dr.textbbox((0, 0), txt, font=f_badge)[2]
        dr.text(((W - tw) // 2, 270), txt, font=f_badge, fill=(248, 113, 113, 255))

    # Scene 4: Glowing DIRECT ORDERS! pill above Rohan's chef hat
    elif sid == 4:
        dr.rounded_rectangle([280, 260, W - 280, 340], radius=26, fill=(250, 204, 21, 250), outline=(15, 23, 42, 255), width=4)
        txt = "DIRECT ORDERS!"
        tw = dr.textbbox((0, 0), txt, font=f_badge)[2]
        dr.text(((W - tw) // 2, 280), txt, font=f_badge, fill=(15, 23, 42, 255))

    # Scene 5: Interactive A/B Cliffhanger Vote pills
    elif sid == 5:
        dr.rounded_rectangle([110, 620, 515, 725], radius=22, fill=(22, 163, 74, 245), outline=(255, 255, 255, 255), width=3)
        dr.rounded_rectangle([565, 620, 970, 725], radius=22, fill=(234, 88, 12, 245), outline=(255, 255, 255, 255), width=3)
        t1, t2 = "A: 28% APP FEE", "B: OWN QR STORE"
        dr.text((110 + (405 - dr.textbbox((0, 0), t1, font=_font(30))[2]) // 2, 654), t1, font=_font(30), fill=(255, 255, 255, 255))
        dr.text((565 + (405 - dr.textbbox((0, 0), t2, font=_font(30))[2]) // 2, 654), t2, font=_font(30), fill=(255, 255, 255, 255))
        # Bouncing pointer
        dy = int(12 * abs(math.sin((t - 21.5) * 4.5)))
        dr.text((525, 750 + dy), "V", font=_font(36), fill=(250, 204, 21, 255))

    # Speaker tag + word-synced bottom caption (like @steamedstartup)
    spk = sc["speaker"]
    spk_w = dr.textbbox((0, 0), spk, font=f_spk)[2] + 36
    sx0 = (W - spk_w) // 2
    dr.rounded_rectangle([sx0, 1410, sx0 + spk_w, 1454], radius=10, fill=(250, 204, 21, 245), outline=(15, 23, 42, 255), width=2)
    dr.text((sx0 + 18, 1418), spk, font=f_spk, fill=(15, 23, 42, 255))

    words = sc["cap"].split()
    rel = min(0.999, max(0.0, (t - sc["vo_start"]) / max(0.3, sc["vo_dur"])))
    active_i = int(rel * len(words))
    chunk_i = active_i // 5
    chunk = words[chunk_i * 5 : (chunk_i + 1) * 5]
    local_i = active_i % 5
    line_s = " ".join(chunk)
    tw = dr.textbbox((0, 0), line_s, font=f_cap)[2]
    cx = (W - tw) // 2
    dr.rounded_rectangle([cx - 24, 1466, cx + tw + 24, 1546], radius=18, fill=(10, 12, 20, 220))
    cur_x = cx
    for wi, w in enumerate(chunk):
        col = (250, 204, 21, 255) if wi == local_i else (255, 255, 255, 255)
        dr.text((cur_x, 1480), w, font=f_cap, fill=col)
        cur_x += dr.textbbox((0, 0), w + " ", font=f_cap)[2]

    return im


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="Ayush M")
    ap.add_argument("--account", type=int, choices=[1, 2, 3])
    ap.add_argument("--force-audio", action="store_true")
    args = ap.parse_args()

    cpp_mp4 = _render_cpp_648()
    norm_wav, timings = _build_audio(voice=args.voice, account=args.account, force_audio=args.force_audio)

    final_mp4 = WORK / "final.mp4"
    tmp_final = WORK / ".final_tmp.mp4"
    cmd = [
        "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
        "-i", str(cpp_mp4),
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-framerate", "24", "-i", "pipe:0",
        "-i", str(norm_wav),
        "-filter_complex", "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
        "-map", "[v]", "-map", "2:a",
        "-t", "27.0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-r", "24",
        "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(tmp_final),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        assert proc.stdin is not None
        for f in range(648):
            proc.stdin.write(_draw_overlay(f / 24.0, timings).tobytes())
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg composite failed rc={rc}")
    tmp_final.replace(final_mp4)

    settings = load_settings()
    cfg = load_client("web-wizard")
    gate = qual_mod.run_gate(final_mp4, settings, cfg, script=None, placeholder_voice=False)
    write_json(WORK / "check.json", gate)

    # 4x2 contact sheet
    frames = []
    for k in range(8):
        ts = 0.5 + k * 25.5 / 7.0
        tmp_p = WORK / f".cs_{k}.png"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{ts:.2f}", "-i", str(final_mp4), "-frames:v", "1", str(tmp_p)], check=True)
        frames.append(Image.open(tmp_p).convert("RGB").resize((270, 480), Image.Resampling.LANCZOS))
        tmp_p.unlink(missing_ok=True)
    sheet = Image.new("RGB", (1080, 960), (10, 12, 18))
    for i, im in enumerate(frames):
        sheet.paste(im, ((i % 4) * 270, (i // 4) * 480))
    sheet.save(WORK / "contact_sheet.png")

    print(json.dumps({"final_mp4": str(final_mp4), "pass": gate.get("pass"), "failed": gate.get("failed")}))
    return 0 if gate.get("pass") else 2


if __name__ == "__main__":
    raise SystemExit(main())
