#!/usr/bin/env python3
"""Optional Meta Business Suite CSV/JSON performance export ingestor."""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
ROOT = RESEARCH_DIR.parent
if str(RESEARCH_DIR) not in sys.path:
    sys.path.insert(0, str(RESEARCH_DIR))

import db


def _to_int(val: object) -> int | None:
    if val is None or val == "":
        return None
    s = re.sub(r"[^0-9.-]", "", str(val))
    return int(float(s)) if s else None


def _to_float(val: object) -> float | None:
    if val is None or val == "":
        return None
    s = re.sub(r"[^0-9.-]", "", str(val))
    return float(s) if s else None


def _shortcode(url: str) -> str | None:
    m = re.search(r"/(?:p|reel|reels)/([A-Za-z0-9_-]+)", url or "")
    return m.group(1) if m else None


def ingest_inbox() -> dict[str, object]:
    conn = db.get_conn()
    db.INBOX_DIR.mkdir(parents=True, exist_ok=True)
    imported = 0
    files: list[str] = []

    for f in sorted(db.INBOX_DIR.iterdir()):
        if not f.is_file() or f.suffix.lower() not in (".csv", ".json"):
            continue
        files.append(f.name)
        rows: list[dict] = []
        if f.suffix.lower() == ".csv":
            with f.open("r", encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.DictReader(fh))
        else:
            raw = json.loads(f.read_text(encoding="utf-8"))
            rows = raw if isinstance(raw, list) else raw.get("posts", raw.get("data", []))

        for r in rows:
            norm = {str(k).strip().lower(): v for k, v in r.items()}
            url = str(norm.get("permalink") or norm.get("url") or norm.get("post url") or "")
            conn.execute(
                """
                INSERT INTO account_performance
                    (source_file, post_url, shortcode, caption, published_at, views, reach, likes, comments, shares, saves, avg_watch_sec)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f.name,
                    url or None,
                    _shortcode(url) or norm.get("shortcode"),
                    norm.get("description") or norm.get("caption") or norm.get("title"),
                    norm.get("publish time") or norm.get("published_at") or norm.get("date"),
                    _to_int(norm.get("views") or norm.get("plays") or norm.get("impressions")),
                    _to_int(norm.get("reach") or norm.get("accounts reached")),
                    _to_int(norm.get("likes") or norm.get("reactions")),
                    _to_int(norm.get("comments")),
                    _to_int(norm.get("shares")),
                    _to_int(norm.get("saves")),
                    _to_float(norm.get("average watch time") or norm.get("avg_watch_sec")),
                ),
            )
            imported += 1

    conn.commit()
    return {"ok": True, "files": files, "imported": imported}


if __name__ == "__main__":
    print(json.dumps(ingest_inbox(), indent=2))
