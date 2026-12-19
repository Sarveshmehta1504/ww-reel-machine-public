#!/usr/bin/env python3
"""Probe video/audio metadata and loudness."""
import argparse, json, re, subprocess


def probe_media(path):
    raw = subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(path)
    ], text=True)
    info = json.loads(raw)
    v = next((s for s in info.get('streams', []) if s.get('codec_type') == 'video'), {})
    a = next((s for s in info.get('streams', []) if s.get('codec_type') == 'audio'), None)
    fps_parts = (v.get('r_frame_rate') or '30/1').split('/')
    fps = float(fps_parts[0]) / max(1.0, float(fps_parts[1])) if len(fps_parts) == 2 else float(fps_parts[0])

    mean_db = None
    if a:
        vd = subprocess.run(
            ['ffmpeg', '-v', 'info', '-i', str(path), '-af', 'volumedetect', '-vn', '-f', 'null', '-'],
            capture_output=True, text=True
        ).stderr
        m = re.search(r'mean_volume:\s*(-?[\d.]+)', vd)
        if m:
            mean_db = float(m.group(1))

    return {
        'path': str(path),
        'duration': round(float(info.get('format', {}).get('duration', 0)), 3),
        'width': int(v.get('width', 0)),
        'height': int(v.get('height', 0)),
        'fps': round(fps, 2),
        'has_audio': a is not None,
        'mean_db': mean_db,
    }


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('path')
    a = ap.parse_args()
    print(json.dumps(probe_media(a.path), indent=2))
