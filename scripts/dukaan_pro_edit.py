#!/usr/bin/env python3
"""Pro Cinema Music & Edit Engine for Dukaan Never Sleeps (Episodes 1, 2, 3).

Upgrades any episode directory (runs/dukaan-ep1, ep2, ep3) using:
- Real background music tracks from MoneyPrinterTurbo/resource/songs/
- Smooth sidechain-style envelope ducking (-15 dB under voice) + cinema sub-bass/whoosh SFX
- Continuous subtle camera push-in + 4-frame act transitions + warm golden flash on turning point
- Crisp cinema hairline letterbox + 3px-stroked Whisper-aligned Hinglish captions
- Quality gate + Whisper WER + Telegram-ready <50MB encode
"""
from __future__ import annotations

import argparse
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

EPISODES = {
    1: {
        "dir": "dukaan-ep1",
        "title_1": "What If Your Dukaan",
        "title_2": "Never Closed?",
        "part": "( Part 1 )",
        "music": "MoneyPrinterTurbo/resource/songs/output002.mp3",
        "cctv_shot": 5,
        "cctv_label": "MEHTA FARSAN - YESTERDAY 02:12",
        "turn_shot": 8,
        "end_cta_1": "Aapki dukaan ko bhi 24 ghante kholo.",
        "end_cta_2": "Comment karo: WEB",
        "end_sub": "(Part 2 kal)",
    },
    2: {
        "dir": "dukaan-ep2",
        "title_1": "What If Your Rival",
        "title_2": "Stole Your Night Orders?",
        "part": "( Part 2 )",
        "music": "MoneyPrinterTurbo/resource/songs/output001.mp3",
        "cctv_shot": 4,
        "cctv_label": "MEHTA FARSAN - 01:15 AM",
        "turn_shot": 8,
        "end_cta_1": "Apne business ko 24x7 chalao.",
        "end_cta_2": "Comment karo: PRO",
        "end_sub": "(Part 3: Automation?)",
    },
    3: {
        "dir": "dukaan-ep3",
        "title_1": "What If A Small Shop",
        "title_2": "Built An Empire Overnight?",
        "part": "( Final Part )",
        "music": "MoneyPrinterTurbo/resource/songs/output004.mp3",
        "cctv_shot": 4,
        "cctv_label": "MEHTA FARSAN - 02:30 AM",
        "turn_shot": 8,
        "end_cta_1": "Aapki dukaan ki kahani bhi shuru karo.",
        "end_cta_2": "Comment karo: WEB",
        "end_sub": "(Series Complete)",
    },
}


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def _decode_video_frames(mp4_path: Path, target_frames: int) -> list[Image.Image]:
    # Decode slightly oversized (1140x642) so we can apply smooth 1.00 -> 1.035 cinema push-in
    dw, dh = 1140, 642
    vf = f"fps={FPS},scale={dw}:{dh}:flags=lanczos"
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(mp4_path), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    )
    fb = dw * dh * 3
    n = len(raw) // fb
    frames = [Image.frombytes("RGB", (dw, dh), raw[i * fb : (i + 1) * fb]) for i in range(n)]
    if not frames:
        raise RuntimeError(f"No frames in {mp4_path}")
    out: list[Image.Image] = []
    for i in range(target_frames):
        idx = i if i < len(frames) and len(frames) >= target_frames else int(round(i * (len(frames) - 1) / max(1, target_frames - 1)))
        src = frames[min(len(frames) - 1, idx)]
        p = i / max(1, target_frames - 1)
        zoom = 1.0 + 0.035 * p
        cw, ch = BAND_W / zoom, BAND_H / zoom
        x0 = (dw - cw) / 2.0
        y0 = (dh - ch) / 2.0
        out.append(src.crop((x0, y0, x0 + cw, y0 + ch)).resize((BAND_W, BAND_H), Image.Resampling.BILINEAR))
    return out


def _make_vignette(w: int, h: int) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w / 2.0) / (w / 2.0)
    ny = (yy - h / 2.0) / (h / 2.0)
    vig = 1.0 - 0.22 * np.clip(nx * nx + ny * ny - 0.42, 0.0, 1.5)
    return vig[:, :, None]


VIG_MASK = _make_vignette(BAND_W, BAND_H)


