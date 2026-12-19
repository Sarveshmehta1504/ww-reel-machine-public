"""Narration for $0 on this computer: Kokoro-82M text-to-speech (Apache-2.0) via kokoro-onnx. No account, no API.

  scripts/py scripts/voice.py <project>          script.json -> data/narration.wav + data/lines.json (exact line times)
  scripts/py scripts/voice.py --list             voices that narrate well
  scripts/py scripts/voice.py --download         only fetch the model files (~340 MB, once)

script.json: { "voice": "am_michael", "speed": 1.05, "lead": 0.45, "outro": 0.9, "gap": 0.32,
               "lines": [ { "text": "What if you swallow gum?", "caps": "...", "gap": 0.3 }, ... ] }
One line = one CUT, not one sentence: a sentence can run across several lines ("It slides down your throat and lands
in your stomach," / "where acid gets to work on it."). Lines are grouped into whole sentences and each sentence is
spoken in ONE pass, so the intonation flows naturally; then every cut inside a sentence is found in the audio (snapped
to the nearest pause, else placed by length). "gap" (on a sentence's last line) = the pause after that sentence.
Write numbers the way they're SAID. Then run words.py for the word timings.

Delivery (v2, all optional, per line; a multi-line sentence takes its first line's values) - what makes it sound read by a person:
  "speed": 0.95      this line's pace (slow the twist / payoff, quicken the montage); top-level "speed" is the default
  "voice": "am_puck" another voice for a character's quoted line (the narrator stops doing everyone)
  "say": "Wait... what?"  what is spoken, when it should differ from the caption "text" (ellipses = a held beat)
  "pre": 0.4         silence before the line (a beat before a punchline); "gap" stays the pause after
  "gain": 1.1        loudness of the line (an aside quieter, a punch louder)
  "breath": true     a soft in-breath in the silence before the line (needs pre/gap >= ~0.3 s)
  "pitch": 1.5      semitones up (excited) or down (serious); done by synthesising slower and resampling, so no artefacts
  "energy": 0.4      blend the voice toward a lively one (top-level "energy_voice", default am_puck): more animated read
  "clause": 0.25     pause at commas inside the line (Kokoro default 0.1): a more deliberate, spoken phrasing
  "parts": [{"say": "In the desert...", "speed": 0.95, "gain": 1.1, "pitch": 1, "pause": 0.2}, ...]
                     speak a line as separate phrases, each with its own pace/level/pitch and a pause after: stress
                     the key words. Inherits the line's values; overrides "say".
Top level: "room": 0.12 adds a small-room reflection (the dry TTS 'in a vacuum' sound is a big part of the robot feel),
"vary": 0.03 random +-3% pace drift per sentence (people never hold one tempo).
"""
import argparse, json, os, re, sys, urllib.request
from pathlib import Path
import numpy as np
from scipy.io import wavfile

HOME = Path(os.environ.get('FACELESS_HOME', Path.home() / '.faceless-shorts'))
KDIR = HOME / 'kokoro'
FILES = {
    'kokoro-v1.0.onnx': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx',
    'voices-v1.0.bin': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin',
}
GOOD = {
    'am_michael': 'US male, steady explainer (default)', 'am_puck': 'US male, lively, playful', 'am_fenrir': 'US male, deeper',
    'am_onyx': 'US male, low', 'af_heart': 'US female, warm (best overall)', 'af_bella': 'US female, bright',
    'af_nicole': 'US female, soft and close', 'bm_george': 'UK male, documentary', 'bm_fable': 'UK male, storyteller',
    'bf_emma': 'UK female, calm',
}
SR = 24000


def ensure_models():
    KDIR.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        p = KDIR / name
        if p.exists() and p.stat().st_size > 1_000_000: continue
        print(f'downloading {name} (once)...', flush=True)
        tmp = p.with_suffix('.part'); urllib.request.urlretrieve(url, tmp); tmp.rename(p)


