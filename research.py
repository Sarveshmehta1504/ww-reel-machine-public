#!/usr/bin/env python3
"""Web Wizard Viral Reel Research System (Step 1: Brand Brief -> Discovery -> Transcription -> Playbook).
Runs 100% locally with zero paid API keys (uses yt-dlp + faster-whisper + local NLP; optionally enriches with Claude if ANTHROPIC_API_KEY is set).
"""
import os, re, sys, json, argparse, datetime, pathlib, subprocess, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
REFS = ROOT / 'references'

WEB_WIZARD_QUERIES = [
    'restaurant billing POS CRM software india shorts',
    'retail shop billing inventory app hindi shorts',
    'whatsapp chatbot automation business india shorts',
    'website kyun zaroori hai business hindi shorts',
    'digital marketing agency lead generation hindi shorts',
    'jewellery shop software billing india shorts',
]

WEB_WIZARD_DEFAULTS = {
    'brand': 'Web Wizard',
    'website': 'https://www.web-wizard.in',
    'instagram': '@web_wizard.in',
    'phone': '+91 00000 00000',
    'email': 'contact@example.com',
    'tagline': 'From Offline to Online',
    'services': [
        'Custom Software (Restaurant CRM, Retail CRM+ERP+POS, Jewellery CRM)',
        'High-Converting Websites & E-Commerce',
        'AI Automation (24x7 WhatsApp Chatbots & Workflows)',
        'Social Media Marketing & Reels Growth',
        'Meta Ads & Lead Generation',
        'Influencer Marketing & Brand Design',
    ],
    'audiences': [
        'Offline business owners in India (restaurants, retail shops, jewellers)',
        'Hospitals, clinics, schools & event companies',
        'Small US/UK online & retail stores',
    ],
    'pain_points': [
        'Losing orders on paper parchi & registers during rush hours',
        'Missed WhatsApp/Instagram DMs & slow price replies',
        'Customers Googling the brand and finding no website',
        'Managing 4 disconnected vendors with zero accountability',
    ],
    'tone': 'Direct, fast-paced, numbers-driven Hindi/Hinglish for Indian business owners — more customers, less chaos.',
}

CTA_WORDS = ('comment', 'dm', 'whatsapp', 'link', 'bio', 'call', 'scale', 'website', 'auto', 'follow', 'save', 'कमेंट', 'कॉल', 'व्हाट्सएप', 'लिंक')
PROBLEM_WORDS = ('problem', 'loss', 'miss', 'fail', 'rush', 'chaos', 'गलत', 'नुकसान', 'मिस', 'परेशान', 'गायब', 'बंद', 'नहीं', 'खर्च', 'टाइम')
TWIST_WORDS = ('lekin', 'magar', 'solution', 'system', 'auto', 'smart', 'लेकिन', 'मगर', 'असली', 'सच', 'सिस्टम', 'ऑटो', 'एक')


def _site_text(url):
    """Fetch a webpage using Scrapling (with stealthy headers) and extract structured text & headings."""
    try:
        from scrapling.fetchers import Fetcher
        page = Fetcher.get(url, stealthy_headers=True, timeout=20)
        title = (page.css('title::text').get() or '').strip()
        desc = (page.css('meta[name="description"]::attr(content)').get() or '').strip()
        headings = [h.strip() for h in page.css('h1::text, h2::text, h3::text').getall() if h and h.strip()]
        links = sorted({a.attrib.get('href', '') for a in page.css('a[href]') if a.attrib.get('href')})
        text = re.sub(r'\s+', ' ', ' '.join(page.css('body *::text').getall())).strip()
        return {
            'title': title,
            'meta_description': desc,
            'headings': headings[:30],
            'links': links,
            'text': text[:10000],
            'scraper': 'scrapling',
        }
    except Exception:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'ignore')
        title = re.search(r'(?is)<title>(.*?)</title>', html)
        desc = re.search(r'(?is)<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', html)
        clean = re.sub(r'(?is)<(script|style|noscript).*?</\1>', ' ', html)
        clean = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', clean)).strip()
        return {
            'title': title.group(1).strip() if title else '',
            'meta_description': desc.group(1).strip() if desc else '',
            'headings': [],
            'links': [],
            'text': clean[:10000],
            'scraper': 'urllib_fallback',
        }


