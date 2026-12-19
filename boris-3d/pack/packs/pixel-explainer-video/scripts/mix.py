#!/usr/bin/env python3
"""Final audio mix: voice untouched + ambience/SFX bed ducked under it, normalised for YouTube.

  python mix.py <project> [--lufs -16] [--no-bed]

Writes audio/final_mix.wav (render.mjs muxes it automatically) and audio/mix_report.json.
Pass criteria (printed): voice-to-bed ratio while speaking >= 16 dB (tasteful, never competes with the
voice), true peak <= -1.0 dB, integrated loudness within 0.5 LU of the target. If the ratio is too low,
lower the gains in beds.json and re-run sound_design.py - do not touch the voice.
"""
import argparse, json, os, re, subprocess, wave
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--lufs', type=float, default=-16.0); ap.add_argument('--no-bed', action='store_true')
a = ap.parse_args()
A = os.path.join(os.path.abspath(a.project), 'audio')
clean, bed, pre, out = [os.path.join(A, f) for f in ('clean.wav', 'sfx_bed.wav', 'premix.wav', 'final_mix.wav')]
ff = lambda *args: subprocess.run(['ffmpeg', '-hide_banner', '-y', '-loglevel', 'error', *args], check=True)
if a.no_bed or not os.path.exists(bed):
    ff('-i', clean, '-af', 'aformat=channel_layouts=stereo', '-ar', '48000', '-c:a', 'pcm_s16le', pre)
else:
    ff('-i', clean, '-i', bed, '-filter_complex',
       '[0:a]aformat=channel_layouts=stereo,asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=700:makeup=1[duck];'
       '[v][duck]amix=inputs=2:normalize=0:duration=first[out]', '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', pre)
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', pre, '-af', f'loudnorm=I={a.lufs}:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True)
m = json.loads(re.search(r'\{[^{}]*\}', r.stderr[r.stderr.rfind('{') - 1:], re.S).group(0))
ff('-i', pre, '-af', f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
   f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", '-ar', '48000', '-c:a', 'pcm_s16le', out)
e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])

def load(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x.reshape(-1, w.getnchannels()), w.getframerate()
ratio = None
if not a.no_bed and os.path.exists(bed):
    mx, sr = load(pre); v, _ = load(clean); v = v[:, 0] * .7071
    n = min(len(mx), len(v)); part = mx[:n, 0] - v[:n]
    sp = np.zeros(n, bool)
    for p in json.load(open(os.path.join(A, 'timeline.json'), encoding='utf-8')): sp[int(p['s'] * sr):int(p['e'] * sr)] = True
    rms = lambda z: 20 * np.log10(np.sqrt(np.mean(z ** 2)) + 1e-9)
    ratio = round(float(rms(v[:n][sp]) - rms(part[sp])), 1)
rep = {'integrated_lufs': float(I), 'true_peak_dbfs': float(TP), 'voice_to_bed_db_while_speaking': ratio,
       'pass': bool((ratio is None or ratio >= 16) and TP <= -1.0 and abs(I - a.lufs) <= .5)}
json.dump(rep, open(os.path.join(A, 'mix_report.json'), 'w'), indent=1); os.remove(pre)
print(json.dumps(rep, indent=1))
