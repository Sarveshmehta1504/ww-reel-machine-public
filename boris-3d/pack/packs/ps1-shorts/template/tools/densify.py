"""Densify a TTS voice-over: shorten the silent gaps between words WITHOUT touching any voiced sound.
   python tools/densify.py <in.(mp3|wav)> <out.wav> [--thr -55] [--keep 0.10] [--ratio 0.2] [--cap 0.18]
                           [--min-gap 0.16] [--pad-out 0.05] [--pad-in 0.035] [--xfade 0.01]

Method (all times in seconds, 48 kHz mono float):
 1. Envelope on 10 ms windows / 2.5 ms hop. A window is VOICE if its RMS > thr OR its peak > thr + 12 dB
    (the peak test catches plosive bursts and clicks that are too short to lift the RMS).
 2. Protective pads: every voice region is dilated by pad-out after its last voiced window (breathy word
    endings, fricative tails) and pad-in before its first (soft onsets, pre-voicing). Nothing inside a
    dilated voice region is ever removed.
 3. Every interior gap (voice end -> next voice onset) of length G >= min-gap is shortened to
    T = clamp(keep + ratio * (G - keep), keep, cap): long sentence pauses stay a little longer than comma
    pauses (prosody survives), but everything collapses toward ~keep. Gaps < min-gap (stop closures inside
    words, e.g. the 'k' in 'backrooms') are never touched.
 4. The removed chunk sits in the MIDDLE of the padded silence; the splice is an equal-power crossfade
    between two sub-threshold signals, so it cannot click.
 5. Self-check (fails loudly): every removed 10 ms window must be sub-threshold by the SAME definition as
    step 1 (RMS < thr and peak < thr + 12; the bed between TTS words is ~-60 dBFS room tone with the odd
    single-sample tick), and the total voiced duration of the output must equal the input's (within 1%). A JSON report with the cut list and the
    orig->new time map is written next to the output.
Verify the words afterwards with whisper (tools/ingest-vo.mjs prints the script-alignment match count)."""
import sys, json, subprocess, pathlib
import numpy as np

SR = 48000

def opt(k, d):
    a = sys.argv
    return type(d)(a[a.index('--' + k) + 1]) if '--' + k in a else d

def load(p):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, stdin=subprocess.DEVNULL, check=True).stdout
    return np.frombuffer(pcm, np.float32).copy()