def build_brief():
    """Deep-crawl Web Wizard's website via Scrapling and write brief.json (zero API key needed)."""
    url = os.environ.get('SITE_URL', WEB_WIZARD_DEFAULTS['website']).rstrip('/')
    brief = dict(WEB_WIZARD_DEFAULTS)
    brief['fetched_at'] = datetime.datetime.now().isoformat(timespec='seconds')
    try:
        home = _site_text(url)
        brief['scraper'] = home.get('scraper', 'scrapling')
        brief['live_title'] = home['title']
        brief['live_description'] = home['meta_description']
        brief['live_headings'] = home.get('headings', [])
        brief['live_excerpt'] = home['text'][:2000]

        # Deep-crawl key internal pages discovered on Web Wizard
        subpaths = [p for p in ('/services', '/work', '/about', '/founders/sarvesh-mehta', '/journal')
                    if p in home.get('links', []) or f'{url}{p}' in home.get('links', [])]
        pages = {}
        for sp in subpaths:
            try:
                pg = _site_text(f'{url}{sp}')
                pages[sp] = {
                    'title': pg['title'],
                    'headings': pg.get('headings', [])[:15],
                    'excerpt': pg['text'][:1200],
                }
            except Exception:
                pass
        brief['pages_crawled'] = pages
        brief['live_fetch_ok'] = True
    except Exception as e:
        brief['live_fetch_ok'] = False
        brief['live_fetch_error'] = str(e)

    if os.environ.get('ANTHROPIC_API_KEY') and brief.get('live_excerpt'):
        try:
            import machine
            ai = machine.claude(
                brief['live_excerpt'],
                'You read an agency website. Return JSON only: {"services":[...],"audiences":[...],"proof_points":[...],"tone":str,"offers":[...]}.',
                2000,
            )
            brief.update({k: v for k, v in ai.items() if v})
        except Exception:
            pass

    (ROOT / 'brief.json').write_text(json.dumps(brief, ensure_ascii=False, indent=2))
    print(f"brief.json written (live_fetch_ok={brief['live_fetch_ok']})")
    return brief


def _run_ytdlp(args):
    return subprocess.run(['yt-dlp', *args], capture_output=True, text=True, timeout=120)


def discover_reels(queries=None, max_per_query=2, max_total=10, extra_urls=None, refresh=False):
    """Discover and download short-form viral reference reels in Web Wizard's niche into ./references/."""
    REFS.mkdir(parents=True, exist_ok=True)
    if refresh:
        for f in REFS.glob('*.mp4'):
            f.unlink()

    queries = queries or WEB_WIZARD_QUERIES
    manifest_path = REFS / 'manifest.json'
    manifest = json.loads(manifest_path.read_text()) if (manifest_path.exists() and not refresh) else []
    seen_ids = {m.get('id') for m in manifest if m.get('id')}
    existing_mp4s = len(list(REFS.glob('*.mp4')))

    targets = []
    sources_file = ROOT / 'research_sources.json'
    ig_urls, ig_profiles, ig_hashtags = [], [], []
    for u in (extra_urls or []):
        if 'instagram.com' in u:
            ig_urls.append(u)
        else:
            targets.append(('manual', u))

    if sources_file.exists():
        try:
            src = json.loads(sources_file.read_text())
            for u in src.get('instagram_urls', []) + src.get('urls', []):
                if 'instagram.com' in u:
                    ig_urls.append(u)
                else:
                    targets.append(('sources_file', u))
            ig_profiles = src.get('instagram_profiles', [])
            ig_hashtags = src.get('instagram_hashtags', [])
            if not queries and src.get('queries'):
                queries = src['queries']
        except Exception:
            pass

    if ig_urls or ig_profiles or ig_hashtags:
        try:
            import ig_research
            ig_items = ig_research.discover_instagram(ig_urls, ig_profiles, ig_hashtags, max_per_source=max_per_query)
            for m in ig_items:
                if m.get('id') not in seen_ids:
                    manifest.append(m)
                    seen_ids.add(m.get('id'))
                    downloaded += 1
                    existing_mp4s += 1
        except Exception as e:
            print(f'Instagram Playwright discovery warning: {e}')

    # Search YouTube Shorts for each Web Wizard niche query (fast, no login needed)
    for q in queries:
        if existing_mp4s >= max_total:
            break
        res = _run_ytdlp([
            '--flat-playlist', '--dump-single-json', '--no-warnings',
            f'ytsearch{max_per_query + 2}:{q}',
        ])
        if res.returncode != 0 or not res.stdout.strip():
            continue
        try:
            entries = json.loads(res.stdout).get('entries', [])
        except Exception:
            continue
        picked = 0
        for e in entries:
            if not e:
                continue
            dur = e.get('duration') or 0
            vid_id = e.get('id')
            url = e.get('url') or e.get('webpage_url')
            if not vid_id or not url or vid_id in seen_ids:
                continue
            if dur and dur > 75:  # short-form reels/shorts only
                continue
            targets.append((q, url))
            seen_ids.add(vid_id)
            picked += 1
            if picked >= max_per_query:
                break

    downloaded = 0
    for q, url in targets:
        if existing_mp4s >= max_total:
            break
        out_tpl = str(REFS / '%(id)s.%(ext)s')
        res = _run_ytdlp([
            '-f', 'bv*[height<=1280]+ba/b[height<=1280]/b',
            '--merge-output-format', 'mp4',
            '--match-filter', 'duration <= 75',
            '--max-filesize', '25M',
            '--no-playlist', '--no-warnings', '--print-json',
            '-o', out_tpl, url,
        ])
        if res.returncode == 0 and res.stdout.strip():
            for line in res.stdout.strip().splitlines():
                try:
                    info = json.loads(line)
                    fname = pathlib.Path(info.get('_filename', '')).name
                    manifest.append({
                        'id': info.get('id'),
                        'file': fname,
                        'title': info.get('title'),
                        'url': info.get('webpage_url') or url,
                        'duration': info.get('duration'),
                        'view_count': info.get('view_count'),
                        'like_count': info.get('like_count'),
                        'channel': info.get('channel') or info.get('uploader'),
                        'query': q,
                        'fetched_at': datetime.datetime.now().isoformat(timespec='seconds'),
                    })
                    downloaded += 1
                    existing_mp4s += 1
                except Exception:
                    pass

    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    print(f'Discovered {downloaded} new reels ({len(list(REFS.glob("*.mp4")))} total .mp4 in ./references/)')
    return manifest


