"""Global reel output naming convention for ww-reel-machine.

Format:
  - Client reel:  <client_slug>_reel_<N>.mp4          (or <client_slug>_reel_<N>_r<R>.mp4 on revision)
  - Generic reel: <title_slug>_reel_<N>.mp4           (or <title_slug>_reel_<N>_r<R>.mp4 on revision)

Revision suffix (_r1, _r2, ...) is only appended when revision >= 1 is explicitly requested.
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTER_PATH = ROOT / "data" / "reel_counter.json"


def slugify(value: str, fallback: str = "reel") -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", (value or "").strip().lower()).strip("-")
    return s or fallback


def _load_counters() -> dict[str, int]:
    if not COUNTER_PATH.exists():
        return {}
    try:
        data = json.loads(COUNTER_PATH.read_text(encoding="utf-8"))
        return {str(k): int(v) for k, v in data.items()} if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_counters(data: dict[str, int]) -> None:
    COUNTER_PATH.parent.mkdir(parents=True, exist_ok=True)
    COUNTER_PATH.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def owner_key(client: str | None = None, title: str | None = None) -> str:
    if client and str(client).strip():
        return slugify(str(client), fallback="client")
    if title and str(title).strip():
        return slugify(str(title), fallback="generic")
    return "generic"


def next_reel_number(client: str | None = None, title: str | None = None) -> int:
    key = owner_key(client=client, title=title)
    counters = _load_counters()
    n = counters.get(key, 0) + 1
    counters[key] = n
    _save_counters(counters)
    return n


def current_reel_number(client: str | None = None, title: str | None = None) -> int:
    key = owner_key(client=client, title=title)
    counters = _load_counters()
    return max(1, counters.get(key, 1))


def build_reel_filename(
    client: str | None = None,
    title: str | None = None,
    reel_number: int | None = None,
    revision: int | None = None,
    ext: str = "mp4",
) -> str:
    owner = owner_key(client=client, title=title)
    if reel_number is None:
        reel_number = current_reel_number(client=client, title=title) if (revision and int(revision) >= 1) else next_reel_number(client=client, title=title)
    rev_part = f"_r{int(revision)}" if (revision is not None and int(revision) >= 1) else ""
    clean_ext = ext.lstrip(".") or "mp4"
    return f"{owner}_reel_{int(reel_number)}{rev_part}.{clean_ext}"


def rename_output_video(
    src_path: Path,
    client: str | None = None,
    title: str | None = None,
    reel_number: int | None = None,
    revision: int | None = None,
) -> Path:
    src = Path(src_path)
    if not src.exists():
        raise FileNotFoundError(f"Video not found for renaming: {src}")
    fname = build_reel_filename(
        client=client,
        title=title,
        reel_number=reel_number,
        revision=revision,
        ext=src.suffix or "mp4",
    )
    dest = src.with_name(fname)
    if src.resolve() != dest.resolve():
        shutil.move(str(src), str(dest))
    return dest


def resolve_run_video(run_dir: Path) -> Path | None:
    """Return the named reel MP4 in run_dir (highest revision if multiple), or legacy final.mp4."""
    d = Path(run_dir)
    if not d.exists():
        return None
    candidates = sorted(d.glob("*_reel_*.mp4"))
    if candidates:
        def _sort_key(p: Path) -> tuple[int, int, float]:
            m = re.search(r"_reel_(\d+)(?:_r(\d+))?\.mp4$", p.name)
            rnum = int(m.group(1)) if m else 0
            rev = int(m.group(2)) if (m and m.group(2)) else 0
            return (rnum, rev, p.stat().st_mtime)
        candidates.sort(key=_sort_key, reverse=True)
        return candidates[0]
    legacy = d / "final.mp4"
    return legacy if legacy.exists() else None
