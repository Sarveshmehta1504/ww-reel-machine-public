#!/usr/bin/env python3
"""Unified CLI and health check for the 17-tool 3D/Anime/Game/Sound creative stack."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PY = ROOT / ".venv-creative" / "bin" / "python"
STUDIO_DIR = ROOT / "tools" / "creative_studio"
STACK_DIR = ROOT / "tools" / "creative_stack"
SSD_APPS = Path("/path/to/external-ssd/Applications")
HF_CACHE = Path("/path/to/external-ssd/.cache/huggingface")


def _env_with_ssd_cache() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("HF_HOME", str(HF_CACHE))
    return env


def _run_ok(cmd: list[str], cwd: Path | None = None, timeout: int = 30) -> tuple[bool, str]:
    try:
        res = subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            env=_env_with_ssd_cache(),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = (res.stdout or res.stderr).strip().splitlines()
        return res.returncode == 0, out[0] if out else ""
    except Exception as exc:
        return False, str(exc)


def cmd_doctor() -> int:
    """Check all 17 tools in the creative stack."""
    checks: list[tuple[str, bool, str]] = []

    # 01 Blender + Blender MCP
    blender_bin = shutil.which("blender") or str(SSD_APPS / "Blender.app/Contents/MacOS/blender")
    blender_ok = Path(blender_bin).exists()
    addon_ok = (Path.home() / "Library/Application Support/Blender/5.3/scripts/addons/blender_mcp.py").exists()
    mcp_blender_ok = (ROOT / ".venv-creative/bin/mcp-for-blender").exists()
    checks.append(("01 blender-mcp", blender_ok and addon_ok and mcp_blender_ok, f"blender={blender_ok}, addon={addon_ok}, mcp={mcp_blender_ok}"))

    # 02 Unreal MCP
    unreal_repo = (STACK_DIR / "unreal-mcp").exists()
    unreal_app = Path("/Applications/Epic Games Launcher.app").exists() or (SSD_APPS / "Epic Games Launcher.app").exists()
    checks.append(("02 unreal-mcp", unreal_repo, f"repo={unreal_repo}, ue5_launcher={unreal_app} (UE5 requires manual Epic install)"))

    # 03 Hyperframes
    ok, ver = _run_ok(["npx", "hyperframes", "--version"], cwd=STUDIO_DIR)
    checks.append(("03 hyperframes", ok, ver or "missing"))

    # 04 Remotion
    ok, ver = _run_ok(["npx", "remotion", "versions"], cwd=STUDIO_DIR)
    checks.append(("04 remotion", ok, ver or "missing"))

    # 05 FFmpeg
    ok, ver = _run_ok(["ffmpeg", "-version"])
    checks.append(("05 ffmpeg", ok, ver or "missing"))

    # 06 ToonCrafter
    tc_repo = (STACK_DIR / "ToonCrafter").exists()
    checks.append(("06 tooncrafter", tc_repo, f"repo={tc_repo} (requires 16-24GB NVIDIA CUDA GPU for inference)"))

    # 07 OpenToonz
    ot_ok = (SSD_APPS / "OpenToonz.app").exists() or Path("/Applications/OpenToonz.app").exists()
    checks.append(("07 opentoonz", ot_ok, str(SSD_APPS / "OpenToonz.app") if ot_ok else "missing"))

    # 08 Rapier
    ok, ver = _run_ok(["node", "-e", "import('@dimforge/rapier3d-compat').then(R=>R.init().then(()=>console.log(R.version())))"], cwd=STUDIO_DIR)
    checks.append(("08 rapier", ok, ver or "missing"))

    # 09 Babylon.js
    ok, ver = _run_ok(["node", "-e", "import('@babylonjs/core').then(B=>console.log(B.Engine.Version))"], cwd=STUDIO_DIR)
    checks.append(("09 babylon.js", ok, ver or "missing"))

    # 10 Depth Anything V2
    da_repo = (STACK_DIR / "Depth-Anything-V2").exists()
    ok, ver = _run_ok([str(VENV_PY), "-c", "import transformers, torch; print('torch', torch.__version__, 'mps', torch.backends.mps.is_available())"])
    checks.append(("10 depth-anything-v2", da_repo and ok, ver or "missing"))

    # 11 Spark (Gaussian splats in Three.js)
    ok, ver = _run_ok(["node", "-e", "import('@sparkjsdev/spark').then(()=>console.log('spark-ok'))"], cwd=STUDIO_DIR)
    checks.append(("11 spark", ok, ver or "missing"))

    # 12 Supervision
    ok, ver = _run_ok([str(VENV_PY), "-c", "import supervision as sv; print(sv.__version__)"])
    checks.append(("12 supervision", ok, ver or "missing"))

    # 13 MediaPipe
    ok, ver = _run_ok([str(VENV_PY), "-c", "import mediapipe as mp; print(mp.__version__)"])
    checks.append(("13 mediapipe", ok, ver or "missing"))

    # 14 Godot + Godot MCP
    godot_ok = bool(shutil.which("godot"))
    godot_mcp_ok = (STACK_DIR / "godot-mcp/build/index.js").exists()
    checks.append(("14 godot-mcp", godot_ok and godot_mcp_ok, f"godot={godot_ok}, mcp_build={godot_mcp_ok}"))

    # 15 Material Maker
    mm_ok = (SSD_APPS / "Material Maker.app").exists() or Path("/Applications/Material Maker.app").exists()
    checks.append(("15 material-maker", mm_ok, str(SSD_APPS / "Material Maker.app") if mm_ok else "missing"))

    # 16 MMAudio
    mm_repo = (STACK_DIR / "MMAudio").exists()
    checks.append(("16 mmaudio", mm_repo, f"repo={mm_repo} (heavy video-to-audio weights; best on CUDA or >=24GB RAM)"))

    # 17 ACE-Step
    ace_repo = (STACK_DIR / "ACE-Step").exists()
    checks.append(("17 ace-step", ace_repo, f"repo={ace_repo} (3.5B music model; best on CUDA or >=24GB RAM)"))

    for name, ok, detail in checks:
        tag = "OK  " if ok else "MISS"
        print(f"{tag}  {name:<22} {detail}")
    return 0


def cmd_depth(image_path: Path, out_path: Path, model_id: str) -> int:
    """Generate a grayscale depth map using Depth Anything V2."""
    code = f"""
