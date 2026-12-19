#!/usr/bin/env python3
"""Unified CLI for Astra 6.3 3D & Montage Edit System inside ww-reel-machine.

Commands:
  python3 astra.py doctor
  python3 astra.py init <slug> [--name ASTRA] [--edition 6.3] [--title ROYALTY] [--accent 0]
  python3 astra.py render <slug_or_dir> [--preview] [--still N] [--music track.mp3]
  python3 astra.py remix <clips_dir> [--slug remix-edit] [--preview] [--music track.mp3]
  python3 astra.py web-wizard [--slug web-wizard-pro] [--accent 208] [--preview] [--still N] [--music track.mp3]
"""
from __future__ import annotations

import argparse
import json
import sys

from astra_system import original_ad, project, restaurant_crm_ad, tools


def cmd_doctor(_args: argparse.Namespace) -> None:
    st = tools.doctor()
    print(json.dumps(st, indent=2))
    if not (st["kit_present"] and st["node_ok"] and st["node_modules_installed"] and st["chrome_ok"] and st["ffmpeg"] and st["ffprobe"]):
        sys.exit(1)


def cmd_init(args: argparse.Namespace) -> None:
    proj = project.init_project(
        args.slug,
        name=args.name,
        edition=args.edition,
        title=args.title,
        accent_degrees=args.accent,
        overwrite=args.overwrite,
    )
    print(json.dumps({"ok": True, "project_dir": str(proj)}, indent=2))


def cmd_render(args: argparse.Namespace) -> None:
    res = project.render_project(
        args.target,
        preview=args.preview,
        still=args.still,
        music=args.music,
        vo=args.vo,
    )
    print(json.dumps(res, indent=2))


def cmd_remix(args: argparse.Namespace) -> None:
    res = project.remix_clips(
        args.clips_dir,
        slug=args.slug,
        preview=args.preview,
        music=args.music,
    )
    print(json.dumps(res, indent=2))


def cmd_web_wizard(args: argparse.Namespace) -> None:
    proj = project.create_web_wizard_project(
        slug=args.slug,
        accent_degrees=args.accent,
        logo_path=args.logo,
        overwrite=not args.no_overwrite,
    )
    res = project.render_project(
        proj,
        preview=args.preview,
        still=args.still,
        music=args.music,
        vo=args.vo,
    )
    res["project_dir"] = str(proj)
    print(json.dumps(res, indent=2))


def cmd_web_wizard_ad(args: argparse.Namespace) -> None:
    proj = project.create_web_wizard_ad_project(
        slug=args.slug,
        accent_degrees=args.accent,
        logo_path=args.logo,
        overwrite=not args.no_overwrite,
    )
    res = project.render_project(
        proj,
        preview=args.preview,
        still=args.still,
        music=args.music,
        vo=args.vo,
    )
    res["project_dir"] = str(proj)
    print(json.dumps(res, indent=2))


def cmd_web_wizard_original(args: argparse.Namespace) -> None:
    proj = original_ad.build_original_ad_project(
        slug=args.slug,
        accent_degrees=args.accent,
        logo_path=args.logo,
        overwrite=not args.no_overwrite,
    )
    res = project.render_project(
        proj,
        preview=args.preview,
        still=args.still,
        music=args.music,
        vo=args.vo,
    )
    res["project_dir"] = str(proj)
    print(json.dumps(res, indent=2))