def trim(x, thr=0.008):
    """cut leading/trailing silence so line start/end times are exact"""
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx): return x
    a = max(0, idx[0] - int(0.01 * SR)); b = min(len(x), idx[-1] + int(0.03 * SR)); return x[a:b]


def silences(x, thr=0.012, min_len=0.06):
    """pauses inside speech: [(start_s, end_s)] where the 10 ms RMS stays under thr for >= min_len"""
    hop = int(0.01 * SR); n = len(x) // hop
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)); quiet = rms < thr * np.abs(x).max()
    out, st = [], None
    for f, q in enumerate(quiet):
        if q and st is None: st = f
        if (not q or f == n - 1) and st is not None:
            if (f - st) * 0.01 >= min_len: out.append((st * 0.01, f * 0.01))
            st = None
    return out


def breath(n, rng):
    """a quiet in-breath: band-passed noise (600-2600 Hz) with a rise-and-fall envelope, ~-30 dB under speech peaks"""
    from scipy import signal
    x = signal.lfilter(*signal.butter(2, [600 / (SR / 2), 2600 / (SR / 2)], 'band'), rng.standard_normal(n))
    e = np.sin(np.linspace(0, np.pi, n)) ** 1.5; x = x * e; return x / (np.abs(x).max() + 1e-9) * 0.035


