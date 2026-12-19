"""Real SFX on the exact story frames of 'The homework that wasn't', mixed into a copy of the bed.
v2 (user: "Rick's Clips has SFX for almost all events"): every camera move / cut gets a swish, every room an ambience bed
(classroom + office clock, night crickets, street birds), every on-screen action its own sound; a synthesised airliner flyby.
Sources (all CC0): Kenney Impact Sounds (assets/sfx_dl/kenney_impact) + OpenGameArt packs in assets/sfx_dl/oga
(Kenney RPG audio, 100 CC0 SFX, 80 CC0 RPG SFX, swishes, pencil sounds, chalk drawing, clock tick, bell ding, crickets loop,
park ambience birds, book page flips). Times come from stage.ts / takes.ts formulas on the voice clock (identity timeline).
usage: python tools/sfx_04.py   -> public/04_dantzig/bed_sfx.wav (bed.wav is left untouched)"""
import json, re, subprocess, numpy as np, wave
from scipy import signal
SR = 48000
KEN = 'assets/sfx_dl/kenney_impact/Audio/'
O = 'assets/sfx_dl/oga/'
tl = open('src/videos/04_dantzig/timeline.ts').read()
SHOT = json.loads(re.search(r'SHOT_REAL[^=]*= (\{.*?\});', tl).group(1))
WORDS = json.loads(re.search(r'WORDS_REAL[^=]*= (\[.*?\]);', tl, re.S).group(1))
KEYS = json.load(open('data/04/keys.json'))['keys']
norm = lambda x: re.sub(r'[^a-z]', '', x.lower())
def w(shot, word): return next(s for x, s, e in WORDS if s >= SHOT[shot] - 0.01 and norm(x) == word)
F = 1 / 30
STEP = 1 / (2 * 1.45)                       # rig walk: pace 1.45 -> a foot lands every 0.345 s
END = WORDS[-1][2] + 0.6

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
_c = {}
def snd(name):
    if name not in _c:
        p = KEN + name + '.ogg' if not name.startswith('oga:') else O + name[4:]
        x = load(p); i = np.argmax(np.abs(x) > 0.02 * np.abs(x).max()); _c[name] = x[max(0, i - 48):]   # trim leading silence
    return _c[name]

ev = []    # one-shots: (time s, sound, peak dBFS, max length s or None)
amb = []   # beds: (t0, t1, sound, rms dBFS)
SW = [f'oga:swishes/swishes/swish-{k}.wav' for k in (1, 3, 5, 7, 9, 11, 13, 2, 4, 6)]
# ---- camera: a swish into every cut, a softer one on every move (RC: the camera never moves silently)
cuts = [t['keys'][0]['t'] for t in KEYS][1:]
ev += [(t - 0.12, SW[i % len(SW)], -19, None) for i, t in enumerate(cuts)]
mv = [(k['t'], k['move']) for t in KEYS for k in t['keys'][1:] if k.get('move')]
ev += [(t - 0.06, SW[(i + 3) % len(SW)], -27 if m != 'dolly' else -32, None) for i, (t, m) in enumerate(mv)]
# ---- room tone
CLASS = [(0.0, SHOT['nights']), (SHOT['yousee'], SHOT['phd'])]
for a, b in CLASS + [(SHOT['drop'], SHOT['knock'])]:   # wall clock in the classroom + office
    k = 0
    while a + k < b - 0.2: ev.append((a + 0.3 + k, 'oga:Timetick/Timetick.ogg', -37, None)); k += 1
amb += [(SHOT['nights'], SHOT['drop'], 'oga:crickets-oneloop/crickets-oneloop.mp3', -40)]
amb += [(SHOT['knock'], SHOT['yousee'], 'oga:park_ambience_birds/park_ambience_birds.wav', -40), (SHOT['phd'], SHOT['ending'], 'oga:park_ambience_birds/park_ambience_birds.wav', -40),
        (SHOT['ending'], END, 'oga:park_ambience_birds/park_ambience_birds.wav', -43)]
