"""Dedicated YouTube Shorts System: create new 9:16 Shorts and clip long-form videos into Shorts."""
import datetime
import json
import pathlib
import re
import shutil
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from . import ROOT, planner, tools
from reelmachine import approve, generate, quality, renderers, timing, tts
from reelmachine.config import load_client, load_settings
from reelmachine.scriptcheck import validate_script
from reelmachine.util import log, probe, read_json, sh, today, write_json


SHORTS_MAX_SEC = 59.5


def _parse_srt_time(ts: str) -> float:
    h, m, rest = ts.strip().replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(rest)


def parse_srt(srt_path: str) -> List[Dict[str, Any]]:
    """Parse an .srt file into [{index, start, end, text}]."""
    raw = pathlib.Path(srt_path).read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        return []
    blocks = re.split(r"\r?\n\r?\n+", raw)
    cues: List[Dict[str, Any]] = []
    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        ts_idx = 1 if "-->" in lines[1] else (0 if "-->" in lines[0] else -1)
        if ts_idx < 0:
            continue
        parts = lines[ts_idx].split("-->")
        if len(parts) != 2:
            continue
        start = _parse_srt_time(parts[0])
        end = _parse_srt_time(parts[1].split()[0])
        text = " ".join(lines[ts_idx + 1 :]).strip()
        if text:
            cues.append({"index": len(cues) + 1, "start": round(start, 2), "end": round(end, 2), "text": text})
    return cues


