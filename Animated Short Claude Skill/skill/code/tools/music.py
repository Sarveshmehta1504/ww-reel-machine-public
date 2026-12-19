"""TEMPLATE (from video 02, hotel TV). Copy per story; change the 4 STORY BEATS lines + chords to fit.
  python tools/music.py <story_id>   e.g. 02_hotel_tv

Procedural music bed for 'He hacked GTA 6 from a hotel TV' (numpy only: no samples, no downloads, no AI audio).

  python tools/music.py   -> public/02_hotel_tv/bed.wav (48 kHz stereo, already ducked under the voice)

Sneaky lo-fi groove in A minor, 92 BPM: soft kick + brushed shaker, staccato walking bass, warm electric-piano stabs,
a plucked 'tip-toe' motif. Story map (shot times from timeline.ts):
  hook..clips   groove (motif enters at 'inside', when he gets into Rockstar)
  raid 'burst'  hard stop -> 1 s of silence -> low tense pulse through 'you see'
  release..end  groove returns brighter (relative major), fades out on the last word
Everything is low-passed (< 6 kHz) and kept soft: the voice owns the track."""
import json, re, sys
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
GAIN_DB = -12.8   # measured: bed -31.0 LUFS vs voice -16.1 LUFS = 15 LU under (soft, like RC)
P = Path(__file__).resolve().parent.parent
STORY = sys.argv[1] if len(sys.argv) > 1 else '02_hotel_tv'
tl = (P / f'src/videos/{STORY}/timeline.ts').read_text()
SHOT = json.loads(re.search(r'SHOT_REAL[^=]*= (\{.*?\});', tl).group(1))
WORDS = json.loads(re.search(r'WORDS_REAL[^=]*= (\[.*?\]);', tl, re.S).group(1))
def word(w, after=0.0): return next(s for x, s, e in WORDS if re.sub(r'[^a-z]', '', x.lower()) == w and s >= after)
END = WORDS[-1][2] + 0.35
DUR = END + 0.6; N = int(DUR * SR)
# STORY BEATS (story-specific shot ids / words): motif entry, hard stop, bright return
T_MOTIF, T_BURST, T_REL = SHOT['inside'], word('burst', SHOT['raid']), SHOT['release']

rng = np.random.default_rng(7)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return signal.lfilter(*signal.butter(o, f / (SR / 2), 'low'), x)
def hp(x, f, o=2): return signal.lfilter(*signal.butter(o, f / (SR / 2), 'high'), x)
def env(n, a, r): e = np.exp(-np.linspace(0, r, n)); na = max(1, int(a * SR)); e[:na] *= np.linspace(0, 1, na); return e
def add(buf, x, t):
    i = int(t * SR); n = min(len(x), N - i)
    if n > 0 and i >= 0: buf[i:i + n] += x[:n]
def hz(m): return 440 * 2 ** ((m - 69) / 12)                       # MIDI note -> Hz

def kick(): t = tt(0.25); return np.sin(2 * np.pi * (48 + 70 * np.exp(-t * 28)) * t) * env(len(t), 0.002, 7)
def shaker(): return lp(hp(rng.standard_normal(int(0.07 * SR)), 2500), 6000) * env(int(0.07 * SR), 0.01, 8)
def bass(m, d=0.22): t = tt(d); f = hz(m); return lp(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t), 900) * env(len(t), 0.004, 5)
def epiano(ms, d=0.5):                                             # soft Rhodes-ish stab: sine + bell partial, slow decay, a little tremolo
    t = tt(d); x = sum(np.sin(2 * np.pi * hz(m) * t) + 0.18 * np.sin(2 * np.pi * hz(m) * 3.5 * t) * np.exp(-t * 12) for m in ms)
    return lp(x * env(len(t), 0.006, 4) * (1 + 0.08 * np.sin(2 * np.pi * 5 * t)), 3200)
