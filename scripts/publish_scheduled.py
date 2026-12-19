#!/usr/bin/env python3
"""Publish due scheduled reels from research.db (schedule_queue) and notify Telegram."""
from __future__ import annotations

import datetime
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from reelmachine import approve, posting
from reelmachine.util import load_env, read_json

DB_PATH = ROOT / "research" / "research.db"


def main() -> int:
    load_env()
    if not DB_PATH.exists():
        return 0
    now = datetime.datetime.now().astimezone()
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM schedule_queue WHERE status = 'queued'").fetchall()
    for r in rows:
        pub_raw = r["publish_at"] or ""
        try:
            pub_dt = datetime.datetime.fromisoformat(pub_raw)
            if pub_dt.tzinfo is None:
                pub_dt = pub_dt.replace(tzinfo=now.tzinfo)
        except Exception:
            continue
        if pub_dt > now:
            continue
        bundle = Path(r["bundle_dir"] or "")
        if not bundle.is_absolute():
            bundle = ROOT / bundle
        mp4 = bundle / "final.mp4"
        if not mp4.exists():
            continue
        sc = read_json(bundle / "script.json", {}) or {}
        cap_body = (sc.get("caption") or sc.get("title") or "").strip()
        tags = " ".join((sc.get("hashtags") or [])[:5])
        full_caption = f"{cap_body}\n\n{tags}".strip() if tags else cap_body
        cov = bundle / "cover.jpg"
        try:
            res = posting.publish(
                r["client"],
                now.date().isoformat(),
                int(r["id"]),
                None,
                full_caption,
                {"status": "approved"},
                video_path=str(mp4),
                cover_path=str(cov) if cov.exists() else None,
                run_dir=str(bundle),
                trial=False,
            )
            conn.execute("UPDATE schedule_queue SET status = 'published' WHERE id = ?", (r["id"],))
            conn.commit()
            mid = res.get("media_id") if isinstance(res, dict) else str(res)
            link = res.get("permalink", "") if isinstance(res, dict) else ""
            approve.notify(
                f"SCHEDULED REEL PUBLISHED to @followkar.ai!\n"
                f"Concept: {r['concept']}\n"
                f"Media ID: {mid}\n"
                f"Link: {link or '(processing on IG)'}"
            )
        except Exception as e:
            approve.notify(f"Scheduled publish failed ({r['concept']}): {approve.redact(e)}")
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
