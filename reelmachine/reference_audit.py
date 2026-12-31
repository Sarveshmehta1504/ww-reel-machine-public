"""Sample local reference films and public Pinterest frames for visual review only."""
import argparse
import json
import html
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit


def identify(url):
    u = urlsplit(url)
    if u.scheme == "https" and u.netloc in {"www.instagram.com", "instagram.com"}:
        m = re.fullmatch(r"/(?:p|reel)/([\w-]+)/?", u.path)
        if m:
            return "instagram", m[1]
    if u.scheme == "https" and u.netloc in {"in.pinterest.com", "www.pinterest.com"}:
        m = re.fullmatch(r"/pin/(\d+)/?", u.path)
        if m:
            return "pinterest", m[1]
    raise ValueError("Unsupported reference URL")


def sample(url, cache, dest):
    kind, key = identify(url)
    source = cache / (key + ".mp4")
    origin = "local"
    if not source.is_file():
        if kind != "pinterest":
            raise FileNotFoundError("Need the local Instagram reference export")
        import requests
        page = requests.get(url, timeout=20, allow_redirects=False)
        if page.status_code != 200:
            raise ValueError("Pin unavailable")
        body = html.unescape(page.text).replace(r"\/", "/")
        match = re.search(r'https://v\d*\.pinimg\.com/videos/[a-zA-Z0-9/_.-]+\.mp4', body)
        if not match or key not in body[max(0, match.start()-12000):match.end()+12000]:
            raise ValueError("Could not associate a public video with this pin")
        source = match[0]
        origin = "public pin candidate, verify visually"
    sheet = dest / (key + ".jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(source), "-an",
                    "-vf", "fps=1/2:round=up,scale=108:192:force_original_aspect_ratio=decrease,pad=108:192:(ow-iw)/2:(oh-ih)/2,tile=8x2",
                    "-frames:v", "1", str(sheet)], check=True, capture_output=True, timeout=80)
    if not sheet.is_file() or not sheet.stat().st_size:
        raise ValueError("No frames decoded")
    return dict(origin=origin, sheet=sheet.name)


def live_lookup(url):
    """Keep public attribution and engagement labels only. Never save page HTML."""
    import requests
    from datetime import datetime, timezone
    from html.parser import HTMLParser
    result = {"checked": datetime.now(timezone.utc).isoformat()}
    identify(url)
    try:
        proc = subprocess.run(["agent-reach", "web", "read", url], capture_output=True,
                              text=True, timeout=70)
        payload = json.loads(proc.stdout)
        items = payload.get("items") or [{}]
        title = (items[0].get("title") or "").strip()
        code = (payload.get("error") or {}).get("code")
        result["reach"] = code or ("read" if payload.get("ok") and title else "empty")
        if title.casefold().startswith(("login •", "log in •", "sign in to", "login to instagram")):
            result["reach"] = "login page"
        if title:
            result["title"] = title.split(" on Instagram:")[0][:90]
        if code in {"NEED_LOGIN", "PLATFORM_BLOCKED", "RATE_LIMITED", "BUSY"}:
            result["stop"] = True
            return result
    except (OSError, subprocess.TimeoutExpired, ValueError):
        result["reach"] = "unavailable"
    if identify(url)[0] == "instagram":
        class Meta(HTMLParser):
            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if tag == "meta" and values.get("property") == "og:description":
                    hit = re.match(r"([\d.,KM]+) likes?, ([\d.,KM]+) comments? - ([\w.]+) ", values.get("content", ""), re.I)
                    if hit:
                        result.update(zip(("likes_display", "comments_display", "creator"), hit.groups()))
        try:
            page = requests.get(url, timeout=20, allow_redirects=False)
            result["http"] = page.status_code
            if page.status_code == 200:
                Meta().feed(page.text)
            elif page.status_code in (401, 403, 429):
                result["stop"] = True
        except requests.RequestException:
            result["http"] = "unavailable"
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("links", "cache", "destination"):
        p.add_argument(name, type=Path)
    p.add_argument("--live", action="store_true", help="Read public reference metadata with Agent Reach")
    args = p.parse_args()
    stopped = set()
    args.destination.mkdir(parents=True, exist_ok=True)
    rows = []
    for url in dict.fromkeys(args.links.read_text().splitlines()):
        if url.strip():
            row = {"url": url.split("?")[0]}
            try:
                kind, key = identify(row["url"])
                if args.live and kind not in stopped:
                    row["public"] = live_lookup(row["url"])
                    if row["public"].get("stop"):
                        stopped.add(kind)
                if kind in stopped and not (args.cache / (key + ".mp4")).exists():
                    raise PermissionError("Public access paused")
                row.update(sample(row["url"], args.cache, args.destination))
            except Exception as exc:
                row["error"] = type(exc).__name__
            rows.append(row)
    (args.destination / "sources.json").write_text(json.dumps(rows, indent=2))
    print(sum("sheet" in r for r in rows), "of", len(rows), "sampled")
    return int(not rows or any("error" in r for r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