def pluck(m, d=0.35): t = tt(d); f = hz(m); return lp((np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * env(len(t), 0.002, 9), 4500)
def pad(ms, d): t = tt(d); x = sum(np.sin(2 * np.pi * hz(m) * t + 0.4 * np.sin(2 * np.pi * 0.3 * t)) for m in ms); e = np.minimum(1, np.minimum(t, d - t) / 0.5); return lp(x * e, 1400)

bpm = 92; beat = 60 / bpm; bar = 4 * beat
MINOR = [(45, [57, 60, 64]), (45, [57, 60, 64]), (41, [57, 60, 65]), (40, [56, 59, 64])]       # Am Am F E  (sneaky)
MAJOR = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [57, 60, 64]), (41, [57, 60, 65])]       # C G Am F   (the twist / release)
BASSLINE = [0, None, 12, 0, None, 7, None, 10]                     # staccato tip-toe walk on eighths (semitones over the root)
MOTIF = [76, None, 74, 72, None, 69, 72, None]                     # plucked minor-pentatonic phrase, every other bar

drums, low, keys, lead = (np.zeros(N) for _ in range(4))
def groove(t0, t1, prog, motif_from=None):
    k = 0
    while t0 + k * bar < t1 - 0.05:
        tb = t0 + k * bar; root, ch = prog[k % 4]
        add(keys, pad(ch, min(bar, t1 - tb)) * 0.07, tb)        # sustained chord under every bar: the bed never drops out
        for b in range(4):
            tq = tb + b * beat
            if tq >= t1: break
            if b in (0, 2): add(drums, kick() * 0.5, tq)
            add(drums, shaker() * 0.12, tq); add(drums, shaker() * 0.22, tq + beat / 2)
            add(keys, epiano(ch) * (0.2 if b % 2 else 0.14), tq + beat / 2)
        for e, s in enumerate(BASSLINE):
            te = tb + e * beat / 2
            if s is not None and te < t1: add(low, bass(root + s) * 0.38, te)
        if motif_from is not None and tb >= motif_from and k % 2 == 1:
            for e, m in enumerate(MOTIF):
                te = tb + e * beat / 2
                if m is not None and te < t1: add(lead, pluck(m) * 0.18, te)   # A-minor pentatonic also fits C major
        k += 1

# act 1: the hack (groove, motif once he's inside Rockstar)
groove(0.0, T_BURST, MINOR, motif_from=T_MOTIF)
# the raid: hard stop, 1 s of nothing, then a low tense pulse (pad + heartbeat bass) until the release
t_tense = T_BURST + 1.0
add(keys, pad([45, 52, 57], T_REL - t_tense) * 0.10, t_tense)
k = 0
while t_tense + k * beat < T_REL - 0.2: add(low, bass(33, 0.3) * 0.6, t_tense + k * beat); k += 1
# act 3: years later - the groove comes back brighter, through to the last word
groove(T_REL, END, MAJOR, motif_from=T_REL + bar)

m = 1.0 * drums + 1.0 * low + 1.0 * keys + 0.9 * lead
m = lp(m - 0.5 * lp(m, 120), 6500)
i0, i1, fc = int(T_BURST * SR), int(t_tense * SR), int(0.03 * SR)
m[i0 - fc:i0] *= np.linspace(1, 0, fc); m[i0:i1] = 0                   # the raid: everything stops dead on 'burst'                                  # less boom under the voice, no fizz
fade = np.ones(N); fo = int(1.4 * SR); fade[int(END * SR) - fo:int(END * SR)] = np.linspace(1, 0, fo); fade[int(END * SR):] = 0
m *= fade; m /= np.abs(m).max() + 1e-9

# duck under the narration (same voice file the video plays): -7 dB while he talks, back up in the gaps
from subprocess import run
v = np.frombuffer(run(['ffmpeg', '-v', 'error', '-i', str(P / f'public/{STORY}/voice.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                      capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)
lev = np.zeros(N); lev[:min(N, len(v))] = np.abs(v[:N])
lev = signal.lfilter([1 - 0.9993], [1, -0.9993], lev); lev /= np.percentile(lev, 95) + 1e-9
m *= 1 - (1 - 10 ** (-7 / 20)) * np.clip(lev * 1.5, 0, 1)

st = np.stack([m * 0.97, m], 1)                                    # a hair of width
st *= 10 ** (GAIN_DB / 20) / (np.abs(st).max() + 1e-12)          # peak level; GAIN_DB set so the bed sits ~16 LU under the -14 LUFS voice
assert np.abs(st).max() < 1.0, 'bed clips'
wavfile.write(P / f'public/{STORY}/bed.wav', SR, (st * 32767).astype(np.int16))
print(f'bed.wav {DUR:.2f} s · burst {T_BURST:.2f} s · release {T_REL:.2f} s · end {END:.2f} s')
