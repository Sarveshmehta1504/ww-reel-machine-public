#!/usr/bin/env python3
"""Playwright-based Instagram Reel Discovery & Downloader for Web Wizard Research.
- Works on public Instagram reel URLs even without login (intercepts video/mp4 or og:video).
- Supports one-time `login` command to save `.ig_session.json` for full hashtag/profile reel discovery.
- Read-only: never likes, comments, follows, or posts.
"""
import re, sys, json, time, pathlib, argparse, datetime, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
REFS = ROOT / 'references'
SESSION_FILE = ROOT / '.ig_session.json'


def ig_login():
    """Open a visible Chromium window so you can log in to Instagram once; saves .ig_session.json."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        ctx = browser.new_context(viewport={'width': 1280, 'height': 900})
        page = ctx.new_page()
        page.goto('https://www.instagram.com/accounts/login/', wait_until='domcontentloaded')
        print('Log in to Instagram in the opened browser window. Waiting up to 180s for session...')
        deadline = time.time() + 180
        while time.time() < deadline:
            cookies = {c['name']: c['value'] for c in ctx.cookies()}
            if cookies.get('sessionid'):
                ctx.storage_state(path=str(SESSION_FILE))
                print(f'Instagram session saved to {SESSION_FILE}')
                browser.close()
                return True
            time.sleep(2)
        browser.close()
        raise RuntimeError('Timed out waiting for Instagram login (no sessionid cookie).')


def _shortcode(url):
    m = re.search(r'/(?:p|reel|reels)/([A-Za-z0-9_-]+)', url)
    return m.group(1) if m else f'ig_{abs(hash(url)) % 1000000}'


def _export_cookies_txt(cookie_path):
    """Convert .ig_session.json cookies to Netscape cookies.txt for yt-dlp."""
    if not SESSION_FILE.exists():
        return None
    data = json.loads(SESSION_FILE.read_text())
    lines = ['# Netscape HTTP Cookie File']
    for c in data.get('cookies', []):
        dom = c.get('domain', '')
        sub = 'TRUE' if dom.startswith('.') else 'FALSE'
        path = c.get('path', '/')
        sec = 'TRUE' if c.get('secure') else 'FALSE'
        exp = str(int(c.get('expires', 0) or 0))
        lines.append(f"{dom}\t{sub}\t{path}\t{sec}\t{exp}\t{c.get('name', '')}\t{c.get('value', '')}")
    cookie_path.write_text('\n'.join(lines) + '\n')
    return cookie_path


def fetch_instagram_reel(url, out_dir=REFS):
    """Download a single Instagram reel/post .mp4 + metadata via yt-dlp (with session cookies) or Playwright."""
    import subprocess, tempfile, urllib.parse
    from playwright.sync_api import sync_playwright
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    code = _shortcode(url)
    out_mp4 = out_dir / f'ig_{code}.mp4'

    meta = {'id': f'ig_{code}', 'file': out_mp4.name, 'url': url, 'query': 'instagram', 'source': 'instagram'}

    # Fast path: yt-dlp with logged-in Instagram cookies (downloads full merged video+audio MP4)
    if SESSION_FILE.exists():
        with tempfile.TemporaryDirectory() as tmp:
            ck = _export_cookies_txt(pathlib.Path(tmp) / 'cookies.txt')
            res = subprocess.run([
                'yt-dlp', '--cookies', str(ck),
                '-f', 'bv*[height<=1280]+ba/b[height<=1280]/b',
                '--merge-output-format', 'mp4', '--no-warnings', '--print-json',
                '-o', str(out_mp4), url,
            ], capture_output=True, text=True, timeout=90)
            if res.returncode == 0 and out_mp4.exists() and out_mp4.stat().st_size > 50000:
                try:
                    info = json.loads(res.stdout.strip().splitlines()[-1])
                    meta['title'] = info.get('title') or info.get('description', '')[:120]
                    meta['description'] = info.get('description', '')
                    meta['duration'] = info.get('duration')
                    meta['like_count'] = info.get('like_count')
                    meta['view_count'] = info.get('view_count')
                except Exception:
                    pass
                meta['size_bytes'] = out_mp4.stat().st_size
                meta['fetched_at'] = datetime.datetime.now().isoformat(timespec='seconds')
                return meta

    video_urls = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx_kwargs = {'viewport': {'width': 1080, 'height': 1350}, 'user_agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'}
        if SESSION_FILE.exists():
            ctx_kwargs['storage_state'] = str(SESSION_FILE)
        ctx = browser.new_context(**ctx_kwargs)
        page = ctx.new_page()

        def on_response(resp):
            ct = (resp.headers or {}).get('content-type', '')
            u = resp.url
            if 'video/mp4' in ct or ('.mp4' in u and ('cdninstagram' in u or 'fbcdn' in u)):
                # Strip DASH byte-range params so we fetch the full progressive file if possible
                pr = urllib.parse.urlsplit(u)
                qs = [(k, v) for k, v in urllib.parse.parse_qsl(pr.query) if k not in ('bytestart', 'byteend')]
                clean_u = urllib.parse.urlunsplit((pr.scheme, pr.netloc, pr.path, urllib.parse.urlencode(qs), pr.fragment))
                video_urls.append(clean_u)

        page.on('response', on_response)
        page.goto(url, wait_until='domcontentloaded', timeout=45000)
        page.wait_for_timeout(4500)

        info = page.evaluate("""() => {
            const g = (sel) => document.querySelector(sel)?.getAttribute('content') || '';
            const v = document.querySelector('video')?.currentSrc || document.querySelector('video')?.src || '';
            return {
                title: g('meta[property="og:title"]') || document.title,
                description: g('meta[property="og:description"]') || g('meta[name="description"]'),
                og_video: g('meta[property="og:video"]') || g('meta[property="og:video:secure_url"]'),
                video_src: v
            };
        }""")
        meta['title'] = info.get('title') or f'Instagram {code}'
        meta['description'] = info.get('description', '')

        for cand in [info.get('og_video'), info.get('video_src'), *video_urls]:
            if cand and cand.startswith('http'):
                try:
                    req = urllib.request.Request(cand, headers={'User-Agent': ctx_kwargs['user_agent'], 'Referer': 'https://www.instagram.com/'})
                    data = urllib.request.urlopen(req, timeout=45).read()
                    if len(data) > 200000:  # full video, not a tiny init segment
                        out_mp4.write_bytes(data)
                        meta['size_bytes'] = len(data)
                        break
                except Exception:
                    continue

        browser.close()

    if not out_mp4.exists() or out_mp4.stat().st_size < 200000:
        if out_mp4.exists():
            out_mp4.unlink()
        return None
    meta['fetched_at'] = datetime.datetime.now().isoformat(timespec='seconds')
    return meta


def discover_instagram(urls=None, profiles=None, hashtags=None, max_per_source=3):
    """Discover & download Instagram reels from explicit URLs, profiles, and hashtags."""
    from playwright.sync_api import sync_playwright
    REFS.mkdir(parents=True, exist_ok=True)
    discovered_urls = list(urls or [])

    if (profiles or hashtags) and not SESSION_FILE.exists():
        print('Note: .ig_session.json not found — profile/hashtag discovery may be limited. Run `python3 ig_research.py login` once for full Instagram access.')

    if profiles or hashtags:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx_kwargs = {'viewport': {'width': 1280, 'height': 900}, 'user_agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'}
            if SESSION_FILE.exists():
                ctx_kwargs['storage_state'] = str(SESSION_FILE)
            ctx = browser.new_context(**ctx_kwargs)
            page = ctx.new_page()

            targets = [f'https://www.instagram.com/{h.lstrip("@")}/reels/' for h in (profiles or [])]
            targets += [f'https://www.instagram.com/explore/tags/{t.lstrip("#")}/' for t in (hashtags or [])]

            for turl in targets:
                try:
                    page.goto(turl, wait_until='domcontentloaded', timeout=30000)
                    page.wait_for_timeout(3500)
                    links = page.evaluate("""() => Array.from(document.querySelectorAll('a[href*="/reel/"], a[href*="/p/"]')).map(a => a.href)""")
                    for lnk in links[:max_per_source]:
                        if lnk not in discovered_urls:
                            discovered_urls.append(lnk)
                except Exception:
                    pass
            browser.close()

    results = []
    for u in discovered_urls:
        m = fetch_instagram_reel(u, REFS)
        if m:
            results.append(m)
            print(f"Downloaded Instagram reel: {m['file']} ({m.get('size_bytes', 0) // 1024} KB)")
    return results


def discover_saved(max_items=6):
    """Fetch reel/post URLs from the logged-in user's Instagram Saved tab and download them."""
    from playwright.sync_api import sync_playwright
    if not SESSION_FILE.exists():
        raise RuntimeError('No .ig_session.json found. Run `python3 research.py ig-login` first.')
    REFS.mkdir(parents=True, exist_ok=True)
    discovered_urls = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            storage_state=str(SESSION_FILE),
            viewport={'width': 1280, 'height': 900},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        )
        page = ctx.new_page()
        page.goto('https://www.instagram.com/', wait_until='domcontentloaded', timeout=35000)
        page.wait_for_timeout(3500)
        prof = page.evaluate("""() => {
            const links = Array.from(document.querySelectorAll('a[href^="/"]'));
            const p = links.find(x => x.innerText.trim().toLowerCase() === 'profile');
            if (p) return p.href;
            // Fallback: link wrapping profile picture img[alt*="profile picture"]
            const img = document.querySelector('a[href^="/"] img[alt*="profile picture"]');
            return img ? img.closest('a').href : '';
        }""")
        if not prof or '/saved/' in prof:
            browser.close()
            raise RuntimeError('Could not detect logged-in Instagram profile URL.')
        page.goto(prof.rstrip('/') + '/saved/all-posts/', wait_until='domcontentloaded', timeout=35000)
        page.wait_for_timeout(4500)
        links = page.evaluate("""() => Array.from(document.querySelectorAll('a[href*="/reel/"], a[href*="/p/"]')).map(a => a.href)""")
        if not links:
            page.goto(prof.rstrip('/') + '/saved/', wait_until='domcontentloaded', timeout=35000)
            page.wait_for_timeout(4500)
            links = page.evaluate("""() => Array.from(document.querySelectorAll('a[href*="/reel/"], a[href*="/p/"]')).map(a => a.href)""")
        for lnk in links:
            if lnk not in discovered_urls:
                discovered_urls.append(lnk)
            if len(discovered_urls) >= max_items:
                break
        browser.close()

    print(f'Found {len(discovered_urls)} saved Instagram items')
    results = []
    for u in discovered_urls:
        m = fetch_instagram_reel(u, REFS)
        if m:
            m['source'] = 'instagram_saved'
            results.append(m)
            print(f"Downloaded saved reel: {m['file']} ({m.get('size_bytes', 0) // 1024} KB)")
    return results


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Playwright Instagram Reel Research')
    p.add_argument('cmd', choices=['login', 'fetch', 'discover', 'saved'])
    p.add_argument('--urls', nargs='*', default=[])
    p.add_argument('--profiles', nargs='*', default=[])
    p.add_argument('--hashtags', nargs='*', default=[])
    p.add_argument('--max', type=int, default=6)
    a = p.parse_args()
    if a.cmd == 'login':
        ig_login()
    elif a.cmd == 'fetch':
        for u in a.urls:
            print(json.dumps(fetch_instagram_reel(u), ensure_ascii=False))
    elif a.cmd == 'saved':
        print(json.dumps(discover_saved(a.max), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(discover_instagram(a.urls, a.profiles, a.hashtags), ensure_ascii=False, indent=2))
