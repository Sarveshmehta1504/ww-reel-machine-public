"""Station 10 - learning loop + Station 3 playbook merge. Pure functions over JSON."""
import statistics, collections

WEIGHTS = {"views": 1.0, "saves": 25.0, "shares": 40.0, "dms": 120.0}  # editable: what a lead-focused account values


def engagement_score(p, weights=WEIGHTS):
    return sum(float(p.get(k, 0) or 0) * w for k, w in weights.items())


def summarize_performance(posts, dims=("hook_formula", "topic", "pillar", "layout_first")):
    """Mean engagement score by dimension value; needs >=2 posts per value to be listed as a signal."""
    out = {}
    for d in dims:
        g = collections.defaultdict(list)
        for p in posts:
            if p.get(d):
                g[str(p[d])].append(engagement_score(p))
        out[d] = sorted(({"value": k, "mean_score": round(statistics.mean(v), 1), "n": len(v)} for k, v in g.items() if len(v) >= 2),
                        key=lambda x: x["mean_score"], reverse=True)
    return out


def merge_teardowns(teardowns, top_n=5):
    """teardowns: [{url, outlier_score, duration_sec, wpm, hook_text, hook_formula, structure, cta, caption_style, topic}] -> playbook dict."""
    if not teardowns:
        return {}
    def weighted_top(key):
        c = collections.Counter()
        for t in teardowns:
            if t.get(key):
                c[t[key]] += float(t.get("outlier_score", 1) or 1)
        return [k for k, _ in c.most_common(top_n)]
    med = lambda k: round(statistics.median([float(t[k]) for t in teardowns if t.get(k)]), 1) if any(t.get(k) for t in teardowns) else None
    return {"top_hook_formulas": weighted_top("hook_formula"), "best_duration_sec": med("duration_sec"), "pacing_wpm": med("wpm"),
            "common_structures": weighted_top("structure"), "cta_patterns": weighted_top("cta"), "caption_styles": weighted_top("caption_style"),
            "over_performing_topics": weighted_top("topic"), "built_from_reels": len(teardowns),
            "note": "Patterns only. Never copy another creator's script, footage, voice or music."}


def review_week(db_path=None):
    """Continue / iterate / kill decisions per hook type & visual method from research.db."""
    import sqlite3
    from .util import ROOT
    p = db_path or (ROOT / "research" / "research.db")
    if not p.exists():
        return {"ok": False, "error": "research.db not found", "decisions": []}
    conn = sqlite3.connect(str(p))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT hook_type, method_primary, wpm, cuts_per_min FROM reel_dna").fetchall()
    perf_n = conn.execute("SELECT count(*) FROM account_performance").fetchone()[0]
    conn.close()

    by_hook = collections.Counter(r["hook_type"] for r in rows if r["hook_type"])
    by_method = collections.Counter(r["method_primary"] for r in rows if r["method_primary"])
    decisions = []
    for k, n in by_hook.most_common():
        status = "continue" if n >= 5 else "insufficient_data_explore"
        decisions.append({"dimension": "hook_type", "value": k, "n": n, "decision": status})
    for k, n in by_method.most_common():
        status = "continue" if n >= 5 else "insufficient_data_explore"
        decisions.append({"dimension": "method_primary", "value": k, "n": n, "decision": status})
    return {
        "ok": True,
        "dna_count": len(rows),
        "account_performance_rows": perf_n,
        "note": "insufficient account_performance data (n<5); using ReelDNA structural priors" if perf_n < 5 else "using live account_performance",
        "decisions": decisions,
    }


def _published(posts):
    latest = {}
    for p in posts:
        if p.get("post_id"):
            latest[str(p["post_id"])] = p
    return (p for p in latest.values() if p.get("status") == "published")


def duration_band(seconds):
    import math
    if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Expected positive reference duration in seconds")
    return "under_30" if seconds < 30 else "30_to_59" if seconds < 60 else "60_to_89" if seconds < 90 else "90_plus"


def hook_signals(posts, min_posts=3):
    """Compare measured funnels, not raw views or imported reference examples.

    One observation per published post. All three counts must use the same
    audience basis. Use medians to reduce the effect of a single viral outlier.
    """
    import math
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for p in _published(posts):
        fmt, hook = p.get("format"), p.get("hook_formula")
        if not all(isinstance(x, str) and x.strip() for x in (fmt, hook)):
            continue
        age, starts, held, ends = (p.get(k) for k in ("age_hours", "starts", "held_3s", "completions"))
        if type(age) not in (int, float) or not math.isfinite(age) or age < 48:
            continue
        if not all(type(x) is int for x in (starts, held, ends)):
            continue
        if not (starts > 0 and 0 <= ends <= held <= starts):
            continue
        try:
            band = duration_band(p.get("duration_sec"))
        except ValueError:
            continue
        if p["duration_sec"] < 3:
            continue
        groups[(fmt, band)][hook].append((held / starts, ends / starts))
    result = {}
    for (fmt, band), hooks in groups.items():
        rows = []
        for hook, rates in hooks.items():
            if len(rates) < min_posts:
                continue
            hold, completion = (statistics.median(x) for x in zip(*rates))
            rows.append(dict(hook=hook, n=len(rates), median_hold=round(hold, 5),
                             median_completion=round(completion, 5)))
        if len(rows) >= 2:
            rows.sort(key=lambda r: (-r["median_completion"], -r["median_hold"], r["hook"]))
            result.setdefault(fmt, {})[band] = rows
    return result


def route_signals(posts, min_posts=3):
    """Estimate relative response per view from repeated, comparable published posts.

    Input is a client snapshot, last observation per post wins. Never pool formats
    or goals. Neutral until at least two routes have enough observations.
    """
    import math
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for p in _published(posts):
        route = p.get('route_id')
        fmt = p.get('format')
        if not isinstance(route, str) or not route or not isinstance(fmt, str) or not fmt:
            continue
        def number(key):
            v = p.get(key)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
                raise ValueError(key)
            return v
        try:
            views = number('views')
            if not views or number('age_hours') < 48:
                continue
        except ValueError:
            continue
        for goal, metrics in [('leads', ('dms',)), ('authority', ('shares', 'saves')), ('views', ('views',))]:
            try:
                value = sum(number(k) for k in metrics)
            except ValueError:
                continue
            groups[(fmt, goal)][route].append(value if goal == 'views' else value / views)
    result = {}
    for (fmt, goal), routes in groups.items():
        rates = {r: statistics.median(vals) for r, vals in routes.items() if len(vals) >= min_posts}
        if len(rates) < 2:
            continue
        baseline = statistics.median(rates.values())
        bucket = result.setdefault(fmt, {}).setdefault(goal, {})
        for r, rate in rates.items():
            n = len(routes[r])
            delta = (rate - baseline) / (rate + baseline) if rate + baseline else 0
            bucket[r] = {'n': n, 'median': round(rate, 7),
                         'score': round(.5 + .5 * delta * n / (n + 5), 5)}
    return result
