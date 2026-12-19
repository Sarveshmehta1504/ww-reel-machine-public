#!/usr/bin/env python3
"""YouTube Long-Form & YouTube Shorts System CLI.  python3 yt.py --help"""
import argparse
import json
import os
import shutil
import sys

from reelmachine.config import list_clients, load_client
from reelmachine.util import ROOT, load_env, read_json
from yt_system import longform, planner, shorts, tools

load_env()


def cmd_doctor(_a):
    rows = []
    for b in ("ffmpeg", "ffprobe"):
        rows.append(("OK" if shutil.which(b) else "FAIL", f"{b} installed"))
    for name, path in tools.TOOLS.items():
        rows.append(("OK" if path.exists() else "FAIL", f"youtube-agent-skill tool {name}: {path.relative_to(ROOT)}"))
    claude_skills = ROOT / ".claude" / "skills"
    yt_skills = sorted(p.name for p in claude_skills.glob("yt-*")) if claude_skills.exists() else []
    rows.append(("OK" if len(yt_skills) == 11 else "WARN", f".claude/skills/yt-* installed: {len(yt_skills)}/11"))
    for c in list_clients():
        vp = tools.voice_profile_path(c)
        rows.append(("OK" if vp.exists() else "WARN", f"client {c} voice.md: {'present' if vp.exists() else f'missing -> python3 yt.py init-voice --client {c}'}"))
    for lvl, msg in rows:
        print(f"{lvl:<5} {msg}")
    return 1 if any(l == "FAIL" for l, _ in rows) else 0


def cmd_init_voice(a):
    p = tools.init_voice_profile(a.client, force=a.force)
    print(f"voice profile ready: {p}")
    return 0


def cmd_plan(a):
    plan = planner.build_youtube_week(a.client, days=a.days)
    for row in plan:
        print(f"{row['date']}  {row['format']:<15} [{row['pillar']}]  {row['topic']}")
    return 0


def cmd_hook_score(a):
    if a.hook:
        res = tools.score_hook(a.hook)
    elif a.file:
        lines = [ln.strip() for ln in open(a.file, encoding="utf-8") if ln.strip()]
        res = tools.score_hooks(lines)
    else:
        sys.exit("give --hook '...' or --file hooks.txt")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_package(a):
    res = tools.lint_package(a.title, a.thumb or "")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_edit(a):
    print(json.dumps(tools.analyze_deadair(a.srt, floor=a.floor), ensure_ascii=False, indent=2))
    return 0


def cmd_chapters(a):
    print(json.dumps(tools.generate_chapters(a.srt, target=a.target), ensure_ascii=False, indent=2))
    return 0


def cmd_retention(a):
    print(json.dumps(tools.analyze_retention(a.csv, a.srt), ensure_ascii=False, indent=2))
    return 0


def cmd_viral(a):
    print(json.dumps(tools.rank_viral(a.file, min_multiple=a.min), ensure_ascii=False, indent=2))
    return 0


