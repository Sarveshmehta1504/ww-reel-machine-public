#!/usr/bin/env python3
"""The music and the sound effects, made in code ($0, nothing to license), mixed under the spoken hook.

build.py calls make_mix(timeline, run) -> run/mix.wav. Or on its own:
  python3 sound.py runs/x/timeline.json        (timeline.json is written by build.py)

The originals run one 'original music' track at a steady level the whole video: the narrator says the hook over it, then
the music carries the rest. This makes a minor-key piece in that shape:
  hook        soft piano arpeggio + low drone, the voice on top (music ducked 9 dB)
  card        a deep boom + the string pad comes in
  story       pad + piano + a slow pulse
  "dark"      (markers.dark: the disaster beat) low drums like a heartbeat, a riser into it, a boom on the hit
  "calm"      (markers.calm: the aftermath) drums out, piano alone, sadder voicing
  "end"       last boom + a held chord under the end card, then silence
Sound effects on demand (shots' "sfx"): rumble, boom, whoosh, wind, water.
"""
import json, os, subprocess, sys
import numpy as np

SR = 44100
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def lp_fast(x, cutoff):
    """Cheap smoothing low-pass: FFT brick-ish with a soft knee (fine for pads and noise)."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, n)


def hp_fast(x, cutoff):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= 1 - 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, n)


def reverb(x, seconds=2.2, mix=0.35, seed=1):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir = lp_fast(ir, 5000)
    ir /= np.sqrt(np.sum(ir ** 2))
    L = len(x) + n
    N = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
    return (1 - mix) * x + mix * wet * 0.9


def env_ad(n, a, d):
    t = np.arange(n) / SR
    e = np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) / d)
    return e


def piano(f, dur, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3) + 0.12 * np.sin(6 * np.pi * f * t) * np.exp(-t * 5))
    return s * env_ad(n, 0.004, 0.9) * vel


def pad(freqs, dur, bright=1400):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.13):
            ph = np.random.random() * 2 * np.pi
            ff = f * 2 ** (det / 12)
            s += 2 * ((ff * t + ph / (2 * np.pi)) % 1.0) - 1  # saw
    s = lp_fast(s, bright)
    a = int(min(1.2, dur / 3) * SR)
    e = np.ones(n)
    e[:a] = np.linspace(0, 1, a) ** 1.5
    e[-a:] *= np.linspace(1, 0, a) ** 1.5
    return s * e / (len(freqs) * 3)


def boom(seed=0):
    n = int(3.0 * SR)
    t = np.arange(n) / SR
    f = 55 * np.exp(-t * 1.2) + 28
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    rng = np.random.default_rng(seed)
    s += lp_fast(rng.standard_normal(n), 400) * np.exp(-t * 4) * 0.8
    return s


def drum(seed=0):
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    f = 90 * np.exp(-t * 9) + 45
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
    rng = np.random.default_rng(seed)
    s += lp_fast(rng.standard_normal(n), 900) * np.exp(-t * 25) * 0.3
    return s


def riser(dur, seed=0):
    n = int(dur * SR)
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    k = 8
    for i in range(k):  # sweep up in steps
        a, b = i * n // k, (i + 1) * n // k
        out[a:b] = lp_fast(x[a:b], 300 + 4000 * (i / k) ** 2)
    return out * np.linspace(0, 1, n) ** 2


def noise_bed(dur, cutoff, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = lp_fast(rng.standard_normal(n), cutoff)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * np.arange(n) / SR / 5.3)
    return x * lfo / (np.std(x) + 1e-9)


def add(buf, x, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[:j - i] * gain


def music(T, m, key='D', bpm=78, seed=7):
    np.random.seed(seed)
    root = 50 + NOTE.get(key, 2) - 2   # D3 = 50
    beat = 60 / bpm
    bar = 4 * beat
    # i - VI - III - VII  (Dm Bb F C in D minor), 2 bars each; calm section: i - iv - VI - V
    prog = [[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]]
    calm_prog = [[0, 3, 7], [5, 8, 12], [-4, 0, 3], [-5, -1, 2]]
    n = int(T * SR) + SR
    mus = np.zeros(n)
    t_card, t_dark, t_calm, t_end = m.get('card', 5), m.get('dark', 1e9), m.get('calm', 1e9), m.get('end', T - 3)
    t = 0.0
    k = 0
    while t < T:
        calm = t_calm <= t < t_end
        ch = (calm_prog if calm else prog)[(k // 2) % 4]
        # pad from the card on (thin during the hook)
        if t >= t_card - 0.5 and t < t_end + 0.1:
            add(mus, pad([hz(root + c - 12) for c in ch] + [hz(root + ch[0] - 24)], bar + 0.6, 1100 if calm else 1500), t, 0.30)
        # piano arpeggio, eighths: root fifth third octave ...
        pat = [0, 2, 1, 2, 0, 2, 1, 2] if not calm else [0, 1, 2, 1, 0, 1, 2, 1]
        for i in range(8):
            tt = t + i * beat / 2
            if tt >= t_end:
                break
            note = root + 12 + ch[pat[i]] + (12 if i == 3 or i == 7 else 0)
            vel = (0.55 if i % 2 else 0.8) * (0.75 if calm else 1.0)
            add(mus, piano(hz(note), 1.6, vel), tt, 0.16)
        # melody: a slow 2-note sigh every bar after the card
        if t >= t_card:
            mel = root + 24 + ch[2]
            add(mus, piano(hz(mel), 2.6, 0.9), t + beat * 2, 0.10)
            add(mus, piano(hz(mel - 1 if not calm else mel - 2), 2.6, 0.7), t + beat * 3, 0.10)
        # drums in the dark section
        if t_dark <= t < t_calm:
            for b in range(4):
                add(mus, drum(b), t + b * beat, 0.55 if b % 2 == 0 else 0.35)
            add(mus, drum(9), t + 3.5 * beat, 0.25)
        # low drone the whole time
        add(mus, np.sin(2 * np.pi * hz(root - 24) * np.arange(int(bar * SR)) / SR) * 0.5, t, 0.10)
        t += bar
        k += 1
    # end chord, held
    add(mus, pad([hz(root + c - 12) for c in [0, 3, 7, 12]] + [hz(root - 24)], 4.0, 1200), t_end, 0.34)
    add(mus, piano(hz(root + 12), 4.0, 1.0), t_end, 0.2)
    add(mus, piano(hz(root + 19), 4.0, 0.8), t_end + 0.02, 0.15)
    mus = reverb(mus, 2.6, 0.38)
    # hits
    for tt in [t_card, t_dark, t_end] + m.get('booms', []):
        if tt < T:
            add(mus, boom(int(tt * 10)), tt, 0.9)
    if t_dark < T:
        add(mus, riser(2.2), max(0, t_dark - 2.2), 0.18)
    return mus[:int(T * SR)]


def sfx_track(T, events):
    n = int(T * SR)
    out = np.zeros(n)
    for e in events:
        k, t = e['kind'], e['t']
        if k == 'rumble':
            d = 3.0
            x = noise_bed(d, 120, int(t * 7)) * np.sin(np.linspace(0, np.pi, int(d * SR))) ** 0.7
            add(out, x, t, 0.35)
        elif k == 'boom':
            add(out, boom(int(t * 3)), t, 0.8)
        elif k == 'whoosh':
            d = 1.2
            x = hp_fast(noise_bed(d, 3000, int(t * 5)), 300) * np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2
            add(out, x, t - 0.5, 0.10)
        elif k == 'water':
            d = e.get('d', 4.0)
            x = hp_fast(noise_bed(d, 2500, int(t * 11)), 200) * np.minimum(1, np.linspace(0, 6, int(d * SR))) * np.linspace(1, 0.2, int(d * SR))
            add(out, x, t, 0.16)
        elif k == 'wind':
            d = e.get('d', 6.0)
            x = noise_bed(d, 500, int(t * 13))
            x *= np.minimum(1, np.minimum(np.linspace(0, 3, len(x)), np.linspace(3, 0, len(x))))
            add(out, x, t, 0.06)
    return out


def load_audio(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768


def make_mix(tl, run):
    T = tl['total']
    m = tl['markers']
    mus = music(T, m, tl.get('key', 'D'), tl.get('bpm', 78))
    mus /= (np.max(np.abs(mus)) + 1e-9)
    fx = sfx_track(T, tl.get('sfx', []))
    n = int(T * SR)
    mix = np.zeros(n)
    duck = np.ones(n)
    vo_path = os.path.join(run, 'voice.mp3')
    if os.path.exists(vo_path):
        vo = load_audio(vo_path)
        vo = vo / (np.max(np.abs(vo)) + 1e-9) * 0.92
        add(mix, vo, tl['vo_offset'], 1.0)
        a, b = int(tl['vo_offset'] * SR), int((tl['vo_offset'] + len(vo) / SR + 0.2) * SR)
        duck[a:b] = 0.35
        r = int(0.6 * SR)
        duck[b:b + r] = np.linspace(0.35, 1, len(duck[b:b + r]))
    mix += mus * 0.42 * duck + fx
    fade = int(0.5 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix /= max(1.0, np.max(np.abs(mix)) / 0.95)
    out = os.path.join(run, 'mix.wav')
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(out, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return out


if __name__ == '__main__':
    p = sys.argv[1]
    print(make_mix(json.load(open(p)), os.path.dirname(os.path.abspath(p))))
