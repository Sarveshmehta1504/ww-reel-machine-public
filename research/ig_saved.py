#!/usr/bin/env python3
"""Calm, read-only Playwright ingestor for Instagram Saved Posts & Collections.

Rules:
- Never post, like, comment, or follow.
- Never print, log, or commit .ig_session.json.
- Stops immediately on login prompt, 2FA, security checkpoint, or CAPTCHA.
- Incremental checkpoints into research/research.db after every item.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
ROOT = RESEARCH_DIR.parent
if str(RESEARCH_DIR) not in sys.path:
    sys.path.insert(0, str(RESEARCH_DIR))

import db

SESSION_FILE = ROOT / ".ig_session.json"

BLOCK_MARKERS = (
    "/accounts/login",
    "/challenge/",
    "/checkpoint/",
    "two_factor",
    "captcha",
    "suspicious",
)


def _human_pause(min_s: float = 2.2, max_s: float = 4.8) -> None:
    time.sleep(random.uniform(min_s, max_s))


def _shortcode(url: str) -> str | None:
    m = re.search(r"/(?:p|reel|reels)/([A-Za-z0-9_-]+)", url)
    return m.group(1) if m else None


def _export_cookies_txt(dest: Path) -> Path | None:
    if not SESSION_FILE.exists():
        return None
    data = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
    lines = ["# Netscape HTTP Cookie File"]
    for c in data.get("cookies", []):
        dom = c.get("domain", "")
        sub = "TRUE" if dom.startswith(".") else "FALSE"
        path = c.get("path", "/")
        sec = "TRUE" if c.get("secure") else "FALSE"
        exp = str(int(c.get("expires", 0) or 0))
        lines.append(f"{dom}\t{sub}\t{path}\t{sec}\t{exp}\t{c.get('name', '')}\t{c.get('value', '')}")
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return dest


def _check_blocked(page) -> str | None:
    url = (page.url or "").lower()
    for marker in BLOCK_MARKERS:
        if marker in url:
            return f"Blocked/auth URL detected: {page.url}"
    try:
        body_text = (page.inner_text("body") or "")[:1200].lower()
    except Exception:
        body_text = ""
    for phrase in (
        "log in to continue",
        "confirm it's you",
        "enter the code",
        "try again later",
        "unusual login",
        "please wait a few minutes",
    ):
        if phrase in body_text:
            return f"Instagram prompt detected: '{phrase}'"
    return None


def _download_reel(url: str, shortcode: str) -> Path | None:
    db.INBOX_REELS_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = db.INBOX_REELS_DIR / f"ig_{shortcode}.mp4"
    if out_mp4.exists() and out_mp4.stat().st_size > 50_000:
        return out_mp4

    with tempfile.TemporaryDirectory() as tmp:
        ck = _export_cookies_txt(Path(tmp) / "cookies.txt")
        cmd = [
            "yt-dlp",
            "--no-check-certificates",
            "--no-warnings",
            "-f", "bv*[height<=1280]+ba/b[height<=1280]/b",
            "--merge-output-format", "mp4",
            "-o", str(out_mp4),
        ]
        if ck:
            cmd.extend(["--cookies", str(ck)])
        cmd.append(url)
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        if r.returncode == 0 and out_mp4.exists() and out_mp4.stat().st_size > 50_000:
            return out_mp4
    return None


def _detect_username(page) -> str | None:
    """Detect logged-in Instagram username from the profile link in the nav bar."""
    try:
        page.goto("https://www.instagram.com/", wait_until="domcontentloaded", timeout=45_000)
        _human_pause(2.5, 4.0)
        if _check_blocked(page):
            return None
        uname = page.evaluate("""() => {
            const skip = new Set(['explore', 'reels', 'direct', 'accounts', 'stories', 'p', 'reel', 'saved', '']);
            for (const a of document.querySelectorAll('nav a[href^="/"], a[role="link"][href^="/"]')) {
                const h = (a.getAttribute('href') || '').split('?')[0].replace(/^\\/+|\\/+$/g, '');
                if (h && !h.includes('/') && !skip.has(h.toLowerCase())) {
                    const txt = (a.innerText || '').trim().toLowerCase();
                    if (txt === 'profile' || a.querySelector('img[alt*="profile picture" i]')) return h;
                }
            }
            return null;
        }""")
        return uname
    except Exception:
        return None


def ingest_saved(max_items: int = 20, scroll_rounds: int = 4, download: bool = True, headless: bool = True, username: str | None = None) -> dict[str, object]:
    if not SESSION_FILE.exists():
        return {
            "ok": False,
            "blocked": True,
            "reason": "Missing .ig_session.json. Run `python3 ig_research.py login` to log in manually.",
            "saved_count": 0,
        }

    from playwright.sync_api import sync_playwright

    conn = db.get_conn()
    saved_items: list[dict[str, object]] = []
    seen_codes: set[str] = set()
    blocked_reason: str | None = None

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        ctx = browser.new_context(
            storage_state=str(SESSION_FILE),
            viewport={"width": 1280, "height": 900},
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
            ),
        )
        page = ctx.new_page()

        uname = username or _detect_username(page) or "followkar.ai"
        saved_root = f"https://www.instagram.com/{uname}/saved/"
        all_posts_url = f"https://www.instagram.com/{uname}/saved/all-posts/"

        # 1. Visit Saved Collections overview first (calm human pace)
        collections: list[tuple[str, str]] = [("All Posts", all_posts_url)]
        page.goto(saved_root, wait_until="domcontentloaded", timeout=45_000)
        _human_pause(3.0, 5.0)
        blocked_reason = _check_blocked(page)
        if blocked_reason:
            browser.close()
            return {"ok": False, "blocked": True, "reason": blocked_reason, "saved_count": 0, "username": uname}

        try:
            col_links = page.evaluate("""() => {
                const out = [];
                for (const a of document.querySelectorAll('a[href*="/saved/"]')) {
                    const href = a.href || '';
                    const txt = (a.innerText || '').trim().split('\\n')[0];
                    if (href.includes('/saved/') && !href.endsWith('/saved/') && !href.includes('/all-posts/')) {
                        out.push([txt || 'Collection', href]);
                    }
                }
                return out;
            }""")
            for name, href in col_links[:6]:
                if all(h != href for _, h in collections):
                    collections.append((name, href))
        except Exception:
            pass

        # 2. Step through each collection slowly and checkpoint every post
        order_idx = 0
        for col_name, col_url in collections:
            if len(saved_items) >= max_items:
                break
            page.goto(col_url, wait_until="domcontentloaded", timeout=45_000)
            _human_pause(2.5, 4.5)
            blocked_reason = _check_blocked(page)
            if blocked_reason:
                break

            for _ in range(scroll_rounds):
                links = page.evaluate("""() => {
                    const out = [];
                    for (const a of document.querySelectorAll('a[href*="/p/"], a[href*="/reel/"]')) {
                        const href = a.href.split('?')[0];
                        const img = a.querySelector('img');
                        const alt = img ? (img.getAttribute('alt') || '') : '';
                        out.push({ url: href, alt });
                    }
                    return out;
                }""")
                for item in links:
                    url = item["url"]
                    code = _shortcode(url)
                    if not code or code in seen_codes:
                        continue
                    seen_codes.add(code)
                    order_idx += 1
                    is_reel = "/reel/" in url
                    hashtags = re.findall(r"#([A-Za-z0-9_]+)", item.get("alt") or "")
                    post_id = db.upsert_post(
                        conn,
                        source="ig_saved",
                        platform="instagram",
                        url=url,
                        shortcode=f"ig_{code}",
                        collection_name=col_name,
                        caption=item.get("alt") or "",
                        hashtags=hashtags,
                        post_type="reel" if is_reel else "post",
                        saved_order=order_idx,
                        status="discovered",
                    )
                    saved_items.append({"post_id": post_id, "shortcode": f"ig_{code}", "url": url, "collection": col_name})
                    if len(saved_items) >= max_items:
                        break

                if len(saved_items) >= max_items:
                    break
                page.mouse.wheel(0, random.randint(550, 900))
                _human_pause(2.0, 4.0)

        # 3. Calmly visit up to 10 individual posts to enrich creator handle + caption + download reel
        for entry in saved_items[:10]:
            if blocked_reason:
                break
            try:
                page.goto(str(entry["url"]), wait_until="domcontentloaded", timeout=45_000)
                _human_pause(2.5, 4.5)
                blocked_reason = _check_blocked(page)
                if blocked_reason:
                    break
                meta = page.evaluate("""() => {
                    const g = (sel) => document.querySelector(sel)?.getAttribute('content') || '';
                    const desc = g('meta[property="og:description"]') || g('meta[name="description"]');
                    const title = g('meta[property="og:title"]') || document.title || '';
                    let handle = '';
                    const a = document.querySelector('header a[href^="/"]');
                    if (a) handle = (a.getAttribute('href') || '').replace(/\\//g, '');
                    return { desc, title, handle };
                }""")
                caption = meta.get("desc") or ""
                handle = meta.get("handle") or ""
                hashtags = re.findall(r"#([A-Za-z0-9_]+)", caption)
                vid_path = _download_reel(str(entry["url"]), str(entry["shortcode"]).replace("ig_", "")) if download else None
                db.upsert_post(
                    conn,
                    shortcode=entry["shortcode"],
                    creator_handle=handle or None,
                    title=meta.get("title") or None,
                    caption=caption or None,
                    hashtags=hashtags or None,
                    video_path=str(vid_path) if vid_path else None,
                    status="downloaded" if vid_path else "enriched",
                )
            except Exception:
                continue

        browser.close()

    return {
        "ok": blocked_reason is None,
        "blocked": blocked_reason is not None,
        "reason": blocked_reason,
        "username": uname,
        "saved_count": len(saved_items),
        "db_path": str(db.DB_PATH),
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Calm Instagram Saved Posts & Collections ingestor")
    p.add_argument("--username", default="followkar.ai")
    p.add_argument("--max-items", type=int, default=20)
    p.add_argument("--scroll-rounds", type=int, default=4)
    p.add_argument("--no-download", action="store_true")
    p.add_argument("--headed", action="store_true")
    args = p.parse_args()
    res = ingest_saved(
        max_items=args.max_items,
        scroll_rounds=args.scroll_rounds,
        download=not args.no_download,
        headless=not args.headed,
        username=args.username,
    )
    print(json.dumps(res, indent=2))
    if res.get("blocked"):
        sys.exit(2)


if __name__ == "__main__":
    main()