def cmd_restaurant_crm(args: argparse.Namespace) -> None:
    proj = restaurant_crm_ad.build_restaurant_crm_project(
        slug=args.slug,
        accent_degrees=args.accent,
        logo_path=args.logo,
        overwrite=not args.no_overwrite,
    )
    res = project.render_project(
        proj,
        preview=args.preview,
        still=args.still,
        music=args.music,
        vo=args.vo,
    )
    res["project_dir"] = str(proj)
    print(json.dumps(res, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser(description="Astra 6.3 3D & Montage Edit CLI for ww-reel-machine")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor").set_defaults(func=cmd_doctor)

    init_p = sub.add_parser("init")
    init_p.add_argument("slug")
    init_p.add_argument("--name", default="ASTRA")
    init_p.add_argument("--edition", default="6.3")
    init_p.add_argument("--title", default="ROYALTY")
    init_p.add_argument("--accent", type=int, default=0)
    init_p.add_argument("--overwrite", action="store_true")
    init_p.set_defaults(func=cmd_init)

    ren_p = sub.add_parser("render")
    ren_p.add_argument("target", help="Project slug under runs/astra/ or path")
    ren_p.add_argument("--preview", action="store_true")
    ren_p.add_argument("--still", type=int, default=None)
    ren_p.add_argument("--music", default=None)
    ren_p.add_argument("--vo", default=None)
    ren_p.set_defaults(func=cmd_render)

    rem_p = sub.add_parser("remix")
    rem_p.add_argument("clips_dir", help="Directory of 1-32 numbered local clips")
    rem_p.add_argument("--slug", default="remix-edit")
    rem_p.add_argument("--preview", action="store_true")
    rem_p.add_argument("--music", default=None)
    rem_p.set_defaults(func=cmd_remix)

    ww_p = sub.add_parser("web-wizard")
    ww_p.add_argument("--slug", default="web-wizard-pro")
    ww_p.add_argument("--accent", type=int, default=208, help="0=garnet, 208=sapphire, 153=emerald, 287=violet")
    ww_p.add_argument("--logo", default=None)
    ww_p.add_argument("--preview", action="store_true")
    ww_p.add_argument("--still", type=int, default=None)
    ww_p.add_argument("--music", default=None)
    ww_p.add_argument("--vo", default=None)
    ww_p.add_argument("--no-overwrite", action="store_true")
    ww_p.set_defaults(func=cmd_web_wizard)

    wwa_p = sub.add_parser("web-wizard-ad")
    wwa_p.add_argument("--slug", default="web-wizard-ad")
    wwa_p.add_argument("--accent", type=int, default=208, help="0=garnet, 208=sapphire, 153=emerald, 287=violet")
    wwa_p.add_argument("--logo", default=None)
    wwa_p.add_argument("--preview", action="store_true")
    wwa_p.add_argument("--still", type=int, default=None)
    wwa_p.add_argument("--music", default=None)
    wwa_p.add_argument("--vo", default=None)
    wwa_p.add_argument("--no-overwrite", action="store_true")
    wwa_p.set_defaults(func=cmd_web_wizard_ad)

    wwo_p = sub.add_parser("web-wizard-original")
    wwo_p.add_argument("--slug", default="web-wizard-original")
    wwo_p.add_argument("--accent", type=int, default=208, help="0=garnet, 208=sapphire, 153=emerald, 287=violet")
    wwo_p.add_argument("--logo", default=None)
    wwo_p.add_argument("--preview", action="store_true")
    wwo_p.add_argument("--still", type=int, default=None)
    wwo_p.add_argument("--music", default=None)
    wwo_p.add_argument("--vo", default=None)
    wwo_p.add_argument("--no-overwrite", action="store_true")
    wwo_p.set_defaults(func=cmd_web_wizard_original)

    rc_p = sub.add_parser("restaurant-crm")
    rc_p.add_argument("--slug", default="web-wizard-restaurant-crm")
    rc_p.add_argument("--accent", type=int, default=208)
    rc_p.add_argument("--logo", default=None)
    rc_p.add_argument("--preview", action="store_true")
    rc_p.add_argument("--still", type=int, default=None)
    rc_p.add_argument("--music", default=None)
    rc_p.add_argument("--vo", default=None)
    rc_p.add_argument("--no-overwrite", action="store_true")
    rc_p.set_defaults(func=cmd_restaurant_crm)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
