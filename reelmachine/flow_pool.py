"""Google Flow account pool, credit/cooldown tracking, and doctor health check."""
from __future__ import annotations

import json
import os
import time
import urllib.request
from pathlib import Path
from typing import Any

from . import watermark
from .util import ROOT, read_json, write_json

POOL_STATE_PATH = ROOT / "data" / "flow_pool_state.json"
DEFAULT_ACCOUNTS = [
    {"id": "acc1", "cdp_url": "http://127.0.0.1:9333", "studio_url": "http://127.0.0.1:8787"},
    {"id": "acc2", "cdp_url": "http://127.0.0.1:9402", "studio_url": "http://127.0.0.1:8788"},
]
MAX_FLOW_CLIPS_PER_REEL = int(os.environ.get("MAX_FLOW_CLIPS_PER_REEL", "5"))
DEFAULT_COOLDOWN_SEC = 1800
FALLBACK_ROUTES = ("R2", "R4", "R3")


class FlowFallbackRequired(RuntimeError):
    """Raised when Flow hits cooldown, out-of-credits, login, or CAPTCHA."""

    def __init__(self, reason: str, fallback_routes: tuple[str, ...] = FALLBACK_ROUTES):
        super().__init__(reason)
        self.reason = reason
        self.fallback_routes = fallback_routes


def _probe_http(url: str, timeout: float = 1.5) -> bool:
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        req = urllib.request.Request(url, method="GET")
        with opener.open(req, timeout=timeout) as resp:
            return 200 <= resp.status < 400
    except Exception:
        return False


def load_accounts() -> list[dict[str, Any]]:
    """Return configured Flow accounts (without ever reading or exposing tokens)."""
    cfg_path = ROOT / "config" / "flow_accounts.json"
    if cfg_path.exists():
        data = read_json(cfg_path, {}) or {}
        if isinstance(data, dict) and data.get("accounts"):
            return list(data["accounts"])
    return list(DEFAULT_ACCOUNTS)


def load_pool_state(path: Path | None = None) -> dict[str, Any]:
    return read_json(path or POOL_STATE_PATH, {"accounts": {}}) or {"accounts": {}}


def save_pool_state(state: dict[str, Any], path: Path | None = None) -> None:
    write_json(path or POOL_STATE_PATH, state)


def mark_cooldown(account_id: str, reason: str, seconds: int = DEFAULT_COOLDOWN_SEC, path: Path | None = None) -> None:
    state = load_pool_state(path)
    acc = state.setdefault("accounts", {}).setdefault(account_id, {})
    acc["cooldown_until"] = time.time() + max(60, int(seconds))
    acc["last_reason"] = reason
    save_pool_state(state, path)


def pick_available_account(min_credits: int = 1, state_path: Path | None = None) -> dict[str, Any]:
    """Select first reachable, non-cooldown Flow account, or raise FlowFallbackRequired."""
    now = time.time()
    state = load_pool_state(state_path)
    accounts = load_accounts()
    for acc in accounts:
        aid = acc["id"]
        st = (state.get("accounts") or {}).get(aid, {})
        if st.get("cooldown_until", 0) > now:
            continue
        credits_known = st.get("credits")
        if credits_known is not None and credits_known < min_credits:
            continue
        cdp_ok = _probe_http(f"{acc['cdp_url'].rstrip('/')}/json/version")
        studio_ok = _probe_http(f"{acc['studio_url'].rstrip('/')}/api/health")
        if cdp_ok or studio_ok:
            return {**acc, "cdp_ok": cdp_ok, "studio_ok": studio_ok}
    raise FlowFallbackRequired("No reachable, non-cooldown Google Flow account available.")


def health_check() -> dict[str, Any]:
    """Doctor check for R7 flow_agent: requires BOTH Flow session reachability and watermark remover."""
    wm = watermark.health_check()
    accounts = load_accounts()
    reachable = []
    for acc in accounts:
        cdp_ok = _probe_http(f"{acc['cdp_url'].rstrip('/')}/json/version")
        studio_ok = _probe_http(f"{acc['studio_url'].rstrip('/')}/api/health")
        if cdp_ok or studio_ok:
            reachable.append({"id": acc["id"], "cdp_ok": cdp_ok, "studio_ok": studio_ok})

    ok = bool(wm.get("ok") and reachable)
    return {
        "ok": ok,
        "watermark_ok": bool(wm.get("ok")),
        "watermark": wm,
        "reachable_accounts": reachable,
        "max_clips_per_reel": MAX_FLOW_CLIPS_PER_REEL,
        "fallback_routes": list(FALLBACK_ROUTES),
    }


def main(argv=None) -> int:
    info = health_check()
    print(json.dumps(info, indent=2))
    return 0 if info["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
