"""Project initialization and rendering for In This Town 3D cartoon shorts."""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
from typing import Optional

from . import tools


def _resolve_plan(target: str) -> tuple[pathlib.Path, pathlib.Path]:
    p = pathlib.Path(target)
    if p.exists() and p.is_file():
        return p.resolve(), p.resolve().parent
    proj = tools.RUNS_DIR / target
    plan = proj / "story.json"
    if plan.exists():
        return plan.resolve(), proj.resolve()
    ex = tools.KIT_DIR / "examples" / f"{target}.json"
    if ex.exists():
        return ex.resolve(), (tools.RUNS_DIR / target).resolve()
    raise FileNotFoundError(f"Could not find story JSON for '{target}' (checked file, runs/in-this-town/<slug>/story.json, examples/<name>.json)")


def init_project(slug: str, template: str = "payday", overwrite: bool = False) -> pathlib.Path:
    proj = tools.RUNS_DIR / slug
    proj.mkdir(parents=True, exist_ok=True)
    dst = proj / "story.json"
    if dst.exists() and not overwrite:
        return proj
    src = tools.KIT_DIR / "examples" / f"{template}.json"
    if not src.exists():
        raise FileNotFoundError(f"Template not found: {src}")
    shutil.copy2(src, dst)
    return proj


def create_web_wizard_project(slug: str = "web-wizard", overwrite: bool = True) -> pathlib.Path:
    """Create a Web Wizard branded 'In this town' episode using the town rule storytelling format."""
    proj = tools.RUNS_DIR / slug
    proj.mkdir(parents=True, exist_ok=True)
    dst = proj / "story.json"
    if dst.exists() and not overwrite:
        return proj
    story = {
        "name": "Dev",
        "shirt": "#2563eb",
        "captionColor": "#facc15",
        "duration": 18,
        "music": True,
        "shots": [
            {"at": 0, "scene": "street"},
            {"at": 2.4, "scene": "hero"},
            {"at": 4.8, "scene": "pitch", "id": 1, "food": "burger"},
            {"at": 7.0, "scene": "flight", "food": "burger"},
            {"at": 9.2, "scene": "pet", "pet": "lion", "coins": True},
            {"at": 12.2, "scene": "coins", "count": 24},
            {"at": 15.0, "scene": "best"},
        ],
        "lines": [
            [0.3, "In this town, every slow reply costs you a lead."],
            [3.2, "So Dev wired Web Wizard to reply in five seconds flat."],
            [7.2, "One quick automation turned a cold DM into a booked call."],
            [11.8, "Now the whole pipeline pays out while you sleep."],
            [15.2, "Automate or get left behind."],
        ],
    }
    dst.write_text(json.dumps(story, indent=2), encoding="utf-8")
    return proj


def _run_make(args: list[str]) -> None:
    env = os.environ.copy()
    chrome = tools.find_chrome()
    if chrome and not env.get("CHROME_PATH"):
        env["CHROME_PATH"] = chrome
    subprocess.run(["node", str(tools.KIT_DIR / "scripts" / "make.mjs"), *args], cwd=str(tools.KIT_DIR), env=env, check=True)


def render_sheet(target: str, out: Optional[str] = None) -> dict[str, object]:
    plan, proj = _resolve_plan(target)
    proj.mkdir(parents=True, exist_ok=True)
    out_path = pathlib.Path(out).resolve() if out else proj / "shots.jpg"
    _run_make(["--plan", str(plan), "--sheet", "--out", str(out_path)])
    return {"ok": True, "plan": str(plan), "sheet": str(out_path)}


def render_still(target: str, time_sec: float = 5.9, width: int = 540, out: Optional[str] = None) -> dict[str, object]:
    plan, proj = _resolve_plan(target)
    proj.mkdir(parents=True, exist_ok=True)
    out_path = pathlib.Path(out).resolve() if out else proj / "cover.jpg"
    _run_make(["--plan", str(plan), "--still", str(time_sec), "--width", str(width), "--out", str(out_path)])
    return {"ok": True, "plan": str(plan), "still": str(out_path), "time": time_sec, "width": width}


def render_video(
    target: str,
    preview: bool = False,
    silent: bool = False,
    tts: str = "native",
    voice: Optional[str] = None,
    audio: Optional[str] = None,
    out: Optional[str] = None,
    limit: Optional[float] = None,
) -> dict[str, object]:
    plan, proj = _resolve_plan(target)
    proj.mkdir(parents=True, exist_ok=True)
    out_path = pathlib.Path(out).resolve() if out else proj / ("preview.mp4" if preview else "town.mp4")

    args = ["--plan", str(plan), "--out", str(out_path)]
    if preview:
        args += ["--width", "540", "--fps", "15"]
        if limit is None:
            limit = 6.0
    if limit is not None:
        args += ["--limit", str(limit)]

    if silent:
        args.append("--silent")
    elif audio:
        args += ["--audio", str(pathlib.Path(audio).resolve())]
    elif tts in ("elevenlabs_web", "elevenlabs", "edge", "say"):
        story = json.loads(plan.read_text(encoding="utf-8"))
        prov = "elevenlabs_web" if tts == "elevenlabs" else tts
        wav_path, words = tools.synth_narration_track(story, proj / "audio_tmp", provider=prov, voice=voice)
        if words:
            story["words"] = words
            timed_plan = proj / "story.timed.json"
            timed_plan.write_text(json.dumps(story, indent=2), encoding="utf-8")
            args[1] = str(timed_plan)
        args += ["--audio", str(wav_path)]
    elif voice:
        args += ["--voice", voice]

    _run_make(args)
    info = tools.ffprobe_summary(out_path)
    return {"ok": True, "plan": str(plan), "tts": tts, **info}
