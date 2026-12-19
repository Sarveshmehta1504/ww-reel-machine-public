"""Watermark removal wrapper for Google Flow videos and images.

Wraps `/path/to/external-ssd/code/veo-watermark-remover/` tools (`wmr-macos-arm64/wmr`
and `GeminiWatermarkTool-Video`) with SHA-256 content-hash caching in `cache/clean_flow/`,
`ffprobe` pre/post stream verification, and clean timeout/error reporting.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from .util import ROOT, probe

WMR_ROOT = Path(os.environ.get("VEO_WMR_DIR", "/path/to/external-ssd/code/veo-watermark-remover"))
WMR_BIN = WMR_ROOT / "wmr-macos-arm64" / "wmr"
GWT_BIN = WMR_ROOT / "GeminiWatermarkTool-Video"
VENV_PY = WMR_ROOT / "venv_cv" / "bin" / "python"
VWR_SCRIPT = WMR_ROOT / "video_watermark_remover.py"
CACHE_DIR = ROOT / "cache" / "clean_flow"

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def health_check() -> dict:
    """Return availability status of watermark-remover binaries and ffprobe."""
    ffprobe_ok = shutil.which("ffprobe") is not None
    wmr_ok = WMR_BIN.exists() and os.access(WMR_BIN, os.X_OK)
    gwt_ok = GWT_BIN.exists() and os.access(GWT_BIN, os.X_OK)
    venv_ok = VENV_PY.exists() and VWR_SCRIPT.exists()
    return {
        "ok": bool(ffprobe_ok and (wmr_ok or gwt_ok)),
        "wmr_root": str(WMR_ROOT),
        "wmr_bin": wmr_ok,
        "gwt_bin": gwt_ok,
        "venv_cv": venv_ok,
        "ffprobe": ffprobe_ok,
        "cache_dir": str(CACHE_DIR),
    }


def content_hash(path: Path, mode: str, backend: str) -> str:
    """Compute SHA-256 content hash of file bytes + mode/backend tag."""
    h = hashlib.sha256()
    h.update(f"{mode}:{backend}:".encode("utf-8"))
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()[:24]


def verify_video_streams(
    pre: dict,
    post: dict,
    *,
    duration_tol: float = 0.2,
    fps_tol: float = 0.5,
) -> None:
    """Validate that cleaned video preserves resolution, fps, audio, and duration."""
    if post.get("width", 0) <= 0 or post.get("height", 0) <= 0:
        raise RuntimeError(f"Output video has invalid dimensions: {post}")
    if post["width"] != pre["width"] or post["height"] != pre["height"]:
        raise RuntimeError(
            f"Resolution mismatch: input {pre['width']}x{pre['height']} != output {post['width']}x{post['height']}"
        )
    if pre.get("fps", 0) > 0 and abs(post.get("fps", 0) - pre["fps"]) > fps_tol:
        raise RuntimeError(f"FPS mismatch: input {pre['fps']} != output {post.get('fps')}")
    if abs(post.get("duration", 0.0) - pre.get("duration", 0.0)) > duration_tol:
        raise RuntimeError(
            f"Duration mismatch (tol +/-{duration_tol}s): input {pre.get('duration')}s != output {post.get('duration')}s"
        )
    if pre.get("has_audio") and not post.get("has_audio"):
        raise RuntimeError("Audio stream was lost during watermark removal")


def _run_tool(cmd: list[str], timeout: int) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"Watermark remover timed out after {timeout}s: {' '.join(cmd[:3])}") from exc
    except OSError as exc:
        raise RuntimeError(f"Failed to launch watermark remover ({cmd[0]}): {exc}") from exc


def clean_video(
    input_path,
    output_path=None,
    *,
    backend: str = "vwr",
    variant: str | None = None,
    force: bool = False,
    use_cache: bool = True,
    timeout: int = 300,
) -> dict:
    """Remove watermark from a video clip with caching and ffprobe pre/post verification."""
    src = Path(input_path).resolve()
    if not src.exists():
        raise FileNotFoundError(f"Input video not found: {src}")

    pre = probe(src)
    if pre["width"] <= 0 or pre["height"] <= 0 or pre["duration"] <= 0:
        raise RuntimeError(f"Invalid input video stream: {pre}")

    if backend == "auto":
        backend = "vwr" if (VENV_PY.exists() and VWR_SCRIPT.exists()) else ("wmr" if WMR_BIN.exists() else "gwt")
    if backend == "vwr" and not (VENV_PY.exists() and VWR_SCRIPT.exists()):
        raise RuntimeError(f"venv_cv/video_watermark_remover.py not found under {WMR_ROOT}")
    if backend == "wmr" and not WMR_BIN.exists():
        raise RuntimeError(f"wmr binary not found at {WMR_BIN}")
    if backend == "gwt" and not GWT_BIN.exists():
        raise RuntimeError(f"GeminiWatermarkTool-Video not found at {GWT_BIN}")

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = content_hash(src, "video", f"{backend}:{variant or 'auto'}:{int(force)}")
    cache_path = CACHE_DIR / f"{key}.mp4"
    dst = Path(output_path).resolve() if output_path else cache_path

    if use_cache and cache_path.exists() and cache_path.stat().st_size > 0:
        try:
            post = probe(cache_path)
            verify_video_streams(pre, post)
            if dst != cache_path:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cache_path, dst)
            return {
                "ok": True,
                "cached": True,
                "mode": "video",
                "backend": backend,
                "input": str(src),
                "output": str(dst),
                "cache_path": str(cache_path),
                "pre_probe": pre,
                "post_probe": post,
                "elapsed_sec": 0.0,
            }
        except Exception:
            cache_path.unlink(missing_ok=True)

    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="wmr_vid_") as tmpdir:
        tmp_out = Path(tmpdir) / f"{src.stem}_clean.mp4"
        if backend == "vwr":
            py_code = (
                "import sys; sys.path.insert(0, sys.argv[1]); "
                "import video_watermark_remover as vwr; "
                "sys.exit(0 if vwr.process_video(sys.argv[2], sys.argv[3]) else 1)"
            )
            cmd = [str(VENV_PY), "-c", py_code, str(WMR_ROOT), str(src), str(tmp_out)]
        elif backend == "wmr":
            cmd = [str(WMR_BIN), "video", str(src), "-o", str(tmp_out)]
            if variant:
                cmd.extend(["--variant", variant])
            if force:
                cmd.append("-f")
        else:
            cmd = [str(GWT_BIN), "--no-banner", "--veo", "-i", str(src), "-o", str(tmp_out)]
            if variant:
                cmd.extend(["--variant", variant])
            if force:
                cmd.append("-f")

        res = _run_tool(cmd, timeout=timeout)
        if res.returncode != 0 or not tmp_out.exists() or tmp_out.stat().st_size == 0:
            tail = (res.stderr or res.stdout or "").strip()[-400:]
            raise RuntimeError(f"Video watermark removal failed (rc={res.returncode}): {tail}")

        post = probe(tmp_out)
        verify_video_streams(pre, post)

        shutil.copy2(tmp_out, cache_path)
        if dst != cache_path:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(cache_path, dst)

    return {
        "ok": True,
        "cached": False,
        "mode": "video",
        "backend": backend,
        "input": str(src),
        "output": str(dst),
        "cache_path": str(cache_path),
        "pre_probe": pre,
        "post_probe": post,
        "elapsed_sec": round(time.monotonic() - t0, 2),
    }


def clean_image(
    input_path,
    output_path=None,
    *,
    backend: str = "gwt",
    force: bool = False,
    use_cache: bool = True,
    timeout: int = 60,
) -> dict:
    """Remove watermark from a Flow-generated image with caching and ffprobe verification."""
    src = Path(input_path).resolve()
    if not src.exists():
        raise FileNotFoundError(f"Input image not found: {src}")

    pre = probe(src)
    if pre["width"] <= 0 or pre["height"] <= 0:
        raise RuntimeError(f"Invalid input image: {pre}")

    if backend == "auto":
        backend = "gwt" if GWT_BIN.exists() else "wmr"
    if backend == "gwt" and not GWT_BIN.exists():
        raise RuntimeError(f"GeminiWatermarkTool-Video not found at {GWT_BIN}")
    if backend == "wmr" and not WMR_BIN.exists():
        raise RuntimeError(f"wmr binary not found at {WMR_BIN}")

    ext = src.suffix.lower() or ".png"
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = content_hash(src, "image", f"{backend}:{int(force)}")
    cache_path = CACHE_DIR / f"{key}{ext}"
    dst = Path(output_path).resolve() if output_path else cache_path

    if use_cache and cache_path.exists() and cache_path.stat().st_size > 0:
        try:
            post = probe(cache_path)
            if post["width"] == pre["width"] and post["height"] == pre["height"]:
                if dst != cache_path:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(cache_path, dst)
                return {
                    "ok": True,
                    "cached": True,
                    "skipped_no_watermark": False,
                    "mode": "image",
                    "backend": backend,
                    "input": str(src),
                    "output": str(dst),
                    "cache_path": str(cache_path),
                    "pre_probe": pre,
                    "post_probe": post,
                    "elapsed_sec": 0.0,
                }
        except Exception:
            cache_path.unlink(missing_ok=True)

    t0 = time.monotonic()
    skipped_no_watermark = False
    with tempfile.TemporaryDirectory(prefix="wmr_img_") as tmpdir:
        tmp_out = Path(tmpdir) / f"{src.stem}_clean{ext}"
        if backend == "gwt":
            cmd = [str(GWT_BIN), "--no-banner", "-i", str(src), "-o", str(tmp_out)]
            if force:
                cmd.append("-f")
        else:
            cmd = [str(WMR_BIN), "remove", str(src), "-o", str(tmp_out)]
            if force:
                cmd.append("-f")

        res = _run_tool(cmd, timeout=timeout)
        combined = f"{res.stdout}\n{res.stderr}"
        if res.returncode != 0 and ("No watermark detected" in combined or "[SKIP]" in combined):
            shutil.copy2(src, tmp_out)
            skipped_no_watermark = True
        elif res.returncode != 0 or not tmp_out.exists() or tmp_out.stat().st_size == 0:
            raise RuntimeError(f"Image watermark removal failed (rc={res.returncode}): {combined.strip()[-400:]}")

        post = probe(tmp_out)
        if post["width"] != pre["width"] or post["height"] != pre["height"]:
            raise RuntimeError(
                f"Image dimension mismatch: input {pre['width']}x{pre['height']} != output {post['width']}x{post['height']}"
            )

        shutil.copy2(tmp_out, cache_path)
        if dst != cache_path:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(cache_path, dst)

    return {
        "ok": True,
        "cached": False,
        "skipped_no_watermark": skipped_no_watermark,
        "mode": "image",
        "backend": backend,
        "input": str(src),
        "output": str(dst),
        "cache_path": str(cache_path),
        "pre_probe": pre,
        "post_probe": post,
        "elapsed_sec": round(time.monotonic() - t0, 2),
    }


def clean_media(input_path, output_path=None, mode: str = "auto", **kwargs) -> dict:
    """Auto-dispatch video or image watermark removal."""
    ext = Path(input_path).suffix.lower()
    if mode == "auto":
        if ext in VIDEO_EXTS:
            mode = "video"
        elif ext in IMAGE_EXTS:
            mode = "image"
        else:
            raise ValueError(f"Cannot infer media mode for extension '{ext}'; pass --mode video|image")
    if mode == "video":
        return clean_video(input_path, output_path, **kwargs)
    if mode == "image":
        return clean_image(input_path, output_path, **kwargs)
    raise ValueError(f"Unknown mode: {mode}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Remove Veo/Gemini watermarks from videos and images.")
    ap.add_argument("--input", "-i", help="Input video or image path")
    ap.add_argument("--output", "-o", help="Output path (optional; defaults to cache/clean_flow/)")
    ap.add_argument("--mode", default="auto", choices=["auto", "video", "image"])
    ap.add_argument("--backend", default="auto", choices=["auto", "vwr", "wmr", "gwt"])
    ap.add_argument("--variant", default=None, help="Video geometry override (e.g. 720p-1, 720p-2)")
    ap.add_argument("--force", action="store_true", help="Force removal even if detection confidence is low")
    ap.add_argument("--no-cache", action="store_true", help="Bypass cache/clean_flow lookup")
    ap.add_argument("--health", action="store_true", help="Print watermark-remover health check JSON")
    args = ap.parse_args(argv)

    if args.health:
        info = health_check()
        print(json.dumps(info, indent=2))
        return 0 if info["ok"] else 1

    if not args.input:
        ap.error("--input is required unless --health is passed")

    kwargs = {"backend": args.backend, "force": args.force, "use_cache": not args.no_cache}
    if args.variant:
        kwargs["variant"] = args.variant
    res = clean_media(args.input, args.output, mode=args.mode, **kwargs)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
