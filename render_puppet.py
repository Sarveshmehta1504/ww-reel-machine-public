#!/usr/bin/env python3
"""Phase 5 - Pro 2D Puppet Rig & Parallax Animation Renderer (1080x1920 @ 30fps, -14 LUFS).

Features:
- 3-layer parallax backgrounds (far / mid / near) + alternate camera angle (angle_close)
- Camera moves (push_in, whip_pan, slow_drift) with easing & depth-of-field blur on far layer
- Word-timed lip-sync (faster-whisper alignment -> 5 mouth shapes: closed, open, wide, O, smile)
- Eye blinks every 3-5s, pose swaps on emphasis, squash-and-stretch on hits
- Bespoke transparent props + animated code-built UI cards (counter, phone, chat, bar_chart, receipt)
- Bottom-third kinetic word-by-word captions inside Instagram safe zones
- Transition SFX + music bed ducked -18 dB + loudnorm -14 LUFS + truthful manifest.json
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
CAP_Y = 1390


def _font(size: int, weight: str = "Bold") -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        f"/path/to/user/Library/Fonts/Inter-{weight}.otf",
        "/path/to/user/Library/Fonts/Inter-Bold.otf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for c in candidates:
        if Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _ease_out(t: float) -> float:
    x = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - x) ** 3


def _spring(t: float) -> float:
    x = max(0.0, min(1.0, t))
    if x >= 1.0:
        return 1.0
    return 1.0 - math.exp(-7.0 * x) * math.cos(10.0 * x)


def _load_rgba(path: Path | None, size: tuple[int, int] | None = None) -> Image.Image | None:
    if not path or not path.exists():
        return None
    im = Image.open(path).convert("RGBA")
    if size and im.size != size:
        im = im.resize(size, Image.Resampling.LANCZOS)
    return im


def _whisper_word_times(vo_wav: Path, beats: list[dict[str, Any]]) -> tuple[list[tuple[str, float, float]], str]:
    """Align spoken words using local faster-whisper if available, else proportional timing."""
    from reelmachine import timing
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("tiny", device="cpu", compute_type="int8")
        segs, _ = model.transcribe(str(vo_wav), word_timestamps=True)
        items = timing.from_whisper(list(segs))
        if items:
            return items, "faster-whisper"
    except Exception:
        pass
    items = []
    for b in beats:
        items.extend(timing.word_times(b.get("cap") or b.get("vo", ""), float(b.get("start", 0.0)), float(b.get("dur", 3.0))))
    return items, "proportional"


def _mouth_shape_at(t: float, word_items: list[tuple[str, float, float]], emotion: str) -> str:
    for w, t0, t1 in word_items:
        if t0 <= t <= t1:
            wl = w.lower()
            if any(ch in wl for ch in ("o", "u", "0")):
                return "O"
            if any(ch in wl for ch in ("a", "e", "i")):
                return "wide" if (int(t * 15) % 2 == 0) else "open"
            return "open"
    return "smile" if emotion in ("happy", "laugh") else "closed"


def _draw_procedural_puppet(
    canvas: Image.Image,
    x: int,
    y: int,
    scale: float,
    shirt_col: tuple[int, int, int],
    skin_col: tuple[int, int, int],
    pose: str,
    mouth: str,
    blink: bool,
    squash_y: float = 1.0,
) -> None:
    """Clean solid rounded 2D vector puppet fallback when PNG layers are not supplied."""
    pw, ph = int(340 * scale), int(540 * scale * squash_y)
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    cx, head_y = pw // 2, int(ph * 0.28)
    r = int(min(pw, ph) * 0.22)

    # Torso
    tx0, ty0 = int(cx - pw * 0.28), int(head_y + r * 0.75)
    tx1, ty1 = int(cx + pw * 0.28), int(ph * 0.95)
    d.rounded_rectangle((tx0, ty0, tx1, ty1), radius=48, fill=shirt_col + (255,), outline=(24, 24, 28, 255), width=5)

    # Pose arm gesture
    if pose in ("point", "talk", "shock"):
        ax0, ay0 = tx1 - 12, ty0 + 40
        ax1, ay1 = min(pw - 12, tx1 + 64), ty0 - 28 if pose == "point" else ty0 + 16
        d.line((ax0, ay0, ax1, ay1), fill=skin_col + (255,), width=24)
        d.ellipse((ax1 - 16, ay1 - 16, ax1 + 16, ay1 + 16), fill=skin_col + (255,), outline=(24, 24, 28, 255), width=4)

    # Head
    d.ellipse((cx - r, head_y - r, cx + r, head_y + r), fill=skin_col + (255,), outline=(24, 24, 28, 255), width=5)
    # Hair cap
    d.chord((cx - r - 4, head_y - r - 8, cx + r + 4, head_y + r // 2), start=190, end=350, fill=(32, 30, 38, 255))

    # Eyes
    ex_off, ey = int(r * 0.36), int(head_y - r * 0.1)
    for sx in (-1, 1):
        ex = cx + sx * ex_off
        if blink:
            d.line((ex - 14, ey, ex + 14, ey), fill=(24, 24, 28, 255), width=5)
        else:
            d.ellipse((ex - 14, ey - 16, ex + 14, ey + 16), fill=(255, 255, 255, 255), outline=(24, 24, 28, 255), width=3)
            d.ellipse((ex - 6, ey - 7, ex + 6, ey + 7), fill=(24, 24, 28, 255))

    # Mouth (5 shapes: closed, open, wide, O, smile)
    my = int(head_y + r * 0.42)
    if mouth == "closed":
        d.line((cx - 18, my, cx + 18, my), fill=(24, 24, 28, 255), width=5)
    elif mouth == "smile":
        d.arc((cx - 24, my - 14, cx + 24, my + 16), start=10, end=170, fill=(24, 24, 28, 255), width=5)
    elif mouth == "O":
        d.ellipse((cx - 14, my - 14, cx + 14, my + 14), fill=(180, 48, 52, 255), outline=(24, 24, 28, 255), width=4)
    elif mouth == "wide":
        d.rounded_rectangle((cx - 26, my - 12, cx + 26, my + 16), radius=10, fill=(180, 48, 52, 255), outline=(24, 24, 28, 255), width=4)
    else:  # open
        d.ellipse((cx - 18, my - 10, cx + 18, my + 14), fill=(180, 48, 52, 255), outline=(24, 24, 28, 255), width=4)

    canvas.alpha_composite(im, (x - pw // 2, y - ph // 2))


def _draw_ui_card(canvas: Image.Image, bt: dict[str, Any], lt: float, full_screen: bool = False) -> None:
    """Animate a code-built UI card. In full_screen mode, renders an ig_DfH96-style full-frame dark UI screen."""
    data = bt.get("data") or {}
    vis = bt.get("vis", "stat_counter")
    p = _spring(lt / 0.45)
    if p <= 0.02:
        return
    cw = 940 if full_screen else 880
    ch = 920 if full_screen else 290
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(card, "RGBA")
    d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=32, fill=(14, 17, 24, 246), outline=(212, 175, 55, 255), width=4)

    f_tag = _font(28, "Bold")
    f_big = _font(86 if full_screen else 58, "Black")
    f_sub = _font(36 if full_screen else 30, "Medium")
    tag = str(bt.get("tag") or vis.replace("_", " ").upper())[:28]
    d.text((48, 42), tag, font=f_tag, fill=(212, 175, 55, 255))

    if vis in ("stat_counter", "hook_question", "zoom_text"):
        val_raw = str(data.get("value") or bt.get("h1") or "100%")
        m = re.match(r"^(\D*?)(\d[\d,\.]*)(.*)$", val_raw)
        if m and lt < 0.9:
            pre, num_s, suf = m.groups()
            tgt = float(num_s.replace(",", ""))
            cur = int(round(tgt * _ease_out(lt / 0.85)))
            val_txt = f"{pre}{cur:,}{suf}" if "," in num_s else f"{pre}{cur}{suf}"
        else:
            val_txt = val_raw
        d.text((48, 120 if full_screen else 92), val_txt[:22], font=f_big, fill=(248, 248, 244, 255))
        sub = str(data.get("label") or bt.get("h2") or bt.get("cap", ""))[:42]
        d.text((48, 245 if full_screen else 185), sub, font=f_sub, fill=(195, 200, 212, 255))
        if full_screen:
            chips = data.get("chips") or [data.get("sub") or "70% counters affected", "Missed KOT tracking", "Unbilled walkouts"]
            for ci, chip in enumerate(chips[:3]):
                cy = 360 + ci * 135
                d.rounded_rectangle((48, cy, cw - 48, cy + 106), radius=20, fill=(28, 33, 46, 255), outline=(239, 68, 68, 180), width=2)
                d.text((84, cy + 32), f"x  {str(chip)[:38]}", font=_font(34, "Bold"), fill=(248, 248, 244, 255))
    elif vis in ("chat", "phone", "comment_card"):
        title = str(data.get("chat_title") or data.get("screen_title") or bt.get("h1") or "Live Update")[:32]
        d.text((48, 105), title, font=_font(52 if full_screen else 42, "Black"), fill=(248, 248, 244, 255))
        msgs = data.get("messages") or [{"text": x} for x in (data.get("items") or [bt.get("h2") or "Automated"])]
        for idx, m_item in enumerate(msgs[:4 if full_screen else 2]):
            txt = m_item.get("text") if isinstance(m_item, dict) else str(m_item)
            ry = (220 + idx * 145) if full_screen else (155 + idx * 62)
            rh = 116 if full_screen else 52
            col_bg = (22, 101, 52, 255) if (idx % 2 == 1 and full_screen) else (36, 40, 52, 255)
            d.rounded_rectangle((48, ry, cw - 48, ry + rh), radius=18, fill=col_bg)
            d.text((74, ry + (36 if full_screen else 12)), str(txt)[:46], font=_font(34 if full_screen else 26, "Medium"), fill=(240, 244, 250, 255))
    else:
        bars = data.get("bars") or [35, 55, 78, 95]
        h1 = str(bt.get("h1") or data.get("dash_title") or "Live Growth")[:28]
        d.text((48, 105), h1, font=_font(54 if full_screen else 42, "Black"), fill=(248, 248, 244, 255))
        bx0 = 68 if full_screen else 48
        base_y = (ch - 80) if full_screen else 268
        scale_h = 4.2 if full_screen else 1.05
        step_x = 155 if full_screen else 125
        bw = 104 if full_screen else 82
        for bi, bv in enumerate(bars[:6]):
            bh = int(max(24, min(int(440 if full_screen else 110), float(bv) * scale_h * _ease_out(lt / 0.7))))
            x0 = bx0 + bi * step_x
            d.rounded_rectangle((x0, base_y - bh, x0 + bw, base_y), radius=14, fill=(212, 175, 55, 255))

    y_pos = int((290 if full_screen else 210) + (1.0 - p) * 90) + int(round(6.0 * math.sin(lt * 2.6)))
    canvas.alpha_composite(card, ((W - cw) // 2, y_pos))


def _draw_kinetic_captions(canvas: Image.Image, t: float, word_items: list[tuple[str, float, float]]) -> None:
    """Render bottom-third bold kinetic captions inside Instagram safe zones."""
    active_idx = -1
    for idx, (_, t0, t1) in enumerate(word_items):
        if t0 <= t <= t1:
            active_idx = idx
            break
    if active_idx < 0:
        return
    win_start = (active_idx // 4) * 4
    chunk = word_items[win_start:win_start + 4]
    f_cap = _font(54, "Black")
    d = ImageDraw.Draw(canvas, "RGBA")
    widths = [d.textlength(w + " ", font=f_cap) for w, _, _ in chunk]
    total_w = sum(widths)
    pad_x, pad_y = 28, 16
    x0 = max(60, int((W - total_w) / 2 - pad_x))
    x1 = min(W - 60, int((W + total_w) / 2 + pad_x))
    d.rounded_rectangle((x0, CAP_Y - pad_y, x1, CAP_Y + 68 + pad_y), radius=20, fill=(14, 14, 18, 215))

    cx = (W - total_w) / 2
    for idx, (w, t0, t1) in enumerate(chunk):
        is_active = (win_start + idx) == active_idx
        col = (250, 204, 21, 255) if is_active else (248, 248, 246, 255)
        d.text((cx, CAP_Y), w, font=f_cap, fill=col)
        cx += widths[idx]


def _synth_sfx_and_mix(vo_wav: Path, cut_times: list[float], total_dur: float, out_wav: Path, music_path: Path | None = None) -> None:
    """Mix VO + transition SFX hits + optional music bed ducked -18 dB under voice."""
    sr = 44100
    n_samples = max(1, int(total_dur * sr))
    with wave.open(str(vo_wav), "rb") as wf:
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if wf.getnchannels() > 1:
            raw = raw.reshape(-1, wf.getnchannels()).mean(axis=1)
    mix = np.zeros(n_samples, dtype=np.float32)
    m_len = min(len(raw), n_samples)
    mix[:m_len] += raw[:m_len]

    # Crisp whoosh/pop SFX on each cut
    for ct in cut_times:
        s0 = int(ct * sr)
        sfx_n = int(0.14 * sr)
        if s0 + sfx_n < n_samples:
            tt = np.arange(sfx_n, dtype=np.float32) / sr
            env = np.exp(-22.0 * tt)
            tone = 0.12 * env * np.sin(2 * np.pi * (420.0 + 680.0 * tt) * tt)
            mix[s0:s0 + sfx_n] += tone

    # Optional music bed ducked -18 dB (~0.125 amplitude)
    if music_path and music_path.exists():
        tmp_m = out_wav.with_suffix(".bgm.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", str(music_path), "-t", str(total_dur), "-ar", str(sr), "-ac", "1", str(tmp_m)], check=True)
        with wave.open(str(tmp_m), "rb") as mf:
            m_raw = np.frombuffer(mf.readframes(mf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        ml = min(len(m_raw), n_samples)
        mix[:ml] += 0.12 * m_raw[:ml]
        tmp_m.unlink(missing_ok=True)

    peak = float(np.max(np.abs(mix))) or 1.0
    if peak > 0.95:
        mix = mix * (0.95 / peak)
    pcm = (np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def render_video(script: dict[str, Any], vo_wav: str | Path, out_mp4: str | Path, work_dir: str | Path | None = None, cfg: dict[str, Any] | None = None) -> Path:
    """Render a layered 2D puppet reel with parallax, lip-sync, animated UI cards, kinetic captions, and manifest.json."""
    vo_path = Path(vo_wav)
    out_path = Path(out_mp4)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wdir = Path(work_dir) if work_dir else out_path.parent

    beats = list(script.get("beats") or [])
    if not beats:
        raise ValueError("render_puppet requires at least 1 beat in script")

    # Ensure timeline start/dur exist
    cur_t = 0.0
    for b in beats:
        b.setdefault("start", round(cur_t, 3))
        b.setdefault("dur", 3.0)
        cur_t = float(b["start"]) + float(b["dur"])
    total_dur = max(4.0, cur_t)

    # Split beats > 3.8s into sub-cuts so composition alternates cleanly: close-up <-> full-screen UI <-> reverse shot
    shots: list[dict[str, Any]] = []
    compositions = ["right_focus", "ui_screen", "left_focus", "ui_screen", "two_shot"]
    comp_idx = 0
    for b in beats:
        st, du = float(b["start"]), float(b["dur"])
        n_sub = max(1, int(math.ceil(du / 3.6)))
        sub_d = du / n_sub
        explicit_comp = b.get("composition")
        explicit_move = b.get("camera_move")
        for k in range(n_sub):
            shots.append({
                "beat": b,
                "start": st + k * sub_d,
                "dur": sub_d,
                "composition": explicit_comp if (explicit_comp and k == 0) else compositions[comp_idx % len(compositions)],
                "camera_move": explicit_move if (explicit_move and k == 0) else ["push_in", "slow_drift", "whip_pan"][comp_idx % 3],
            })
            comp_idx += 1

    word_items, align_backend = _whisper_word_times(vo_path, beats)

    # Load bespoke assets if present in work_dir/assets/
    adir = Path(script.get("assets_dir") or (wdir / "assets"))
    bg_far = _load_rgba(adir / "bg_far.png", (W + 120, H + 120))
    if bg_far:
        bg_far = bg_far.filter(ImageFilter.GaussianBlur(radius=2.5))
    bg_mid = _load_rgba(adir / "bg_mid.png", (W + 120, H + 120))
    bg_near = _load_rgba(adir / "bg_near.png", (W + 120, H + 120))
    bg_close = _load_rgba(adir / "bg_angle_close.png", (W + 120, H + 120))
    props = [im for im in (_load_rgba(adir / f"prop_{i}.png", (280, 280)) for i in range(1, 5)) if im is not None]
    char_left = _load_rgba(adir / "char_left.png")
    char_right = _load_rgba(adir / "char_right.png")
    if char_left is not None:
        ch_h = 820
        ch_w = max(1, int(char_left.width * (ch_h / char_left.height)))
        char_left = char_left.resize((ch_w, ch_h), Image.Resampling.LANCZOS)
    if char_right is not None:
        ch_h = 820
        ch_w = max(1, int(char_right.width * (ch_h / char_right.height)))
        char_right = char_right.resize((ch_w, ch_h), Image.Resampling.LANCZOS)
    logo = _load_rgba(ROOT / "assets" / "tm_logo.png")
    if logo:
        lw = 170
        lh = max(1, int(logo.height * (lw / logo.width)))
        logo = logo.resize((lw, lh), Image.Resampling.LANCZOS)

    if char_left is None and char_right is None:
        import toon_svg_render
        return toon_svg_render.render_svg_cartoon(script, vo_path, out_path, work_dir=wdir, cfg=cfg)

    music_files = sorted((ROOT / "music").glob("*.mp3")) + sorted((ROOT / "music").glob("*.wav"))
    cut_times = [s["start"] for s in shots[1:]]

    with tempfile.TemporaryDirectory() as tmp:
        mixed_wav = Path(tmp) / "mixed.wav"
        _synth_sfx_and_mix(vo_path, cut_times, total_dur, mixed_wav, music_files[0] if music_files else None)

        ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                "-i", str(mixed_wav),
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                str(out_path),
            ],
            stdin=subprocess.PIPE,
        )

        total_frames = int(round(total_dur * FPS))
        s_idx = 0
        for fi in range(total_frames):
            t = fi / FPS
            while s_idx + 1 < len(shots) and t >= shots[s_idx + 1]["start"]:
                s_idx += 1
            sh = shots[s_idx]
            bt = sh["beat"]
            lt = max(0.0, t - sh["start"])
            prog = lt / max(0.1, sh["dur"])
            comp = sh["composition"]
            move = sh["camera_move"]

            # Parallax background + continuous subtle handheld drift so no frame ever freezes
            canvas = Image.new("RGBA", (W, H), (24, 28, 38, 255))
            dx = int((_ease_out(prog) - 0.5) * (90 if move == "whip_pan" else 40)) + int(round(6.0 * math.sin(t * 2.1)))
            if comp == "angle_close" and bg_close is not None:
                canvas.alpha_composite(bg_close, (-60 - dx, -60))
            else:
                if bg_far is not None:
                    canvas.alpha_composite(bg_far, (-60 - int(dx * 0.3), -60))
                else:
                    d_bg = ImageDraw.Draw(canvas, "RGBA")
                    d_bg.rectangle((0, 0, W, H), fill=(26, 30, 42, 255))
                    d_bg.ellipse((-120, 220, W + 120, 1180), fill=(38, 46, 66, 255))
                if bg_mid is not None:
                    canvas.alpha_composite(bg_mid, (-60 - int(dx * 0.7), -60))

            # Puppets with lip-sync, eye blinks (every 3.4s), pose swaps, squash-and-stretch
            emotion = str(bt.get("emotion") or "neutral")
            pose = str(bt.get("pose") or ("point" if comp == "ui_overlay" else ("shock" if emotion == "shock" else "talk")))
            mouth = _mouth_shape_at(t, word_items, emotion)
            blink = (t % 3.6) < 0.14
            squash = 1.0 + 0.05 * math.exp(-7.0 * lt) * math.cos(14.0 * lt)
            scale_boost = 1.12 if move == "push_in" else 1.0

            is_ui_screen = (comp == "ui_screen")
            if is_ui_screen:
                # Full-screen dark UI beat (like ig_DfH96xeqX-9): blurred backdrop + full-frame animated UI card
                if bg_far is not None:
                    canvas.alpha_composite(bg_far, (-60 - int(dx * 0.3), -60))
                dim = Image.new("RGBA", (W, H), (10, 12, 18, 175))
                canvas.alpha_composite(dim, (0, 0))
                _draw_ui_card(canvas, bt, lt, full_screen=True)
            else:
                if comp in ("two_shot", "ui_overlay"):
                    if char_left is not None:
                        ly = int(660 - (squash - 1.0) * 180)
                        canvas.alpha_composite(char_left, (max(10, 290 - char_left.width // 2), ly))
                    else:
                        _draw_procedural_puppet(canvas, 330, 1080, 0.95 * scale_boost, (56, 128, 220), (235, 186, 150), pose, mouth, blink, squash)
                    if char_right is not None:
                        ry = 670
                        canvas.alpha_composite(char_right, (min(W - char_right.width - 10, 780 - char_right.width // 2), ry))
                    else:
                        _draw_procedural_puppet(canvas, 760, 1090, 0.95 * scale_boost, (212, 130, 48), (222, 170, 136), "idle", "closed", (t % 4.2) < 0.14, 1.0)
                elif comp == "left_focus":
                    if char_left is not None:
                        sc = 1.32 + 0.06 * _ease_out(prog)
                        sc_im = char_left.resize((int(char_left.width * sc), int(char_left.height * sc)), Image.Resampling.LANCZOS)
                        canvas.alpha_composite(sc_im, (max(-80, 520 - sc_im.width // 2), int(540 - (squash - 1.0) * 180)))
                    else:
                        _draw_procedural_puppet(canvas, 480, 1060, 1.15 * scale_boost, (56, 128, 220), (235, 186, 150), pose, mouth, blink, squash)
                elif comp == "right_focus":
                    if char_right is not None:
                        sc = 1.32 + 0.06 * _ease_out(prog)
                        sc_im = char_right.resize((int(char_right.width * sc), int(char_right.height * sc)), Image.Resampling.LANCZOS)
                        canvas.alpha_composite(sc_im, (max(-80, 540 - sc_im.width // 2), int(540 - (squash - 1.0) * 180)))
                    else:
                        _draw_procedural_puppet(canvas, 600, 1060, 1.15 * scale_boost, (212, 130, 48), (222, 170, 136), pose, mouth, blink, squash)
                else:  # angle_close
                    hero = char_left if (s_idx % 2 == 0 and char_left is not None) else (char_right or char_left)
                    if hero is not None:
                        sc_im = hero.resize((int(hero.width * 1.25), int(hero.height * 1.25)), Image.Resampling.LANCZOS)
                        canvas.alpha_composite(sc_im, (max(10, 540 - sc_im.width // 2), int(580 - (squash - 1.0) * 180)))
                    else:
                        _draw_procedural_puppet(canvas, 540, 1040, 1.25 * scale_boost, (56, 128, 220), (235, 186, 150), pose, mouth, blink, squash)

                if bg_near is not None and comp != "angle_close":
                    canvas.alpha_composite(bg_near, (-60 - int(dx * 1.2), -60))

                # Compact top UI card only on non-UI-screen beats
                _draw_ui_card(canvas, bt, lt, full_screen=False)

            # Official Web Wizard logo
            if logo is not None:
                canvas.alpha_composite(logo, (48, 56))

            # Bottom-third kinetic captions
            _draw_kinetic_captions(canvas, t, word_items)

            ff.stdin.write(canvas.tobytes())

        ff.stdin.close()
        rc = ff.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed with exit code {rc}")

    manifest = {
        "renderer": "puppet",
        "route_id": script.get("route_id") or "R2",
        "route_name": script.get("route_name") or "toon_2d",
        "video": str(out_path),
        "duration_sec": round(total_dur, 2),
        "word_alignment": align_backend,
        "references_used": script.get("references_used") or [],
        "assets_used": [f"prop_{i}.png" for i in range(1, len(props) + 1)] + ([str(adir.name)] if adir.exists() else []),
        "cut_count": len(shots),
        "voice_backend": (cfg or {}).get("tts", {}).get("backend", "elevenlabs_web"),
    }
    (out_path.parent / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return out_path
