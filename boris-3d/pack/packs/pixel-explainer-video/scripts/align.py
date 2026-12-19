#!/usr/bin/env python3
"""Step 3: frame-accurate word/phrase timing for audio/clean.wav from the corrected audio/transcript.txt.

  python align.py <project> [--lang en] [--align-model medium.en] [--verify-model small.en]

Pipeline (each stage exists because the previous one had a real failure mode):
  1. stable-ts forced alignment of the exact corrected text  -> word times (can squeeze/merge words).
  2. snap to the waveform: starts that sit in silence move to the first voiced frame; ends extend
     through the decay tail (never into the next word).
  3. pause anchoring: every real pause (< -50 dB, >= 90 ms) must fall BETWEEN words; a word
     straddling a pause is split to the side holding most of its voiced frames.
  4. phrases = the audio's own voiced regions between pauses (ground truth), words assigned by midpoint.
  5. independent check: every phrase region is transcribed on its own (with 200 ms silence padding,
     because Whisper drops the first word of clips that start abruptly) and words are moved across a
     pause when the recogniser clearly hears them on the other side.
  6. false pauses (stop-consonant closures such as the silent 'k' in "se-ctors") are merged: a tiny
     region whose heard text doesn't match, next to a very short gap, joins its neighbour.
Outputs: audio/timeline.json  [{s,e,text,words:[{w,s,e}]}], audio/script_timed.txt (one phrase per line
with start time - use it to storyboard), audio/captions.srt, audio/align_report.json.
Remaining mismatches in the report are usually recogniser spellings ("47gb", "3" vs "III"); read them.
"""
import argparse, json, os, re, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('project'); ap.add_argument('--lang', default='en')
ap.add_argument('--align-model', default=None); ap.add_argument('--verify-model', default=None)
a = ap.parse_args()
A = os.path.join(os.path.abspath(a.project), 'audio')
import torch, stable_whisper
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
en = a.lang == 'en'
text = ' '.join(open(os.path.join(A, 'transcript.txt'), encoding='utf-8').read().split())

w = wave.open(os.path.join(A, 'clean.wav')); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
HOP = .005; hop = int(sr * HOP)
db = 20 * np.log10(np.sqrt((x[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1) + 1e-12))
F = lambda t: min(len(db) - 1, max(0, int(round(t / HOP))))
ON, OFF = -42, -50

# 1. forced alignment
print(f'aligning on {DEV} ...')
am = stable_whisper.load_model(a.align_model or ('medium.en' if en else 'medium'), device=DEV)
res = am.align(os.path.join(A, 'clean.wav'), text, language=a.lang)
words = [{'w': wd.word.strip(), 's': float(wd.start), 'e': float(wd.end)} for sg in res.segments for wd in sg.words if wd.word.strip()]
del am
if DEV == 'cuda': torch.cuda.empty_cache()

# 2. snap to waveform
fixed = []
for i, wd in enumerate(words):
    s, e = F(wd['s']), F(wd['e'])
    prev_e = F(fixed[-1]['e']) if fixed else 0
    nxt = F(words[i + 1]['s']) if i + 1 < len(words) else len(db) - 1
    if db[s:s + 8].max() < ON:
        k = s
        while k < min(e, s + 30) and db[k] < ON: k += 1
        s = k
    else:
        while s > prev_e and db[s - 1] > OFF: s -= 1
    while e < nxt and db[e] > OFF: e += 1
    if e <= s: e = s + 4
    fixed.append({'w': wd['w'], 's': s * HOP, 'e': e * HOP})
words = fixed

# 3. pause anchoring
q = db < -50; pauses = []; i = 0
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if (j - i) * HOP >= .09: pauses.append((i * HOP, j * HOP))
        i = j
    else: i += 1
straddle = 0
for pa, pb in pauses:
    for k, wd in enumerate(words):
        if wd['s'] < pa - .03 and wd['e'] > pb + .03:
            straddle += 1
            left = (db[F(wd['s']):F(pa)] > ON).sum(); right = (db[F(pb):F(wd['e'])] > ON).sum()
            if left >= right:
                if k + 1 < len(words): words[k + 1]['s'] = min(words[k + 1]['s'], pb)
                wd['e'] = pa
            else:
                if k > 0: words[k - 1]['e'] = max(words[k - 1]['e'], pa)
                wd['s'] = pb
            break
for k in range(1, len(words)):
    words[k]['s'] = max(words[k]['s'], words[k - 1]['s'] + .02)
    words[k - 1]['e'] = min(words[k - 1]['e'], max(words[k]['s'], words[k - 1]['s'] + .02))
    words[k]['e'] = max(words[k]['e'], words[k]['s'] + .02)

# 4. phrases from the audio's voiced regions
dur = len(x) / sr
edges = [0.0] + [t for p in pauses for t in p] + [dur]
regions = []
for i in range(0, len(edges) - 1, 2):
    ra, rb = edges[i], edges[i + 1]
    idx = np.nonzero(db[F(ra):F(rb)] > -50)[0]
    if len(idx) and rb - ra > .05: regions.append([ra + idx[0] * HOP, ra + (idx[-1] + 1) * HOP])
starts = np.array([r[0] for r in regions]); groups = [[] for _ in regions]
for wd in words:
    m = (wd['s'] + wd['e']) / 2
    k = int(np.clip(np.searchsorted(starts, m) - 1, 0, len(regions) - 1))
    if k + 1 < len(regions) and m > regions[k][1] and regions[k + 1][0] - m < m - regions[k][1]: k += 1
    groups[k].append(wd['w'])

# 5. independent verification per region
vm = stable_whisper.load_model(a.verify_model or ('small.en' if en else 'small'), device=DEV)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace('-', ' ').replace(',', '')).split()
pad = np.zeros(int(.2 * sr), np.float32); cache = {}
def hear(k):
    key = tuple(regions[k])
    if key not in cache:
        ra, rb = regions[k]
        clip = np.concatenate([pad, x[int(ra * sr):int(rb * sr)], pad])
        c16 = np.interp(np.arange(0, len(clip), sr / 16000), np.arange(len(clip)), clip).astype(np.float32)
        cache[key] = norm(vm.transcribe(c16, language=a.lang, fp16=DEV == 'cuda', condition_on_previous_text=False, verbose=None).text)
    return cache[key]
