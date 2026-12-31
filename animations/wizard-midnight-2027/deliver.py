from pathlib import Path
import json
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from reelmachine.config import load_settings
from reelmachine.quality import run_gate

video = "wizard-midnight-2027.mp4"


def ff(*args):
    sp.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


# Full decode check
ff("-xerror", "-i", video, "-f", "null", "-")

# Cover (golden 2027 reveal + logo + fireworks at 24.4s) and 4:5 feed post
ff("-ss", "24.4", "-i", video, "-frames:v", "1", "-q:v", "1", "cover.jpg")
ff("-i", "cover.jpg", "-vf", "crop=1080:1350:0:170", "-q:v", "1", "post.jpg")

# 26-second contact sheet (1 frame every 1.4s -> 6x3 grid)
ff("-i", video, "-vf", "fps=1/1.45,scale=216:384,tile=6x3", "-frames:v", "1", "-q:v", "2", "proof/contact.jpg")
for name in ["cover", "post"]:
    ff("-i", f"{name}.jpg", "-vf", "scale=360:-1", "-q:v", "2", f"proof/{name}.jpg")

# Standard Reel Machine quality gate (25-45s default window, no overrides needed)
lines = json.loads(Path("dialogue/lines.json").read_text())
script_obj = {"beats": [{"cap": item["caption"], "vo": item["text"]} for item in lines]}

gate = run_gate(
    video,
    load_settings(),
    {"end_card_sec": 2.7},
    script=script_obj,
)
Path("checks.json").write_text(json.dumps(gate, indent=2))
print(json.dumps(gate, indent=2))
if not gate.get("pass"):
    sys.exit(1)
