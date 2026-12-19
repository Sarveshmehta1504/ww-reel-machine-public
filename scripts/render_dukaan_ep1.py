#!/usr/bin/env python3
"""Render Episode 1 of 'Dukaan Never Sleeps' ('What If Your Dukaan Never Closed? (Part 1)').

Uses real 16:9 animated video clips (Google Flow Omni 1.2 Flash, watermark-cleaned + edge-cropped)
composited into the exact reference format:
- 1080x1920 @ 30fps, pure black letterbox around centered 16:9 animated band (1080x608 at y=656..1264)
- Top: 2-line bold white title ("What If Your Dukaan" / "Never Closed?")
- Bottom: "( Part 1 )"
- Word-timed Hinglish captions inside the band bottom (clean drop-shadow, no heavy box)
- Audio: eleven_web.py Hindi narration + music/SFX ducked -15 dB under voice, -14 LUFS.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from reelmachine import config as rm_config, quality, timing, voice_qc  # noqa: E402
from reelmachine.util import probe, read_wav, write_wav  # noqa: E402

W, H = 1080, 1920
BAND_W, BAND_H = 1080, 608
BAND_Y = (H - BAND_H) // 2  # 656
FPS = 30
SR = 44100

FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
FONT_MONO = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"

SHOTS = [
    {
        "id": 1,
        "vo": "रात के नौ बजे। हसमुख काका ने दुकान का शटर गिरा दिया।",
        "cap": "Raat ke 9 baje",
        "palette": "blue",
        "pause_after": 0.15,
        "sfx": "shutter",
    },
    {
        "id": 2,
        "vo": "रोज़ की तरह। पर आज बेटे ने एक सवाल पूछ लिया था।",
        "cap": "Roz ki tarah",
        "palette": "blue",
        "pause_after": 0.40,
        "sfx": "key_click",
    },
    {
        "id": 3,
        "vo": "पापा, रात में भी लोग आपकी दुकान ढूंढते हैं।",
        "cap": "\"Raat mein bhi log dhundhte hain\"",
        "palette": "blue",
        "pause_after": 0.20,
        "sfx": "phone_buzz",
    },
    {
        "id": 4,
        "vo": "गूगल पर सबसे ऊपर... सामने वाली दुकान।",
        "cap": "Google par sabse upar... samne wali",
        "palette": "blue",
        "pause_after": 0.20,
        "sfx": "ui_blip",
    },
    {
        "id": 5,
        "vo": "कल रात दो बजे। कोई फ़रसान ढूंढ रहा था।",
        "cap": "Kal raat 2 baje",
        "palette": "cctv",
        "pause_after": 0.20,
        "sfx": "cctv_hum",
    },
    {
        "id": 6,
        "vo": "चौदह ऑर्डर। जो हमारे नहीं हुए।",
        "cap": "14 orders. Kisi aur ke.",
        "palette": "magenta",
        "pause_after": 0.45,
        "sfx": "heartbeat",
    },
    {
        "id": 7,
        "vo": "पापा की बही। चालीस साल की मेहनत।",
        "cap": "40 saal ki mehnat",
        "palette": "magenta_warm",
        "pause_after": 0.25,
        "sfx": "paper",
    },
    {
        "id": 8,
        "vo": "उसी रात बेटे ने वेबसाइट बनवा ली।",
        "cap": "Usi raat website",
        "palette": "gold",
        "pause_after": 0.20,
        "sfx": "keyboard_chime",
    },
    {
        "id": 9,
        "vo": "रात भर फ़ोन बजता रहा।",
        "cap": "Raat bhar phone bajta raha",
        "palette": "gold",
        "pause_after": 0.20,
        "sfx": "buzz_layers",
    },
    {
        "id": 10,
        "vo": "सुबह तक सत्ताईस ऑर्डर।",
        "cap": "Subah tak 27 orders",
        "palette": "gold",
        "pause_after": 0.45,
        "sfx": "birds_relief",
    },
    {
        "id": 11,
        "vo": "पापा की दुकान, अब कभी बंद नहीं होती।",
        "cap": "Ab kabhi band nahi hoti",
        "palette": "gold",
        "pause_after": 0.25,
        "sfx": "piano",
    },
    {
        "id": 12,
        "vo": "अपनी दुकान को भी रात में खुला रखिए। कमेंट में लिखिए, वेब।",
        "cap": "Comment karo: WEB",
        "palette": "endcard",
        "pause_after": 0.60,
        "sfx": "logo_sting",
    },
]


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def _convert_to_wav(src: Path, dst: Path) -> float:
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(src),
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.3:stop_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
            "-ar", str(SR), "-ac", "1", str(dst),
        ],
        check=True,
    )
    info = probe(dst)
    return float(info.get("duration") or 0.0)


def _whisper_align_shot(wav_path: Path, cap_text: str, start_t: float, vo_dur: float) -> list[tuple[str, float, float]]:
    words = [w for w in cap_text.split() if w]
    if not words:
        return []
    try:
        from faster_whisper import WhisperModel
        if not hasattr(_whisper_align_shot, "_model"):
            _whisper_align_shot._model = WhisperModel("tiny", device="cpu", compute_type="int8")
        segs, _ = _whisper_align_shot._model.transcribe(str(wav_path), word_timestamps=True)
        w_items = timing.from_whisper(segs)
        if w_items:
            s0 = max(0.0, w_items[0][1])
            s1 = min(vo_dur, w_items[-1][2])
            if s1 - s0 > 0.25:
                return timing.word_times(cap_text, start_t + s0, s1 - s0, lead=0.02, tail=0.04)
    except Exception:
        pass
    return timing.word_times(cap_text, start_t, vo_dur, lead=0.04, tail=0.06)


def _decode_video_frames(mp4_path: Path, target_frames: int) -> list[Image.Image]:
    """Decode animated 16:9 clip at 30fps, scaled cleanly to 1080x608."""
    vf = f"fps={FPS},scale={BAND_W}:{BAND_H}:flags=lanczos"
    raw = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-i", str(mp4_path),
            "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ]
    )
    frame_bytes = BAND_W * BAND_H * 3
    n = len(raw) // frame_bytes
    frames = [
        Image.frombytes("RGB", (BAND_W, BAND_H), raw[i * frame_bytes : (i + 1) * frame_bytes])
        for i in range(n)
    ]
    if not frames:
        raise RuntimeError(f"No frames decoded from {mp4_path}")
    # Map target_frames smoothly across decoded frames (ping-pong or gentle stretch if slightly shorter)
    if len(frames) >= target_frames:
        return frames[:target_frames]
    out: list[Image.Image] = []
    for i in range(target_frames):
        idx = int(round(i * (len(frames) - 1) / max(1, target_frames - 1)))
        out.append(frames[min(len(frames) - 1, idx)])
    return out


def _make_vignette(w: int, h: int) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w / 2.0) / (w / 2.0)
    ny = (yy - h / 2.0) / (h / 2.0)
    r2 = nx * nx + ny * ny
    vig = 1.0 - 0.24 * np.clip(r2 - 0.40, 0.0, 1.5)
    return vig[:, :, None]


VIG_MASK = _make_vignette(BAND_W, BAND_H)


def _apply_palette(im: Image.Image, palette: str, progress: float) -> Image.Image:
    if palette == "cctv":
        g = im.convert("L").convert("RGB")
        g = ImageEnhance.Contrast(g).enhance(1.15)
        arr = np.array(g, dtype=np.float32)
        arr[::3, :, :] *= 0.86
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    if palette == "magenta":
        arr = np.array(im, dtype=np.float32)
        tint = np.array([163.0, 24.0, 74.0], dtype=np.float32)
        arr = arr * 0.85 + tint * 0.15
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    if palette == "gold":
        arr = np.array(im, dtype=np.float32)
        tint = np.array([232.0, 176.0, 74.0], dtype=np.float32)
        arr = arr * 0.94 + tint * 0.06
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    return im


def _composite_shot_overlays(
    band: Image.Image,
    shot_id: int,
    t_local: float,
    dur: float,
    logo_white: Image.Image,
    rng: np.random.Generator,
) -> Image.Image:
    p = max(0.0, min(1.0, t_local / max(0.01, dur)))
    out = band.convert("RGBA")
    draw = ImageDraw.Draw(out)

    # Shot 1: small tm_logo.png bug in first 1.1s
    if shot_id == 1 and t_local <= 1.15:
        alpha_mult = 0.88 if t_local <= 0.85 else max(0.0, (1.15 - t_local) / 0.30) * 0.88
        lw = 142
        lh = max(1, int(logo_white.height * lw / logo_white.width))
        lg = logo_white.resize((lw, lh), Image.Resampling.LANCZOS)
        r, g, b, a = lg.split()
        a = a.point(lambda v: int(v * alpha_mult))
        lg = Image.merge("RGBA", (r, g, b, a))
        out.alpha_composite(lg, (BAND_W - lw - 26, 20))

    # Shot 5: CCTV burned-in timestamp (matching reference style)
    elif shot_id == 5:
        draw.text((28, 22), "MEHTA FARSAN - YESTERDAY 02:12", font=_font(FONT_MONO, 24), fill=(235, 240, 235, 235))
        if int(t_local * 2) % 2 == 0:
            draw.ellipse([BAND_W - 110, 28, BAND_W - 94, 44], fill=(225, 45, 55, 255))
        draw.text((BAND_W - 86, 23), "REC", font=_font(FONT_MONO, 22), fill=(240, 240, 240, 235))

    # Shot 6: clean glowing digital counter on pulsing magenta screen (no clunky border)
    elif shot_id == 6:
        val = max(1, min(14, int(round(1 + 13 * min(1.0, p * 1.25)))))
        num_txt = f"{val:02d}"
        f_num = _font(FONT_BLACK, 112)
        nb = draw.textbbox((0, 0), num_txt, font=f_num)
        nx = (BAND_W - (nb[2] - nb[0])) // 2
        ny = 175
        draw.text((nx + 3, ny + 3), num_txt, font=f_num, fill=(40, 4, 18, 180))
        draw.text((nx, ny), num_txt, font=f_num, fill=(255, 242, 246, 255))
        sub_txt = "ORDERS MISSED"
        f_sub = _font(FONT_BOLD, 30)
        sb = draw.textbbox((0, 0), sub_txt, font=f_sub)
        sx = (BAND_W - (sb[2] - sb[0])) // 2
        draw.text((sx + 2, 314), sub_txt, font=f_sub, fill=(40, 4, 18, 180))
        draw.text((sx, 312), sub_txt, font=f_sub, fill=(255, 200, 220, 250))

    # Shot 8: crisp tm_logo.png composited cleanly on the laptop header
    elif shot_id == 8:
        lw = 132
        lh = max(1, int(logo_white.height * lw / logo_white.width))
        lg = logo_white.resize((lw, lh), Image.Resampling.LANCZOS)
        out.alpha_composite(lg, (758, 258))

    # Shot 12: End card with large centered tm_logo.png + CTA + (Part 2 kal)
    elif shot_id == 12:
        lw = 460
        lh = max(1, int(logo_white.height * lw / logo_white.width))
        lg = logo_white.resize((lw, lh), Image.Resampling.LANCZOS)
        out.alpha_composite(lg, ((BAND_W - lw) // 2, 118))

        cta1 = "Aapki dukaan ko bhi 24 ghante kholo."
        f1 = _font(FONT_BOLD, 34)
        b1 = draw.textbbox((0, 0), cta1, font=f1)
        draw.text(((BAND_W - (b1[2] - b1[0])) // 2, 286), cta1, font=f1, fill=(248, 245, 238, 255))

        cta2 = "Comment karo: WEB"
        f2 = _font(FONT_BLACK, 42)
        b2 = draw.textbbox((0, 0), cta2, font=f2)
        pw = (b2[2] - b2[0]) + 54
        px0 = (BAND_W - pw) // 2
        draw.rounded_rectangle([px0, 346, px0 + pw, 418], radius=18, fill=(232, 176, 74, 255))
        draw.text(((BAND_W - (b2[2] - b2[0])) // 2, 358), cta2, font=f2, fill=(14, 14, 18, 255))

        part2 = "(Part 2 kal)"
        f3 = _font(FONT_BOLD, 24)
        b3 = draw.textbbox((0, 0), part2, font=f3)
        draw.text(((BAND_W - (b3[2] - b3[0])) // 2, 442), part2, font=f3, fill=(210, 200, 180, 230))

    # Subtle 3% film grain + vignette
    rgb = np.array(out.convert("RGB"), dtype=np.float32)
    grain = rng.normal(0.0, 255.0 * 0.03, size=(BAND_H, BAND_W, 1)).astype(np.float32)
    rgb = rgb * VIG_MASK + grain
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")


def _draw_captions(canvas: Image.Image, cap_text: str, words_timed: list[tuple[str, float, float]], t_global: float) -> None:
    if not cap_text:
        return
    draw = ImageDraw.Draw(canvas, "RGBA")
    font = _font(FONT_BOLD, 42)
    words = cap_text.split()
    active_idx = -1
    for i, (_, t0, t1) in enumerate(words_timed):
        if t0 <= t_global <= t1:
            active_idx = i
            break
    if active_idx == -1 and words_timed and t_global > words_timed[-1][2]:
        active_idx = len(words_timed) - 1

    space_w = draw.textbbox((0, 0), " ", font=font)[2]
    widths = [draw.textbbox((0, 0), w, font=font)[2] for w in words]
    total_w = sum(widths) + space_w * max(0, len(words) - 1)
    x = (W - total_w) // 2
    y = BAND_Y + BAND_H - 64

    cx = x
    for i, (w, ww) in enumerate(zip(words, widths)):
        col = (232, 176, 74, 255) if i == active_idx else (255, 255, 255, 255)
        # Crisp dark outline/shadow for readability without boxy pill
        for dx, dy in ((-2, 2), (2, 2), (0, 3), (-2, -1), (2, -1)):
            draw.text((cx + dx, y + dy), w, font=font, fill=(0, 0, 0, 210))
        draw.text((cx, y), w, font=font, fill=col)
        cx += ww + space_w


def _synth_audio_mix(vo_wavs: list[Path], timeline: list[dict[str, Any]], total_dur: float, out_wav: Path) -> None:
    n_total = int(round(total_dur * SR))
    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros(n_total, dtype=np.float32)
    music_track = np.zeros(n_total, dtype=np.float32)
    rng = np.random.default_rng(42)

    for item, wpath in zip(timeline, vo_wavs):
        data, _ = read_wav(wpath)
        if data.ndim > 1:
            data = data.mean(axis=1)
        i0 = int(round(item["start"] * SR))
        i1 = min(n_total, i0 + len(data))
        if i1 > i0:
            vo_track[i0:i1] += data[: i1 - i0]

    t = np.arange(n_total, dtype=np.float32) / SR
    for item in timeline:
        s0 = int(round(item["start"] * SR))
        s1 = min(n_total, int(round((item["start"] + item["dur"]) * SR)))
        if s1 <= s0:
            continue
        lt = np.arange(s1 - s0, dtype=np.float32) / SR
        sid = item["id"]
        if sid <= 4:
            pad = 0.35 * np.sin(2 * np.pi * 110.0 * t[s0:s1]) + 0.22 * np.sin(2 * np.pi * 164.81 * t[s0:s1])
            pulse = 0.75 + 0.25 * np.sin(2 * np.pi * 0.5 * t[s0:s1])
            music_track[s0:s1] = pad * pulse
        elif sid <= 7:
            freq = 92.5 + 18.0 * (lt / max(0.1, item["dur"]))
            pad = 0.32 * np.sin(2 * np.pi * freq * lt) + 0.18 * np.sin(2 * np.pi * 138.59 * t[s0:s1])
            music_track[s0:s1] = pad
        elif sid <= 11:
            pad = (
                0.28 * np.sin(2 * np.pi * 130.81 * t[s0:s1])
                + 0.22 * np.sin(2 * np.pi * 261.63 * t[s0:s1])
                + 0.16 * np.sin(2 * np.pi * 329.63 * t[s0:s1])
            )
            note_env = np.exp(-lt * 2.2)
            piano = 0.30 * note_env * np.sin(2 * np.pi * (523.25 if sid % 2 == 0 else 392.0) * lt)
            music_track[s0:s1] = pad + piano
        else:
            env = np.exp(-lt * 1.4)
            sting = env * (
                0.35 * np.sin(2 * np.pi * 261.63 * lt)
                + 0.30 * np.sin(2 * np.pi * 392.00 * lt)
                + 0.25 * np.sin(2 * np.pi * 523.25 * lt)
            )
            music_track[s0:s1] = sting

        sfx_len = min(s1 - s0, int(0.45 * SR))
        st_l = np.arange(sfx_len, dtype=np.float32) / SR
        kind = item["sfx"]
        if kind == "shutter":
            sig = np.exp(-st_l * 12.0) * (0.35 * np.sin(2 * np.pi * 95.0 * st_l) + 0.15 * rng.normal(0, 1, sfx_len))
        elif kind == "key_click":
            sig = np.exp(-st_l * 45.0) * 0.45 * np.sin(2 * np.pi * 1850.0 * st_l)
        elif kind in ("phone_buzz", "buzz_layers"):
            sig = np.exp(-st_l * 6.0) * 0.22 * np.sin(2 * np.pi * 180.0 * st_l) * (0.5 + 0.5 * np.sin(2 * np.pi * 22.0 * st_l))
        elif kind in ("ui_blip", "keyboard_chime", "birds_relief"):
            sig = np.exp(-st_l * 14.0) * 0.26 * np.sin(2 * np.pi * 880.0 * st_l)
        elif kind == "heartbeat":
            sig = np.exp(-st_l * 10.0) * 0.42 * np.sin(2 * np.pi * 62.0 * st_l)
        elif kind == "cctv_hum":
            sig = 0.08 * rng.normal(0, 1, sfx_len) + 0.10 * np.sin(2 * np.pi * 120.0 * st_l)
        else:
            sig = np.exp(-st_l * 8.0) * 0.15 * np.sin(2 * np.pi * 440.0 * st_l)
        sfx_track[s0 : s0 + sfx_len] += sig.astype(np.float32) * 0.35

    win = int(0.15 * SR)
    vo_env = np.convolve(np.abs(vo_track), np.ones(win, dtype=np.float32) / win, mode="same")
    duck = np.where(vo_env > 0.012, 0.08, 0.32).astype(np.float32)
    mix = vo_track * 0.92 + music_track * duck * 0.35 + sfx_track
    peak = float(np.max(np.abs(mix))) if len(mix) else 1.0
    if peak > 0.95:
        mix = mix * (0.95 / peak)
    write_wav(out_wav, mix, SR)


def main() -> None:
    run_dir = ROOT / "runs" / "dukaan-ep1"
    assets_dir = run_dir / "assets"
    clips_dir = run_dir / "clips"
    audio_dir = run_dir / "audio"
    out_mp4 = run_dir / "final.mp4"
    tg_mp4 = run_dir / "final_tg.mp4"

    logo_path = ROOT / "assets" / "tm_logo.png"
    logo_white = Image.open(logo_path).convert("RGBA")

    # 1. Timeline from 12 MP3s
    vo_wavs: list[Path] = []
    timeline: list[dict[str, Any]] = []
    t_cur = 0.0
    for s in SHOTS:
        sid = s["id"]
        mp3 = audio_dir / f"shot_{sid:02d}.mp3"
        wav = audio_dir / f"shot_{sid:02d}.wav"
        vo_dur = _convert_to_wav(mp3, wav)
        min_d = 4.5 if sid == 12 else (3.6 if sid in (1, 5, 7, 11) else 3.0)
        shot_dur = max(min_d, vo_dur + s["pause_after"] + 0.15)
        vo_wavs.append(wav)
        words_timed = _whisper_align_shot(wav, s["cap"], t_cur, vo_dur)
        timeline.append({**s, "start": round(t_cur, 3), "dur": round(shot_dur, 3), "vo_dur": round(vo_dur, 3), "words_timed": words_timed})
        t_cur += shot_dur
    total_dur = round(t_cur, 3)
    print(f"Timeline built: {len(timeline)} shots, total_dur={total_dur:.2f}s", flush=True)

    # 2. Mix audio
    mixed_wav = audio_dir / "mixed.wav"
    _synth_audio_mix(vo_wavs, timeline, total_dur, mixed_wav)

    # 3. Decode real animated video clips (1..11) + Shot 12 backdrop
    shot_frames: dict[int, list[Image.Image]] = {}
    for item in timeline:
        sid = item["id"]
        n_sc = max(1, int(round(item["dur"] * FPS)))
        if sid <= 11:
            shot_frames[sid] = _decode_video_frames(clips_dir / f"shot_{sid:02d}.mp4", n_sc)
        else:
            im12 = Image.open(assets_dir / "shot_12.png").convert("RGB").resize((BAND_W, BAND_H), Image.Resampling.LANCZOS)
            # Subtle radial pulse across end card frames (never frozen)
            shot_frames[12] = [ImageEnhance.Brightness(im12).enhance(0.97 + 0.05 * math.sin(i / 15.0)) for i in range(n_sc)]

    # 4. Reference-exact black frame with 2-line title and ( Part 1 )
    base_frame = Image.new("RGB", (W, H), (0, 0, 0))
    bdraw = ImageDraw.Draw(base_frame)
    f_title = _font(FONT_BLACK, 56)
    t1, t2 = "What If Your Dukaan", "Never Closed?"
    b1 = bdraw.textbbox((0, 0), t1, font=f_title)
    b2 = bdraw.textbbox((0, 0), t2, font=f_title)
    bdraw.text(((W - (b1[2] - b1[0])) // 2, 438), t1, font=f_title, fill=(255, 255, 255))
    bdraw.text(((W - (b2[2] - b2[0])) // 2, 510), t2, font=f_title, fill=(255, 255, 255))
    f_part = _font(FONT_BLACK, 46)
    p_txt = "( Part 1 )"
    bp = bdraw.textbbox((0, 0), p_txt, font=f_part)
    bdraw.text(((W - (bp[2] - bp[0])) // 2, 1488), p_txt, font=f_part, fill=(255, 255, 255))

    # 5. Stream composited frames to ffmpeg
    rng = np.random.default_rng(12345)
    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", str(mixed_wav),
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(out_mp4),
        ],
        stdin=subprocess.PIPE,
    )
    assert ff.stdin is not None
    tg_cur = 0.0
    for item in timeline:
        sid = item["id"]
        frames = shot_frames[sid]
        dur = item["dur"]
        for fi, band in enumerate(frames):
            t_local = fi / FPS
            p = min(1.0, t_local / max(0.01, dur))
            band = _apply_palette(band, item["palette"], p)
            band = _composite_shot_overlays(band, sid, t_local, dur, logo_white, rng)
            frame = base_frame.copy()
            frame.paste(band, (0, BAND_Y))
            if sid != 12:
                _draw_captions(frame, item["cap"], item["words_timed"], tg_cur + t_local)
            ff.stdin.write(frame.tobytes())
        tg_cur += dur

    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg render failed")
    print(f"Rendered animated master: {out_mp4}", flush=True)

    # Telegram-sized (<40MB) copy
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(out_mp4),
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "6M", "-bufsize", "12M",
            "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(tg_mp4),
        ],
        check=True,
    )

    # 6. Contact sheet (1 tile / 2s)
    cs_path = run_dir / "contact_sheet.png"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vf", "fps=0.5,scale=270:-1,tile=6x5", str(cs_path)],
        check=True,
    )

    # 7. Whisper WER + Quality Gate + Manifest
    concat_wav = audio_dir / "vo_full.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error"]
        + sum([["-i", str(w)] for w in vo_wavs], [])
        + ["-filter_complex", f"concat=n={len(vo_wavs)}:v=0:a=1", str(concat_wav)],
        check=True,
    )
    wer_res = voice_qc.whisper_wer_check(concat_wav, " ".join(s["vo"] for s in SHOTS))
    gate_res = quality.run_gate(out_mp4, rm_config.load_settings(), rm_config.load_client("web-wizard"), script={"beats": timeline})

    manifest = {
        "episode": "Dukaan Never Sleeps - Part 1",
        "title": "What If Your Dukaan Never Closed? (Part 1)",
        "animated_clips": True,
        "watermark_cleaned": True,
        "duration_sec": total_dur,
        "resolution": f"{W}x{H}",
        "fps": FPS,
        "voice": {"backend": "eleven_web.py", "account": 1, "voice": "Ayush M - Deep Mythology Narrator", "model": "eleven_v3"},
        "logo": str(logo_path),
        "shots": [{k: v for k, v in item.items() if k != "words_timed"} for item in timeline],
        "whisper_wer": wer_res,
        "quality_gate": gate_res,
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Manifest & QC saved:", json.dumps({"wer": wer_res.get("wer"), "gate_pass": gate_res.get("pass")}, indent=2))


if __name__ == "__main__":
    main()
