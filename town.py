#!/usr/bin/env python3
"""Unified CLI for In This Town 3D cartoon shorts inside ww-reel-machine.

Commands:
  python3 town.py doctor
  python3 town.py init <slug> [--template payday|animals]
  python3 town.py sheet <slug_or_json> [--out shots.jpg]
  python3 town.py still <slug_or_json> [--time 5.9] [--width 540] [--out cover.jpg]
  python3 town.py render <slug_or_json> [--preview] [--silent] [--tts native|elevenlabs_web|edge|say] [--voice ...]
  python3 town.py web-wizard [--slug web-wizard] [--preview] [--tts native|elevenlabs_web|edge|say]
"""
from __future__ import annotations

import argparse
import json
import sys

from in_this_town_system import project, tools


def cmd_doctor(_args: argparse.Namespace) -> None:
    st = tools.doctor()
    print(json.dumps(st, indent=2))
    if not (st["kit_present"] and st["node_ok"] and st["node_modules_installed"] and st["chrome_ok"] and st["ffmpeg"] and st["ffprobe"]):
        sys.exit(1)


def cmd_init(args: argparse.Namespace) -> None:
    proj = project.init_project(args.slug, template=args.template, overwrite=args.overwrite)
    print(json.dumps({"ok": True, "project_dir": str(proj), "story_json": str(proj / "story.json")}, indent=2))


def cmd_sheet(args: argparse.Namespace) -> None:
    print(json.dumps(project.render_sheet(args.target, out=args.out), indent=2))


def cmd_still(args: argparse.Namespace) -> None:
    print(json.dumps(project.render_still(args.target, time_sec=args.time, width=args.width, out=args.out), indent=2))


def cmd_render(args: argparse.Namespace) -> None:
    res = project.render_video(
        args.target,
        preview=args.preview,
        silent=args.silent,
        tts=args.tts,
        voice=args.voice,
        audio=args.audio,
        out=args.out,
        limit=args.limit,
    )
    print(json.dumps(res, indent=2))


def cmd_web_wizard(args: argparse.Namespace) -> None:
    proj = project.create_web_wizard_project(slug=args.slug, overwrite=not args.no_overwrite)
    res = project.render_video(
        str(proj / "story.json"),
        preview=args.preview,
        silent=args.silent,
        tts=args.tts,
        voice=args.voice,
        out=args.out,
        limit=args.limit,
    )
    res["project_dir"] = str(proj)
    print(json.dumps(res, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser(description="In This Town 3D cartoon CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)

    p_init = sub.add_parser("init")
    p_init.add_argument("slug")
    p_init.add_argument("--template", default="payday", choices=["payday", "animals"])
    p_init.add_argument("--overwrite", action="store_true")
    p_init.set_defaults(fn=cmd_init)

    p_sh = sub.add_parser("sheet")
    p_sh.add_argument("target")
    p_sh.add_argument("--out")
    p_sh.set_defaults(fn=cmd_sheet)

    p_st = sub.add_parser("still")
    p_st.add_argument("target")
    p_st.add_argument("--time", type=float, default=5.9)
    p_st.add_argument("--width", type=int, default=540)
    p_st.add_argument("--out")
    p_st.set_defaults(fn=cmd_still)

    for name, fn, has_slug in (("render", cmd_render, False), ("web-wizard", cmd_web_wizard, True)):
        p = sub.add_parser(name)
        if has_slug:
            p.add_argument("--slug", default="web-wizard")
            p.add_argument("--no-overwrite", action="store_true")
        else:
            p.add_argument("target")
        p.add_argument("--preview", action="store_true")
        p.add_argument("--silent", action="store_true")
        p.add_argument("--tts", default="native", choices=["native", "elevenlabs_web", "elevenlabs", "edge", "say"])
        p.add_argument("--voice")
        if not has_slug:
            p.add_argument("--audio")
        p.add_argument("--out")
        p.add_argument("--limit", type=float)
        p.set_defaults(fn=fn)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
