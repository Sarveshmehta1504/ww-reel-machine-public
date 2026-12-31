"""Verify official Web Wizard logo identity directly in decoded MP4 frames and Cover."""
import hashlib
import json
import subprocess
from pathlib import Path
from PIL import Image
import numpy as np

root = Path(__file__).resolve().parent
logo = root / "maps" / "logo.png"
source = root / "../../clients/web-wizard/brand/tm_logo.png"
if source.is_file():
    assert source.read_bytes() == logo.read_bytes(), "Logo file mismatch with brand master!"

original = Image.open(logo).getchannel("A").crop((30, 410, 1050, 680))
checks = []


def check(name, t, x, y, w):
    x, y, w = round(x), round(y), round(w)
    h = round(w * 270 / 1020)
    args = ["ffmpeg", "-nostdin", "-v", "error", "-threads", "2"]
    if t is not None:
        args += ["-ss", str(t)]
    args += ["-i", str(root / name), "-frames:v", "1", "-vf", f"format=gray,crop={w}:{h}:{round(x - w / 2)}:{round(y - h / 2)}", "-f", "rawvideo", "-"]
    raw = subprocess.check_output(args)
    frame = np.frombuffer(raw, np.uint8).reshape(h, w)
    mask = np.array(original.resize((w, h), Image.Resampling.LANCZOS))
    coeff = float(np.corrcoef(mask.ravel(), frame.ravel())[0, 1])
    value = {"file": name, "seconds": t, "correlation": round(coeff, 4)}
    checks.append(value)
    print(name, t, round(coeff, 4), flush=True)


movie = "web-wizard-new-year-2027-ad.mp4"
for t in [1.5, 6.0, 11.5, 17.5]:
    check(movie, t, 540, 165, 340)
for t in [23.5, 29.5]:
    check(movie, t, 540, 1385, 560)
check("Cover.jpg", None, 540, 1385, 560)

result = {"source_sha256": hashlib.sha256(logo.read_bytes()).hexdigest(), "checks": checks}
(root / "Logo-checks.json").write_text(json.dumps(result, indent=2))
assert all(item["correlation"] > 0.78 for item in checks), f"Logo check failed: {checks}"
