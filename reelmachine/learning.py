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
