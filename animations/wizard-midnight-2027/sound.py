import json
import pathlib
import subprocess
import numpy as np
from scipy.io.wavfile import read as wav_read, write as wav_write
from scipy.signal import butter, sosfilt

ROOT = pathlib.Path(__file__).resolve().parent
DLG = ROOT / "dialogue"
SR = 48000
DUR = 26.0
N = int(DUR * SR)

PLACEMENTS = [
    (0, 0.40),
    (1, 4.55),
    (2, 10.25),
    (3, 13.95),
    (4, 19.35),
]

BURSTS = [13.92, 14.65, 15.40, 16.30, 17.25, 18.45, 19.60, 20.85, 22.25, 23.80]


def load_mono(path: pathlib.Path) -> np.ndarray:
    sr, data = wav_read(str(path))
    if data.dtype == np.int16:
        arr = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        arr = data.astype(np.float32) / 2147483648.0
    else:
        arr = data.astype(np.float32)
    if arr.ndim > 1:
        arr = arr.mean(axis=1)
    if sr != SR:
        raise ValueError(f"Expected {SR}Hz, got {sr}Hz for {path}")
    return arr


def smooth_envelope(sig: np.ndarray, win_ms: float = 120.0) -> np.ndarray:
    w = max(1, int(SR * win_ms / 1000.0))
    rect = np.abs(sig)
    kernel = np.ones(w, dtype=np.float32) / w
    env = np.convolve(rect, kernel, mode="same")
    # Dilate slightly so music ducks ahead of syllables and holds between words
    w2 = max(1, int(SR * 0.28))
    k2 = np.ones(w2, dtype=np.float32)
    active = np.convolve((env > 0.015).astype(np.float32), k2, mode="same")
    active = np.clip(active / (w2 * 0.15), 0.0, 1.0)
    # Smooth step
    return np.convolve(active, np.ones(int(SR * 0.12), dtype=np.float32) / int(SR * 0.12), mode="same")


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
    env = np.minimum(1.0, t * 280.0) * np.exp(-3.6 * t / max(dur, 0.05))
    buf[i:i + m] += v * level * env


