#!/usr/bin/env python3
"""Unified CLI for 3d-science-shorts inside ww-reel-machine.

Commands:
  python3 science_shorts.py doctor
  python3 science_shorts.py init-stills <slug> [--example harbour]
  python3 science_shorts.py init-3d <slug> [--example harbour|turtle]
  python3 science_shorts.py voice-plan <slug>
  python3 science_shorts.py prompts <slug>
  python3 science_shorts.py alive <slug> [--masks] [--shot N]
  python3 science_shorts.py edit <slug> [--cuts whip|hard] [--fx FILE] [--tts kokoro|edge|elevenlabs_web|say] [--voice ...]
  python3 science_shorts.py render-3d <slug> [--stills] [--draft]
  python3 science_shorts.py web-wizard [--slug web-wizard-viral] [--tts kokoro|edge|elevenlabs_web|say] [--voice ...]
"""
from __future__ import annotations

import argparse
import json
import sys

from science_shorts_system import project, tools


def cmd_doctor(_args: argparse.Namespace) -> None:
    st = tools.doctor()
    print(json.dumps(st, indent=2))
    ok = (
        st["kit_present"]
        and st["python_ok"]
        and st["chrome_ok"]
        and st["ffmpeg"]
        and st["ffprobe"]
        and st["cv2"]
        and st["kokoro_onnx"]
        and st["faster_whisper"]
        and st["kokoro_models"]
    )
    if not ok:
        sys.exit(1)


def cmd_init_stills(args: argparse.Namespace) -> None:
    proj = project.init_stills_project(args.slug, example=args.example, overwrite=args.overwrite)
    print(json.dumps({"ok": True, "project_dir": str(proj)}, indent=2))


def cmd_init_3d(args: argparse.Namespace) -> None:
    proj = project.init_3d_project(args.slug, example=args.example, overwrite=args.overwrite)
    print(json.dumps({"ok": True, "project_dir": str(proj)}, indent=2))


def cmd_voice_plan(args: argparse.Namespace) -> None:
    print(json.dumps(project.voice_plan(args.target), indent=2))


def cmd_prompts(args: argparse.Namespace) -> None:
    print(json.dumps(project.prompts(args.target), indent=2))


def cmd_alive(args: argparse.Namespace) -> None:
    print(json.dumps(project.alive(args.target, masks=args.masks, shot=args.shot), indent=2))


def cmd_edit(args: argparse.Namespace) -> None:
    res = project.edit(
        args.target,
        cuts=args.cuts,
        fx=args.fx,
        tts=args.tts,
        voice=args.voice,
        stills_only=args.stills_only,
    )
    print(json.dumps(res, indent=2))


def cmd_render_3d(args: argparse.Namespace) -> None:
    mode = "stills" if args.stills else "full"
    print(json.dumps(project.render_3d(args.target, mode=mode, draft=args.draft), indent=2))


def cmd_web_wizard(args: argparse.Namespace) -> None:
    proj = project.create_web_wizard_viral_project(slug=args.slug, overwrite=not args.no_overwrite)
    if args.tts == "kokoro":
        project.voice_plan(str(proj))
    if not args.no_alive:
        project.alive(str(proj))
    res = project.edit(
        str(proj),
        cuts=args.cuts,
        fx=args.fx,
        tts=args.tts,
        voice=args.voice,
        stills_only=args.no_alive,
    )
    res["project_dir"] = str(proj)
    print(json.dumps(res, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser(description="3d-science-shorts CLI for ww-reel-machine")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)

    p_is = sub.add_parser("init-stills")
    p_is.add_argument("slug")
    p_is.add_argument("--example", default="harbour")
    p_is.add_argument("--overwrite", action="store_true")
    p_is.set_defaults(fn=cmd_init_stills)

    p_i3 = sub.add_parser("init-3d")
    p_i3.add_argument("slug")
    p_i3.add_argument("--example", default="harbour", choices=["harbour", "turtle"])
    p_i3.add_argument("--overwrite", action="store_true")
    p_i3.set_defaults(fn=cmd_init_3d)

    p_vp = sub.add_parser("voice-plan")
    p_vp.add_argument("target")
    p_vp.set_defaults(fn=cmd_voice_plan)

    p_pr = sub.add_parser("prompts")
    p_pr.add_argument("target")
    p_pr.set_defaults(fn=cmd_prompts)

    p_al = sub.add_parser("alive")
    p_al.add_argument("target")
    p_al.add_argument("--masks", action="store_true")
    p_al.add_argument("--shot", type=int)
    p_al.set_defaults(fn=cmd_alive)

    p_ed = sub.add_parser("edit")
    p_ed.add_argument("target")
    p_ed.add_argument("--cuts", default="whip", choices=["whip", "hard"])
    p_ed.add_argument("--fx")
    p_ed.add_argument("--tts", default="kokoro", choices=["kokoro", "edge", "elevenlabs_web", "say"])
    p_ed.add_argument("--voice")
    p_ed.add_argument("--stills-only", action="store_true")
    p_ed.set_defaults(fn=cmd_edit)

    p_r3 = sub.add_parser("render-3d")
    p_r3.add_argument("target")
    p_r3.add_argument("--stills", action="store_true")
    p_r3.add_argument("--draft", action="store_true")
    p_r3.set_defaults(fn=cmd_render_3d)

    p_ww = sub.add_parser("web-wizard")
    p_ww.add_argument("--slug", default="web-wizard-viral")
    p_ww.add_argument("--no-overwrite", action="store_true")
    p_ww.add_argument("--no-alive", action="store_true")
    p_ww.add_argument("--cuts", default="whip", choices=["whip", "hard"])
    p_ww.add_argument("--fx")
    p_ww.add_argument("--tts", default="kokoro", choices=["kokoro", "edge", "elevenlabs_web", "say"])
    p_ww.add_argument("--voice")
    p_ww.set_defaults(fn=cmd_web_wizard)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
