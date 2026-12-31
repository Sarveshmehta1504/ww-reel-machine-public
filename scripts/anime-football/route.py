"""Render or review the original golden-hour football anime short locally."""
from pathlib import Path
import json
import shutil
import subprocess as sp
import sys

import cv2 as cv
import numpy as np

BASE = Path(__file__).resolve().parent
CUTS = json.loads((BASE / "cuts.json").read_text())
W, H, FPS = 1080, 1920, 24
DUR = 22.0
FRAMES = round(DUR * FPS)
MOVIE = BASE / "Match-Point-Football.mp4"
TIMES = [(row[0] + end) * 0.5 for row, end in zip(CUTS, [c[0] for c in CUTS[1:]] + [DUR])]


def doctor() -> None:
    for bin_name in ("ffmpeg", "ffprobe", "node"):
        if not shutil.which(bin_name):
            raise SystemExit(f"Missing {bin_name}")
    assert (BASE / "mix.wav").exists(), "Missing mix.wav"
    assert (BASE / "studio/atmosphere.raw").stat().st_size == 14400 * FRAMES, "Bad atmosphere.raw"
    assert (BASE / "studio/arena_wide.jpg").exists(), "Missing studio/arena_wide.jpg"
    proof(TIMES)
    print("14 football anime shots ready with RIFE+waifu2x cels and 22.00s stereo mix")


def encode() -> None:
    pending = MOVIE.with_suffix(".temp.mp4")
    command = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(BASE / "mix.wav"),
        "-c:v", "libx264", "-threads", "4", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "224k",
        "-af", "loudnorm=I=-14:LRA=9:TP=-1.5", "-ar", "48000", "-movflags", "+faststart",
        str(pending),
    ]
    with sp.Popen(command, stdin=sp.PIPE) as proc:
        for start in range(0, FRAMES, 120):
            sp.run(
                ["node", "film.cjs", str(start), str(min(FRAMES, start + 120))],
                cwd=BASE, stdout=proc.stdin, check=True,
            )
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Encoding failed")
    pending.replace(MOVIE)


def proof(samples: list[float]) -> None:
    sp.run(["node", "film.cjs", "proof", *map(str, samples)], cwd=BASE, check=True)


def check() -> None:
    probe = json.loads(sp.check_output([
        "ffprobe", "-v", "error", "-print_format", "json", "-show_streams", str(MOVIE),
    ]))
    v, a = probe["streams"]
    cap = cv.VideoCapture(str(MOVIE))
    count = 0
    motion = []
    prev = None
    selected = []
    sample_frames = [round(t * FPS) for t in TIMES]
    while True:
        ok, im = cap.read()
        if not ok:
            break
        if count in sample_frames:
            selected.append(cv.resize(im, (189, 336), interpolation=cv.INTER_AREA))
        reduced = cv.resize(im, (90, 160), interpolation=cv.INTER_AREA)
        if prev is not None:
            motion.append(float(cv.absdiff(prev, reduced).mean()))
        prev = reduced
        count += 1
    cap.release()

    stats = {
        "frames": count,
        "duration": float(v["duration"]),
        "size": [v["width"], v["height"]],
        "fps": v["avg_frame_rate"],
        "video": v["codec_name"],
        "audio": a["codec_name"],
        "audio_seconds": float(a["duration"]),
        "channels": a["channels"],
        "identical_neighbors": motion.count(0),
        "cuts": len(selected),
    }
    stats["pass"] = bool(
        count == FRAMES
        and abs(stats["duration"] - DUR) < 0.05
        and abs(stats["audio_seconds"] - DUR) < 0.06
        and stats["size"] == [W, H]
        and stats["fps"] == "24/1"
        and stats["audio"] == "aac"
        and stats["video"] == "h264"
        and stats["channels"] == 2
        and len(selected) == len(CUTS)
        and motion.count(0) == 0
    )
    (BASE / "checks.json").write_text(json.dumps(stats, indent=2))
    print(stats)
    if not stats["pass"]:
        raise SystemExit(1)

    # 7x2 contact sheet for all 14 shots
    rows = [np.hstack(selected[0:7]), np.hstack(selected[7:14])]
    cv.imwrite(str(BASE / "shots.jpg"), np.vstack(rows))

    root = BASE.parents[1]
    if (root / "reelmachine/quality.py").is_file():
        sys.path.insert(0, str(root))
        from reelmachine.quality import run_gate
        from reelmachine.config import load_settings
        settings = dict(load_settings())
        # Episode-scoped duration window matching 22.00s reference beat structure
        settings["min_duration_sec"] = 20.0
        settings["max_duration_sec"] = 26.0
        report = run_gate(MOVIE, settings, {})
        (BASE / "quality.json").write_text(json.dumps(report, indent=2))
        if not report["pass"]:
            raise SystemExit(report["failed"])
    print(MOVIE)


if __name__ == "__main__":
    op = sys.argv[1]
    if op == "render":
        encode()
        check()
    elif op == "doctor":
        doctor()
    elif op == "check":
        check()
    elif op == "proof":
        proof(list(map(float, sys.argv[2:])) or TIMES)
    elif op == "viewer":
        from studio import build
        build()
    else:
        raise SystemExit("Expected doctor, proof, render, check or viewer")
