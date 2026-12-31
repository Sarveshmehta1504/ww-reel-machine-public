#!/usr/bin/env python3
"""Assemble timed dialogue, original procedural score, SFX, and lip-sync envelope for electronics-600."""
import json
import math
import pathlib
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

HERE = pathlib.Path(__file__).resolve().parent
DLG = HERE / "dialogue"
SR = 48000
FPS = 24


def read_mono_48k(path: pathlib.Path) -> np.ndarray:
    sr, data = wavfile.read(str(path))
    if data.dtype == np.int16:
        x = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        x = data.astype(np.float32) / 2147483648.0
    else:
        x = data.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    assert sr == SR, f"Expected {SR}, got {sr}"
    return x


def env_sfx_tick(t):
    return np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 90) * 0.22 + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 60) * 0.14


def sfx_chaching(rng):
    dur = 0.72
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    bell = (
        np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 7.5) * 0.35
        + np.sin(2 * np.pi * 2637 * t) * np.exp(-t * 9.0) * 0.26
        + np.sin(2 * np.pi * 3520 * t) * np.exp(-t * 11.5) * 0.18
    )
    drawer = rng.normal(0, 0.12, len(t)) * np.exp(-((t - 0.03) / 0.025) ** 2)
    return (bell + drawer).astype(np.float32)


def sfx_pop(freq=560):
    dur = 0.16
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = freq * (1.0 + 0.9 * np.exp(-t * 28))
    phase = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(phase) * np.exp(-t * 22) * 0.28).astype(np.float32)


def sfx_boom():
    dur = 0.55
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = 115 * np.exp(-t * 4.5) + 42
    phase = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(phase) * np.exp(-t * 5.0) * 0.45).astype(np.float32)


def sfx_whoosh(rng, dur=0.28):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    n = rng.normal(0, 1, len(t))
    sos = butter(3, [320, 2200], btype="bandpass", fs=SR, output="sos")
    w = sosfilt(sos, n)
    env = np.sin(np.pi * t / dur) ** 1.6
    return (w * env * 0.35).astype(np.float32)


def sfx_bell():
    dur = 0.85
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (
        (np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 4.5) * 0.26
         + np.sin(2 * np.pi * 2637.0 * t) * np.exp(-t * 7.2) * 0.14)
    ).astype(np.float32)


def add_clip(buf: np.ndarray, start_sec: float, clip: np.ndarray, gain: float = 1.0):
    i0 = max(0, int(round(start_sec * SR)))
    i1 = min(len(buf), i0 + len(clip))
    if i1 > i0:
        buf[i0:i1] += clip[: i1 - i0] * gain


