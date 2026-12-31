#!/usr/bin/env python3
"""Build 54.0s stereo 48kHz mix + 24fps lip-sync envelope for Web Wizard 2027 Blender reel."""
import json
import pathlib
import subprocess
import numpy as np
from scipy.io.wavfile import read as wav_read, write as wav_write
from scipy.signal import butter, sosfilt

ROOT = pathlib.Path(__file__).resolve().parent
DLG = ROOT / "dialogue"
SR = 48000
FPS = 24
DUR = 59.0
N = int(DUR * SR)
TOTAL_FRAMES = int(DUR * FPS)  # 1416

manifest = json.loads((DLG / "manifest.json").read_text())

# Per-line tempo (natural energetic Reels pacing)
TEMPOS = {
    0: 1.15,
    1: 1.13,
    2: 1.12,
    3: 1.06,
    4: 1.15,
    5: 1.07,
    6: 1.15,
    7: 1.08,
    8: 1.16,
    9: 1.04,
    10: 1.00,
    11: 1.14,
}

# Explicit gaps after each line (seconds) to leave breathing room for visual gags (clock, fan, scooter/door, fireworks)
GAPS_AFTER = {
    0: 0.30,
    1: 0.25,
    2: 0.22,
    3: 0.22,
    4: 0.35,  # beat for Inspector reaction
    5: 0.85,  # scooter + Rohan entering door!
    6: 0.20,
    7: 0.30,  # split-screen CLICK != VISIT flash
    8: 0.28,
    9: 0.20,
    10: 0.55, # Case closed stamp + transition to midnight fireworks!
    11: 0.0,
}


def load_respeed(idx: int, tempo: float) -> np.ndarray:
    src = DLG / f"{idx}.wav"
    if abs(tempo - 1.0) < 1e-3:
        sr, d = wav_read(str(src))
        assert sr == SR
        arr = d.astype(np.float32) / 32768.0
    else:
        raw = subprocess.check_output(
            [
                "ffmpeg", "-v", "error", "-i", str(src),
                "-af", f"atempo={tempo:.3f}",
                "-f", "f32le", "-ar", str(SR), "-ac", "1", "-",
            ]
        )
        arr = np.frombuffer(raw, dtype="<f4").copy()
    if arr.ndim > 1:
        arr = arr.mean(axis=1)
    peak = float(np.max(np.abs(arr)) + 1e-6)
    return arr * (0.84 / peak)


def smooth_envelope(sig: np.ndarray, win_ms: float = 120.0) -> np.ndarray:
    w = max(1, int(SR * win_ms / 1000.0))
    env = np.convolve(np.abs(sig), np.ones(w, dtype=np.float32) / w, mode="same")
    w2 = max(1, int(SR * 0.26))
    active = np.convolve((env > 0.014).astype(np.float32), np.ones(w2, dtype=np.float32), mode="same")
    active = np.clip(active / (w2 * 0.14), 0.0, 1.0)
    return np.convolve(active, np.ones(int(SR * 0.10), dtype=np.float32) / int(SR * 0.10), mode="same")


def add_note(buf, start, dur, level, midi=None, cutoff=900, rng=None):
    i = int(SR * start)
    if i >= len(buf) or i < 0:
        return
    m = min(int(SR * dur), len(buf) - i)
    if m <= 0:
        return
    t = np.arange(m, dtype=np.float32) / SR
    if midi is None:
        v = sosfilt(butter(2, cutoff, fs=SR, output="sos"), rng.normal(size=m)).astype(np.float32) * np.sqrt(SR / cutoff)
    else:
        f = 440.0 * (2.0 ** ((midi - 69) / 12.0)) * 2.0 * np.pi * t
        v = (np.sin(f) + 0.30 * np.sin(2.003 * f) + 0.12 * np.sin(3.99 * f) * np.exp(-5.0 * t)).astype(np.float32)
    env = np.minimum(1.0, t * 280.0) * np.exp(-3.5 * t / max(dur, 0.05))
    buf[i:i + m] += v * level * env


