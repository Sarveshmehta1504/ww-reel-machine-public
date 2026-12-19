#!/usr/bin/env python3
"""Reference reel breakdown & style report generator."""
import argparse, json, pathlib
import cv2, numpy as np
from . import probe


def analyze_style(mp4_path, out_json=None):
    info = probe.probe_media(mp4_path)
    cap = cv2.VideoCapture(str(mp4_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

    # Sample every 0.5s to measure cuts & mean brightness/color
    step = max(1, int(fps * 0.5))
    prev_hist = None
    cuts = 0
    colors = []
    idx = 0
    while idx < total_frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if not ok:
            break
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [16, 16], [0, 180, 0, 256])
        cv2.normalize(hist, hist)
        if prev_hist is not None:
            corr = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)
            if corr < 0.72:
                cuts += 1
        prev_hist = hist
        colors.append(frame.mean(axis=(0, 1)).tolist())
        idx += step
    cap.release()

    avg_bgr = np.mean(colors, axis=0) if colors else [128, 128, 128]
    rep = {
        **info,
        'estimated_cuts': cuts,
        'avg_shot_sec': round(info['duration'] / max(1, cuts + 1), 2),
        'dominant_rgb': [int(avg_bgr[2]), int(avg_bgr[1]), int(avg_bgr[0])],
    }
    if out_json:
        pathlib.Path(out_json).write_text(json.dumps(rep, indent=2))
    return rep


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mp4')
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    print(json.dumps(analyze_style(a.mp4, a.out or None), indent=2))
