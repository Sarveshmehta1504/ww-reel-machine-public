"""Station 4 planning: topic rotation (no repeat within N days), pillar mix, layout rotation, multi-reel calendar."""
import datetime, hashlib
from .util import ROOT, read_json, write_json


def history_path(client):
    return ROOT / "data" / client / "history.json"


def load_history(client):
    return read_json(history_path(client), []) or []


def record(client, entry):
    h = load_history(client)
    h = [e for e in h if not (e.get("date") == entry.get("date") and e.get("slot") == entry.get("slot"))]
    h.append(entry)
    write_json(history_path(client), h)


def recent_topics(history, today, days):
    cutoff = today - datetime.timedelta(days=days)
    return {e["topic"] for e in history if e.get("topic") and datetime.date.fromisoformat(e["date"]) > cutoff}


def pick_pillar(pillars, history, today):
    """Choose the pillar most under-served versus its target weight over the last 14 entries."""
    last = [e.get("pillar") for e in history[-14:] if e.get("pillar")]
    best, gap = None, -1e9
    for name, w in sorted(pillars.items()):
        actual = (last.count(name) / len(last)) if last else 0.0
        if w - actual > gap:
            best, gap = name, w - actual
    return best


def pick_topic(topics, history, today, no_repeat_days=14, trending=(), exclude=(), pillar=None):
    """Trending angles first (if not recently used), then rotating calendar. Topics may be str or {topic, pillar}."""
    used = recent_topics(history, today, no_repeat_days) | set(exclude)
    norm = [t if isinstance(t, dict) else {"topic": t} for t in list(trending) + list(topics)]
    for want in ([pillar] if pillar else []) + [None]:
        for t in norm:
            if t["topic"] in used:
                continue
            if want and t.get("pillar") not in (want, None):
                continue
            return t
    raise LookupError(f"All topics were used in the last {no_repeat_days} days. Add more topics to the client's growth.json.")


def layout_fingerprint(script):
    """Visual sequence identity: ordered tuple of distinct vis types used (excluding end card)."""
    seq = [b.get("vis") for b in script.get("beats", []) if b.get("vis") not in ("end",)]
    out = []
    for v in seq:
        if v not in out:
            out.append(v)
    return tuple(out)


def differs_from_last(script, history):
    last = next((e for e in reversed(history) if e.get("layout")), None)
    return last is None or tuple(last["layout"]) != layout_fingerprint(script)


def first_vis(script):
    return next((b.get("vis") for b in script.get("beats", [])), None)


_ROUTE_KEYWORDS = (
    ("R3", ("cartoon", "boris", "parody", "skit", "comedy", "character", "claude")),
    ("R4", ("town", "neighborhood", "dialogue", "conversation")),
    ("R2", ("3d", "montage", "promo", "launch", "showcase")),
    ("R5", ("cinematic", "ai video", "b-roll", "story", "dream", "future")),
    ("R6", ("history", "mystery", "dark", "case", "secret", "truth")),
    ("R7", ("2d", "anime", "animated", "explainer")),
    ("R8", ("youtube", "shorts", "clip", "podcast")),
    ("R9", ("screen", "demo", "walkthrough", "tutorial", "photobooth", "sketch", "jewel")),
    ("R1", ("saas", "crm", "dashboard", "checklist", "website", "seo", "automation", "roi")),
)


def pick_route(topic, history, available_routes=None, preferred_route=None):
    """Pick an available route (R1..R9) matching topic/pillar while rotating away from the last route."""
    if available_routes is None:
        from . import routes as rt_mod
        available_routes = rt_mod.load_routes()
    usable = [r for r in available_routes if r.get("status", "available") != "unavailable"]
    if not usable:
        return {"route_id": None, "route_name": None}

    if preferred_route:
        for r in usable:
            if r["id"] == preferred_route or r["name"] == preferred_route:
                return {"route_id": r["id"], "route_name": r["name"]}

    last_route = next((e.get("route_id") for e in reversed(history) if e.get("route_id")), None)
    text = f"{topic.get('topic', '')} {topic.get('pillar', '')}".lower()
    scored = []
    for idx, r in enumerate(usable):
        score = 0
        for rid, kws in _ROUTE_KEYWORDS:
            if r["id"] == rid:
                score += sum(2 for kw in kws if kw in text)
        if r["id"] != last_route:
            score += 1
        scored.append((score, -idx, r))
    scored.sort(reverse=True)
    best = scored[0][2]
    return {"route_id": best["id"], "route_name": best["name"]}


def build_calendar(cfg, history, start, days, available_routes=None):
    """Dry plan of topics/pillars/routes for N days x reels_per_day (does not write history)."""
    sim, plan = list(history), []
    for d in range(days):
        day = start + datetime.timedelta(days=d)
        for slot in range(int(cfg.get("reels_per_day", 1))):
            pillar = pick_pillar(cfg["pillars"], sim, day)
            t = pick_topic(cfg["topics"], sim, day, cfg.get("no_repeat_days", 14), pillar=pillar)
            rt = pick_route(t, sim, available_routes=available_routes)
            mode = "explore" if (len(plan) % 5 == 4) else "exploit"
            e = {
                "date": day.isoformat(),
                "slot": slot,
                "topic": t["topic"],
                "pillar": t.get("pillar") or pillar,
                "route_id": rt["route_id"],
                "route_name": rt["route_name"],
                "mode": mode,
            }
            plan.append(e); sim.append(e)
    return plan


def mark(client, date, slot, status):
    """Set history status (pending/approved/redo) for a reel."""
    h = load_history(client)
    for e in h:
        if e.get("date") == date and e.get("slot") == slot:
            e["status"] = status
    write_json(history_path(client), h)
