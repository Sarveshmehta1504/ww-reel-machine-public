"""Inspect the actual bitstream and check the edit."""
import json
import os
import subprocess
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
os.chdir(base)


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-xerror", *args], check=True)


delivery = "web-wizard-new-year-2027-ad.mp4"
info = json.loads(
    subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "stream=codec_name,width,height,nb_frames,duration,avg_frame_rate,sample_rate,channels,pix_fmt",
            "-of", "json", delivery,
        ]
    )
)
print(info, flush=True)
v, a = info["streams"]
assert (v["width"], v["height"], v["nb_frames"], v["avg_frame_rate"], v["pix_fmt"]) == (1080, 1920, "930", "30/1", "yuv420p")
assert a["channels"] == 2 and a["sample_rate"] == "48000" and a["codec_name"] == "aac"
assert all(abs(float(s["duration"]) - 31.0) < 0.05 for s in (v, a))

audio = subprocess.run(
    [
        "ffmpeg", "-hide_banner", "-xerror", "-i", delivery,
        "-af", "ebur128=peak=true",
        "-vf", "blackdetect=d=0.09:pix_th=0.06",
        "-f", "null", "-",
    ],
    capture_output=True,
    text=True,
    check=True,
).stderr
assert "black_start:" not in audio
info["loudness"] = audio.split("Summary:")[-1].strip()
print(info["loudness"], flush=True)

ff("-i", delivery, "-vf", "fps=1,scale=180:320,tile=8x4", "-frames:v", "1", "Storyboard.jpg")
ff("-ss", "29.5", "-i", delivery, "-frames:v", "1", "-q:v", "1", "Cover.jpg")
ff("-i", "Cover.jpg", "-vf", "crop=1080:1350:0:170", "-q:v", "1", "post.jpg")

caption = json.loads(Path("captions.json").read_text())


def srt(t):
    ms = round(1000 * t)
    return f"00:00:{ms // 1000:02d},{ms % 1000:03d}"


for i, (start, end, line) in enumerate(caption):
    assert start < end <= 31.0 and (not i or start >= caption[i - 1][1]) and line
Path("web-wizard-new-year-2027-ad.srt").write_text(
    "".join(f"{i + 1}\n{srt(start)} --> {srt(end)}\n{line}\n\n" for i, (start, end, line) in enumerate(caption))
)
info["caption_cues"] = len(caption)

if (base.parents[1] / "reelmachine" / "quality.py").exists():
    sys.path.insert(0, str(base.parents[1]))
    from reelmachine.quality import run_gate
    from reelmachine.config import load_settings

    lines = json.loads(Path("dialogue/lines.json").read_text())
    script_obj = {"beats": [{"cap": item["caption"], "vo": item["text"]} for item in lines]}
    info["project"] = run_gate(delivery, load_settings(), {"end_card_sec": 2.4}, script=script_obj)
    print("Project checks failed:", info["project"]["failed"], flush=True)

subprocess.run([sys.executable, "logo_check.py"], check=True)
Path("checks.json").write_text(json.dumps(info, indent=2))
if "project" in info:
    assert info["project"]["pass"], info["project"]["failed"]