def build_music_bed(total_dur: float, timeline: list, rng) -> np.ndarray:
    """Warm playful marimba + acoustic bass + crisp shaker groove (original procedural score)."""
    n = int(math.ceil(total_dur * SR))
    m = np.zeros(n, dtype=np.float32)
    bpm = 112.0
    beat = 60.0 / bpm

    # D major / B minor storytelling progression
    # Root frequencies in Hz
    chords = [
        (146.83, [293.66, 369.99, 440.00, 587.33]),  # D
        (123.47, [246.94, 293.66, 369.99, 493.88]),  # Bm
        (196.00, [293.66, 392.00, 493.88, 587.33]),  # G
        (164.81, [329.63, 440.00, 493.88, 659.25]),  # A/Em feel
    ]
    # Find reveal/math times to vary energy!
    t_math = timeline[14]["start"] if len(timeline) > 14 else total_dur * 0.65
    t_end = timeline[-1]["start"] if timeline else total_dur * 0.85

    t_cur = 0.0
    step = 0
    while t_cur < total_dur:
        bar = (step // 4) % len(chords)
        beat_in_bar = step % 4
        root, arp = chords[bar]
        energy = 0.9 if t_cur < t_math else (1.15 if t_cur < t_end else 1.0)

        # Plucked warm bass on 0 and 2
        if beat_in_bar in (0, 2):
            bt = np.linspace(0, beat * 0.85, int(SR * beat * 0.85), endpoint=False)
            bass = (np.sin(2 * np.pi * root * bt) + 0.32 * np.sin(2 * np.pi * root * 2 * bt)) * np.exp(-bt * 4.8)
            add_clip(m, t_cur, bass.astype(np.float32), 0.085 * energy)

        # Light marimba eighth-note curiosity pattern
        for sub in (0, 0.5):
            note_f = arp[(step * 2 + int(sub * 2)) % len(arp)]
            if t_cur >= t_math:
                note_f *= 1.0 if sub == 0 else 1.5 if (step % 2 == 0) else 1.0
            nt = np.linspace(0, 0.24, int(SR * 0.24), endpoint=False)
            mar = (np.sin(2 * np.pi * note_f * nt) + 0.25 * np.sin(2 * np.pi * note_f * 2.75 * nt) * np.exp(-nt * 28)) * np.exp(-nt * 12.0)
            add_clip(m, t_cur + sub * beat, mar.astype(np.float32), 0.036 * energy)

        # Crisp soft shaker on off-beats
        if beat_in_bar in (1, 3) or t_cur >= t_math:
            st = np.linspace(0, 0.06, int(SR * 0.06), endpoint=False)
            sh = rng.normal(0, 1, len(st)) * np.exp(-st * 65)
            sos = butter(2, 5500, btype="highpass", fs=SR, output="sos")
            sh = sosfilt(sos, sh)
            add_clip(m, t_cur + 0.5 * beat, sh.astype(np.float32), 0.024 * energy)

        t_cur += beat
        step += 1

    # Soft fade-in / fade-out
    fi = min(int(0.6 * SR), n)
    fo = min(int(1.6 * SR), n)
    m[:fi] *= np.linspace(0, 1, fi)
    m[-fo:] *= np.linspace(1, 0, fo)
    return m


def main():
    manifest = json.loads((DLG / "manifest.json").read_text())
    rng = np.random.default_rng(600)

    # Natural snappy pacing pauses between lines
    pauses = {
        0: 0.35, 1: 0.28, 2: 0.28, 3: 0.32, 4: 0.24, 5: 0.34,
        6: 0.24, 7: 0.28, 8: 0.28, 9: 0.30, 10: 0.32, 11: 0.22,
        12: 0.36, 13: 0.32, 14: 0.28, 15: 0.36, 16: 0.90,
    }

    t = 0.28
    timeline = []
    clips = []
    for item in manifest:
        x = read_mono_48k(DLG / item["wav"])
        dur = len(x) / SR
        entry = {
            **item,
            "start": round(t, 3),
            "end": round(t + dur, 3),
            "duration": round(dur, 3),
        }
        timeline.append(entry)
        clips.append((t, x, item["speaker"]))
        t += dur + pauses.get(item["id"], 0.30)

    total_dur = round(t + 0.4, 2)
    total_frames = int(round(total_dur * FPS))
    n = int(math.ceil(total_dur * SR))

    voice_buf = np.zeros(n, dtype=np.float32)
    for start, x, _ in clips:
        # Normalize each take gently before mixing
        peak = max(1e-4, float(np.max(np.abs(x))))
        x_norm = x * min(1.0, 0.85 / peak)
        add_clip(voice_buf, start, x_norm, 1.0)

    # Music bed ducked automatically under speech
    music = build_music_bed(total_dur, timeline, rng)
    # Envelope follower for gentle ducking
    hop = int(SR / 50)
    v_rms = np.array([
        np.sqrt(np.mean(voice_buf[i : i + hop] ** 2))
        for i in range(0, n, hop)
    ])
    v_act = np.clip(v_rms * 8.0, 0.0, 1.0)
    # Smooth ducking curve
    kernel = np.ones(12) / 12.0
    v_act_s = np.convolve(v_act, kernel, mode="same")
    duck = np.interp(np.arange(n), np.arange(len(v_act_s)) * hop, 1.0 - 0.58 * v_act_s)
    bed = music * duck

    sfx = np.zeros(n, dtype=np.float32)
    # Whoosh on scene transitions
    for idx in (1, 2, 3, 4, 6, 8, 10, 11, 13, 14, 15, 16):
        if idx < len(timeline):
            add_clip(sfx, max(0.0, timeline[idx]["start"] - 0.14), sfx_whoosh(rng), 0.45)
    # Pops on hook ₹600 & 3x!
    add_clip(sfx, timeline[0]["start"] + 1.8, sfx_pop(620), 0.55)
    add_clip(sfx, timeline[0]["end"] - 0.6, sfx_chaching(rng), 0.42)
    # Clock ticks during workshop/mockery
    if len(timeline) > 3:
        tt = np.linspace(0, 0.08, int(SR * 0.08), endpoint=False)
        for k in range(3):
            add_clip(sfx, timeline[3]["end"] - 1.1 + k * 0.36, env_sfx_tick(tt).astype(np.float32), 0.6)
    # Door chime when couple enters Suresh's shop
    if len(timeline) > 8:
        add_clip(sfx, timeline[8]["start"] + 0.1, sfx_bell(), 0.48)
    # Reveal bass boom on Karan's shock!
    if len(timeline) > 11:
        add_clip(sfx, timeline[11]["start"] - 0.05, sfx_boom(), 0.52)
    # Cash register cha-ching & coin pops on math scenes!
    if len(timeline) > 14:
        for k in range(4):
            add_clip(sfx, timeline[14]["start"] + 0.4 + k * 0.65, sfx_pop(520 + k * 110), 0.52)
        add_clip(sfx, timeline[14]["end"] - 0.5, sfx_chaching(rng), 0.68)
    if len(timeline) > 15:
        add_clip(sfx, timeline[15]["start"] + 1.5, sfx_chaching(rng), 0.62)
        add_clip(sfx, timeline[15]["end"] - 0.8, sfx_chaching(rng), 0.72)
    if len(timeline) > 16:
        add_clip(sfx, timeline[16]["start"] + 0.2, sfx_bell(), 0.45)

    mono_mix = voice_buf + bed + sfx
    # Subtle stereo width on music + centered crisp voice
    stereo_L = voice_buf * 1.0 + bed * 1.04 + sfx * 0.96
    stereo_R = voice_buf * 1.0 + bed * 0.96 + sfx * 1.04
    stereo = np.stack([stereo_L, stereo_R], axis=1)
    peak = max(1e-4, float(np.max(np.abs(stereo))))
    if peak > 0.95:
        stereo *= 0.95 / peak

    raw_wav = HERE / "mix_raw.wav"
    final_wav = HERE / "mix.wav"
    wavfile.write(str(raw_wav), SR, np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16))

    # Broadcast loudness normalize to -14.5 LUFS, -1.5 dBTP, 48kHz stereo
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=9",
            "-ar", "48000", "-ac", "2", str(final_wav),
        ],
        check=True,
    )
    raw_wav.unlink(missing_ok=True)

    # Frame-accurate lip-sync amplitude envelope per speaker
    mouth = {}
    for f in range(1, total_frames + 1):
        ts = (f - 1) / FPS
        i0 = int(ts * SR)
        i1 = min(n, i0 + int(SR / FPS))
        amp = float(np.sqrt(np.mean(voice_buf[i0:i1] ** 2))) if i1 > i0 else 0.0
        spk = None
        for entry in timeline:
            if entry["start"] <= ts <= entry["end"]:
                spk = entry["speaker"]
                break
        mouth[str(f)] = {"s": spk, "a": round(min(1.0, amp * 5.2), 3)}

    meta = {"fps": FPS, "duration": total_dur, "total_frames": total_frames, "timeline": timeline}
    (HERE / "timeline.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    (HERE / "mouth.json").write_text(json.dumps(mouth))
    print(f"Mixed {final_wav} | {total_dur:.2f}s | {total_frames} frames @ {FPS}fps")


if __name__ == "__main__":
    main()
