#!/usr/bin/env python3
"""Cut dead space / silence from talking-head clips using FFmpeg silencedetect."""
import argparse, json, pathlib, re, subprocess, tempfile


def cut_deadspace(in_mp4, out_mp4, noise_db='-35dB', min_sil=0.28, pad=0.06):
    in_mp4, out_mp4 = pathlib.Path(in_mp4), pathlib.Path(out_mp4)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    dur = float(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(in_mp4)
    ], text=True).strip())

    res = subprocess.run([
        'ffmpeg', '-i', str(in_mp4), '-af', f'silencedetect=noise={noise_db}:d={min_sil}', '-f', 'null', '-'
    ], capture_output=True, text=True)

    starts = [float(x) for x in re.findall(r'silence_start:\s*([\d.]+)', res.stderr)]
    ends = [float(x) for x in re.findall(r'silence_end:\s*([\d.]+)', res.stderr)]

    # Build speech segments
    segs = []
    cur = 0.0
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else dur
        if s - cur > 0.12:
            segs.append((max(0.0, cur - pad), min(dur, s + pad)))
        cur = e
    if dur - cur > 0.12:
        segs.append((max(0.0, cur - pad), dur))

    if not segs:
        segs = [(0.0, dur)]

    if len(segs) == 1:
        s0, s1 = segs[0]
        subprocess.run([
            'ffmpeg', '-y', '-v', 'error', '-ss', f'{s0:.3f}', '-to', f'{s1:.3f}',
            '-i', str(in_mp4), '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-c:a', 'aac', str(out_mp4)
        ], check=True)
        return {'segments': len(segs), 'in_dur': round(dur, 2), 'out_dur': round(s1 - s0, 2)}

    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for idx, (s0, s1) in enumerate(segs):
            p = pathlib.Path(tmp) / f'seg_{idx:03d}.mp4'
            subprocess.run([
                'ffmpeg', '-y', '-v', 'error', '-ss', f'{s0:.3f}', '-to', f'{s1:.3f}',
                '-i', str(in_mp4), '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-c:a', 'aac', str(p)
            ], check=True)
            parts.append(p)
        lst = pathlib.Path(tmp) / 'list.txt'
        lst.write_text('\n'.join(f"file '{p}'" for p in parts))
        subprocess.run([
            'ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst),
            '-c', 'copy', str(out_mp4)
        ], check=True)

    out_dur = sum(s1 - s0 for s0, s1 in segs)
    return {'segments': len(segs), 'in_dur': round(dur, 2), 'out_dur': round(out_dur, 2)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('input')
    ap.add_argument('output')
    a = ap.parse_args()
    print(json.dumps(cut_deadspace(a.input, a.output), indent=2))