def room(y, wet):
    """small-room early reflections + a short soft tail (synthetic IR), so the voice sounds recorded in a space"""
    from scipy import signal
    rng = np.random.default_rng(3); n = int(0.18 * SR); ir = np.zeros(n); ir[0] = 1.0
    for d, g in ((0.011, 0.5), (0.017, 0.38), (0.023, 0.3), (0.031, 0.22), (0.041, 0.15)): ir[int(d * SR)] += g
    tail = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.045 * SR)) * 0.08; ir += tail
    ir = signal.lfilter(*signal.butter(1, 5000 / (SR / 2)), ir)
    w = signal.fftconvolve(y, ir)[:len(y)]; return (1 - wet) * y + wet * w / (np.abs(w).max() + 1e-9) * np.abs(y).max()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project', nargs='?'); ap.add_argument('--list', action='store_true'); ap.add_argument('--download', action='store_true')
    ap.add_argument('--voice'); ap.add_argument('--speed', type=float)
    a = ap.parse_args()
    if a.list:
        for k, v in GOOD.items(): print(f'{k:12s} {v}')
        return
    ensure_models()
    if a.download: return
    if not a.project: ap.error('project folder missing')
    from kokoro_onnx import Kokoro
    P = Path(a.project); S = json.loads((P / 'script.json').read_text())
    voice = a.voice or S.get('voice', 'am_michael'); speed = a.speed or S.get('speed', 1.0)
    k = Kokoro(str(KDIR / 'kokoro-v1.0.onnx'), str(KDIR / 'voices-v1.0.bin'))
    lang = 'en-gb' if voice.startswith('b') else 'en-us'
    rng = np.random.default_rng(7)
    from scipy import signal
    def say(text, v=None, sp=None, pitch=0.0, energy=0.0, clause=0.1):
        v = v or voice; sp = sp or speed; st = k.get_voice_style(v)
        if energy: st = (1 - energy) * st + energy * k.get_voice_style(S.get('energy_voice', 'am_puck'))
        q = 2 ** (pitch / 12)                                   # synthesise q x slower, then play q x faster: pitch x q, same length
        x = np.asarray(k.create(text, voice=st.astype(np.float32), speed=sp / q, lang='en-gb' if v.startswith('b') else 'en-us', clause_pause=clause)[0], dtype=np.float64)
        if pitch: x = signal.resample_poly(x, 1000, int(round(1000 * q)))
        return trim(x)
    def line_audio(L, v, sp, text):
        base = dict(pitch=float(L.get('pitch', 0)), energy=float(L.get('energy', 0)), clause=float(L.get('clause', 0.1)))
        if 'parts' not in L: return say(text, v, sp, **base) * float(L.get('gain', 1.0))
        seg = []
        for P_ in L['parts']:
            o = {**base, **{kk: float(P_[kk]) for kk in ('pitch', 'energy', 'clause') if kk in P_}}
            seg += [say(P_['say'], P_.get('voice', v), float(P_.get('speed', sp)), **o) * float(P_.get('gain', L.get('gain', 1.0))),
                    np.zeros(int(float(P_.get('pause', 0.12)) * SR))]
        return np.concatenate(seg[:-1])
    # group the lines into whole sentences (a line ending in . ? ! closes one; "break": true forces a close)
    groups, cur = [], []
    for i, ln in enumerate(S['lines']):
        cur.append(i)
        if re.search(r'[.?!]["\')]*$', ln['text'].strip()) or ln.get('break') or i == len(S['lines']) - 1: groups.append(cur); cur = []
    out = [np.zeros(int(S.get('lead', 0.4) * SR))]; t = len(out[0]) / SR; lines = [None] * len(S['lines'])
    for g in groups:
        L0 = S['lines'][g[0]]; v = L0.get('voice'); sp = float(L0.get('speed', speed)) * (1 + float(S.get('vary', 0)) * rng.uniform(-1, 1))
        pre = np.zeros(int(float(L0.get('pre', 0)) * SR))
        if L0.get('breath'):                                # soft in-breath laid into the silence before the line (no timing change)
            k0 = len(out[-1]); buf = np.concatenate([out[-1], pre]); n = int(min(0.34, len(buf) / SR - 0.1) * SR)
            if n > int(0.14 * SR): o = len(buf) - n - int(0.06 * SR); buf[o:o + n] += breath(n, rng); out[-1], pre = buf[:k0], buf[k0:]
        out.append(pre); t += len(pre) / SR
        x = line_audio(L0, v, sp, ' '.join(S['lines'][i].get('say', S['lines'][i]['text']) for i in g))
        cuts = [0.0]
        if len(g) > 1:                                    # find each cut inside the sentence
            lens = np.array([len(line_audio(S['lines'][i], v, sp, S['lines'][i].get('say', S['lines'][i]['text']))) for i in g], dtype=float)
            pauses = silences(x)
            for c in np.cumsum(lens)[:-1] / lens.sum() * len(x) / SR:
                near = [p for p in pauses if abs((p[0] + p[1]) / 2 - c) < 0.4]
                if near: p = min(near, key=lambda p: abs((p[0] + p[1]) / 2 - c)); cuts.append((p[0], p[1]))
                else: cuts.append((c, c))
        n = len(x) / SR
        for j, i in enumerate(g):
            a = 0.0 if j == 0 else cuts[j][1]; b = n if j == len(g) - 1 else cuts[j + 1][0]
            lines[i] = {'i': i, 'text': S['lines'][i]['text'], 'start': round(t + a, 3), 'end': round(t + b, 3)}
            print(f'{i:2d} {lines[i]["start"]:6.2f}-{lines[i]["end"]:6.2f}  {S["lines"][i]["text"]}', flush=True)
        gap = np.zeros(int(float(S['lines'][g[-1]].get('gap', S.get('gap', 0.3))) * SR))
        out += [x, gap]; t += (len(x) + len(gap)) / SR
    outro = np.zeros(int(float(S.get('outro', 0.9)) * SR)); out.append(outro)
    y = np.concatenate(out)
    if S.get('room'): y = room(y, float(S['room']))
    y = y / (np.abs(y).max() + 1e-9) * 0.9
    (P / 'data').mkdir(exist_ok=True)
    wavfile.write(P / 'data/narration.wav', SR, (y * 32767).astype(np.int16))
    dur = len(y) / SR
    (P / 'data/lines.json').write_text(json.dumps({'duration': round(dur, 3), 'voice': voice, 'speed': speed, 'lines': lines}, indent=1))
    print(f'data/narration.wav ({dur:.2f} s, {voice} x{speed}) + data/lines.json. Next: words.py')


if __name__ == '__main__':
    main()
