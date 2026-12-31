from scipy.signal import fftconvolve
import json
import pathlib
import subprocess
import numpy as np
from scipy.io.wavfile import read as wav_read, write as wav_write
from scipy.signal import butter, sosfilt

ROOT = pathlib.Path(__file__).resolve().parent
DLG = ROOT / "dialogue"
SR = 48000
info=json.load(open('motion.json'));T=info['times'];DUR=info['frames']/24
N = int(DUR * SR)

PLACEMENTS = json.loads((ROOT/'places.json').read_text())
BURSTS = [T[30]+x for x in (0,1.25,2.61,3.66)]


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
    env = fftconvolve(np.abs(sig), np.ones(w, dtype=np.float32) / w, mode="same")
    w2 = max(1, int(SR * 0.28))
    active = fftconvolve((env > 0.014).astype(np.float32), np.ones(w2, dtype=np.float32), mode="same")
    active = np.clip(active / (w2 * 0.14), 0.0, 1.0)
    return fftconvolve(active, np.ones(int(SR * 0.12), dtype=np.float32) / int(SR * 0.12), mode="same")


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
    vikram_voice = np.zeros(N, dtype=np.float32)
    meera_voice = np.zeros(N, dtype=np.float32)
    timeline = []

    for idx, t0, spk in PLACEMENTS:
        clip = load_mono(DLG / f"{idx}.wav")
        peak = np.max(np.abs(clip)) + 1e-6
        clip = clip * (0.80 / peak)
        s = int(t0 * SR)
        e = min(N, s + len(clip))
        seg = clip[:e - s]
        voice[s:e] += seg
        if spk == "VIKRAM":
            vikram_voice[s:e] += seg
        elif spk == "RAO":
            meera_voice[s:e] += seg
        timeline.append({"id": idx, "speaker": spk, "start": t0, "end": round(t0 + (e - s) / SR, 3)})

    fps = 24
    total_frames = int(DUR * fps)
    spf = SR // fps
    v_rms, m_rms = [], []
    for f in range(total_frames):
        s0, s1 = f * spf, (f + 1) * spf
        vr = float(np.sqrt(np.mean(vikram_voice[s0:s1] ** 2)))
        mr = float(np.sqrt(np.mean(meera_voice[s0:s1] ** 2)))
        v_rms.append(round(min(1.0, vr * 4.5), 3))
        m_rms.append(round(min(1.0, mr * 4.5), 3))
    (DLG / "envelope.json").write_text(json.dumps({"timeline": timeline, "fps": fps, "vikram": v_rms, "meera": m_rms}))

    music = np.zeros(N, dtype=np.float32)
    sfx = np.zeros(N, dtype=np.float32)
    rng = np.random.default_rng(202701)

    for at in np.arange(.05,2.9,.4):
        tick=rng.normal(size=2400)*np.exp(-np.arange(2400)/310)
        sfx[int(at*SR):int(at*SR)+2400]+=tick*.12
    # Act 1-2 (0 - 15.8s): energetic rhythmic business groove
    act1_chords = [
        (0.0, [45, 57, 60, 64, 71]),
        (2.4, [41, 57, 60, 64, 69]),
        (4.8, [50, 57, 60, 64, 69]),
        (7.2, [43, 55, 59, 62, 67]),
        (9.6, [45, 57, 60, 64, 72]),
        (12.2, [41, 53, 57, 60, 69]),
        (14.0, [43, 55, 59, 62, 71]),
    ]
    for s, chord in act1_chords:
        for j, n in enumerate(chord):
            add_note(music, s + 0.035 * j, 2.7, 0.16 if j == 0 else 0.065, n)

    # WhatsApp notification double-pings in Act 1
    for p_t in [T[7]+.63,T[10]+1.73,T[27]-.25]:
        add_note(sfx, p_t, 0.14, 0.13, 88)
        add_note(sfx, p_t + 0.09, 0.18, 0.14, 93)

    # Unification lock chimes as 4 cubes snap into Web Wizard Core (11.5 - 15.6s)
    for idx, ch_t in enumerate([T[3]+1,T[3]+3.6,T[11]+2.6,T[25]+.44]):
        add_note(sfx, ch_t, 0.35, 0.14, 72 + idx * 4)
    add_note(sfx, T[30], 0.55, 0.24, 36)
    add_note(sfx, T[30], 0.35, 0.18, 84)

    # Act 4-5 (16.0 - 31.0s): uplifting celebratory New Year 2027 progression
    act2_chords = [
        (16.0, [36, 55, 60, 64, 74]),
        (18.4, [43, 55, 59, 62, 71]),
        (20.8, [45, 57, 60, 64, 72]),
        (23.2, [41, 53, 57, 60, 69]),
        (25.6, [43, 55, 59, 62, 71]),
        (28.0, [36, 48, 55, 60, 64, 72]),
    ]
    act2_chords += [(30.1,[43,55,59,62]),(31.9,[36,52,60,64,72])]
    act2_chords += [(x+16,c) for x,c in act2_chords]
    act2_chords=[(t+offset,c) for offset in (0,32,64) for t,c in act2_chords if t+offset<T[30]-1.4]+[(T[30],[36,55,60,64,72]),(T[30]+2,[36,48,60,67,76])]
    for s, chord in act2_chords:
        for j, n in enumerate(chord):
            add_note(music, s + 0.03 * j, 2.9, 0.22 if j == 0 else 0.095, n)

    melody = [76, 0, 79, 81, 0, 84, 83, 0, 79, 76, 0, 79, 84, 86, 88, 0, 84, 83, 0, 79, 81, 0, 84, 86, 88, 0, 91, 88, 0, 84, 0, 79, 84, 0, 88, 84, 0, 91, 88, 0, 84]
    for j, n in enumerate(melody):
        t_note = T[30]-9 + j * 0.33
        if n and t_note < DUR-.5:
            add_note(music, t_note, 1.15, 0.095, n)

    add_note(sfx,T[7]+1.14,.19,.095,93)
    add_note(sfx,T[7]+1.15,.12,.13,None,2550,rng)
    for t in np.arange(T[7]+1.45,T[8]-.13,.25):add_note(sfx,t,.06,.09,None,940,rng)
    for at in [T[19]+2.18,T[19]+2.52]:add_note(sfx,at,.44,.105,84)
    for at in [T[7]+1.29,T[10]+1.85,T[26]+1.36,T[28]+.38]:add_note(sfx,at,.065,.16,None,1260,rng)
    # Fireworks
    for s in BURSTS:
        add_note(sfx, s, 0.65, 0.07, None, 150, rng)
        add_note(sfx, s, 0.35, 0.04, None, 2600, rng)
        for _ in range(18):
            add_note(sfx, s + rng.uniform(0.08, 0.58), 0.03, 0.024, None, 7200, rng)

    music_l = music + 0.18 * np.roll(music, 14400)
    music_r = 0.92 * music + 0.08 * np.roll(music, 600) + 0.18 * np.roll(music, 14900)

    duck = 1.0 - 0.65 * smooth_envelope(voice)
    sfx_duck = 1.0 - 0.45 * smooth_envelope(voice)

    stereo = np.stack([
        voice * 0.95 + music_l * .31 * duck + sfx * sfx_duck,
        voice * 0.95 + music_r * .31 * duck + sfx * sfx_duck,
    ], axis=1)

    stereo = np.tanh(stereo * 1.15) * 0.88
    fade_len = int(0.45 * SR)
    stereo[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)[:, None]

    raw_mix = ROOT / "mix_raw.wav"
    final_mix = ROOT / "mix.wav"
    wav_write(str(raw_mix), SR, (np.clip(stereo, -1.0, 1.0) * 32767).astype(np.int16))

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