def cmd_bundle(a):
    res = longform.prepare_longform_bundle(
        client_slug=a.client,
        topic=a.topic,
        title=a.title,
        thumb_text=a.thumb or "",
        hooks=a.hooks or [],
        srt_path=a.srt,
        retention_csv=a.retention,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_shorts_candidates(a):
    cands = shorts.find_short_candidates(a.srt, min_sec=a.min_sec, max_sec=a.max_sec, top=a.top)
    print(json.dumps(cands, ensure_ascii=False, indent=2))
    return 0


def cmd_shorts_clip(a):
    res = shorts.clip_short_from_video(
        video_path=a.video,
        srt_path=a.srt,
        start=a.start,
        end=a.end,
        framing=a.framing,
        new_hook=a.new_hook,
        onscreen_hook=a.onscreen_hook,
        title=a.title,
        thumb_text=a.thumb or "",
        client_slug=a.client,
    )
    print(json.dumps({
        "video": res["video"],
        "duration_sec": res["duration_sec"],
        "hook_verdict": (res.get("hook_panel") or {}).get("verdict"),
        "gate_pass": res["gate"]["pass"],
        "gate_failed": res["gate"]["failed"],
        "gate_question": res["gate_question"],
    }, ensure_ascii=False, indent=2))
    return 0 if res["gate"]["pass"] else 1


def cmd_shorts_create(a):
    res = shorts.create_short(
        client_slug=a.client,
        slot=a.slot,
        tts_backend=a.tts,
        script_path=a.script,
        topic=a.topic,
        title=a.title,
        thumb_text=a.thumb or "",
        onscreen_hook=a.onscreen_hook,
        renderer=a.renderer,
        send=a.send,
    )
    print(json.dumps({
        "client": res["client"],
        "topic": res["topic"],
        "video": res["video"],
        "hook_verdict": (res.get("hook_panel") or {}).get("verdict"),
        "gate_pass": res["gate"]["pass"],
        "gate_failed": res["gate"]["failed"],
        "gate_question": res["gate_question"],
    }, ensure_ascii=False, indent=2))
    return 0 if res["gate"]["pass"] else 1


def cmd_status(_a):
    for c in list_clients():
        yt_runs = sorted((ROOT / "runs" / "youtube" / c).glob("*/*/bundle.json"))
        sh_runs = sorted((ROOT / "runs" / "youtube_shorts" / c).glob("*/slot*/metadata.json"))
        yt_msg = f"longform={len(yt_runs)}"
        sh_msg = f"shorts={len(sh_runs)}"
        if sh_runs:
            last = read_json(sh_runs[-1]) or {}
            gate = "PASS" if (last.get("gate") or {}).get("pass") else "FAIL"
            sh_msg += f" (last {last.get('date')} gate={gate})"
        print(f"{c:<22} {yt_msg:<14} {sh_msg}")
    return 0


def main():
    p = argparse.ArgumentParser(prog="yt.py", description="YouTube Long-Form & YouTube Shorts System")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="Check YouTube & Shorts environment").set_defaults(fn=cmd_doctor)

    iv = sub.add_parser("init-voice", help="Create voice.md profile from template")
    iv.add_argument("--client", help="Client slug (omit for ~/.claude/youtube/voice.md)")
    iv.add_argument("--force", action="store_true")
    iv.set_defaults(fn=cmd_init_voice)

    pl = sub.add_parser("plan", help="Weekly YouTube plan (anchor + cheap + 3 Shorts)")
    pl.add_argument("--client", required=True)
    pl.add_argument("--days", type=int, default=7)
    pl.set_defaults(fn=cmd_plan)

    hs = sub.add_parser("hook-score", help="Score spoken hooks with hookscore.py")
    hs.add_argument("--hook")
    hs.add_argument("--file")
    hs.set_defaults(fn=cmd_hook_score)

    pk = sub.add_parser("package", help="Lint title + thumbnail pairing with title.py")
    pk.add_argument("--title", required=True)
    pk.add_argument("--thumb", default="")
    pk.set_defaults(fn=cmd_package)

    ed = sub.add_parser("edit", help="Edit decision list from transcript via deadair.py")
    ed.add_argument("--srt", required=True)
    ed.add_argument("--floor", type=float, default=0.4)
    ed.set_defaults(fn=cmd_edit)

    ch = sub.add_parser("chapters", help="Validated YouTube chapters via chapters.py")
    ch.add_argument("--srt", required=True)
    ch.add_argument("--target", type=int, default=8)
    ch.set_defaults(fn=cmd_chapters)

    rt = sub.add_parser("retention", help="Read Studio retention CSV via retention.py")
    rt.add_argument("--csv", required=True)
    rt.add_argument("--srt")
    rt.set_defaults(fn=cmd_retention)

    vr = sub.add_parser("viral", help="Rank niche outliers by channel median via swipe.py")
    vr.add_argument("--file", required=True)
    vr.add_argument("--min", type=float, default=2.0)
    vr.set_defaults(fn=cmd_viral)

    bd = sub.add_parser("bundle", help="Build a long-form YouTube production bundle")
    bd.add_argument("--client", required=True)
    bd.add_argument("--topic", required=True)
    bd.add_argument("--title", required=True)
    bd.add_argument("--thumb", default="")
    bd.add_argument("--hooks", nargs="*", default=[])
    bd.add_argument("--srt")
    bd.add_argument("--retention")
    bd.set_defaults(fn=cmd_bundle)

    sh_p = sub.add_parser("shorts", help="YouTube Shorts system (create, clip, candidates)")
    sh_sub = sh_p.add_subparsers(dest="shorts_cmd", required=True)

    sc = sh_sub.add_parser("candidates", help="Find 20-55s Short candidates in a transcript")
    sc.add_argument("--srt", required=True)
    sc.add_argument("--min-sec", type=float, default=20.0)
    sc.add_argument("--max-sec", type=float, default=55.0)
    sc.add_argument("--top", type=int, default=5)
    sc.set_defaults(fn=cmd_shorts_candidates)

    sl = sh_sub.add_parser("clip", help="Clip a long-form video into a 9:16 YouTube Short")
    sl.add_argument("--video", required=True)
    sl.add_argument("--srt")
    sl.add_argument("--start", type=float)
    sl.add_argument("--end", type=float)
    sl.add_argument("--framing", choices=("blur", "crop"), default="blur")
    sl.add_argument("--new-hook")
    sl.add_argument("--onscreen-hook")
    sl.add_argument("--title")
    sl.add_argument("--thumb", default="")
    sl.add_argument("--client", default="standalone")
    sl.set_defaults(fn=cmd_shorts_clip)

    sr = sh_sub.add_parser("create", help="Create a new 9:16 YouTube Short from scratch")
    sr.add_argument("--client", required=True)
    sr.add_argument("--slot", type=int)
    sr.add_argument("--tts", choices=("edge", "elevenlabs", "elevenlabs_web", "silent"))
    sr.add_argument("--script")
    sr.add_argument("--topic")
    sr.add_argument("--title")
    sr.add_argument("--thumb", default="")
    sr.add_argument("--onscreen-hook")
    sr.add_argument("--renderer")
    sr.add_argument("--send", action="store_true")
    sr.set_defaults(fn=cmd_shorts_create)

    sub.add_parser("status", help="Show YouTube & Shorts run status").set_defaults(fn=cmd_status)

    args = p.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
