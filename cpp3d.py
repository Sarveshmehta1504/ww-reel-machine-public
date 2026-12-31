#!/usr/bin/env python3
"""Unified CLI for Route R10 (cpp_3d): C++20 3D Reels via cpp-3d-styles + ElevenLabs Web only.

Commands:
  python3 cpp3d.py doctor
  python3 cpp3d.py styles <query>
  python3 cpp3d.py render-steamed [--voice "Ayush M"] [--account 1] [--force-audio]
  python3 cpp3d.py build-15 [--only <slug>] [--workers 4]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CPP_REPO = ROOT / "cpp-3d-styles"


def cmd_doctor(_args: argparse.Namespace) -> None:
    from eleven_web import saved_accounts
    checks = {
        "cpp_3d_styles_repo": (CPP_REPO / "styles.py").is_file(),
        "steamed_episode_cpp": (ROOT / "runs" / "cpp3d_steamed" / "steamed_episode.cpp").is_file(),
        "eleven_web_py": (ROOT / "eleven_web.py").is_file(),
        "eleven_web_session": bool(saved_accounts()),
        "clang++": bool(shutil.which("clang++")),
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "ffprobe": bool(shutil.which("ffprobe")),
        "pil": importlib.util.find_spec("PIL") is not None,
        "numpy": importlib.util.find_spec("numpy") is not None,
    }
    ok = all(checks.values())
    print(json.dumps({"ok": ok, "route": "R10", "adapter": "cpp_3d", "checks": checks}, indent=2))
    if not ok:
        sys.exit(1)


def cmd_styles(args: argparse.Namespace) -> None:
    r = subprocess.run(
        ["python3", str(CPP_REPO / "styles.py"), "find", args.query],
        cwd=str(CPP_REPO),
        check=False,
    )
    sys.exit(r.returncode)


def cmd_render_steamed(args: argparse.Namespace) -> None:
    cmd = [
        "python3",
        str(ROOT / "scripts" / "build_steamed_episode.py"),
        "--voice", args.voice,
    ]
    if args.account is not None:
        cmd.extend(["--account", str(args.account)])
    if args.force_audio:
        cmd.append("--force-audio")
    r = subprocess.run(cmd, cwd=str(ROOT), check=False)
    sys.exit(r.returncode)


def cmd_build_15(args: argparse.Namespace) -> None:
    cmd = ["python3", str(ROOT / "scripts" / "build_cpp3d_15_reels.py"), "--workers", str(args.workers)]
    if args.only:
        cmd.extend(["--only", args.only])
    r = subprocess.run(cmd, cwd=str(ROOT), check=False)
    sys.exit(r.returncode)


def main() -> None:
    p = argparse.ArgumentParser(description="Route R10: C++20 3D Reels CLI (ElevenLabs Web only)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor").set_defaults(func=cmd_doctor)

    sp_styles = sub.add_parser("styles")
    sp_styles.add_argument("query", help="Visual look query for cpp-3d-styles")
    sp_styles.set_defaults(func=cmd_styles)

    sp_steamed = sub.add_parser("render-steamed")
    sp_steamed.add_argument("--voice", default="Ayush M", help="ElevenLabs Web voice name")
    sp_steamed.add_argument("--account", type=int, choices=[1, 2, 3], help="Pin the ElevenLabs Web account (default: automatic)")
    sp_steamed.add_argument("--force-audio", action="store_true", help="Regenerate ElevenLabs Web audio even if cached")
    sp_steamed.set_defaults(func=cmd_render_steamed)

    sp_b15 = sub.add_parser("build-15")
    sp_b15.add_argument("--only", help="Single creator slug")
    sp_b15.add_argument("--workers", type=int, default=4)
    sp_b15.set_defaults(func=cmd_build_15)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