# ---- hook: walks in, sits, copies the board
FS = [f'oga:RPGsounds_Kenney/OGG/footstep0{i}.ogg' for i in range(10)]
ev += [(0.1 + i * STEP, FS[i], -21, None) for i in range(4)] + [(40 * F, 'oga:RPGsounds_Kenney/OGG/creak1.ogg', -24, 0.6), (40 * F, 'impactWood_light_002', -24, None)]
ev += [(1.55, 'oga:pencil/ogg/pencil_write.ogg', -30, 2.2)]
ev += [(w('hook', 'statisticians'), 'oga:MoreSounds/Cloth/Cloth_02.wav', -28, None)]
ev += [(w('hook', 'couldnt'), 'impactPunch_heavy_002', -9, None)]
# weird: the pencil rings HOMEWORK, the '?' pops; he shrugs
hw = w('weird', 'homework')
ev += [(hw - 6 * F, 'oga:pencil/ogg/pencil_write.ogg', -24, 0.36), (hw + 4 * F, 'oga:100-CC0-SFX_0/plop_01.ogg', -18, None)]
ev += [(w('weird', 'thinks'), 'oga:MoreSounds/Cloth/Cloth_04.wav', -26, None)]
# nights: crumpled pages hit the desk/floor, a new coffee cup on night two
PAPER = [f'oga:100-CC0-SFX_0/paper_0{k}.ogg' for k in (1, 2, 3, 4)]
ev += [(w('nights', 'nothing') + k * 3 * F, PAPER[k], -21, 0.5) for k in range(2)]
ev += [(w('nights', 'still') + k * 2 * F, PAPER[(k + 2) % 4], -22, 0.5) for k in range(3)]
ev += [(w('nights', 'two') - 4 * F, 'oga:100-CC0-SFX_0/dishes_01.ogg', -24, 0.6)]
ev += [(SHOT['wife'] + 0.1, 'oga:RPGsounds_Kenney/OGG/creak2.ogg', -26, None)]                       # Anne at the bedroom door
# cracks: a tick per solved problem; the eureka: bell + spring + the lamp flares
ev += [(w('cracks', 'first'), 'oga:pencil/ogg/pencil_write.ogg', -24, 0.25), (w('cracks', 'first') + 0.2, 'oga:100-CC0-SFX_0/plop_02.ogg', -22, None)]
ev += [(w('cracks', 'second'), 'oga:pencil/ogg/pencil_write.ogg', -24, 0.25), (w('cracks', 'second'), 'oga:bell_ding1/bell_ding1.wav', -12, None),
       (w('cracks', 'second'), 'impactBell_heavy_001', -14, None), (w('cracks', 'second') + 0.05, 'oga:100-CC0-SFX_0/spring_01.ogg', -22, None),
       (w('cracks', 'second'), 'oga:100-CC0-SFX_0/switch_01.ogg', -24, None)]