def _analyze_transcript_local(text, segs, meta):
    words = text.split()
    dur = meta.get('duration') or (segs[-1]['end'] if segs else 30.0) or 30.0
    wpm = round(len(words) / max(dur / 60.0, 0.1))
    hook = ' '.join(s['text'].strip() for s in segs[:2]) if segs else ' '.join(words[:12])
    cta = ' '.join(s['text'].strip() for s in segs[-2:]) if len(segs) >= 2 else ' '.join(words[-12:])

    lower = text.lower()
    has_cta = any(w in lower for w in CTA_WORDS)
    has_problem = any(w in lower for w in PROBLEM_WORDS)
    has_twist = any(w in lower for w in TWIST_WORDS)

    score = 50
    if 20 <= dur <= 50:
        score += 15
    if wpm >= 130:
        score += 10
    if has_cta:
        score += 10
    if has_problem:
        score += 10
    if has_twist:
        score += 5

    return {
        'file': meta['file'],
        'title': meta.get('title', ''),
        'url': meta.get('url', ''),
        'query': meta.get('query', ''),
        'duration_s': round(float(dur), 1),
        'view_count': meta.get('view_count'),
        'wpm': wpm,
        'hook': hook[:160],
        'problem': 'Pain point / revenue leak / manual chaos highlighted' if has_problem else 'Implicit workflow bottleneck',
        'twist': 'System / automation / single-team shift' if has_twist else 'Direct feature breakdown',
        'cta': cta[:160],
        'score': min(score, 98),
        'transcript': text.strip(),
    }


