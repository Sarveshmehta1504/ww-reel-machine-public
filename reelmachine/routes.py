"""Phase B - Route catalog & live doctor health checks (config/routes.json)."""
from __future__ import annotations

import importlib
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .util import ROOT

DEFAULT_ROUTES_PATH = ROOT / "config" / "routes.json"


def load_routes(path: Path | None = None) -> list[dict[str, Any]]:
    """Load route definitions R1..R9 from config/routes.json."""
    p = path or DEFAULT_ROUTES_PATH
    data = json.loads(p.read_text(encoding="utf-8"))
    return list(data.get("routes", []))


def _check_files_and_bins(spec: dict[str, Any], root: Path) -> tuple[bool, str]:
    for rel in spec.get("required_files", []):
        if not (root / rel).exists():
            return False, f"missing file: {rel}"
    for b in spec.get("required_bins", []):
        if not shutil.which(b):
            return False, f"missing binary: {b}"
    for mod in spec.get("required_modules", []):
        try:
            importlib.import_module(mod)
        except Exception as e:
            return False, f"missing module {mod}: {e}"
    return True, "all files, binaries, and modules present"


def _check_cli_doctor(spec: dict[str, Any], root: Path, timeout: int = 20) -> tuple[bool, str]:
    cmd = list(spec.get("cmd", []))
    if not cmd:
        return False, "missing doctor command"
    try:
        res = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True, timeout=timeout)
    except Exception as e:
        return False, f"doctor execution failed: {e}"
    if res.returncode != 0:
        err = (res.stderr or res.stdout or "").strip().splitlines()[-1:] or ["non-zero exit"]
        return False, f"doctor exited {res.returncode}: {err[0]}"
    out = (res.stdout or "").strip()
    if out.startswith("{"):
        try:
            payload = json.loads(out)
            for flag in ("ok", "kit_present", "node_ok", "chrome_ok", "ffmpeg", "ffprobe", "boris_dir_present"):
                if flag in payload and not payload[flag]:
                    return False, f"doctor reported {flag}=false"
        except json.JSONDecodeError:
            pass
    return True, "doctor check passed"


def check_route(route: dict[str, Any], root: Path | None = None, timeout: int = 20) -> dict[str, Any]:
    """Run live health check for a single route; returns route copy with status + reason."""
    base = root or ROOT
    spec = route.get("check") or {}
    ctype = spec.get("type", "files_and_bins")

    if ctype == "files_and_bins":
        ok, reason = _check_files_and_bins(spec, base)
    elif ctype == "cli_doctor":
        ok, reason = _check_cli_doctor(spec, base, timeout=timeout)
    else:
        ok, reason = False, f"unknown check type: {ctype}"

    return {
        **route,
        "status": "available" if ok else "unavailable",
        "reason": reason,
    }


def check_all_routes(path: Path | None = None, root: Path | None = None, timeout: int = 20) -> dict[str, Any]:
    """Run health checks across all routes in config/routes.json."""
    routes = load_routes(path)
    checked = [check_route(r, root=root, timeout=timeout) for r in routes]
    available = [r["id"] for r in checked if r["status"] == "available"]
    unavailable = [r["id"] for r in checked if r["status"] != "available"]
    return {
        "ok": True,
        "total": len(checked),
        "available_count": len(available),
        "unavailable_count": len(unavailable),
        "available": available,
        "unavailable": unavailable,
        "routes": checked,
    }
