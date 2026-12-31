"""Search a client's public reference index, verify exact profiles and discover indexed links."""
import argparse
import json
import re
import subprocess
from html.parser import HTMLParser
from urllib.parse import urlsplit
from .util import ROOT
from .research import watchlist


class PublicTitle(HTMLParser):
    title = ""
    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if tag == "meta" and props.get("property") == "og:title":
            self.title = props.get("content") or ""


def profile(handle):
    import requests
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._]{0,29}", handle):
        raise ValueError("Supply one Instagram username")
    url = f"https://www.instagram.com/{handle}/"
    r = requests.get(url, allow_redirects=False, timeout=18)
    tag = PublicTitle()
    if r.status_code == 200:
        tag.feed(r.text)
    verified = ("(@" + handle + ")").lower() in tag.title.lower()
    return dict(url=url, status=r.status_code, matched=verified, title=tag.title[:110] if verified else "")


def live(query, action, limit=5):
    """One read-only Agent Reach action. Never retry a challenge or switch accounts."""
    if action not in {"search", "profile", "posts"} or not 1 <= limit <= 15:
        raise ValueError("Invalid action or limit")
    query = query.strip().lstrip("@")
    if not query or query.startswith("-"):
        raise ValueError("Missing account or search term")
    cmd = ["agent-reach", "instagram", action, query]
    if action != "profile":
        cmd.extend(["--limit", str(limit)])
    try:
        p = subprocess.run(cmd + ["--timeout","85"], capture_output=True, text=True, timeout=105)
        data = json.loads(p.stdout)
    except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
        return {"ok":False, "error":type(exc).__name__, "items":[]}
    rows = []
    for item in data.get("items") or []:
        url = (item.get("url") or "").split("?")[0]
        if not url and action == "profile" and re.fullmatch(r"[A-Za-z0-9_.]{1,30}", query):
            url = f"https://www.instagram.com/{query}/"
        if urlsplit(url).netloc in {"www.instagram.com", "instagram.com"}:
            rows.append({"url":url, "title":(item.get("title") or "")[:100]})
    return {"ok":bool(data.get("ok")), "error":(data.get("error") or {}).get("code"),
            "action":action, "items":rows}


def discover(query):
    p = subprocess.run(["agent-reach","web","search",f"site:instagram.com {query}","--limit","12"],
                       capture_output=True, text=True, timeout=70)
    data = json.loads(p.stdout)
    urls = []
    for item in data.get("items") or []:
        parsed = urlsplit(item.get("url") or "")
        if parsed.netloc in {"www.instagram.com","instagram.com"} and re.fullmatch(
                r"/(?:(?:reel|p)/[a-zA-Z0-9_-]+|[a-zA-Z0-9_.]+)/?", parsed.path):
            urls.append("https://www.instagram.com" + parsed.path)
    return {"ok":data.get("ok"), "links":list(dict.fromkeys(urls)), "error":(data.get("error") or {}).get("code")}


def search(query, client):
    if not re.fullmatch("[a-zA-Z0-9_-]+",client):
        raise ValueError("Invalid client")
    words = query.lower().lstrip("@").split()
    hits = {}
    for path in (ROOT/"research"/client/"references").glob("*.json"):
        for row in json.loads(path.read_text()):
            if urlsplit(row["url"]).netloc != "www.instagram.com":
                continue
            data = row.get("public", {})
            terms = " ".join([row["url"], data.get("title",""), data.get("creator",""), row.get("tags","")]).lower()
            if all(word in terms for word in words):
                hits[row["url"]] = data.get("creator")
    return {"saved_posts":hits, "watchlist":[h for h in watchlist(client) if all(w in h.lower() for w in words)]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--client",default="krishna-jewellers")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--live",choices=["search","profile","posts"])
    modes.add_argument("--profile",action="store_true",help="Check the exact public handle")
    modes.add_argument("--discover",action="store_true",help="Ask Agent Reach for indexed public links")
    args = parser.parse_args()
    result = search(args.query,args.client)
    if args.live:
        result["agent_reach"] = live(args.query,args.live)
    elif args.profile:
        result["profile"] = profile(args.query.lstrip("@"))
    elif args.discover:
        result["agent_reach"] = discover(args.query)
    print(json.dumps(result,ensure_ascii=False,indent=2))
