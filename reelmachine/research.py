"""Stations 0-3 glue. The agent (Claude Code / Antigravity + Agent Reach, logged-in Chrome) COLLECTS reel data into research/<client>/raw/*.json;
this module validates, ranks, writes the shortlist and the playbook. It never scrapes Instagram itself."""
import datetime, json, pathlib, re, urllib.request
from .util import ROOT, read_json, write_json, log
from .scoring import rank_reels
from .learning import merge_teardowns

SCHEMA = {"url": "https://www.instagram.com/reel/XXXX/", "account": "handle", "account_followers": 12000, "account_median_views": 3500,
          "account_recent_views": [3000, 4200, 3100], "views": 52000, "likes": 1800, "comments": 90, "post_date": "2026-11-20", "duration_sec": 31,
          "caption": "...", "audio_type": "voiceover|music|original", "hashtags": ["#..."]}


def rdir(client):
    return ROOT / "research" / client


def watchlist(client):
    out = []
    for p in (ROOT / "clients" / client / "watchlist.txt", ROOT / "config" / "watchlist.txt"):
        if p.exists():
            out += [l.strip() for l in p.read_text().splitlines() if l.strip() and not l.startswith("#")]
    return out


def write_agent_task(client, cfg):
    """research/<client>/TASK.md - exact instructions the agent follows with Agent Reach."""
    d = rdir(client); (d / "raw").mkdir(parents=True, exist_ok=True)
    wl = watchlist(client)
    txt = f"""# Weekly Instagram research task - {cfg.get('name', client)}
Use Agent Reach with the owner's logged-in Chrome (verify its real Instagram commands from `agent-reach --help` / its installed skill; do not guess).
Collect 30-50 recent public reels (last 30 days) from: niche hashtags relevant to {cfg.get('name', client)}, adjacent agency/competitor accounts, and this watchlist: {', '.join(wl) or '(empty - add handles to clients/%s/watchlist.txt)' % client}.
Rules: public accounts only; randomised delays; stop and tell the owner on any login challenge or rate limit; never like/comment/follow/post.
Save ONE JSON list to `research/{client}/raw/{datetime.date.today().isoformat()}.json`, each item shaped like:
```json
{json.dumps(SCHEMA, indent=2)}
```
`account_median_views` (or `account_recent_views` of the account's last ~12 reels) is required for a fair outlier score.
Then run: `python reel.py research-ingest --client {client}` and, after downloading the top reels into `references/{client}/`, `python reel.py teardown --client {client}`.
"""
    (d / "TASK.md").write_text(txt, encoding="utf-8")
    return d / "TASK.md"


def ingest(client, file=None, today=None):
    d = rdir(client)
    files = [pathlib.Path(file)] if file else sorted((d / "raw").glob("*.json"))
    rows = []
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        rows += data if isinstance(data, list) else data.get("reels", [])
    top, bad = rank_reels(rows, 10, today)
    write_json(d / "shortlist.json", {"generated": datetime.datetime.now().isoformat(timespec="seconds"), "from_files": [f.name for f in files],
                                     "rows_read": len(rows), "rejected": [{"row": r.get("url"), "why": w} for r, w in bad], "top": top})
    log(client, "research_ingested", rows=len(rows), kept=len(top), rejected=len(bad))
    return top, bad


def build_playbook(client):
    tds = [read_json(p) for p in sorted((rdir(client) / "teardowns").glob("*.json"))] if (rdir(client) / "teardowns").exists() else []
    pb = merge_teardowns([t for t in tds if t])
    if pb:
        write_json(ROOT / "playbooks" / f"{client}.json", pb)
    return pb


def load_playbook(client):
    pb = read_json(ROOT / "playbooks" / f"{client}.json")
    if pb is None and client == "web-wizard":
        legacy = read_json(ROOT / "playbook.json", {}) or {}
        pb = legacy.get("playbook", {})
    return pb or {}


def newest(path_glob):
    fs = sorted(path_glob, key=lambda p: p.stat().st_mtime)
    return fs[-1] if fs else None


def age_days_of(path):
    if not path or not pathlib.Path(path).exists():
        return None
    return (datetime.datetime.now().timestamp() - pathlib.Path(path).stat().st_mtime) / 86400


def site_text(url, limit=12000):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
    html = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", html)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()[:limit]


def brief_path(cfg):
    p = ROOT / "clients" / cfg["slug"] / "brief.json"
    if not p.exists() and cfg["slug"] == "web-wizard" and (ROOT / "brief.json").exists():
        return ROOT / "brief.json"
    return p


def refresh_brief(cfg, llm=None):
    """Station 0. With an LLM: structured brief from the site + services. Without: keeps what exists, stores the raw site excerpt."""
    p = brief_path(cfg)
    url = cfg.get("site_url")
    if not url:
        return read_json(p, {}) or {}
    text = site_text(url)
    if llm:
        from .generate import parse_json
        out = parse_json(llm("You extract marketing briefs. JSON only.",
                             f"From this website text of {cfg.get('name')} plus services {cfg.get('services', [])}, return JSON: "
                             '{"services":[],"usps":[],"tone":"","proof_points":[],"offers":[],"forbidden_claims":[]}. '
                             "Only use facts present in the text; proof_points must be verifiable there.\n\n" + text))
    else:
        out = (read_json(p, {}) or {}); out["site_excerpt"] = text[:4000]
    out["refreshed"] = datetime.date.today().isoformat()
    write_json(ROOT / "clients" / cfg["slug"] / "brief.json", out)
    return out
