#!/usr/bin/env python3
"""Viral reel & Shorts research using agent-reach + yt-dlp (zero paid API keys).

Niches:
- Indian small business
- Business failures
- History mysteries
- Gujarati / Hindi business & storytelling
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import re
import statistics
import subprocess
import sys
from pathlib import Path

import certifi

RESEARCH_DIR = Path(__file__).resolve().parent
ROOT = RESEARCH_DIR.parent
if str(RESEARCH_DIR) not in sys.path:
    sys.path.insert(0, str(RESEARCH_DIR))

import db

DEFAULT_QUERIES: list[tuple[str, str]] = [
    ("indian_small_business", "indian small business website marketing"),
    ("business_failures", "why nokia failed business case study hindi"),
    ("history_mysteries", "dark history mystery india unsolved"),
    ("gujarati_hindi", "gujarati business tips dhandho"),
]


def _ytdlp_env() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("SSL_CERT_FILE", certifi.where())
    env.setdefault("REQUESTS_CA_BUNDLE", certifi.where())
    return env


def _agent_reach_web_shorts(query: str, limit: int = 8) -> list[dict]:
    r = subprocess.run(
        ["agent-reach", "web", "search", f"site:youtube.com/shorts {query}", "--limit", str(limit)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if r.returncode != 0:
        return []
    try:
        payload = json.loads(r.stdout)
    except Exception:
        return []
    items = payload.get("items") or []
    out = []
    for it in items:
        u = it.get("url") or ""
        m = re.search(r"/shorts/([A-Za-z0-9_-]+)", u)
        if m:
            out.append({"id": m.group(1), "url": u, "title": it.get("title") or "", "channel": it.get("author") or ""})
    return out


def _ytdlp_search(query: str, limit: int = 8) -> list[dict]:
    r = subprocess.run(
        [
            "yt-dlp",
            "--no-check-certificates",
            f"ytsearch{limit}:{query} shorts",
            "--dump-json",
            "--flat-playlist",
            "--no-warnings",
        ],
        env=_ytdlp_env(),
        capture_output=True,
        text=True,
        timeout=90,
    )
    if r.returncode != 0:
        return []
    items = []
    for line in r.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            items.append(json.loads(line))
        except Exception:
            continue
    return items


def _ytdlp_info(url: str) -> dict | None:
    r = subprocess.run(
        ["yt-dlp", "--no-check-certificates", "--dump-json", "--no-warnings", "--skip-download", url],
        env=_ytdlp_env(),
        capture_output=True,
        text=True,
        timeout=60,
    )
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return None


def _download_video(url: str, shortcode: str) -> Path | None:
    db.INBOX_REELS_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = db.INBOX_REELS_DIR / f"{shortcode}.mp4"
    if out_mp4.exists() and out_mp4.stat().st_size > 50_000:
        return out_mp4
    r = subprocess.run(
        [
            "yt-dlp",
            "--no-check-certificates",
            "--no-warnings",
            "-f", "bv*[height<=1280]+ba/b[height<=1280]/b",
            "--merge-output-format", "mp4",
            "-o", str(out_mp4),
            url,
        ],
        env=_ytdlp_env(),
        capture_output=True,
        text=True,
        timeout=120,
    )
    if r.returncode == 0 and out_mp4.exists() and out_mp4.stat().st_size > 50_000:
        return out_mp4
    return None


def _recency_weight(upload_date: str | None) -> float:
    if not upload_date or len(upload_date) != 8:
        return 0.8
    try:
        dt = datetime.datetime.strptime(upload_date, "%Y%m%d").date()
        days = max(1, (datetime.date.today() - dt).days)
        return round(max(0.4, min(1.5, 1.5 - math.log10(days) * 0.35)), 3)
    except Exception:
        return 0.8


def collect_viral(limit_per_query: int = 6, download_top: int = 8) -> dict[str, object]:
    conn = db.get_conn()
    candidates: list[dict] = []

    for niche, query in DEFAULT_QUERIES:
        raw_items = _agent_reach_web_shorts(query, limit=limit_per_query)
        if not raw_items:
            raw_items = _ytdlp_search(query, limit=limit_per_query)

        enriched: list[dict] = []
        for item in raw_items[:limit_per_query]:
            vid_id = item.get("id") or ""
            url = item.get("url") or item.get("webpage_url") or (f"https://www.youtube.com/watch?v={vid_id}" if vid_id else "")
            if not url:
                continue
            info = _ytdlp_info(url) or item
            dur = info.get("duration") or 0
            # Focus on short-form (<= 95s)
            if dur and dur > 95:
                continue
            views = int(info.get("view_count") or 0)
            likes = int(info.get("like_count") or 0)
            handle = info.get("channel") or info.get("uploader") or ""
            title = info.get("title") or ""
            desc = info.get("description") or ""
            upload_date = info.get("upload_date")
            enriched.append({
                "niche": niche,
                "url": url,
                "shortcode": f"yt_{info.get('id') or vid_id}",
                "creator_handle": handle,
                "title": title,
                "caption": desc[:1000],
                "view_count": views,
                "like_count": likes,
                "upload_date": upload_date,
                "raw": info,
            })

        view_vals = [x["view_count"] for x in enriched if x["view_count"] > 0]
        median_views = int(max(1000, statistics.median(view_vals))) if view_vals else 1000
        for row in enriched:
            rw = _recency_weight(row["upload_date"])
            score = round((row["view_count"] / median_views) * rw, 3)
            row["account_median"] = median_views
            row["outlier_score"] = score
            post_id = db.upsert_post(
                conn,
                source="viral_research",
                platform="youtube",
                url=row["url"],
                shortcode=row["shortcode"],
                creator_handle=row["creator_handle"],
                title=row["title"],
                caption=row["caption"],
                post_type="short",
                view_count=row["view_count"],
                like_count=row["like_count"],
                account_median=median_views,
                outlier_score=score,
                niche=niche,
                status="ranked",
                raw_json={"query": query, "upload_date": row["upload_date"]},
            )
            row["post_id"] = post_id
            candidates.append(row)

    candidates.sort(key=lambda x: x["outlier_score"], reverse=True)
    downloaded = 0
    for row in candidates[:download_top]:
        vid = _download_video(row["url"], row["shortcode"])
        if vid:
            db.upsert_post(conn, shortcode=row["shortcode"], video_path=str(vid), status="downloaded")
            downloaded += 1

    return {
        "ok": True,
        "collected": len(candidates),
        "downloaded": downloaded,
        "top_5": [
            {"post_id": r["post_id"], "niche": r["niche"], "outlier_score": r["outlier_score"], "views": r["view_count"], "title": r["title"][:70]}
            for r in candidates[:5]
        ],
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Collect viral shorts/reels via agent-reach + yt-dlp")
    p.add_argument("--limit", type=int, default=6)
    p.add_argument("--download-top", type=int, default=8)
    args = p.parse_args()
    res = collect_viral(limit_per_query=args.limit, download_top=args.download_top)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