def voice_mask(x, thr, win=0.010, hop=0.0025):
    """Per-sample boolean: True where the signal is voice (before padding)."""
    W, H = int(win * SR), int(hop * SR)
    n = max(0, (len(x) - W) // H + 1)
    fr = np.lib.stride_tricks.sliding_window_view(x, W)[::H][:n]
    rms = 20 * np.log10(np.sqrt((fr.astype(np.float64) ** 2).mean(1)) + 1e-12)
    pk = 20 * np.log10(np.abs(fr).max(1) + 1e-12)
    v = (rms > thr) | (pk > thr + 12)
    m = np.zeros(len(x), bool)
    for i in np.flatnonzero(v): m[i * H:i * H + W] = True
    return m

def runs(m):
    """[(start, end)) sample runs where m is True."""
    d = np.diff(np.concatenate([[0], m.view(np.int8), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))

def main():
    src, dst = sys.argv[1], sys.argv[2]
    thr, keep, ratio, cap = opt('thr', -55.0), opt('keep', 0.10), opt('ratio', 0.2), opt('cap', 0.18)
    min_gap, pad_out, pad_in, xf = opt('min-gap', 0.16), opt('pad-out', 0.05), opt('pad-in', 0.035), opt('xfade', 0.01)
    assert keep >= pad_out + pad_in + xf, 'keep must fit both pads + crossfade'
    x = load(src)
    vm = voice_mask(x, thr)
    vr = runs(vm)
    if not vr: sys.exit('no voice found')
    # leading/trailing: keep pad-in before the first onset and 2x pad-out after the last offset
    head, tail = max(0, vr[0][0] - int(pad_in * SR)), min(len(x), vr[-1][1] + int(2 * pad_out * SR))
    cuts = []  # (c0, c1): samples [c0, c1) removed from the original
    for (a0, a1), (b0, b1) in zip(vr, vr[1:]):
        G = (b0 - a1) / SR
        if G < min_gap: continue
        T = min(G, max(keep, min(cap, keep + ratio * (G - keep))))
        R = int(round((G - T) * SR))
        s0, s1 = a1 + int(pad_out * SR), b0 - int(pad_in * SR)  # the padded (removable) silence
        if R <= 0 or s1 - s0 < R + int(xf * SR): continue
        c0 = s0 + (s1 - s0 - R) // 2
        cuts.append((c0, c0 + R))
    # splice: keep [head, c0) + xfade(x[c0:c0+X] -> x[c1:c1+X]) + [c1+X, ...)
    X = int(xf * SR); fade = np.sin(np.linspace(0, np.pi / 2, X, dtype=np.float32))
    parts, pos, removed_pk, removed_rms = [], head, -200.0, -200.0
    for c0, c1 in cuts:
        seg = x[c0:c1 + X]; removed_pk = max(removed_pk, float(20 * np.log10(np.abs(seg).max() + 1e-12)))
        w = np.lib.stride_tricks.sliding_window_view(seg, int(0.010 * SR))[::int(0.0025 * SR)]
        removed_rms = max(removed_rms, float(20 * np.log10(np.sqrt((w.astype(np.float64) ** 2).mean(1)).max() + 1e-12)))
        parts.append(x[pos:c0])
        parts.append(x[c0:c0 + X] * fade[::-1] + x[c1:c1 + X] * fade)
        pos = c1 + X
    parts.append(x[pos:tail])
    y = np.concatenate(parts).astype(np.float32)
    # self-checks
    vin, vout = int(vm[head:tail].sum()), int(voice_mask(y, thr).sum())
    ok_pk = removed_pk < thr + 12 and removed_rms < thr
    ok_voice = abs(vout - vin) <= 0.01 * vin
    # time map: original t -> new t (piecewise, for re-timing anything authored against the raw file)
    tmap, shift = [[round(head / SR, 4), 0.0]], head
    for c0, c1 in cuts:
        tmap.append([round(c0 / SR, 4), round((c0 - shift) / SR, 4)]); shift += c1 - c0
        tmap.append([round(c1 / SR, 4), round((c1 - shift) / SR, 4)])
    gaps_in = [round((b0 - a1) / SR, 3) for (a0, a1), (b0, b1) in zip(vr, vr[1:])]
    rep = {'src': str(src), 'thr': thr, 'keep': keep, 'ratio': ratio, 'cap': cap, 'min_gap': min_gap, 'pad_out': pad_out, 'pad_in': pad_in,
           'dur_in': round(len(x) / SR, 3), 'dur_out': round(len(y) / SR, 3), 'n_cuts': len(cuts), 'removed_s': round(sum(c1 - c0 for c0, c1 in cuts) / SR, 3),
           'removed_peak_db': round(removed_pk, 1), 'removed_rms_db': round(removed_rms, 1), 'voiced_in_s': round(vin / SR, 3), 'voiced_out_s': round(vout / SR, 3),
           'gaps_in_ge_min': sorted(g for g in gaps_in if g >= min_gap), 'cuts': [[round(c0 / SR, 3), round(c1 / SR, 3)] for c0, c1 in cuts], 'tmap': tmap}
    pathlib.Path(dst).with_suffix('.densify.json').write_text(json.dumps(rep, indent=1))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', str(dst)],
                   input=y.tobytes(), check=True)
    print(f"{pathlib.Path(src).name}: {rep['dur_in']}s -> {rep['dur_out']}s  ({len(cuts)} gaps shortened, {rep['removed_s']}s removed)")
    print(f"  voiced in {rep['voiced_in_s']}s / out {rep['voiced_out_s']}s  {'OK' if ok_voice else 'FAIL'}   removed audio: rms {rep['removed_rms_db']} / peak {rep['removed_peak_db']} dBFS  {'OK' if ok_pk else 'FAIL'} (limits {thr} / {thr + 12})")
    if not (ok_pk and ok_voice): sys.exit('densify self-check FAILED')

if __name__ == '__main__':
    main()