NUMW = {'zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen',
        'sixteen','seventeen','eighteen','nineteen','twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety','hundred','thousand','million','billion'}
isnum = lambda w: w.isdigit() or w in NUMW
same = lambda p, q: p[:4] == q[:4] or (isnum(p) and isnum(q))
def edge_ok(k):
    h, e = hear(k), norm(' '.join(groups[k]))
    return not (h and e) or (same(h[0], e[0]) and same(h[-1], e[-1]))
moved = merged = 0
for _ in range(3):
    changed = 0
    # 6. merge false pauses (tiny mismatching region next to a tiny gap)
    k = 1
    while k < len(regions):
        gap = regions[k][0] - regions[k - 1][1]
        tiny = min(regions[k][1] - regions[k][0], regions[k - 1][1] - regions[k - 1][0]) < .45
        if groups[k] and groups[k - 1] and gap < .13 and tiny and not (edge_ok(k) and edge_ok(k - 1)):
            regions[k - 1][1] = regions[k][1]; groups[k - 1] += groups[k]
            del regions[k]; del groups[k]; merged += 1; changed += 1
        else: k += 1
    for k in range(len(regions) - 1):
        cur, nxt = groups[k], groups[k + 1]
        if not cur or not nxt: continue
        h, hn = hear(k), hear(k + 1); ec, en_ = norm(' '.join(cur)), norm(' '.join(nxt))
        if not h or not hn or not ec or not en_: continue
        if same(h[-1], en_[0]) and not same(h[-1], ec[-1]) and not same(hn[0], en_[0]):
            cur.append(nxt.pop(0)); moved += 1; changed += 1
        elif same(hn[0], ec[-1]) and not same(hn[0], en_[0]) and not same(h[-1], ec[-1]) and len(cur) > 1:
            nxt.insert(0, cur.pop()); moved += 1; changed += 1
    if not changed: break

# word times inside each phrase: spread by character count between the region's voiced edges
timeline = []
for (ra, rb), g in zip(regions, groups):
    if not g: continue
    L = [max(2, len(re.sub(r'\W', '', t))) for t in g]; c = np.concatenate([[0], np.cumsum(L)]) / sum(L)
    timeline.append({'s': round(ra, 3), 'e': round(rb, 3), 'text': ' '.join(g),
                     'words': [{'w': t, 's': round(ra + (rb - ra) * c[i], 3), 'e': round(ra + (rb - ra) * c[i + 1], 3)} for i, t in enumerate(g)]})
mism = [{'t': round(regions[k][0], 2), 'expected': ' '.join(groups[k]), 'heard': ' '.join(hear(k))}
        for k in range(len(regions)) if groups[k] and not edge_ok(k)]
json.dump(timeline, open(os.path.join(A, 'timeline.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(os.path.join(A, 'script_timed.txt'), 'w', encoding='utf-8').write(''.join(f"{p['s']:7.2f}  {p['text']}\n" for p in timeline))
ts = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}'.replace('.', ',')
open(os.path.join(A, 'captions.srt'), 'w', encoding='utf-8').write(''.join(f"{i + 1}\n{ts(p['s'])} --> {ts(p['e'])}\n{p['text']}\n\n" for i, p in enumerate(timeline)))
rep = {'words': len(words), 'phrases': len(timeline), 'pauses': len(pauses), 'straddles_fixed': straddle,
       'words_moved_by_verification': moved, 'false_pauses_merged': merged, 'remaining_edge_mismatches': len(mism),
       'mismatches': mism[:60], 'end': round(timeline[-1]['e'], 3), 'duration': round(dur, 3)}
json.dump(rep, open(os.path.join(A, 'align_report.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in rep.items() if k != 'mismatches'}, indent=1))
for m in mism[:25]: print(f"  {m['t']:7.2f}  exp: {m['expected']}\n           got: {m['heard']}")