def main():
    voice = np.zeros(N, dtype=np.float32)
    tracks = {k: np.zeros(N, dtype=np.float32) for k in ("NARRATOR", "SHARMA", "INSPECTOR", "ROHAN")}
    timeline = []

    cursor = 0.22
    for item in manifest:
        idx = item["id"]
        spk = item["speaker"]
        clip = load_respeed(idx, TEMPOS[idx])
        dur = len(clip) / SR
        if cursor + dur > DUR - 1.3 and idx == 11:
            # Ensure final line ends cleanly at least 1.3s before EOF for New Year card hold
            pass
        s = int(cursor * SR)
        e = min(N, s + len(clip))
        seg = clip[:e - s]
        voice[s:e] += seg
        tracks[spk][s:e] += seg
        t0 = round(cursor, 3)
        t1 = round(cursor + (e - s) / SR, 3)
        timeline.append({
            "id": idx,
            "speaker": spk,
            "voice": item["voice"],
            "start": t0,
            "end": t1,
            "start_frame": int(round(t0 * FPS)) + 1,
            "end_frame": int(round(t1 * FPS)) + 1,
            "cap": item["cap"],
            "text": item["text"],
        })
        cursor = t1 + GAPS_AFTER[idx]

    print(f"Total dialogue end: {cursor:.2f}s / {DUR:.2f}s")
    assert cursor <= DUR - 0.8, f"Dialogue overflowed DUR={DUR}s (ended at {cursor:.2f}s)"

    # Per-frame lip-sync RMS envelope at 24 FPS
    spf = SR // FPS
    env_out = {"fps": FPS, "duration": DUR, "total_frames": TOTAL_FRAMES, "timeline": timeline}
    for spk in ("SHARMA", "INSPECTOR", "ROHAN", "NARRATOR"):
        arr = []
        sig = tracks[spk]
        for f in range(TOTAL_FRAMES):
            s0, s1 = f * spf, (f + 1) * spf
            rms = float(np.sqrt(np.mean(sig[s0:s1] ** 2)))
            arr.append(round(min(1.0, rms * 4.8), 3))
        env_out[spk.lower()] = arr
    (DLG / "envelope.json").write_text(json.dumps(env_out, indent=2, ensure_ascii=False))

    # Music + Comedy SFX bed
    music = np.zeros(N, dtype=np.float32)
    sfx = np.zeros(N, dtype=np.float32)
    rng = np.random.default_rng(202702)

    # Ticking clock in opening hook (0.05s - 6.6s)
    for at in np.arange(0.05, 6.6, 0.38):
        tick = rng.normal(size=2400) * np.exp(-np.arange(2400) / 290.0)
        i = int(at * SR)
        if i + 2400 < N:
            sfx[i:i + 2400] += tick * 0.13

    # Act 1-3 Investigative comedic groove (0s - 31.5s)
    t_webwiz = timeline[8]["start"]  # ~31.6s when Rohan introduces Web Wizard
    t_finale = timeline[11]["start"] - 0.35

    t_bar = 0.0
    chords_investigate = [
        [45, 57, 60, 64, 71],
        [41, 57, 60, 64, 69],
        [50, 57, 60, 64, 69],
        [43, 55, 59, 62, 67],
    ]
    bar_idx = 0
    while t_bar < t_webwiz - 0.5:
        chord = chords_investigate[bar_idx % len(chords_investigate)]
        for j, n in enumerate(chord):
            add_note(music, t_bar + 0.035 * j, 2.2, 0.14 if j == 0 else 0.058, n)
        # Light pizzicato pulse
        for step in range(4):
            add_note(music, t_bar + step * 0.55, 0.35, 0.045, chord[1 + (step % 3)] + 12)
        t_bar += 2.2
        bar_idx += 1

    # Phone loading / spinner ticks during Sharma's Wi-Fi bit (line 4)
    t_load = timeline[4]["start"]
    for k in range(8):
        add_note(sfx, t_load + k * 0.45, 0.08, 0.06, 84 if k % 2 == 0 else 79)

    # Door thud + footsteps when Rohan enters (between line 5 and 6)
    t_rohan_enter = timeline[5]["end"] + 0.15
    add_note(sfx, t_rohan_enter, 0.25, 0.22, None, 130, rng)
    add_note(sfx, t_rohan_enter + 0.28, 0.14, 0.12, None, 260, rng)
    add_note(sfx, t_rohan_enter + 0.50, 0.14, 0.12, None, 260, rng)

    # Laptop slam + notification ping on Web Wizard reveal (line 8)
    add_note(sfx, t_webwiz - 0.15, 0.22, 0.18, 36)
    for k in range(4):
        add_note(sfx, t_webwiz + 0.8 + k * 1.1, 0.25, 0.11, 76 + k * 3)

    # Order confirm chime (line 9) + Case closed stamp (line 10)
    t_conf = timeline[9]["start"]
    add_note(sfx, t_conf, 0.15, 0.14, 88)
    add_note(sfx, t_conf + 0.09, 0.22, 0.16, 95)
    t_closed = timeline[10]["start"] + 0.25
    add_note(sfx, t_closed, 0.35, 0.26, None, 140, rng)

    # Uplifting New Year 2027 progression (t_webwiz to DUR)
    chords_happy = [
        [36, 55, 60, 64, 74],
        [43, 55, 59, 62, 71],
        [45, 57, 60, 64, 72],
        [41, 53, 57, 60, 69],
        [43, 55, 59, 62, 71],
        [36, 48, 55, 60, 64, 72],
    ]
    t_h = t_webwiz
    hi = 0
    while t_h < DUR - 0.5:
        chord = chords_happy[hi % len(chords_happy)]
        for j, n in enumerate(chord):
            add_note(music, t_h + 0.03 * j, 2.5, 0.19 if j == 0 else 0.085, n)
        t_h += 2.3
        hi += 1

    # Celebratory sparkle arpeggio + fireworks in Finale
    melody = [76, 0, 79, 81, 0, 84, 83, 0, 79, 76, 0, 79, 84, 86, 88, 0, 84, 83, 0, 79, 84, 88, 91]
    for j, n in enumerate(melody):
        tn = t_finale + j * 0.42
        if n and tn < DUR - 0.5:
            add_note(music, tn, 1.0, 0.085, n)

    burst_times = [t_finale + k * 1.15 for k in range(10) if t_finale + k * 1.15 < DUR - 0.4]
    for s_t in burst_times:
        add_note(sfx, s_t, 0.60, 0.16, None, 150, rng)
        add_note(sfx, s_t, 0.35, 0.07, None, 2500, rng)
        for _ in range(16):
            add_note(sfx, s_t + rng.uniform(0.08, 0.55), 0.03, 0.025, None, 7200, rng)

    music_l = music + 0.16 * np.roll(music, 14400)
    music_r = 0.92 * music + 0.08 * np.roll(music, 600) + 0.16 * np.roll(music, 14900)

    duck = 1.0 - 0.66 * smooth_envelope(voice)
    sfx_duck = 1.0 - 0.42 * smooth_envelope(voice)

    stereo = np.stack([
        voice * 0.96 + music_l * duck + sfx * sfx_duck,
        voice * 0.96 + music_r * duck + sfx * sfx_duck,
    ], axis=1)

    stereo = np.tanh(stereo * 1.12) * 0.88
    fade_len = int(0.45 * SR)
    stereo[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)[:, None]

    raw_mix = ROOT / "mix_raw.wav"
    final_mix = ROOT / "mix.wav"
    wav_write(str(raw_mix), SR, (np.clip(stereo, -1.0, 1.0) * 32767).astype(np.int16))

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_mix),
            "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=9",
            "-ar", "48000", "-ac", "2",
            str(final_mix),
        ],
        check=True,
    )
    raw_mix.unlink(missing_ok=True)
    print("Wrote", final_mix)
    for item in timeline:
        print(f"  [{item['id']:2d}] {item['start']:5.2f}s - {item['end']:5.2f}s (f{item['start_frame']:4d}-f{item['end_frame']:4d}) {item['speaker']:9s}")


if __name__ == "__main__":
    main()
