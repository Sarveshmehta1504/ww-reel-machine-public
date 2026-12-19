"""Real SFX (Kenney Impact Sounds, CC0) on the exact story frames, mixed into a copy of the music bed.
Times come from the story's own staging formulas (timeline.ts: no warp, so real s = shot start + local frame / 30).
usage: python tools/sfx_03.py   -> public/03_13yr_wait/bed_sfx.wav (bed.wav is left untouched)"""
import json, subprocess, numpy as np, wave
SR = 48000
PACK = 'assets/sfx_dl/kenney_impact/Audio/'
SHOT = {"hook": 0.0, "bosses": 2.9, "job": 11.66, "slips": 16.66, "flu": 19.02, "note": 22.04, "notone": 27.66, "ending": 29.28}
LEN = {"hook": 87, "ending": 953 - 878}   # shot lengths in frames (timeline.ts SHOT_START / OLD_TOTAL)
WORDS = json.load(open('data/03/words_v2.json'))
def w(shot, word):   # real start of the first matching word at/after the shot start (same rule as clock.ts W)
    norm = lambda s: s.lower().strip('.,?!')
    return next(x['s'] for x in WORDS if x['s'] >= SHOT[shot] - 0.01 and norm(x['w']) == norm(word))

ev = []   # (time s, file, peak dBFS)
# hook: one soft tick per name checked on the CALLED IN SICK list (stage: n = round(cl(lf/(len-10))*9))
ev += [((k - 0.5) * (LEN['hook'] - 10) / 9 / 30, f'impactGeneric_light_00{k % 5}', -24) for k in range(1, 10)]
ev += [(w('bosses', 'exactly'), 'impactPlate_light_001', -18)]                       # red ring on launch day
bz = round((w('job', 'boss') - SHOT['job']) * 30)                                   # boss walks lf bz-10 .. bz+4
ev += [(SHOT['job'] + (bz - 10 + i * 5) / 30, f'footstep_concrete_00{i}', -22) for i in range(3)]
ev += [(w('slips', 'slips'), 'impactSoft_medium_001', -16), (w('slips', 'again'), 'impactSoft_medium_003', -16)]   # strike-throughs
ev += [(w('slips', 'again'), 'impactPunch_heavy_002', -9)]                           # camera kick
ev += [(w('flu', 'billion'), 'impactBell_heavy_001', -10)]                           # camera kick + cheer
ev += [(w('note', 'note'), 'impactSoft_heavy_000', -15)]                             # note slapped down
ev += [(w('notone', 'waiting'), 'impactPlate_light_003', -18)]                       # phone goes off
a = round((w('ending', 'what') - SHOT['ending']) * 30); span = LEN['ending'] - a - 30   # comment types 22 letters over `span` frames
ev += [(SHOT['ending'] + (a + span * i / 22) / 30, f'impactGeneric_light_00{i % 5}', -30) for i in range(1, 23)]

def load(name):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', PACK + name + '.ogg', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); return x / max(np.abs(x).max(), 1e-6)

def read(p):
    with wave.open(p) as f:
        assert f.getsampwidth() == 2 and f.getframerate() == SR, (p, f.getsampwidth(), f.getframerate())
        x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768; return x.reshape(-1, f.getnchannels())

bed = read('public/03_13yr_wait/bed.wav'); fx = np.zeros(len(bed), np.float32)
for t, name, db in ev:
    s = load(name) * 10 ** (db / 20); i = int(t * SR); n = min(len(s), len(fx) - i); fx[i:i + n] += s[:n]
out = bed + fx[:, None]
assert np.abs(out).max() < 0.99, f'clips: {np.abs(out).max():.2f}'   # never clip
with wave.open('public/03_13yr_wait/bed_sfx.wav', 'w') as f:
    f.setnchannels(out.shape[1]); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype(np.int16).tobytes())
for t, name, db in sorted(ev)[:9] + sorted(ev)[9:20]: print(f'{t:6.2f}s  {name}  {db} dBFS')
print(len(ev), 'hits; peak', round(float(np.abs(out).max()), 3))
