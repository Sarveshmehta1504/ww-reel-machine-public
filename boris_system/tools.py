"""Core environment, Sculta, TTS, and Boris 3D tool wrappers."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BORIS_DIR = ROOT / "boris-3d"
TOOLS_DIR = BORIS_DIR / "skills" / "boris-3d" / "tools"
SCULTA_DIR = ROOT / "sculta"
BORIS_HOME = Path(os.environ.get("BORIS_HOME", Path.home() / ".boris-3d"))


def _run(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    chrome_app = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    if "BORIS_CHROME" not in env and chrome_app.exists():
        env["BORIS_CHROME"] = str(chrome_app)
    proc = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        text=True,
        capture_output=True,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd)}\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc


def doctor() -> dict[str, object]:
    node_bin = shutil.which("node")
    npm_bin = shutil.which("npm")
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")

    node_ver = _run([node_bin, "--version"], check=False).stdout.strip() if node_bin else None
    sculta_ver = None
    if node_bin and SCULTA_DIR.exists():
        r = _run(["npx", "--no-install", "sculta-3d", "--version"], cwd=SCULTA_DIR, check=False)
        if r.returncode == 0:
            sculta_ver = r.stdout.strip()

    edge_tts_ok = _run([sys.executable, "-m", "edge_tts", "--help"], check=False).returncode == 0
    say_ok = shutil.which("say") is not None

    three_ok = (BORIS_HOME / "node_modules" / "three").exists()
    puppeteer_ok = (BORIS_HOME / "node_modules" / "puppeteer").exists()
    sculta_shared_ok = (BORIS_HOME / "node_modules" / "sculta-3d").exists()

    engines_where = None
    if node_bin and (TOOLS_DIR / "engine.mjs").exists():
        r = _run([node_bin, str(TOOLS_DIR / "engine.mjs"), "where"], check=False)
        if r.returncode == 0:
            engines_where = r.stdout.strip()

    return {
        "boris_dir_present": BORIS_DIR.exists(),
        "tools_dir_present": TOOLS_DIR.exists(),
        "sculta_dir_present": SCULTA_DIR.exists(),
        "sculta_version": sculta_ver,
        "node_ok": bool(node_bin),
        "node_version": node_ver,
        "npm_ok": bool(npm_bin),
        "ffmpeg": bool(ffmpeg_bin),
        "ffprobe": bool(ffprobe_bin),
        "boris_home": str(BORIS_HOME),
        "three_installed": three_ok,
        "puppeteer_installed": puppeteer_ok,
        "sculta_shared_installed": sculta_shared_ok,
        "engines_pack": engines_where,
        "edge_tts_ok": edge_tts_ok,
        "macos_say_ok": say_ok,
        "blender_replaced_by": "sculta",
    }


def list_engines() -> str:
    r = _run(["node", str(TOOLS_DIR / "engine.mjs"), "list"])
    return r.stdout


def sculta_eval(
    script_path: Path,
    out_glb: Path | None = None,
    render_png: Path | None = None,
    draw_svg: Path | None = None,
    scene: bool = True,
    strict: bool = True,
) -> str:
    cmd = ["node", str(TOOLS_DIR / "sculta-engine.mjs"), "eval", str(script_path)]
    if out_glb:
        cmd.extend(["--out", str(out_glb)])
    if render_png:
        cmd.extend(["--render", str(render_png)])
    if draw_svg:
        cmd.extend(["--draw", str(draw_svg)])
    if not scene:
        cmd.append("--no-scene")
    if not strict:
        cmd.append("--no-strict")
    return _run(cmd, cwd=ROOT).stdout


def generate_voiceover(text: str, out_wav: Path, voice: str = "en-US-AndrewNeural", provider: str = "edge", web_voice: str = "Vikram") -> Path:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    mp3_tmp = out_wav.with_suffix(".mp3")
    if provider in ("elevenlabs", "elevenlabs_web", "auto"):
        sys.path.insert(0, str(ROOT))
        import voices
        voices.tts(text, mp3_tmp, lang="en", backend=provider, web_voice=web_voice, edge_voice=voice)
        if mp3_tmp.exists() and mp3_tmp.stat().st_size > 1000:
            _run(["ffmpeg", "-hide_banner", "-y", "-i", str(mp3_tmp), "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(out_wav)])
            mp3_tmp.unlink(missing_ok=True)
            return out_wav
    r = _run(
        [sys.executable, "-m", "edge_tts", "--voice", voice, "--rate=+6%", "--text", text, "--write-media", str(mp3_tmp)],
        check=False,
    )
    if r.returncode == 0 and mp3_tmp.exists() and mp3_tmp.stat().st_size > 1000:
        _run(["ffmpeg", "-hide_banner", "-y", "-i", str(mp3_tmp), "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(out_wav)])
        mp3_tmp.unlink(missing_ok=True)
        return out_wav

    # Fallback to macOS `say` if offline
    aiff_tmp = out_wav.with_suffix(".aiff")
    _run(["say", "-v", "Daniel", "-o", str(aiff_tmp), text])
    _run(["ffmpeg", "-hide_banner", "-y", "-i", str(aiff_tmp), "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(out_wav)])
    aiff_tmp.unlink(missing_ok=True)
    return out_wav


def ffprobe_summary(video_path: Path) -> dict[str, object]:
    r = _run([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(video_path),
    ])
    data = json.loads(r.stdout)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    return {
        "file": str(video_path),
        "size_mb": round(int(fmt.get("size", 0)) / (1024 * 1024), 2),
        "duration_sec": round(float(fmt.get("duration", 0)), 2),
        "width": v_stream.get("width"),
        "height": v_stream.get("height"),
        "fps": v_stream.get("r_frame_rate"),
        "video_codec": v_stream.get("codec_name"),
        "has_audio": a_stream is not None,
        "audio_codec": a_stream.get("codec_name") if a_stream else None,
        "audio_sample_rate": a_stream.get("sample_rate") if a_stream else None,
    }
