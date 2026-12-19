#!/usr/bin/env python3
"""Unified CLI for Boris 3D + Sculta inside ww-reel-machine.

Commands:
  python3 boris.py doctor
  python3 boris.py engines
  python3 boris.py sculta-eval --script <file.sculta> --out <out.glb> [--render <quad.png>]
  python3 boris.py new <slug> [--engine <name>] [--size 1080x1920] [--fps 30] [--dur 20]
  python3 boris.py viral-reel [--slug sculta-watch-gears] [--preview-only]
  python3 boris.py render <project_dir> [--audio out/mix.m4a]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from boris_system import project, tools


def cmd_doctor(_args: argparse.Namespace) -> None:
    st = tools.doctor()
    print(json.dumps(st, indent=2))
    ok = (
        st["boris_dir_present"]
        and st["sculta_dir_present"]
        and bool(st["sculta_version"])
        and st["node_ok"]
        and st["ffmpeg"]
        and st["ffprobe"]
        and st["three_installed"]
        and st["puppeteer_installed"]
    )
    if not ok:
        sys.exit(1)


def cmd_engines(_args: argparse.Namespace) -> None:
    print(tools.list_engines())


def cmd_sculta_eval(args: argparse.Namespace) -> None:
    out = tools.sculta_eval(
        Path(args.script),
        out_glb=Path(args.out) if args.out else None,
        render_png=Path(args.render) if args.render else None,
        draw_svg=Path(args.draw) if args.draw else None,
        scene=not args.no_scene,
        strict=not args.no_strict,
    )
    print(out)


def cmd_new(args: argparse.Namespace) -> None:
    proj = project.init_project(
        args.slug,
        engine=args.engine,
        size=args.size,
        fps=args.fps,
        dur=args.dur,
    )
    print(json.dumps({"ok": True, "project_dir": str(proj)}, indent=2))


def cmd_viral_reel(args: argparse.Namespace) -> None:
    if args.mode == "zackd-sculta":
        from boris_system import zackd_sculta
        res = zackd_sculta.build_zackd_sculta_reel(slug=args.slug, preview_only=args.preview_only)
    elif args.mode == "sculta":
        res = project.build_sculta_viral_reel(slug=args.slug, preview_only=args.preview_only)
    else:
        res = project.build_toon_viral_reel(slug=args.slug, preview_only=args.preview_only)
    print(json.dumps(res, indent=2))


def cmd_render(args: argparse.Namespace) -> None:
    cmd = ["node", str(tools.TOOLS_DIR / "render.mjs"), args.project_dir]
    if args.audio:
        cmd.extend(["--audio", args.audio])
    r = tools._run(cmd, cwd=tools.ROOT)
    print(r.stdout)


def main() -> None:
    p = argparse.ArgumentParser(description="Boris 3D + Sculta CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor").set_defaults(func=cmd_doctor)
    sub.add_parser("engines").set_defaults(func=cmd_engines)

    sp_eval = sub.add_parser("sculta-eval")
    sp_eval.add_argument("--script", required=True)
    sp_eval.add_argument("--out")
    sp_eval.add_argument("--render")
    sp_eval.add_argument("--draw")
    sp_eval.add_argument("--no-scene", action="store_true")
    sp_eval.add_argument("--no-strict", action="store_true")
    sp_eval.set_defaults(func=cmd_sculta_eval)

    sp_new = sub.add_parser("new")
    sp_new.add_argument("slug")
    sp_new.add_argument("--engine")
    sp_new.add_argument("--size", default="1080x1920")
    sp_new.add_argument("--fps", type=int, default=30)
    sp_new.add_argument("--dur", type=float, default=20.0)
    sp_new.set_defaults(func=cmd_new)

    sp_viral = sub.add_parser("viral-reel")
    sp_viral.add_argument("--slug", default="late-night-fix")
    sp_viral.add_argument("--mode", choices=["toon", "sculta", "zackd-sculta"], default="toon")
    sp_viral.add_argument("--preview-only", action="store_true")
    sp_viral.set_defaults(func=cmd_viral_reel)

    sp_ren = sub.add_parser("render")
    sp_ren.add_argument("project_dir")
    sp_ren.add_argument("--audio")
    sp_ren.set_defaults(func=cmd_render)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