def main():
    voice = np.zeros(N, dtype=np.float32)
    timeline = []
    for idx, t0 in PLACEMENTS:
        clip = load_mono(DLG / f"{idx}.wav")
        # Peak-normalize each line cleanly so Rogan and Ananya sit at matching loudness
        peak = np.max(np.abs(clip)) + 1e-6
        clip = clip * (0.78 / peak)
        s = int(t0 * SR)
        e = min(N, s + len(clip))
        voice[s:e] += clip[:e - s]
        timeline.append({"id": idx, "start": t0, "end": round(t0 + (e - s) / SR, 3)})

    # Build 30fps amplitude envelope for 3D UI voice reactive animations
    fps = 30
    total_frames = int(DUR * fps)
    spk_env = []
    spf = SR // fps
    for f in range(total_frames):
        seg = voice[f * spf:(f + 1) * spf]
        rms = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0
        spk_env.append(round(min(1.0, rms * 4.5), 3))
    (DLG / "envelope.json").write_text(json.dumps({"timeline": timeline, "fps": fps, "rms": spk_env}))

    # Build music + SFX bed
    music = np.zeros(N, dtype=np.float32)
    sfx = np.zeros(N, dtype=np.float32)
    rng = np.random.default_rng(2027)

    # Act 1 (0 - 13.55s): reflective midnight anticipation chords (Am9 -> Fmaj7 -> Dm9 -> Em7 -> Fmaj7 -> Gsus4)
    act1_chords = [
        (0.0, [45, 57, 60, 64, 71]),
        (2.3, [41, 57, 60, 64, 69]),
        (4.6, [50, 57, 60, 64, 69]),
        (7.2, [40, 55, 59, 62, 67]),
        (9.8, [41, 53, 57, 60, 69]),
        (11.6, [43, 55, 60, 62, 67]),
    ]
    for s, chord in act1_chords:
        for j, n in enumerate(chord):
            add_note(music, s + 0.04 * j, 2.8, 0.16 if j == 0 else 0.07, n)

    # Subtle midnight clock ticks (1s - 10s) and countdown ticks synced to ElevenLabs 3-2-1
    for sec in range(1, 11):
        add_note(sfx, sec * 1.0, 0.035, 0.055, None, 3800, rng)
    for tick in [11.68, 12.45, 13.21]:
        add_note(sfx, tick, 0.06, 0.14, None, 4800, rng)
        add_note(sfx, tick, 0.11, 0.10, 76)

    # Mechanical key press + deep sub-boom at 13.55s
    add_note(sfx, 13.52, 0.065, 0.28, None, 5200, rng)
    add_note(sfx, 13.58, 0.08, 0.26, 54)
    add_note(sfx, 13.60, 0.85, 0.25, 36)

    # Act 2 (13.65 - 26.0s): triumphant golden New Year progression (Cadd9 -> G/B -> Am7 -> Fmaj9 -> G -> C)
    act2_chords = [
        (13.65, [36, 55, 60, 64, 74]),
        (15.70, [43, 55, 59, 62, 71]),
        (17.80, [45, 57, 60, 64, 72]),
        (19.90, [41, 53, 57, 60, 69]),
        (22.00, [43, 55, 59, 62, 71]),
        (23.80, [36, 48, 55, 60, 64, 72]),
    ]
    for s, chord in act2_chords:
        for j, n in enumerate(chord):
            add_note(music, s + 0.03 * j, 2.8, 0.22 if j == 0 else 0.095, n)

    # Sparkling celebratory bell melody in Act 2
    melody = [76, 0, 79, 81, 0, 84, 83, 0, 79, 76, 0, 79, 84, 86, 88, 0, 84, 83, 0, 79, 81, 0, 84, 86, 88, 0, 91, 88, 0, 84, 0, 79, 84, 0, 88, 84]
    for j, n in enumerate(melody):
        t_note = 13.80 + j * 0.29
        if n and t_note < 25.1:
            add_note(music, t_note, 1.15, 0.095, n)

    # Firework launches, booms & high crackles
    for s in BURSTS:
        add_note(sfx, s, 0.65, 0.16, None, 150, rng)
        add_note(sfx, s, 0.35, 0.075, None, 2600, rng)
        for _ in range(22):
            add_note(sfx, s + rng.uniform(0.08, 0.60), 0.03, 0.025, None, 7200, rng)

    # Gentle stereo shimmer on music
    music_l = music + 0.18 * np.roll(music, 14400)
    music_r = 0.92 * music + 0.08 * np.roll(music, 600) + 0.18 * np.roll(music, 14900)

    # Duck music & sfx smoothly under speech
    duck = 1.0 - 0.65 * smooth_envelope(voice)
    sfx_duck = 1.0 - 0.45 * smooth_envelope(voice)

    mix_l = voice * 0.95 + music_l * duck + sfx * sfx_duck
    mix_r = voice * 0.95 + music_r * duck + sfx * sfx_duck

    stereo = np.stack([mix_l, mix_r], axis=1)
    # Soft saturation + tail fade
    stereo = np.tanh(stereo * 1.15) * 0.88
    fade_len = int(0.45 * SR)
    stereo[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)[:, None]

    raw_mix = ROOT / "mix_raw.wav"
    final_mix = ROOT / "mix.wav"
    wav_write(str(raw_mix), SR, (np.clip(stereo, -1.0, 1.0) * 32767).astype(np.int16))

    # Loudness normalize cleanly to -15 LUFS / -1.5 dBTP at 48kHz stereo
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_mix),
            "-af", "loudnorm=I=-15:TP=-1.5:LRA=9",
            "-ar", "48000", "-ac", "2",
            str(final_mix),
        ],
        check=True,
    )
    raw_mix.unlink(missing_ok=True)
    print("Wrote", final_mix)


if __name__ == "__main__":
    main()
