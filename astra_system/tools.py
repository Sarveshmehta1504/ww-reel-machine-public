"""Environment, ffprobe, contact-sheet, and logo utilities for astra_system."""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT_DIR = ROOT / "astra-edits"
RUNS_DIR = ROOT / "runs" / "astra"
DEFAULT_LOGO = ROOT / "assets" / "tm_logo_white.jpg"


def load_dotenv(path: pathlib.Path | None = None) -> None:
    env_path = path or (ROOT / ".env")
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


def _cmd_version(cmd: list[str]) -> str | None:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        if res.returncode == 0:
            out = (res.stdout or res.stderr).strip().splitlines()
            return out[0] if out else "ok"
    except Exception:
        pass
    return None


def find_chrome() -> str | None:
    env_chrome = os.environ.get("CHROME_PATH")
    if env_chrome and os.path.exists(env_chrome):
        return env_chrome
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return None


def doctor() -> dict[str, Any]:
    load_dotenv()
    node_ver = _cmd_version(["node", "-v"])
    node_major = 0
    if node_ver and node_ver.startswith("v"):
        try:
            node_major = int(node_ver[1:].split(".")[0])
        except ValueError:
            node_major = 0

    ffmpeg_ver = _cmd_version(["ffmpeg", "-version"])
    ffprobe_ver = _cmd_version(["ffprobe", "-version"])
    chrome_path = find_chrome()
    node_modules_ok = (KIT_DIR / "node_modules" / "playwright-core").exists()

    return {
        "kit_dir": str(KIT_DIR),
        "kit_present": (KIT_DIR / "render.mjs").exists() and (KIT_DIR / "SKILL.md").exists(),
        "node_version": node_ver,
        "node_ok": node_major >= 20,
        "node_modules_installed": node_modules_ok,
        "chrome_path": chrome_path,
        "chrome_ok": bool(chrome_path),
        "ffmpeg": bool(ffmpeg_ver),
        "ffmpeg_version": ffmpeg_ver,
        "ffprobe": bool(ffprobe_ver),
        "api_key_required_for_astra": False,
        "env_file_present": (ROOT / ".env").exists(),
    }


def probe_video(mp4_path: str | pathlib.Path) -> dict[str, Any]:
    p = pathlib.Path(mp4_path)
    if not p.exists():
        return {"exists": False, "path": str(p)}
    res = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
            "-of", "json",
            str(p),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if res.returncode != 0:
        return {"exists": True, "path": str(p), "error": res.stderr.strip()}
    data = json.loads(res.stdout)
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    return {
        "exists": True,
        "path": str(p),
        "duration_sec": round(float(fmt.get("duration", 0)), 3),
        "size_mb": round(int(fmt.get("size", 0)) / (1024 * 1024), 2),
        "video": {
            "codec": v.get("codec_name"),
            "width": v.get("width"),
            "height": v.get("height"),
            "fps": v.get("r_frame_rate"),
        } if v else None,
        "audio": {
            "codec": a.get("codec_name"),
            "sample_rate": a.get("sample_rate"),
            "channels": a.get("channels"),
        } if a else None,
    }


def make_contact_sheet(mp4_path: str | pathlib.Path, out_jpg: str | pathlib.Path, fps: float = 0.5, cols: int = 5) -> pathlib.Path | None:
    p = pathlib.Path(mp4_path)
    out = pathlib.Path(out_jpg)
    if not p.exists():
        return None
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(p),
        "-vf", f"fps={fps},scale=270:480,tile={cols}x2",
        "-frames:v", "1",
        str(out),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return out if res.returncode == 0 and out.exists() else None


def prepare_transparent_logo(src_logo: str | pathlib.Path, out_png: str | pathlib.Path) -> pathlib.Path:
    """Convert dark-background Web Wizard JPG logo into a crisp transparent white PNG."""
    from PIL import Image
    import numpy as np

    src = pathlib.Path(src_logo)
    out = pathlib.Path(out_png)
    out.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(src).convert("RGBA")
    arr = np.array(img, dtype=np.float32)
    # Luminance of RGB
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    # Background is ~15-25 luminance, logo is bright white (~230-255)
    alpha = np.clip((lum - 45.0) / 140.0, 0.0, 1.0) * 255.0
    # Make foreground pure crisp white
    rgba = np.zeros_like(arr, dtype=np.uint8)
    rgba[:, :, 0] = 255
    rgba[:, :, 1] = 250
    rgba[:, :, 2] = 240
    rgba[:, :, 3] = alpha.astype(np.uint8)

    res_img = Image.fromarray(rgba, mode="RGBA")
    bbox = res_img.getbbox()
    if bbox:
        res_img = res_img.crop(bbox)
    res_img.save(out, format="PNG")
    return out
