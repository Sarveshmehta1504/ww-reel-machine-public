"""Build offline screening room player, thumbnails, poster, and exposure sheet."""
import csv
import json
import subprocess as sp
from pathlib import Path
from PIL import Image

from route import BASE, CUTS, DUR, FPS


def build() -> None:
    times = [(row[0] + end) * 0.5 for row, end in zip(CUTS, [c[0] for c in CUTS[1:]] + [DUR])]
    if not (BASE / "proof" / f"{times[0]:.3f}.jpg").exists():
        from route import proof
        proof(times)

    thumbs = BASE / "thumbs"
    thumbs.mkdir(exist_ok=True)

    proof_files = sorted(
        (p for p in (BASE / "proof").glob("*.jpg") if p.stem.replace(".", "", 1).isdigit()),
        key=lambda p: float(p.stem),
    )
    with (BASE / "exposures.csv").open("w", newline="") as file:
        w = csv.writer(file)
        w.writerow(["Shot", "Key", "Title", "First frame (1 based)", "Last frame"])
        for i, ((t0, key, label), t_mid) in enumerate(zip(CUTS, times)):
            t1 = CUTS[i + 1][0] if i + 1 < len(CUTS) else DUR
            src = min(proof_files, key=lambda p: abs(float(p.stem) - t_mid))
            w.writerow([i + 1, key, label, round(t0 * FPS) + 1, round(t1 * FPS)])
            im = Image.open(src)
            im.resize((243, 432), Image.Resampling.LANCZOS).save(thumbs / f"{i}.jpg", quality=92)

    if (BASE / "Match-Point-Football.mp4").exists():
        sp.run([
            "ffmpeg", "-v", "error", "-y", "-ss", "10.35",
            "-i", str(BASE / "Match-Point-Football.mp4"),
            "-frames:v", "1", "-q:v", "2", str(BASE / "poster.jpg"),
        ], check=True)

    html = (BASE / "studio.html").read_text().replace("__CUTS__", json.dumps(CUTS))
    (BASE / "Match-Point-Football.html").write_text(html)
    print(BASE / "Match-Point-Football.html")


if __name__ == "__main__":
    build()