def analyze_references():
    """Transcribe all ./references/*.mp4 with faster-whisper and build research_report.json + playbook.json."""
    import tempfile, numpy as np, soundfile as sf
    from faster_whisper import WhisperModel
    vids = sorted(REFS.glob('*.mp4'))
    if not vids:
        sys.exit('No .mp4 files in ./references/. Run discover_reels() or drop reference reels first.')

    manifest_path = REFS / 'manifest.json'
    meta_by_file = {}
    if manifest_path.exists():
        for m in json.loads(manifest_path.read_text()):
            if m.get('file'):
                meta_by_file[m['file']] = m

    wm = WhisperModel(os.environ.get('WHISPER_MODEL', 'base'), compute_type='int8')
    analyzed = []
    with tempfile.TemporaryDirectory() as tmp:
        for v in vids:
            wav = pathlib.Path(tmp) / f'{v.stem}.wav'
            ff = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(v), '-ar', '16000', '-ac', '1', str(wav)], capture_output=True)
            meta = dict(meta_by_file.get(v.name, {'file': v.name}))
            if ff.returncode != 0 or not wav.exists():
                analyzed.append(_analyze_transcript_local('', [], meta))
                continue
            audio_np, _ = sf.read(wav, dtype='float32')
            segs_raw, info = wm.transcribe(audio_np)
            segs = [{'start': round(s.start, 2), 'end': round(s.end, 2), 'text': s.text} for s in segs_raw]
            full_text = ' '.join(s['text'].strip() for s in segs)
            meta.setdefault('duration', getattr(info, 'duration', None))
            analyzed.append(_analyze_transcript_local(full_text, segs, meta))

    analyzed.sort(key=lambda r: r['score'], reverse=True)
    avg_wpm = round(sum(r['wpm'] for r in analyzed) / len(analyzed))
    avg_dur = round(sum(r['duration_s'] for r in analyzed) / len(analyzed), 1)

    playbook = {
        'hook_styles': [
            'Pattern-interrupt question in first 2.5s ("1 Brand, 4 Alag Teams?" / "Abhi bhi parchi system?")',
            'Direct rupee/time loss stat in opening beat',
            'Side-by-side comparison (manual chaos vs automated competitor)',
        ],
        'pacing_notes': f'Target {max(145, avg_wpm)} WPM, avg reel duration ~{min(42.0, max(28.0, avg_dur))}s, zero dead air between beats.',
        'cta_styles': [
            'Single-word DM/Comment trigger ("SCALE", "AUTO", "CRM", "WEBSITE")',
            'WhatsApp action button on closing card',
        ],
        'what_to_copy': [
            'Numbered 3-4 pillar breakdown (01 Website, 02 Custom CRM, 03 AI Bot, 04 Ads)',
            'Concrete Indian SMB numbers (₹50,000 loss, -70% CPL, +30% sales, 2 hrs/day saved)',
            'Hinglish on-screen captions with 1-2 highlighted blue power words per beat',
        ],
        'top_hooks_observed': [r['hook'] for r in analyzed[:5] if r['hook']],
    }

    if os.environ.get('ANTHROPIC_API_KEY'):
        try:
            import machine
            ai = machine.claude(
                json.dumps([{'file': r['file'], 'text': r['transcript']} for r in analyzed], ensure_ascii=False),
                'You analyse short Instagram reel transcripts for Web Wizard. Return JSON only: {"reels":[...],"playbook":{...}}',
            )
            if ai.get('playbook'):
                playbook.update(ai['playbook'])
        except Exception:
            pass

    report = {
        'generated_at': datetime.datetime.now().isoformat(timespec='seconds'),
        'brand': 'Web Wizard (web-wizard.in)',
        'reels_analyzed': len(analyzed),
        'avg_duration_s': avg_dur,
        'avg_wpm': avg_wpm,
        'reels': analyzed,
        'playbook': playbook,
    }
    (ROOT / 'research_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    (ROOT / 'playbook.json').write_text(json.dumps({'reels': analyzed, 'playbook': playbook}, ensure_ascii=False, indent=2))
    print(f'research_report.json & playbook.json written from {len(analyzed)} reels (avg {avg_dur}s, {avg_wpm} WPM)')
    return report


def agent_reach_search(query, limit=5):
    """Discover viral reels & hooks via agent-reach (with yt-dlp fallback)."""
    results = []
    try:
        out = subprocess.check_output(
            ['agent-reach', 'search', query, '--limit', str(limit)],
            stderr=subprocess.DEVNULL, text=True, timeout=30
        )
        results = [ln.strip() for ln in out.splitlines() if ln.strip()]
    except Exception:
        try:
            out = subprocess.check_output(
                ['yt-dlp', f'ytsearch{limit}:{query}', '--get-id', '--get-title', '--no-warnings'],
                stderr=subprocess.DEVNULL, text=True, timeout=30
            )
            results = [ln.strip() for ln in out.splitlines() if ln.strip()]
        except Exception:
            pass
    return results


def full_research(max_per_query=2, max_total=8, extra_urls=None, refresh=False, skip_download=False):
    brief = build_brief()
    if not skip_download:
        discover_reels(max_per_query=max_per_query, max_total=max_total, extra_urls=extra_urls, refresh=refresh)
    report = analyze_references()
    return {'brief': brief, 'report': report}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Web Wizard Viral Reel Research System (Step 1)')
    p.add_argument('stage', nargs='?', default='all', choices=['all', 'brief', 'discover', 'analyze', 'ig-login'])
    p.add_argument('--max-per-query', type=int, default=2)
    p.add_argument('--max-total', type=int, default=8)
    p.add_argument('--urls', nargs='*', default=[])
    p.add_argument('--refresh', action='store_true')
    p.add_argument('--skip-download', action='store_true')
    a = p.parse_args()

    if a.stage == 'ig-login':
        import ig_research; ig_research.ig_login()
    elif a.stage == 'brief':
        build_brief()
    elif a.stage == 'discover':
        discover_reels(max_per_query=a.max_per_query, max_total=a.max_total, extra_urls=a.urls, refresh=a.refresh)
    elif a.stage == 'analyze':
        analyze_references()
    else:
        full_research(max_per_query=a.max_per_query, max_total=a.max_total, extra_urls=a.urls, refresh=a.refresh, skip_download=a.skip_download)