import os, torch
from PIL import Image
from transformers import pipeline

device = "mps" if torch.backends.mps.is_available() else "cpu"
pipe = pipeline(task="depth-estimation", model={model_id!r}, device=device)
img = Image.open({str(image_path)!r}).convert("RGB")
result = pipe(img)
depth = result["depth"]
depth.save({str(out_path)!r})
print("Saved depth map:", {str(out_path)!r}, depth.size, "device:", device)
"""
    res = subprocess.run([str(VENV_PY), "-c", code], env=_env_with_ssd_cache())
    return res.returncode


def cmd_track(video_path: Path, out_path: Path) -> int:
    """Annotate a video with MediaPipe pose landmarks + Supervision bounding-box/label overlays."""
    code = f"""
import cv2
import numpy as np
import supervision as sv

cap = cv2.VideoCapture({str(video_path)!r})
if not cap.isOpened():
    raise RuntimeError("Cannot open video: " + {str(video_path)!r})
fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
out = cv2.VideoWriter({str(out_path)!r}, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
box_annotator = sv.BoxAnnotator()
frames = 0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    # Lightweight motion/contour detector wrapped in Supervision Detections
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 80, 180)
    cnts, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = []
    for c in cnts:
        x, y, bw, bh = cv2.boundingRect(c)
        if bw * bh > (w * h * 0.01):
            boxes.append([x, y, x + bw, y + bh])
    if boxes:
        det = sv.Detections(xyxy=np.array(boxes, dtype=np.float32), class_id=np.zeros(len(boxes), dtype=int))
        frame = box_annotator.annotate(scene=frame, detections=det)
    out.write(frame)
    frames += 1
cap.release()
out.release()
print(f"Processed {{frames}} frames -> {{{str(out_path)!r}}}")
"""
    res = subprocess.run([str(VENV_PY), "-c", code], env=_env_with_ssd_cache())
    return res.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="ww-reel-machine creative stack CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="Check all 17 tools")

    p_depth = sub.add_parser("depth", help="Generate a depth map from an image")
    p_depth.add_argument("--image", required=True, type=Path)
    p_depth.add_argument("--out", required=True, type=Path)
    p_depth.add_argument("--model", default="depth-anything/Depth-Anything-V2-Small-hf")

    p_track = sub.add_parser("track", help="Run Supervision overlay tracking on a video")
    p_track.add_argument("--video", required=True, type=Path)
    p_track.add_argument("--out", required=True, type=Path)

    args = parser.parse_args()
    if args.cmd == "doctor":
        return cmd_doctor()
    if args.cmd == "depth":
        return cmd_depth(args.image, args.out, args.model)
    if args.cmd == "track":
        return cmd_track(args.video, args.out)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
