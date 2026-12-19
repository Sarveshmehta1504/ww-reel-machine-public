"""Station 1 ranking: outlier score = views / account median views, weighted toward recent posts."""
import datetime, statistics

HALF_LIFE_DAYS = 14.0
REQUIRED = ("url", "views", "post_date")


def age_days(post_date, today=None):
    today = today or datetime.date.today()
    d = datetime.date.fromisoformat(str(post_date)[:10])
    return max(0, (today - d).days)


def account_median(row):
    if row.get("account_median_views"):
        return float(row["account_median_views"])
    v = row.get("account_recent_views") or []
    return float(statistics.median(v)) if v else 0.0


def outlier_score(row, today=None, half_life=HALF_LIFE_DAYS):
    """views / max(account median, 1000 floor), times recency weight in [0.5, 1.0].
    The 1000 floor stops tiny accounts with 40 views from scoring as 'viral'."""
    med = max(account_median(row), 1000.0)
    recency = 0.5 ** (age_days(row["post_date"], today) / half_life)
    return round((float(row["views"]) / med) * (0.5 + 0.5 * recency), 3)


def validate_row(row):
    missing = [k for k in REQUIRED if row.get(k) in (None, "")]
    if missing:
        return f"missing {', '.join(missing)}"
    try:
        float(row["views"]); datetime.date.fromisoformat(str(row["post_date"])[:10])
    except Exception as e:
        return f"bad value: {e}"
    return None


def rank_reels(rows, top=10, today=None):
    """Validate, dedupe by url, score, return (top_rows, rejected[(row, reason)])."""
    seen, good, bad = set(), [], []
    for r in rows:
        why = validate_row(r)
        if why:
            bad.append((r, why)); continue
        if r["url"] in seen:
            continue
        seen.add(r["url"])
        good.append({**r, "outlier_score": outlier_score(r, today)})
    good.sort(key=lambda r: r["outlier_score"], reverse=True)
    return good[:top], bad
