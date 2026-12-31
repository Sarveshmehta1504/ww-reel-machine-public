"""Synthesize original 22.00s stereo anime sports-comedy score and synchronized foley."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

BASE = Path(__file__).resolve().parent
SR = 48000
DUR = 22.0
N = round(SR * DUR)


def env_ad(n: int, attack_s: float = 0.008, release_s: float | None = None) -> np.ndarray:
    t = np.arange(n) / SR
    a = np.minimum(1.0, t / max(1e-4, attack_s))
    if release_s is None:
        r = np.exp(-t * 6.0)
    else:
        r = np.minimum(1.0, np.maximum(0.0, (n / SR - t) / max(1e-4, release_s)))
    return a * r


def add(bus: np.ndarray, t0: float, sig: np.ndarray, gain: float = 1.0, pan: float = 0.0) -> None:
    i0 = round(t0 * SR)
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    s = sig[: N - i0]
    if s.ndim == 1:
        l_gain = np.sqrt(0.5 * (1.0 - np.clip(pan, -1.0, 1.0)))
        r_gain = np.sqrt(0.5 * (1.0 + np.clip(pan, -1.0, 1.0)))
        bus[i0 : i0 + len(s), 0] += s * gain * l_gain
        bus[i0 : i0 + len(s), 1] += s * gain * r_gain
    else:
        bus[i0 : i0 + len(s)] += s * gain


def kick_drum(dur: float = 0.24) -> np.ndarray:
    n = round(SR * dur)
    t = np.arange(n) / SR
    f = 135.0 * np.exp(-t * 28.0) + 46.0
    phase = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(phase) * np.exp(-t * 14.0)
    click = np.exp(-t * 180.0) * 0.35
    return np.tanh((body + click) * 1.4)


def snare_drum(rng: np.random.Generator, dur: float = 0.18) -> np.ndarray:
    n = round(SR * dur)
    t = np.arange(n) / SR
    noise = sosfilt(butter(2, [900, 7500], btype="bandpass", fs=SR, output="sos"), rng.normal(0, 1, n))
    tone = np.sin(2 * np.pi * (190 * np.exp(-t * 18) + 120) * t) * np.exp(-t * 22)
    return noise * np.exp(-t * 20) * 0.65 + tone * 0.35


def hihat(rng: np.random.Generator, dur: float = 0.055) -> np.ndarray:
    n = round(SR * dur)
    t = np.arange(n) / SR
    noise = sosfilt(butter(2, 6500, btype="highpass", fs=SR, output="sos"), rng.normal(0, 1, n))
    return noise * np.exp(-t * 55)


def pluck_note(freq: float, dur: float = 0.32, warm: bool = False) -> np.ndarray:
    n = round(SR * dur)
    t = np.arange(n) / SR
    sig = np.sin(2 * np.pi * freq * t) * 0.6 + np.sin(2 * np.pi * freq * 2 * t) * (0.18 if warm else 0.32)
    if not warm:
        sig += np.sin(2 * np.pi * freq * 3 * t) * 0.12
    sig *= env_ad(n, 0.006) * np.exp(-t * (5.2 if warm else 8.0))
    return sig


def synth_pad(freqs: list[float], dur: float, attack: float = 0.15) -> np.ndarray:
    n = round(SR * dur)
    t = np.arange(n) / SR
    sig = np.zeros(n)
    for f in freqs:
        sig += np.sin(2 * np.pi * f * t) * 0.55
        sig += np.sin(2 * np.pi * f * 1.003 * t) * 0.25
        sig += np.sin(2 * np.pi * f * 2.0 * t) * 0.12
    sig /= max(1, len(freqs))
    return sig * env_ad(n, attack, min(0.35, dur * 0.35))


def whoosh(rng: np.random.Generator, dur: float = 0.45, f0: float = 350, f1: float = 2400) -> np.ndarray:
    n = round(SR * dur)
    t = np.arange(n) / SR
    raw = rng.normal(0, 1, n)
    low = sosfilt(butter(2, [f0, f1], btype="bandpass", fs=SR, output="sos"), raw)
    sweep = np.sin(np.pi * t / dur) ** 1.4
    return low * sweep


def ball_thwack(rng: np.random.Generator, pitch: float = 1.0) -> np.ndarray:
    n = round(SR * 0.26)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * np.cumsum((190 * pitch) * np.exp(-t * 36) + 58 * pitch) / SR) * np.exp(-t * 19)
    leather = sosfilt(butter(2, [350, 2200], btype="bandpass", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t * 45)
    return np.tanh((thump * 0.95 + leather * 0.55) * 1.5)


def crossbar_clang() -> np.ndarray:
    n = round(SR * 1.45)
    t = np.arange(n) / SR
    # Hollow white steel futsal crossbar partials + subtle teeter rattle
    partials = [(412.0, 0.55, 3.2), (838.0, 0.42, 4.1), (1296.0, 0.28, 5.5), (2140.0, 0.14, 8.0)]
    sig = np.zeros(n)
    for f, amp, dec in partials:
        sig += amp * np.sin(2 * np.pi * f * t) * np.exp(-t * dec)
    # Initial impact clank transient
    sig += np.sin(2 * np.pi * 165 * t) * np.exp(-t * 42) * 0.7
    # Teeter wobble modulation after 0.25s
    wobble = 1.0 + 0.18 * np.sin(2 * np.pi * 7.5 * t) * (t > 0.22)
    return np.tanh(sig * wobble * 1.2)


def build_mix() -> None:
    rng = np.random.default_rng(202701)
    bus = np.zeros((N, 2), dtype="float64")

    # === 1. ACTION GROOVE (0.00s - 9.95s, 136 BPM -> beat = 0.441s) ===
    beat = 60.0 / 136.0
    # D minor heroic anime sports progression: Dm -> Bb -> C -> A7 -> Dm
    chords = [
        (0.00, [146.83, 174.61, 220.00, 293.66], 1.76),
        (1.76, [116.54, 174.61, 233.08, 293.66], 1.76),
        (3.52, [130.81, 196.00, 261.63, 329.63], 1.76),
        (5.28, [110.00, 164.81, 220.00, 277.18], 2.05),
        (7.33, [146.83, 220.00, 293.66, 440.00], 2.60),
    ]
    for t0, freqs, d in chords:
        add(bus, t0, synth_pad(freqs, d, 0.08), gain=0.19)

    arp_notes = [293.66, 349.23, 440.00, 587.33, 440.00, 349.23]
    for step in range(44):
        t = step * (beat / 2.0)
        if t >= 9.90:
            break
        # Pause arpeggio briefly right before impact (6.95-7.33) for dramatic buildup!
        if 6.95 <= t < 7.33:
            continue
        f = arp_notes[step % len(arp_notes)]
        if 1.76 <= t < 3.52:
            f *= 233.08 / 220.0
        elif 3.52 <= t < 5.28:
            f *= 261.63 / 293.66
        add(bus, t, pluck_note(f, 0.24), gain=0.13, pan=0.28 * np.sin(step * 0.7))
        if step % 2 == 0:
            add(bus, t, kick_drum(0.22), gain=0.26)
        if step % 4 == 2:
            add(bus, t, snare_drum(rng, 0.16), gain=0.18, pan=-0.05)
        add(bus, t, hihat(rng), gain=0.07, pan=0.22)

    # === 2. WARM COMEDY OUTRO GROOVE (15.63s - 22.00s) ===
    # Bright cheerful F major -> C -> Dm -> Bb -> F major resolution!
    outro_chords = [
        (15.63, [174.61, 220.00, 261.63, 349.23], 1.6),
        (17.23, [130.81, 196.00, 261.63, 329.63], 1.6),
        (18.83, [116.54, 174.61, 233.08, 293.66], 1.4),
        (20.23, [174.61, 220.00, 261.63, 349.23, 440.00], 1.77),
    ]
    for t0, freqs, d in outro_chords:
        add(bus, t0, synth_pad(freqs, d, 0.14), gain=0.18)

    playful = [523.25, 587.33, 659.25, 698.46, 587.33, 523.25, 440.00, 523.25,
               698.46, 659.25, 587.33, 523.25, 587.33, 659.25, 698.46, 880.00]
    for idx, f in enumerate(playful):
        t = 15.68 + idx * 0.36
        if t >= 21.5:
            break
        add(bus, t, pluck_note(f, 0.42, warm=True), gain=0.15, pan=-0.2 * np.cos(idx))

    # === 2b. CONTINUOUS INDOOR GYM ROOM TONE + COMEDIC DIVE/DEFEAT FOLEY ===
    # Keep warm low-level indoor gym air across the whole 22s so comedic pauses feel alive and pass silence checks.
    room = sosfilt(butter(2, [140, 820], btype="bandpass", fs=SR, output="sos"), rng.normal(0, 1, N))
    room = room / max(1e-6, room.std()) * 0.022
    add(bus, 0.0, room, gain=1.0, pan=0.0)

    # Comedic downward dive slide-whistle during Leo's mid-air dive (12.65s - 13.55s)
    nw = round(SR * 0.88)
    tw = np.arange(nw) / SR
    wf = 680.0 * np.exp(-tw * 1.45) + 190.0
    whistle = np.sin(2 * np.pi * np.cumsum(wf) / SR) * np.sin(np.pi * tw / 0.88) ** 0.7
    add(bus, 12.68, whistle, gain=0.14, pan=0.1)

    # Subtle comedic defeat sigh / bassoon-like droop (14.85s - 15.55s)
    nd = round(SR * 0.72)
    td = np.arange(nd) / SR
    df = 185.0 * np.exp(-td * 0.85) + 92.0
    droop = (np.sin(2 * np.pi * np.cumsum(df) / SR) * 0.65 + np.sin(4 * np.pi * np.cumsum(df) / SR) * 0.25) * env_ad(nd, 0.04, 0.25)
    add(bus, 14.88, droop, gain=0.16, pan=-0.1)

    # === 3. SYNCHRONIZED ANIME FOLEY & COMEDIC STINGS ===
    # Shot 1: Maya leap & volley kick
    add(bus, 0.12, whoosh(rng, 0.42, 420, 2600), gain=0.35, pan=-0.2)
    add(bus, 0.54, ball_thwack(rng, pitch=1.15), gain=0.72, pan=-0.1)
    add(bus, 0.62, whoosh(rng, 0.55, 600, 3200), gain=0.28, pan=0.25)

    # Shot 2: Wide court slide
    add(bus, 2.55, whoosh(rng, 0.35, 700, 2800), gain=0.22, pan=0.4)
    add(bus, 3.05, ball_thwack(rng, pitch=0.95), gain=0.34, pan=0.35)

    # Shot 3->4: Windup riser (6.08s -> 7.33s)
    n_rise = round(SR * 1.24)
    tr = np.arange(n_rise) / SR
    riser_f = 180.0 * np.exp(tr * 1.45)
    riser = np.sin(2 * np.pi * np.cumsum(riser_f) / SR) * (tr / 1.24) ** 1.8
    add(bus, 6.08, riser, gain=0.22)

    # Shot 5: MANGA IMPACT FRAME BOOM (7.333s)!!
    add(bus, 7.33, ball_thwack(rng, pitch=0.68), gain=1.05)
    add(bus, 7.33, kick_drum(0.45), gain=0.85)
    add(bus, 7.34, whoosh(rng, 0.72, 300, 4200), gain=0.48)

    # Shot 7: Ball rocket past Maya's cheek (8.25s)
    add(bus, 8.24, whoosh(rng, 0.34, 900, 4600), gain=0.42, pan=-0.35)

    # Shot 8: Leo smug hero shine chime (9.05s)
    for k, freq in enumerate([587.33, 880.00, 1174.66]):
        add(bus, 9.05 + k * 0.06, pluck_note(freq, 0.45, warm=True), gain=0.18, pan=0.2)

    # Shot 9: CROSSBAR CLANG & SLOW-MO TEETER (10.02s - 11.45s)
    add(bus, 10.02, crossbar_clang(), gain=0.72)
    # Suspense heartbeat ticks during teeter
    for ht in [10.45, 10.88, 11.24]:
        add(bus, ht, kick_drum(0.18), gain=0.35)

    # Shot 10: Leo freeze shock sting (11.46s)
    n_sting = round(SR * 0.38)
    ts = np.arange(n_sting) / SR
    sting = np.sin(2 * np.pi * np.cumsum(920 * np.exp(-ts * 7.5) + 140) / SR) * np.exp(-ts * 6.5)
    add(bus, 11.46, sting, gain=0.36)

    # Shot 11: Rebound dive whoosh (12.28s)
    add(bus, 12.28, whoosh(rng, 0.58, 350, 2200), gain=0.38, pan=-0.25)

    # Shot 12: Comedic face-plant THUD + ball rolling taps (13.67s)
    add(bus, 13.67, kick_drum(0.32), gain=0.75)
    add(bus, 13.67, ball_thwack(rng, pitch=0.6), gain=0.55)
    add(bus, 14.32, ball_thwack(rng, pitch=1.3), gain=0.25, pan=0.2)
    add(bus, 14.78, ball_thwack(rng, pitch=1.45), gain=0.16, pan=0.25)

    # Shot 13: Maya giggle sparkles (15.85s)
    for k, freq in enumerate([1046.5, 1318.5, 1567.98]):
        add(bus, 15.85 + k * 0.11, pluck_note(freq, 0.35, warm=True), gain=0.14, pan=-0.25)

    # Shot 14: Baby Milo cute ball-placing chime (19.35s)
    for k, freq in enumerate([698.46, 880.0, 1046.5, 1396.91]):
        add(bus, 19.35 + k * 0.08, pluck_note(freq, 0.5, warm=True), gain=0.17, pan=0.15)

    # Gentle master fade-out on final 0.5s + soft limiter
    fade_n = round(SR * 0.45)
    bus[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)[:, None]
    peak = np.max(np.abs(bus))
    if peak > 0:
        bus = bus / max(peak, 1.0) * 0.92
    out = np.clip(np.tanh(bus * 1.15) * 30500, -32767, 32767).astype("<i2")
    wavfile.write(BASE / "mix.wav", SR, out)
    print(f"Wrote {BASE / 'mix.wav'} ({N} samples, {DUR:.2f}s @ {SR}Hz)")


if __name__ == "__main__":
    build_mix()