# drop: office door, walks to the desk, the pages slap onto the tower; six weeks: pages pile up fast
ev += [(SHOT['drop'], 'oga:100-CC0-SFX_0/door_open.ogg', -24, 1.0)]
ev += [(SHOT['drop'] + 0.1 + i * STEP, FS[(i + 4) % 10], -22, None) for i in range(3)]
ev += [(w('drop', 'drops'), 'oga:RPGsounds_Kenney/OGG/bookPlace1.ogg', -13, None), (w('drop', 'drops'), PAPER[1], -20, 0.5)]
ev += [(w('leave', 'just'), 'oga:MoreSounds/Cloth/Cloth_06.wav', -26, None)]
ev += [(SHOT['weeks'] + 0.05 + k * 0.11, f'oga:book_flips_-_starninjas/book_flip.{k + 1}.ogg', -22, 0.3) for k in range(9)]
# knock: the professor's footsteps, the Sunday paper, three pounds, the door opens on George in pajamas
ev += [(SHOT['knock'] + i * STEP, f'footstep_concrete_00{i}', -22, None) for i in range(2)]
ev += [(w('knock', 'sunday') - 0.1, PAPER[2], -22, 0.6)]
ev += [(w('knock', 'pounds') + k * 9 * F, f'impactWood_heavy_00{k}', -9, None) for k in range(3)]
ev += [(SHOT['prof'] + 4 * F, 'oga:RPGsounds_Kenney/OGG/doorOpen_1.ogg', -15, None)]
ev += [(w('prof', 'waving') + k * 0.28, PAPER[k], -19, 0.4) for k in range(3)]                           # the pages flap as he waves them
ev += [(w('done', 'done'), 'impactPunch_heavy_003', -10, None), (w('done', 'done'), 'oga:MoreSounds/Cloth/Cloth_01.wav', -24, None)]
# you see: the UNSOLVED stamp slams on; the students jump
st = w('yousee', 'werent') + 2 * F
ev += [(st, 'impactPunch_heavy_000', -9, None), (st, 'oga:100-CC0-SFX_0/slam_01.ogg', -13, None), (st + 0.1, 'oga:100-CC0-SFX_0/spring_03.ogg', -26, None)]
ev += [(w('famous', 'examples'), 'oga:MoreSounds/Cloth/Cloth_03.wav', -27, None), (w('famous', 'famous') + 0.1, 'oga:chalk_drawing_01/chalk_drawing_01.mp3', -24, None)]
g0 = w('nobody', 'george')
ev += [(g0 + 0.1 + i * STEP, FS[(i + 6) % 10], -21, None) for i in range(3)] + [(g0 + 30 * F, 'oga:RPGsounds_Kenney/OGG/creak3.ogg', -24, 0.6), (g0 + 30 * F, 'impactWood_light_003', -24, None)]
# phd: the pages turn into a thesis (sparkle + bell), George cheers
ph = w('phd', 'phd')
ev += [(ph - 8 * F, 'oga:80-CC0-RPG-SFX_0/item_gem_01.ogg', -14, None), (ph, 'impactBell_heavy_003', -12, None), (ph, 'oga:MoreSounds/Cloth/Cloth_05.wav', -24, None)]
# ending: chalk on 'invents', the airliner flies the chalk routes
ev += [(w('ending', 'invents'), 'oga:chalk_drawing_01/chalk_drawing_01.mp3', -21, None), (w('ending', 'invents') + 0.4, 'oga:chalk_drawing_01/chalk_drawing_01.mp3', -24, None)]

def flyby(dur):   # distant airliner: brown-ish noise through a slowly sweeping band-pass, swells in and fades out (no sample needed)
    n = int(dur * SR); rng = np.random.default_rng(3); x = np.cumsum(rng.standard_normal(n)); x -= signal.lfilter([1], [1, -0.999], x) * 0.001
    x = signal.lfilter(*signal.butter(2, [70 / (SR / 2), 900 / (SR / 2)], 'band'), x)
    hum = np.sin(2 * np.pi * np.cumsum(np.linspace(118, 104, n)) / SR) * 0.15   # engine tone, doppler drops as it passes
    t = np.linspace(0, 1, n); e = np.sin(np.pi * t) ** 1.5
    y = (x / (np.abs(x).max() + 1e-9) + hum) * e; return y / (np.abs(y).max() + 1e-9)

def read(p):
    with wave.open(p) as f:
        assert f.getsampwidth() == 2 and f.getframerate() == SR, (p, f.getsampwidth(), f.getframerate())
        x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768; return x.reshape(-1, f.getnchannels())

bed = read('public/04_dantzig/bed.wav'); N = len(bed); fx = np.zeros(N)
def put(x, t):
    i = int(t * SR); n = min(len(x), N - i)
    if n > 0 and i >= 0: fx[i:i + n] += x[:n]
for t, name, db, mx in ev:
    s = snd(name); s = s[:int(mx * SR)] if mx else s
    if mx: s = s * np.minimum(1, np.linspace(len(s) / (0.04 * SR), 0, len(s)))   # short fade at the cut point
    put(s / (np.abs(s).max() + 1e-9) * 10 ** (db / 20), t)
for a, b, name, rms in amb:
    s = snd(name); n = int((b - a) * SR); s = np.tile(s, n // len(s) + 1)[:n]
    s = s / (np.sqrt(np.mean(s ** 2)) + 1e-9) * 10 ** (rms / 20); f = int(0.25 * SR); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); put(s, a)
a = w('ending', 'airlines') - 0.5; put(flyby(END - a) * 10 ** (-20 / 20), a)
out = bed + fx[:, None]
pk = np.abs(out).max(); assert pk < 0.99, f'clips: {pk:.2f}'   # never clip
with wave.open('public/04_dantzig/bed_sfx.wav', 'w') as f:
    f.setnchannels(out.shape[1]); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype(np.int16).tobytes())
print(len(ev), 'one-shots,', len(amb), 'ambience beds + flyby; peak', round(float(pk), 3))