def write_srt_slice(cues: List[Dict[str, Any]], start: float, end: float, out_path: pathlib.Path) -> pathlib.Path:
    """Write a time-shifted .srt slice for [start, end] so deadair.py can inspect just the clip."""
    def fmt(t: float) -> str:
        t = max(0.0, t)
        hh = int(t // 3600)
        mm = int((t % 3600) // 60)
        ss = int(t % 60)
        ms = int(round((t - int(t)) * 1000))
        return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"

    lines = []
    idx = 1
    for c in cues:
        if c["end"] <= start or c["start"] >= end:
            continue
        s = max(0.0, c["start"] - start)
        e = max(s + 0.05, min(end, c["end"]) - start)
        lines.append(f"{idx}\n{fmt(s)} --> {fmt(e)}\n{c['text']}\n")
        idx += 1
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def find_short_candidates(
    srt_path: str,
    min_sec: float = 20.0,
    max_sec: float = 55.0,
    top: int = 5,
) -> List[Dict[str, Any]]:
    """Find self-contained 20-55s Short candidates in a transcript, scored by hookscore.py."""
    cues = parse_srt(srt_path)
    if not cues:
        return []

    raw_spans: List[Dict[str, Any]] = []
    n = len(cues)
    for i in range(n):
        if i > 0:
            prev_text = cues[i - 1]["text"]
            gap = cues[i]["start"] - cues[i - 1]["end"]
            if gap < 0.35 and not prev_text.endswith((".", "?", "!")):
                continue
        for j in range(i, n):
            dur = cues[j]["end"] - cues[i]["start"]
            if dur < min_sec:
                continue
            if dur > max_sec:
                break
            end_text = cues[j]["text"]
            if end_text.endswith((".", "?", "!")) or (j + 1 < n and cues[j + 1]["start"] - cues[j]["end"] >= 0.4):
                full_text = " ".join(c["text"] for c in cues[i : j + 1])
                raw_spans.append({
                    "start": cues[i]["start"],
                    "end": cues[j]["end"],
                    "duration_sec": round(dur, 2),
                    "first_line": cues[i]["text"],
                    "text": full_text,
                })

    if not raw_spans:
        # Fallback: take a single span from start up to max_sec
        end_idx = 0
        for j in range(n):
            if cues[j]["end"] - cues[0]["start"] <= max_sec:
                end_idx = j
            else:
                break
        dur = round(cues[end_idx]["end"] - cues[0]["start"], 2)
        if dur > 0:
            raw_spans.append({
                "start": cues[0]["start"],
                "end": cues[end_idx]["end"],
                "duration_sec": dur,
                "first_line": cues[0]["text"],
                "text": " ".join(c["text"] for c in cues[: end_idx + 1]),
            })

    # Deduplicate overlapping windows keeping distinct starts
    deduped: List[Dict[str, Any]] = []
    for sp in raw_spans:
        if any(abs(sp["start"] - d["start"]) < 8.0 for d in deduped):
            continue
        deduped.append(sp)
        if len(deduped) >= 15:
            break

    hooks = [sp["first_line"] for sp in deduped]
    scored = tools.score_hooks(hooks) if hooks else []
    score_map = {item.get("hook", ""): item for item in scored if isinstance(item, dict)}

    for sp in deduped:
        panel = score_map.get(sp["first_line"]) or tools.score_hook(sp["first_line"])
        sp["hook_score"] = panel.get("verdict", 0) if isinstance(panel, dict) else 0
        sp["hook_panel"] = panel

    deduped.sort(key=lambda x: x.get("hook_score", 0), reverse=True)
    return deduped[:top]


def _render_hook_overlay_png(text: str, out_png: pathlib.Path) -> pathlib.Path:
    """Render a crisp 1080x1920 transparent PNG with a top hook banner for the first 2 seconds."""
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 54)
    except Exception:
        font = ImageFont.load_default()

    words = text.strip().split()
    lines: List[str] = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if len(test) <= 24:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lines = lines[:3]

    pad_x, pad_y = 44, 28
    line_h = 68
    box_h = len(lines) * line_h + pad_y * 2
    box_top = 240
    draw.rounded_rectangle([80, box_top, 1000, box_top + box_h], radius=24, fill=(15, 15, 20, 220))
    for idx, ln in enumerate(lines):
        bbox = draw.textbbox((0, 0), ln, font=font)
        tw = bbox[2] - bbox[0]
        tx = (1080 - tw) // 2
        ty = box_top + pad_y + idx * line_h
        draw.text((tx, ty), ln, font=font, fill=(255, 255, 255, 255))
    img.save(out_png)
    return out_png


def check_short_video(
    mp4_path: pathlib.Path,
    settings: Dict[str, Any],
    min_sec: float = 10.0,
    max_sec: float = SHORTS_MAX_SEC,
    end_card_sec: float = 0.0,
    script: Optional[Dict[str, Any]] = None,
    placeholder_voice: bool = False,
    hook_panel: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Run the YouTube Shorts quality gate (1080x1920, <= 59.5s, audio, loudness, motion, hook)."""
    cfg_override = {
        "min_duration_sec": min_sec,
        "max_duration_sec": max_sec,
        "end_card_sec": end_card_sec,
    }
    rep = quality.run_gate(mp4_path, settings, cfg_override, script=script, placeholder_voice=placeholder_voice)
    if end_card_sec == 0.0 and "end_card" in rep["checks"]:
        rep["checks"]["end_card"] = {"ok": None, "detail": "skipped for clipped YouTube Short (no end card)"}
        rep["failed"] = [k for k, v in rep["checks"].items() if v["ok"] is False]
        rep["pass"] = not rep["failed"]
        rep["approved_ready"] = rep["pass"] and not placeholder_voice

    if hook_panel is not None:
        verdict = hook_panel.get("verdict", 0)
        rep["checks"]["hook_score"] = {
            "ok": None,
            "detail": f"advisory hookscore verdict {verdict}/100 ({hook_panel.get('band', '')})",
        }
        rep["failed"] = [k for k, v in rep["checks"].items() if v["ok"] is False]
        rep["pass"] = not rep["failed"]
        rep["approved_ready"] = rep["pass"] and not placeholder_voice

    return rep


def _next_slot_dir(base: pathlib.Path) -> pathlib.Path:
    n = 0
    while (base / f"slot{n}").exists():
        n += 1
    d = base / f"slot{n}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def clip_short_from_video(
    video_path: str,
    srt_path: Optional[str] = None,
    start: Optional[float] = None,
    end: Optional[float] = None,
    framing: str = "blur",
    new_hook: Optional[str] = None,
    onscreen_hook: Optional[str] = None,
    title: Optional[str] = None,
    thumb_text: str = "",
    client_slug: str = "standalone",
    out_dir: Optional[pathlib.Path] = None,
    date: Optional[str] = None,
) -> Dict[str, Any]:
    """Clip a 16:9 (or any) video into a 9:16 1080x1920 YouTube Short <= 59.5s."""
    src = pathlib.Path(video_path)
    if not src.exists():
        raise FileNotFoundError(f"Video not found: {src}")
    info = probe(str(src))
    if not info.get("duration"):
        raise RuntimeError(f"Could not probe video duration: {src}")

    chosen_candidate = None
    if start is None or end is None:
        if srt_path:
            cands = find_short_candidates(srt_path, top=1)
            if not cands:
                raise RuntimeError(f"No 20-55s Short candidates found in {srt_path}")
            chosen_candidate = cands[0]
            start = chosen_candidate["start"]
            end = chosen_candidate["end"]
        else:
            start = 0.0
            end = min(info["duration"], 55.0)

    dur = float(end) - float(start)
    if dur <= 0 or dur > SHORTS_MAX_SEC:
        raise ValueError(f"Short clip duration must be 1-{SHORTS_MAX_SEC}s, got {dur:.2f}s")

    date = date or today()
    run_dir = pathlib.Path(out_dir) if out_dir else _next_slot_dir(ROOT / "runs" / "youtube_shorts" / client_slug / date)
    run_dir.mkdir(parents=True, exist_ok=True)

    raw_mp4 = run_dir / "short_raw.mp4"
    if framing == "crop":
        vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
    else:
        vf = (
            "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5[bg];"
            "[0:v]scale=1080:-2[fg];"
            "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1"
        )

    if onscreen_hook:
        overlay_png = _render_hook_overlay_png(onscreen_hook, run_dir / "hook_overlay.png")
        if framing == "crop":
            fc = f"[0:v]{vf}[base];[base][1:v]overlay=0:0:enable='between(t,0,2.2)'[v]"
        else:
            fc = f"{vf}[base];[base][1:v]overlay=0:0:enable='between(t,0,2.2)'[v]"
        sh(
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", str(src),
            "-loop", "1", "-t", f"{dur:.2f}", "-i", str(overlay_png),
            "-filter_complex", fc, "-map", "[v]", "-map", "0:a?",
            "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-shortest", str(raw_mp4),
        )
    else:
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", str(src),
        ]
        if framing == "crop":
            cmd.extend(["-vf", vf])
        else:
            cmd.extend(["-filter_complex", vf + "[v]", "-map", "[v]", "-map", "0:a?"])
        cmd.extend(["-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(raw_mp4)])
        sh(*cmd)

    edl = None
    if srt_path:
        cues = parse_srt(srt_path)
        clip_srt = write_srt_slice(cues, start, end, run_dir / "clip.srt")
        edl = tools.analyze_deadair(str(clip_srt))
        write_json(run_dir / "edl.json", edl)

    spoken_hook = new_hook or (chosen_candidate["first_line"] if chosen_candidate else title or "Watch what happens next")
    hook_panel = tools.score_hook(spoken_hook)
    settings = load_settings()
    rep = check_short_video(raw_mp4, settings, min_sec=5.0, max_sec=SHORTS_MAX_SEC, end_card_sec=0.0, hook_panel=hook_panel)
    final_mp4 = run_dir / "final.mp4"
    if not rep["pass"] and set(rep["failed"]) <= {"loudness"}:
        fixed = quality.fix_loudness(str(raw_mp4), str(run_dir / "short_loud.mp4"))
        rep = check_short_video(pathlib.Path(fixed), settings, min_sec=5.0, max_sec=SHORTS_MAX_SEC, end_card_sec=0.0, hook_panel=hook_panel)
        rep["autofix"] = "loudnorm"
        shutil.copy(fixed, final_mp4)
    else:
        shutil.copy(raw_mp4, final_mp4)

    short_title = title or f"{spoken_hook[:48]} #Shorts"
    pkg_lint = tools.lint_package(short_title, thumb_text)
    metadata = {
        "mode": "clip",
        "client": client_slug,
        "date": date,
        "source_video": str(src),
        "start_sec": start,
        "end_sec": end,
        "duration_sec": round(dur, 2),
        "framing": framing,
        "new_hook": spoken_hook,
        "onscreen_hook_2s": onscreen_hook or "",
        "hook_panel": hook_panel,
        "title": short_title,
        "package_lint": pkg_lint,
        "description": f"{spoken_hook}\n\n#Shorts",
        "edl": edl,
        "video": str(final_mp4),
        "gate": rep,
        "gate_question": "ship it, or change it?",
    }
    write_json(run_dir / "check.json", rep)
    write_json(run_dir / "metadata.json", metadata)
    return metadata


def create_short(
    client_slug: str,
    slot: Optional[int] = None,
    tts_backend: Optional[str] = None,
    script_path: Optional[str] = None,
    topic: Optional[str] = None,
    title: Optional[str] = None,
    thumb_text: str = "",
    onscreen_hook: Optional[str] = None,
    renderer: Optional[str] = None,
    send: bool = False,
    date: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a brand-new 9:16 YouTube Short (<= 58s) using reelmachine + youtube-agent-skill."""
    cfg = load_client(client_slug)
    settings = load_settings()
    if renderer:
        cfg["renderer"] = renderer
    date = date or today()
    base = ROOT / "runs" / "youtube_shorts" / client_slug / date
    run_dir = (base / f"slot{slot}") if slot is not None else _next_slot_dir(base)
    run_dir.mkdir(parents=True, exist_ok=True)

    history = planner.load_yt_history(client_slug)
    if topic:
        tp = {"topic": topic, "pillar": None}
    else:
        from reelmachine import planner as rl_planner
        pillar = rl_planner.pick_pillar(cfg["pillars"], history, datetime.date.fromisoformat(date))
        tp = rl_planner.pick_topic(cfg["topics"], history, datetime.date.fromisoformat(date), cfg["no_repeat_days"], pillar=pillar)

    reg = renderers.REGISTRY[cfg["renderer"]]
    allowed = reg["allowed_vis"] + [reg["end_vis"]]

    if script_path:
        script = json.loads(pathlib.Path(script_path).read_text(encoding="utf-8"))
    else:
        from reelmachine import research
        brief = read_json(research.brief_path(cfg), {}) or {}
        script, _ = generate.generate_script(
            cfg, tp, settings, llm=None, brief=brief, playbook=research.load_playbook(client_slug)
        )

    shorts_settings = {**settings, "min_duration_sec": 15.0, "max_duration_sec": 58.0, "max_words": min(140, cfg.get("max_words", 110) + 20)}
    errs, _ = validate_script(script, allowed, shorts_settings, None)
    errs += renderers.validate_schema(cfg["renderer"], script)
    if errs:
        raise RuntimeError("YouTube Short script rejected: " + "; ".join(errs))
    write_json(run_dir / "script.json", script)

    backend = tts_backend or cfg.get("tts", {}).get("backend") or "edge"
    vo, total, placeholder = tts.build_voice(script, run_dir, backend, cfg)
    write_json(run_dir / "timed_script.json", script)
    items = [w for b in script["beats"] for w in timing.word_times(b.get("vo", ""), b["start"], b["dur"])]
    write_json(run_dir / "captions.json", items)
    (run_dir / "captions.srt").write_text(timing.to_srt(items), encoding="utf-8")

    raw_mp4 = run_dir / "short_try1.mp4"
    renderers.render(cfg, script, run_dir / "vo.wav", raw_mp4, run_dir)
    music = sorted((ROOT / "music").glob("*.mp3")) + sorted((ROOT / "music").glob("*.wav"))
    if music and not reg["bgm"]:
        mixed = run_dir / "short_try1_music.mp4"
        renderers.mix_music(raw_mp4, music[0], mixed)
        raw_mp4 = mixed

    spoken_hook = (script.get("beats") or [{}])[0].get("vo", tp["topic"])
    hook_panel = tools.score_hook(spoken_hook)
    rep = check_short_video(
        raw_mp4,
        shorts_settings,
        min_sec=15.0,
        max_sec=58.0,
        end_card_sec=float(cfg.get("end_card_sec", settings["end_card_sec"])),
        script=script,
        placeholder_voice=placeholder,
        hook_panel=hook_panel,
    )
    final_mp4 = run_dir / "final.mp4"
    if not rep["pass"] and set(rep["failed"]) <= {"loudness"}:
        fixed = quality.fix_loudness(str(raw_mp4), str(run_dir / "short_loud.mp4"))
        rep = check_short_video(
            pathlib.Path(fixed),
            shorts_settings,
            min_sec=15.0,
            max_sec=58.0,
            end_card_sec=float(cfg.get("end_card_sec", settings["end_card_sec"])),
            script=script,
            placeholder_voice=placeholder,
            hook_panel=hook_panel,
        )
        rep["autofix"] = "loudnorm"
        shutil.copy(fixed, final_mp4)
    else:
        shutil.copy(raw_mp4, final_mp4)

    short_title = title or f"{tp['topic'][:48]} #Shorts"
    pkg_lint = tools.lint_package(short_title, thumb_text)
    first_cap = (script.get("beats") or [{}])[0].get("cap", "")
    metadata = {
        "mode": "create",
        "client": client_slug,
        "date": date,
        "topic": tp["topic"],
        "pillar": tp.get("pillar"),
        "tts_backend": backend,
        "placeholder_voice": placeholder,
        "spoken_hook": spoken_hook,
        "onscreen_hook_2s": onscreen_hook or first_cap,
        "hook_panel": hook_panel,
        "title": short_title,
        "package_lint": pkg_lint,
        "description": f"{script.get('caption', tp['topic'])}\n\n#Shorts",
        "tags": [client_slug, "shorts", tp.get("pillar") or "youtube"],
        "video": str(final_mp4),
        "gate": rep,
        "gate_question": "ship it, or change it?",
    }
    write_json(run_dir / "check.json", rep)
    write_json(run_dir / "metadata.json", metadata)

    planner.record_yt_run(
        client_slug,
        {"date": date, "topic": tp["topic"], "pillar": tp.get("pillar"), "status": "pending" if rep["pass"] else "failed_gate"},
        kind="short",
    )
    if send and not placeholder and rep["pass"] and approve.configured():
        approve.send_for_approval(final_mp4, script, rep, f"yt-short|{client_slug}|{date}", cfg.get("name", client_slug))
    return metadata
