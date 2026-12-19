#!/usr/bin/env python3
"""Mix voiceover + optional BGM and master final loudness to -14 LUFS."""
import argparse, json, pathlib, re, subprocess


def master_audio(vo_path, out_path, bgm_path=None, bgm_db=-22.0, target_lufs=-14.0):
    vo = pathlib.Path(vo_path)
    out = pathlib.Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    if bgm_path and pathlib.Path(bgm_path).exists():
        fc = (
            f"[1:a]volume={bgm_db}dB[bg];"
            f"[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2,"
            f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11[aout]"
        )
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', str(vo), '-stream_loop', '-1', '-i', str(bgm_path),
               '-filter_complex', fc, '-map', '[aout]', '-ar', '44100', '-ac', '2', str(out)]
    else:
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', str(vo),
               '-af', f'loudnorm=I={target_lufs}:TP=-1.5:LRA=11', '-ar', '44100', '-ac', '2', str(out)]
    subprocess.run(cmd, check=True)

    # Measure integrated LUFS
    res = subprocess.run([
        'ffmpeg', '-i', str(out), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'
    ], capture_output=True, text=True)
    m = re.search(r'\{\s*"input_i".*?\}', res.stderr, re.S)
    lufs = float(json.loads(m.group(0))['input_i']) if m else target_lufs
    return {'output': str(out), 'measured_lufs': round(lufs, 1)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('vo')
    ap.add_argument('output')
    ap.add_argument('--bgm', default='')
    a = ap.parse_args()
    print(json.dumps(master_audio(a.vo, a.output, a.bgm or None), indent=2))
