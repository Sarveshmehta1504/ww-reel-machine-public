#!/usr/bin/env python3
"""Generate research/report.md from research/research.db with cited row IDs."""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter
from pathlib import Path

RESEARCH_DIR = Path(__file__).resolve().parent
ROOT = RESEARCH_DIR.parent
if str(RESEARCH_DIR) not in sys.path:
    sys.path.insert(0, str(RESEARCH_DIR))

import db

REPORT_PATH = db.RESEARCH_DIR / "report.md"


def generate_report() -> dict[str, object]:
    conn = db.get_conn()
    total_posts = conn.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
    total_teardowns = conn.execute("SELECT COUNT(*) FROM teardowns").fetchone()[0]
    total_perf = conn.execute("SELECT COUNT(*) FROM account_performance").fetchone()[0]

    rows = conn.execute(
        """
        SELECT p.id AS post_id, p.source, p.platform, p.shortcode, p.creator_handle,
               p.collection_name, p.title, p.niche, p.view_count, p.like_count,
               p.outlier_score, p.hashtags,
               t.id AS td_id, t.duration_sec, t.cuts_count, t.cuts_per_min,
               t.word_count, t.words_per_min, t.hook_text, t.cta_text,
               t.visual_style, t.caption_style
        FROM posts p
        LEFT JOIN teardowns t ON t.post_id = p.id
        ORDER BY COALESCE(p.outlier_score, 0) DESC, COALESCE(p.view_count, 0) DESC, p.id ASC
        """
    ).fetchall()

    td_rows = [r for r in rows if r["td_id"] is not None]
    durs = [r["duration_sec"] for r in td_rows if r["duration_sec"]]
    cuts_pm = [r["cuts_per_min"] for r in td_rows if r["cuts_per_min"] is not None]
    wpms = [r["words_per_min"] for r in td_rows if r["words_per_min"] and r["words_per_min"] > 0]

    vis_counts = Counter(r["visual_style"] for r in td_rows if r["visual_style"])
    cap_counts = Counter(r["caption_style"] for r in td_rows if r["caption_style"])
    niche_counts = Counter(r["niche"] for r in rows if r["niche"])

    hook_candidates = [r for r in td_rows if (r["hook_text"] or "").strip()]
    top_hooks = hook_candidates[:10]

    lines: list[str] = [
        "# Web Wizard Viral & Saved Research Report",
        "",
        f"- **Database**: `research/research.db` (`posts`: {total_posts}, `teardowns`: {total_teardowns}, `account_performance`: {total_perf})",
        "- **Rule**: Every metric and pattern below is computed directly from `research.db` row IDs.",
        "",
        "## 1. Benchmark Metrics (from Analyzed Teardowns)",
    ]

    if td_rows:
        lines.extend([
            f"- **Ideal length**: median **{round(statistics.median(durs), 1)}s** (range {round(min(durs), 1)}s – {round(max(durs), 1)}s across {len(durs)} analyzed videos).",
            f"- **Cut rate**: median **{round(statistics.median(cuts_pm), 1)} cuts/min** (max {round(max(cuts_pm), 1)} cuts/min).",
            f"- **Spoken pace (WPM)**: median **{round(statistics.median(wpms), 1)} WPM** (across {len(wpms)} videos with speech)." if wpms else "- **Spoken pace (WPM)**: no spoken-word transcripts available yet.",
        ])
    else:
        lines.append("- No teardowns analyzed yet.")

    lines.extend(["", "## 2. Visual Formats & Caption Styles"])
    for style, cnt in vis_counts.most_common():
        ids = ", ".join(f"td #{r['td_id']}" for r in td_rows if r["visual_style"] == style)[:120]
        lines.append(f"- **{style}**: {cnt} videos ({ids})")
    for style, cnt in cap_counts.most_common():
        ids = ", ".join(f"td #{r['td_id']}" for r in td_rows if r["caption_style"] == style)[:120]
        lines.append(f"- **{style}**: {cnt} videos ({ids})")

    lines.extend(["", "## 3. Top Hook Patterns (Cited from Teardowns)"])
    if top_hooks:
        for i, r in enumerate(top_hooks, 1):
            views_txt = f"{r['view_count']:,} views" if r["view_count"] else "views n/a"
            out_txt = f"outlier {r['outlier_score']}x" if r["outlier_score"] else "local ref"
            hook_clean = str(r["hook_text"]).replace("\n", " ").strip()
            lines.append(
                f"{i}. **[post #{r['post_id']} / td #{r['td_id']}]** (`{r['shortcode']}`, {r['niche'] or r['source']}, {views_txt}, {out_txt}): "
                f"\"{hook_clean}\""
            )
    else:
        lines.append("- No spoken hooks transcribed yet.")

    lines.extend(["", "## 4. Recurring Niches & Topics"])
    for niche, cnt in niche_counts.most_common():
        sample_ids = ", ".join(f"post #{r['post_id']}" for r in rows if r["niche"] == niche)[:120]
        lines.append(f"- **{niche}**: {cnt} items ({sample_ids})")

    lines.extend(["", "## 5. Top Outlier & Reference Posts"])
    lines.append("| Post ID | Source | Niche | Views | Outlier | Duration | Cuts/min | WPM | Title |")
    lines.append("|---:|---|---|---:|---:|---:|---:|---:|---|")
    for r in rows[:20]:
        title = (r["title"] or r["shortcode"] or "").replace("|", "/")[:48]
        views = f"{r['view_count']:,}" if r["view_count"] else "-"
        out = f"{r['outlier_score']:.2f}" if r["outlier_score"] else "-"
        dur = f"{r['duration_sec']:.1f}s" if r["duration_sec"] else "-"
        cpm = f"{r['cuts_per_min']:.1f}" if r["cuts_per_min"] is not None else "-"
        wpm = f"{r['words_per_min']:.0f}" if r["words_per_min"] else "-"
        lines.append(f"| #{r['post_id']} | {r['source']} | {r['niche'] or '-'} | {views} | {out} | {dur} | {cpm} | {wpm} | {title} |")

    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "ok": True,
        "report_path": str(REPORT_PATH),
        "total_posts": total_posts,
        "total_teardowns": total_teardowns,
    }


if __name__ == "__main__":
    print(json.dumps(generate_report(), indent=2))