def _apply_palette(im: Image.Image, palette: str) -> Image.Image:
    if palette == "cctv":
        g = im.convert("L").convert("RGB")
        g = ImageEnhance.Contrast(g).enhance(1.16)
        arr = np.array(g, dtype=np.float32)
        arr[::3, :, :] *= 0.87
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    if palette == "magenta":
        arr = np.array(im, dtype=np.float32)
        tint = np.array([163.0, 24.0, 74.0], dtype=np.float32)
        return Image.fromarray(np.clip(arr * 0.87 + tint * 0.13, 0, 255).astype(np.uint8), "RGB")
    if palette == "gold":
        arr = np.array(im, dtype=np.float32)
        tint = np.array([232.0, 176.0, 74.0], dtype=np.float32)
        return Image.fromarray(np.clip(arr * 0.94 + tint * 0.06, 0, 255).astype(np.uint8), "RGB")
    return im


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


def _synth_pro_audio(
    ep_cfg: dict[str, Any],
    vo_wavs: list[Path],
    timeline: list[dict[str, Any]],
    total_dur: float,
    out_wav: Path,
) -> None:
    n_total = int(round(total_dur * SR))
    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros(n_total, dtype=np.float32)
    rng = np.random.default_rng(314)

    # 1. Voiceover track
    for item, wpath in zip(timeline, vo_wavs):
        data, _ = read_wav(wpath)
        if data.ndim > 1:
            data = data.mean(axis=1)
        i0 = int(round(item["start"] * SR))
        i1 = min(n_total, i0 + len(data))
        if i1 > i0:
            vo_track[i0:i1] += data[: i1 - i0]

    # 2. Real Music Score (looped/trimmed via ffmpeg, smoothed fades)
    music_mp3 = ROOT / ep_cfg["music"]
    raw_music = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", str(music_mp3),
            "-t", f"{total_dur + 0.5:.3f}", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-",
        ]
    )
    music = np.frombuffer(raw_music, dtype=np.float32)[:n_total].copy()
    if len(music) < n_total:
        music = np.pad(music, (0, n_total - len(music)))

    # Normalize music RMS before ducking
    m_rms = float(np.sqrt(np.mean(music**2))) + 1e-6
    music = music * (0.18 / m_rms)
    # Fade in 1.0s, fade out 1.5s
    fi = min(n_total, int(1.0 * SR))
    fo = min(n_total, int(1.5 * SR))
    music[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    music[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)

    # 3. Pro Cinema SFX (sub-bass thumps + soft air-whooshes at key act cuts, zero sine beeps)
    for item in timeline:
        sid = item["id"]
        s0 = int(round(item["start"] * SR))
        # Sub-bass thump on Hook (1), CCTV/tension (3,4,5), and Turn (8)
        if sid in (1, 3, ep_cfg["cctv_shot"], ep_cfg["turn_shot"], 12):
            dur_s = int(0.45 * SR)
            end_s = min(n_total, s0 + dur_s)
            lt = np.arange(end_s - s0, dtype=np.float32) / SR
            f_sweep = 58.0 * np.exp(-lt * 3.5) + 28.0
            phase = 2.0 * np.pi * np.cumsum(f_sweep) / SR
            boom = np.tanh(1.4 * np.sin(phase)) * np.exp(-lt * 5.2) * 0.24
            sfx_track[s0:end_s] += boom.astype(np.float32)

        # Soft air-whoosh transition before act cuts (0.20s centered on cut)
        if sid in (2, 4, 5, 8, 10, 12) and s0 > int(0.12 * SR):
            w_len = int(0.22 * SR)
            w0 = max(0, s0 - int(0.11 * SR))
            w1 = min(n_total, w0 + w_len)
            noise = rng.normal(0.0, 1.0, w1 - w0).astype(np.float32)
            # Low-pass smooth noise -> warm air whoosh
            k = np.ones(18, dtype=np.float32) / 18.0
            air = np.convolve(noise, k, mode="same")
            env = np.hanning(w1 - w0).astype(np.float32)
            sfx_track[w0:w1] += air * env * 0.16

    # 4. Smooth sidechain-style envelope ducking (-15 dB under voice, smooth 120ms/350ms)
    vo_abs = np.abs(vo_track)
    env = np.zeros(n_total, dtype=np.float32)
    att = 1.0 - math.exp(-1.0 / (0.04 * SR))
    rel = 1.0 - math.exp(-1.0 / (0.32 * SR))
    cur = 0.0
    # Downsampled 5ms envelope for fast pure-numpy/python loop
    step = int(0.005 * SR)
    blk = vo_abs[: (n_total // step) * step].reshape(-1, step).max(axis=1)
    blk_env = np.zeros(len(blk), dtype=np.float32)
    att_b = 1.0 - math.exp(-0.005 / 0.04)
    rel_b = 1.0 - math.exp(-0.005 / 0.32)
    for i, v in enumerate(blk):
        c = att_b if v > cur else rel_b
        cur = cur + c * (v - cur)
        blk_env[i] = cur
    env_full = np.interp(np.arange(n_total), np.arange(len(blk_env)) * step, blk_env).astype(np.float32)
    # Duck music to 0.19x (~ -14.5 dB) during speech, swell to 0.85x during pauses & end card
    gain = np.where(env_full > 0.015, 0.20, 0.85).astype(np.float32)
    # Smooth gain transitions
    k_sm = np.ones(int(0.08 * SR), dtype=np.float32) / int(0.08 * SR)
    gain = np.convolve(gain, k_sm, mode="same")

    mix = vo_track * 0.94 + music * gain + sfx_track
    peak = float(np.max(np.abs(mix))) if len(mix) else 1.0
    if peak > 0.95:
        mix = mix * (0.95 / peak)
    write_wav(out_wav, mix, SR)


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
        draw.text((cx, y), w, font=font, fill=col, stroke_width=3, stroke_fill=(0, 0, 0, 230))
        cx += ww + space_w


def _composite_overlays(
    ep_id: int,
    ep_cfg: dict[str, Any],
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

    # Shot 1: opening brand bug
    if shot_id == 1 and t_local <= 1.2:
        alpha_mult = 0.90 if t_local <= 0.85 else max(0.0, (1.2 - t_local) / 0.35) * 0.90
        lw = 144
        lh = max(1, int(logo_white.height * lw / logo_white.width))
        lg = logo_white.resize((lw, lh), Image.Resampling.LANCZOS)
        r, g, b, a = lg.split()
        lg = Image.merge("RGBA", (r, g, b, a.point(lambda v: int(v * alpha_mult))))
        out.alpha_composite(lg, (BAND_W - lw - 26, 20))

    # CCTV timestamp
    elif shot_id == ep_cfg["cctv_shot"]:
        draw.text((28, 22), ep_cfg["cctv_label"], font=_font(FONT_MONO, 24), fill=(235, 240, 235, 240), stroke_width=2, stroke_fill=(0, 0, 0, 200))
        if int(t_local * 2) % 2 == 0:
            draw.ellipse([BAND_W - 110, 28, BAND_W - 94, 44], fill=(225, 45, 55, 255))
        draw.text((BAND_W - 86, 23), "REC", font=_font(FONT_MONO, 22), fill=(240, 240, 240, 240))

    # Ep 1 Shot 6 counter
    elif ep_id == 1 and shot_id == 6:
        val = max(1, min(14, int(round(1 + 13 * min(1.0, p * 1.25)))))
        f_num = _font(FONT_BLACK, 112)
        num_txt = f"{val:02d}"
        nb = draw.textbbox((0, 0), num_txt, font=f_num)
        draw.text(((BAND_W - (nb[2] - nb[0])) // 2, 175), num_txt, font=f_num, fill=(255, 242, 246, 255), stroke_width=3, stroke_fill=(40, 4, 18, 220))
        f_sub = _font(FONT_BOLD, 30)
        sub_txt = "ORDERS MISSED"
        sb = draw.textbbox((0, 0), sub_txt, font=f_sub)
        draw.text(((BAND_W - (sb[2] - sb[0])) // 2, 312), sub_txt, font=f_sub, fill=(255, 205, 222, 255), stroke_width=2, stroke_fill=(40, 4, 18, 200))

    # Ep 2 Shot 5 bulk order
    elif ep_id == 2 and shot_id == 5:
        bx, by = 340, 220
        draw.rounded_rectangle([bx, by, bx + 400, by + 132], radius=18, fill=(22, 18, 12, 225), outline=(232, 176, 74, 235), width=2)
        draw.text((bx + 26, by + 18), "250 BOXES - PAID", font=_font(FONT_BLACK, 38), fill=(232, 176, 74, 255))
        draw.text((bx + 28, by + 76), "Wedding Bulk Order • 01:15 AM", font=_font(FONT_BOLD, 22), fill=(245, 238, 220, 255))

    # Shot 8: crisp tm_logo.png on laptop screen + subtle 3-frame golden flash pulse at start
    elif shot_id == ep_cfg["turn_shot"]:
        if ep_id in (1, 2):
            lw = 132
            lg = logo_white.resize((lw, max(1, int(logo_white.height * lw / logo_white.width))), Image.Resampling.LANCZOS)
            out.alpha_composite(lg, (758, 258))
        else:
            lw = 128
            lg = logo_white.resize((lw, max(1, int(logo_white.height * lw / logo_white.width))), Image.Resampling.LANCZOS)
            lx, ly = 445, 320
            draw.rounded_rectangle([lx - 10, ly - 8, lx + lw + 10, ly + lg.height + 8], radius=8, fill=(14, 18, 28, 215), outline=(232, 176, 74, 185), width=2)
            out.alpha_composite(lg, (lx, ly))

    # Shot 12: End Card
    elif shot_id == 12:
        lw = 460
        lg = logo_white.resize((lw, max(1, int(logo_white.height * lw / logo_white.width))), Image.Resampling.LANCZOS)
        out.alpha_composite(lg, ((BAND_W - lw) // 2, 118))
        f1 = _font(FONT_BOLD, 32)
        b1 = draw.textbbox((0, 0), ep_cfg["end_cta_1"], font=f1)
        draw.text(((BAND_W - (b1[2] - b1[0])) // 2, 286), ep_cfg["end_cta_1"], font=f1, fill=(248, 245, 238, 255))
        f2 = _font(FONT_BLACK, 42)
        b2 = draw.textbbox((0, 0), ep_cfg["end_cta_2"], font=f2)
        pw = (b2[2] - b2[0]) + 54
        px0 = (BAND_W - pw) // 2
        draw.rounded_rectangle([px0, 346, px0 + pw, 418], radius=18, fill=(232, 176, 74, 255))
        draw.text(((BAND_W - (b2[2] - b2[0])) // 2, 358), ep_cfg["end_cta_2"], font=f2, fill=(14, 14, 18, 255))
        f3 = _font(FONT_BOLD, 24)
        b3 = draw.textbbox((0, 0), ep_cfg["end_sub"], font=f3)
        draw.text(((BAND_W - (b3[2] - b3[0])) // 2, 442), ep_cfg["end_sub"], font=f3, fill=(210, 200, 180, 230))

    rgb = np.array(out.convert("RGB"), dtype=np.float32)
    grain = rng.normal(0.0, 255.0 * 0.025, size=(BAND_H, BAND_W, 1)).astype(np.float32)
    rgb = rgb * VIG_MASK + grain
    # Subtle 3-frame warm golden flash on turning point Shot 8
    if shot_id == ep_cfg["turn_shot"] and t_local < 0.12:
        flash = (1.0 - t_local / 0.12) * 0.22
        rgb = rgb * (1.0 - flash) + np.array([255.0, 224.0, 150.0]) * flash
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")


def render_episode(ep_id: int) -> None:
    ep_cfg = EPISODES[ep_id]
    run_dir = ROOT / "runs" / ep_cfg["dir"]
    manifest_old = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    shots = manifest_old["shots"]
    clips_dir = run_dir / "clips"
    audio_dir = run_dir / "audio"
    assets_dir = run_dir / "assets"
    out_mp4 = run_dir / "final.mp4"
    tg_mp4 = run_dir / "final_tg.mp4"

    logo_white = Image.open(ROOT / "assets" / "tm_logo.png").convert("RGBA")

    # 1. Timeline & Whisper captions
    vo_wavs: list[Path] = []
    timeline: list[dict[str, Any]] = []
    t_cur = 0.0
    for s in shots:
        sid = s["id"]
        wav = audio_dir / f"shot_{sid:02d}.wav"
        vo_dur = float(s.get("vo_dur") or probe(wav).get("duration") or 3.0)
        min_d = 4.2 if sid == 12 else 2.6
        shot_dur = max(min_d, vo_dur + 0.08)
        vo_wavs.append(wav)
        words_timed = _whisper_align_shot(wav, s["cap"], t_cur, vo_dur)
        timeline.append({**s, "start": round(t_cur, 3), "dur": round(shot_dur, 3), "vo_dur": round(vo_dur, 3), "words_timed": words_timed})
        t_cur += shot_dur
    total_dur = round(t_cur, 3)
    print(f"[Ep {ep_id}] Timeline: {len(timeline)} shots, total_dur={total_dur:.2f}s", flush=True)

    # 2. Pro Music + SFX mix
    mixed_wav = audio_dir / "mixed_pro.wav"
    _synth_pro_audio(ep_cfg, vo_wavs, timeline, total_dur, mixed_wav)

    # 3. Decode clips with smooth cinema push-in
    shot_frames: dict[int, list[Image.Image]] = {}
    for item in timeline:
        sid = item["id"]
        n_sc = max(1, int(round(item["dur"] * FPS)))
        if sid <= 11:
            shot_frames[sid] = _decode_video_frames(clips_dir / f"shot_{sid:02d}.mp4", n_sc)
        else:
            im12 = Image.open(assets_dir / "shot_12.png").convert("RGB").resize((BAND_W, BAND_H), Image.Resampling.LANCZOS)
            shot_frames[12] = [ImageEnhance.Brightness(im12).enhance(0.97 + 0.05 * math.sin(i / 15.0)) for i in range(n_sc)]

    # 4. Base black frame + subtle cinema hairline around 16:9 band
    base_frame = Image.new("RGB", (W, H), (0, 0, 0))
    bdraw = ImageDraw.Draw(base_frame)
    f_title = _font(FONT_BLACK, 52)
    b1 = bdraw.textbbox((0, 0), ep_cfg["title_1"], font=f_title)
    b2 = bdraw.textbbox((0, 0), ep_cfg["title_2"], font=f_title)
    bdraw.text(((W - (b1[2] - b1[0])) // 2, 438), ep_cfg["title_1"], font=f_title, fill=(255, 255, 255))
    bdraw.text(((W - (b2[2] - b2[0])) // 2, 510), ep_cfg["title_2"], font=f_title, fill=(255, 255, 255))
    f_part = _font(FONT_BLACK, 46)
    bp = bdraw.textbbox((0, 0), ep_cfg["part"], font=f_part)
    bdraw.text(((W - (bp[2] - bp[0])) // 2, 1488), ep_cfg["part"], font=f_part, fill=(255, 255, 255))
    # Subtle 1px cinema hairline top & bottom of 16:9 band
    bdraw.line([(0, BAND_Y - 1), (W, BAND_Y - 1)], fill=(38, 38, 42), width=1)
    bdraw.line([(0, BAND_Y + BAND_H), (W, BAND_Y + BAND_H)], fill=(38, 38, 42), width=1)

    # 5. Stream frames with 4-frame smooth cross-dissolves at major act boundaries
    dissolve_shots = {ep_cfg["cctv_shot"], ep_cfg["turn_shot"], 12}
    rng = np.random.default_rng(700 + ep_id)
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
    prev_last_band: Image.Image | None = None
    for item in timeline:
        sid = item["id"]
        frames = shot_frames[sid]
        dur = item["dur"]
        for fi, band in enumerate(frames):
            t_local = fi / FPS
            band = _apply_palette(band, item["palette"])
            band = _composite_overlays(ep_id, ep_cfg, band, sid, t_local, dur, logo_white, rng)
            if sid in dissolve_shots and fi < 4 and prev_last_band is not None:
                alpha = (fi + 1) / 5.0
                band = Image.blend(prev_last_band, band, alpha)
            frame = base_frame.copy()
            frame.paste(band, (0, BAND_Y))
            if sid != 12:
                _draw_captions(frame, item["cap"], item["words_timed"], tg_cur + t_local)
            ff.stdin.write(frame.tobytes())
            prev_last_band = band
        tg_cur += dur

    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for ep {ep_id}")

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(out_mp4),
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "6M", "-bufsize", "12M",
            "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(tg_mp4),
        ],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vf", "fps=0.5,scale=270:-1,tile=6x5", str(run_dir / "contact_sheet.png")],
        check=True,
    )

    concat_wav = audio_dir / "vo_full.wav"
    wer_res = voice_qc.whisper_wer_check(concat_wav, " ".join(s["vo"] for s in shots))
    gate_res = quality.run_gate(out_mp4, rm_config.load_settings(), rm_config.load_client("web-wizard"), script={"beats": timeline})

    manifest_old["duration_sec"] = total_dur
    manifest_old["music_track"] = ep_cfg["music"]
    manifest_old["pro_edit"] = True
    manifest_old["shots"] = [{k: v for k, v in item.items() if k != "words_timed"} for item in timeline]
    manifest_old["whisper_wer"] = wer_res
    manifest_old["quality_gate"] = gate_res
    (run_dir / "manifest.json").write_text(json.dumps(manifest_old, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[Ep {ep_id}] Done! gate_pass={gate_res.get('pass')} wer={wer_res.get('wer')} loud={gate_res['checks']['loudness']['detail']}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", type=int, nargs="+", default=[1, 2, 3])
    args = ap.parse_args()
    for e in args.ep:
        render_episode(e)
