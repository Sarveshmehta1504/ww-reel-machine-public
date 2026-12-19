"""Google Flow Agent Mode renderer + watermark-removal + final encode pipeline.

Enforces exact Flow Agent Mode settings before every generation:
  - aspect_ratio: 9:16
  - model: omni1.2 flash
  - with_audio: True (With Audio ON)
  - resolution: 720p
  - duration: <= 15s (max 15s)
  - variations: 1 (always 1x clip only; never 2x)

Pipeline order:
  script -> Flow Character Asset -> Flow Agent Mode (1x) -> image watermark removal
  -> edit/motion/UI cards/captions/music/brand -> video watermark removal (second-to-last)
  -> final render (1080x1920, 30fps, -14 LUFS) & QC.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
from pathlib import Path
from typing import Any

from . import flow_character, flow_pool, quality, watermark
from .util import ROOT, probe, read_json, sh, write_json

CACHE_FLOW_CLEAN = ROOT / "cache" / "flow_clean"

REQUIRED_AGENT_SETTINGS = {
    "aspect_ratio": "9:16",
    "model": "omni1.2 flash",
    "with_audio": True,
    "resolution": "720p",
    "max_duration_sec": 15,
    "variations": 1,
}


def preflight_agent_settings(settings: dict[str, Any] | None = None) -> dict[str, Any]:
    """Validate and normalize Flow Agent Mode settings; reject 2x or invalid settings."""
    cfg = dict(REQUIRED_AGENT_SETTINGS)
    if settings:
        cfg.update(settings)

    if cfg.get("aspect_ratio") != "9:16":
        raise ValueError(f"Flow Agent Mode requires aspect_ratio='9:16', got {cfg.get('aspect_ratio')!r}")
    model_norm = str(cfg.get("model", "")).strip().lower()
    if "omni" not in model_norm or "1.2" not in model_norm:
        raise ValueError(f"Flow Agent Mode requires model='omni1.2 flash', got {cfg.get('model')!r}")
    if cfg.get("with_audio") is not True:
        raise ValueError("Flow Agent Mode requires with_audio=True (With Audio ON)")
    if cfg.get("resolution") != "720p":
        raise ValueError(f"Flow Agent Mode requires resolution='720p', got {cfg.get('resolution')!r}")
    dur = int(cfg.get("duration_sec", cfg.get("max_duration_sec", 15)))
    if dur < 3 or dur > 15:
        raise ValueError(f"Flow Agent Mode duration must be 3..15s, got {dur}s")
    if int(cfg.get("variations", 1)) != 1:
        raise ValueError(f"Flow Agent Mode must always use 1x clip only (got {cfg.get('variations')}x)")

    cfg["duration_sec"] = dur
    cfg["variations"] = 1
    return cfg


def build_flow_prompt(
    beat: dict[str, Any],
    *,
    character_bible: dict[str, Any] | None = None,
    attached_assets: list[str] | None = None,
) -> str:
    """Build a self-contained 9:16 Flow Agent Mode prompt with @Handle + asset references."""
    parts = ["NO TEXT IN THE IMAGE: do not render words, labels, captions, or watermarks."]
    if character_bible:
        handle = character_bible.get("handle") or f"@{character_bible.get('name', 'Character')}"
        anchor = character_bible.get("prompt_anchor") or character_bible.get("portrait_prompt") or ""
        parts.append(f"CHARACTER {handle}: {anchor}".strip())
    if attached_assets:
        names = ", ".join(Path(a).stem for a in attached_assets)
        parts.append(f"ATTACHED ASSETS: {names} (keep exact brand/prop appearance).")
    visual = (beat.get("flow_prompt") or beat.get("visual") or beat.get("cap") or "").strip()
    if visual:
        parts.append(visual)
    vo = (beat.get("vo") or "").strip()
    if vo:
        parts.append(f"AUDIO: Spoken dialogue: \"{vo}\" with natural room ambience.")
    return " ".join(parts).strip()


def read_flow_credits_cdp(page) -> int | None:
    """Read available credit balance from Flow Account details panel."""
    try:
        acct = page.get_by_role("button", name="Account details").first
        if acct.is_visible():
            acct.click(timeout=5000)
            link = page.get_by_role("link", name=re.compile(r"Google Flow credits", re.I)).first
            link.wait_for(state="visible", timeout=5000)
            digits = re.sub(r"[^\d]", "", link.inner_text())
            flow_character._dismiss_overlays(page)
            return int(digits) if digits else None
    except Exception:
        flow_character._dismiss_overlays(page)
    return None


def apply_flow_agent_settings_cdp(page, settings: dict[str, Any]) -> dict[str, Any]:
    """Enforce 9:16, omni1.2 flash, Audio ON, 720p, <=15s Length slider, 1x in Flow UI."""
    cfg = preflight_agent_settings(settings)
    flow_character._check_flow_gate(page)
    credits = read_flow_credits_cdp(page)
    flow_character._dismiss_overlays(page)
    if credits is not None and credits <= 0:
        raise flow_pool.FlowFallbackRequired("Google Flow account has 0 credits remaining.")

    # Open composer settings popover (scoped to prompt box or Settings trigger)
    trigger = page.get_by_role("button", name="Settings trigger").or_(
        page.locator("flow-base-prompt-box button:has-text('Video'), flow-base-prompt-box button:has-text('Image')")
    ).first
    trigger.click()
    page.wait_for_timeout(500)

    for label in ("Video", "Ingredients", cfg["aspect_ratio"], cfg["resolution"], "x1"):
        btn = page.get_by_role("radio", name=re.compile(rf"^{re.escape(label)}", re.I)).first
        if btn.is_visible():
            btn.click()
            page.wait_for_timeout(200)

    # Set Length slider (3..15s)
    slider = page.get_by_role("slider", name="Length").first
    if slider.is_visible():
        slider.focus()
        page.keyboard.press("Home")
        page.wait_for_timeout(200)
        for _ in range(max(0, cfg["duration_sec"] - 3)):
            page.keyboard.press("ArrowRight")
            page.wait_for_timeout(60)

    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    return {**cfg, "credits_before": credits}


def generate_clip_via_studio(
    project: str,
    prompt: str,
    *,
    account_id: str = "acc2",
    studio_url: str = "http://127.0.0.1:8788",
    reference_images: list[str] | None = None,
    first_frame: str | None = None,
    duration_sec: int = 15,
    max_credits: int = 100,
    timeout_sec: int = 300,
) -> list[str]:
    """Generate a single 1x 9:16 720p Omni 1.2 Flash clip via flow-mcp Studio HTTP API."""
    import json, time, urllib.request
    cfg = preflight_agent_settings({"duration_sec": duration_sec, "variations": 1})
    tok_path = Path.home() / ".flow-mcp" / "accounts" / account_id / "token"
    if not tok_path.exists():
        raise flow_pool.FlowFallbackRequired(f"Missing flow-mcp token for {account_id}")
    token = tok_path.read_text(encoding="utf-8").strip()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _post(ep: str, body: dict) -> dict:
        req = urllib.request.Request(
            f"{studio_url.rstrip('/')}/api/{ep}",
            data=json.dumps(body).encode("utf-8"),
            headers={"content-type": "application/json", "x-flow-token": token},
            method="POST",
        )
        with opener.open(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))

    scene: dict[str, Any] = {
        "prompt": prompt,
        "type": "video",
        "model": "Omni 1.2 Flash",
        "aspect_ratio": cfg["aspect_ratio"],
        "resolution": cfg["resolution"],
        "duration": cfg["duration_sec"],
        "variants": 1,
        "max_credits": max_credits,
    }
    if first_frame:
        scene["first_frame"] = str(first_frame)
    elif reference_images:
        scene["reference_images"] = reference_images[:3]

    gen = _post("generate", {"project": project, "scenes": [scene]})
    job_ids = set(gen.get("job_ids") or ([gen["job_id"]] if gen.get("job_id") else []))
    if not job_ids and isinstance(gen.get("jobs"), list):
        job_ids = {j["id"] for j in gen["jobs"] if j.get("id")}
    deadline = time.monotonic() + timeout_sec
    while time.monotonic() < deadline:
        res = _post("wait", {"job_ids": list(job_ids), "timeout_seconds": 35} if job_ids else {"timeout_seconds": 35})
        matched = [j for j in res.get("jobs", []) if not job_ids or j.get("id") in job_ids]
        failed = [j for j in matched if j.get("status") == "failed"]
        if failed:
            raise RuntimeError(f"flow-mcp job failed: {failed[0].get('error')}")
        if matched and all(j.get("status") == "done" for j in matched):
            files = []
            for j in matched:
                files.extend(j.get("files") or [])
            if not files:
                raise RuntimeError(f"flow-mcp finished with no files: {matched}")
            return files
        if res.get("finished") and not job_ids:
            break
        time.sleep(2)
    raise RuntimeError(f"Timed out waiting for flow-mcp generation after {timeout_sec}s")


def chain_watermark_clean(
    raw_path: str | Path,
    *,
    mode: str = "auto",
    dest_dir: Path | None = None,
) -> dict[str, Any]:
    """Clean a Flow-generated video or image and store in `cache/flow_clean/`."""
    src = Path(raw_path).resolve()
    CACHE_FLOW_CLEAN.mkdir(parents=True, exist_ok=True)
    target_dir = dest_dir or CACHE_FLOW_CLEAN
    target_dir.mkdir(parents=True, exist_ok=True)
    out = target_dir / f"{src.stem}_clean{src.suffix.lower()}"
    return watermark.clean_media(src, out, mode=mode)


def conform_final_reel(
    cleaned_clip: str | Path,
    output_mp4: str | Path,
    *,
    dub_audio: str | Path | None = None,
    duck_flow_audio: float = 0.18,
) -> dict[str, Any]:
    """Final encode step (1080x1920, 30fps, -14 LUFS) AFTER video watermark removal."""
    src = Path(cleaned_clip).resolve()
    dst = Path(output_mp4).resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)

    pre = probe(src)
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p"

    if dub_audio and Path(dub_audio).exists():
        if pre["has_audio"]:
            af = (
                f"[0:a]volume={duck_flow_audio}[bg];"
                f"[1:a]aresample=48000[fg];"
                f"[bg][fg]amix=inputs=2:duration=longest:dropout_transition=2,"
                f"loudnorm=I=-14:TP=-1.0:LRA=9[aout]"
            )
            sh(
                "ffmpeg", "-y", "-v", "error",
                "-i", str(src), "-i", str(dub_audio),
                "-vf", vf, "-filter_complex", af,
                "-map", "0:v:0", "-map", "[aout]",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                "-c:a", "aac", "-b:a", "192k", "-shortest", str(dst),
            )
        else:
            sh(
                "ffmpeg", "-y", "-v", "error",
                "-i", str(src), "-i", str(dub_audio),
                "-vf", vf, "-af", "loudnorm=I=-14:TP=-1.0:LRA=9",
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                "-c:a", "aac", "-b:a", "192k", "-shortest", str(dst),
            )
    else:
        af_args = ["-af", "loudnorm=I=-14:TP=-1.0:LRA=9"] if pre["has_audio"] else []
        sh(
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src), "-vf", vf, *af_args,
            "-c:v", "libx264", "-crf", "18", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", str(dst),
        )

    post = probe(dst)
    return {"ok": True, "output": str(dst), "probe": post}


def render_flow_reel(
    client_slug: str,
    script: dict[str, Any],
    out_dir: str | Path,
    *,
    raw_clips: list[str | Path] | None = None,
    dub_audio: str | Path | None = None,
    character_name: str | None = None,
    settings: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute Flow reel pipeline with watermark removal as the second-to-last step.

    If Flow is unavailable/cooldown/out-of-credits and no `raw_clips` are supplied,
    returns a structured fallback directive (`fallback_route`: R2/R4/R3).
    """
    cfg = preflight_agent_settings(settings)
    work = Path(out_dir).resolve()
    work.mkdir(parents=True, exist_ok=True)

    bible = flow_character.load_bible(client_slug, character_name) if character_name else {}
    beats = script.get("beats") or []
    if len(beats) > flow_pool.MAX_FLOW_CLIPS_PER_REEL and not raw_clips:
        beats = beats[: flow_pool.MAX_FLOW_CLIPS_PER_REEL]

    prompts = [build_flow_prompt(b, character_bible=bible) for b in beats]

    clips = [Path(c) for c in (raw_clips or []) if Path(c).exists()]
    if not clips:
        try:
            acc = flow_pool.pick_available_account()
        except flow_pool.FlowFallbackRequired as exc:
            return {
                "ok": False,
                "fallback_required": True,
                "reason": exc.reason,
                "fallback_routes": list(exc.fallback_routes),
                "prompts": prompts,
                "settings": cfg,
            }
        # Account is reachable; live generation requires explicit clip list or CDP session
        return {
            "ok": False,
            "fallback_required": False,
            "account": acc["id"],
            "prompts": prompts,
            "settings": cfg,
            "note": "Preflight passed; supply generated clips or invoke live CDP runner.",
        }

    # Concat raw clips if multiple, then run video watermark removal as second-to-last step
    merged_raw = work / "merged_raw.mp4"
    if len(clips) == 1:
        shutil.copy2(clips[0], merged_raw)
    else:
        concat_txt = work / "concat.txt"
        concat_txt.write_text("".join(f"file '{c.resolve()}'\n" for c in clips), encoding="utf-8")
        sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(merged_raw))

    # Second-to-last step: Video watermark removal
    cleaned = chain_watermark_clean(merged_raw, mode="video", dest_dir=work)

    # Final step: Encode 1080x1920 @ 30fps, -14 LUFS
    final_mp4 = work / "final.mp4"
    conformed = conform_final_reel(cleaned["output"], final_mp4, dub_audio=dub_audio)

    manifest = {
        "route_id": "R7",
        "route_name": "flow_agent",
        "renderer": "flow",
        "settings": cfg,
        "watermark_cleaned": True,
        "watermark_backend": cleaned.get("backend"),
        "final_mp4": str(final_mp4),
    }
    write_json(work / "manifest.json", manifest)
    return {
        "ok": True,
        "video": str(final_mp4),
        "manifest": manifest,
        "probe": conformed["probe"],
    }
