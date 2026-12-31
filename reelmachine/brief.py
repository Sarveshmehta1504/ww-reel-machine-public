"""Phase 3 - Research-driven Creative Director.

Workflow:
  1. build_workorder(): consumes research.db, research/dna/*.json, assets/INDEX.json,
     client config, and recent history -> writes WORKORDER_BRIEF.md (and starter brief_template.json).
  2. validate_brief() / score_brief(): validates references_used, hook_options, beat_outline,
     non-quarantined assets, originality, and 5-dimension rubric scoring.
  3. table_read_doctor(): runs structural, originality, hygiene, and beat-by-beat table-read
     critique on script.json -> writes table_read_report.json + table_read_report.md.
"""
from __future__ import annotations

import datetime
import json
import re
import sqlite3
import statistics
from pathlib import Path
from typing import Any

from . import asset_index, decide as decide_mod, generate as gen_mod, planner
from .config import load_client, load_settings
from .renderers import REGISTRY
from .scriptcheck import check_topic_integrity, onscreen_text, text_hygiene, validate_script, words
from .util import ROOT, read_json, write_json

DB_PATH = ROOT / "research" / "research.db"
DNA_DIR = ROOT / "research" / "dna"

RUBRIC_DIMENSIONS = (
    "hook_power",
    "story_escalation",
    "visual_specificity",
    "originality_and_brand_fit",
    "cta_and_conversion",
)


def _no_em_dash(obj: Any) -> list[str]:
    """Return paths where an em dash appears in any string value."""
    hits: list[str] = []

    def _walk(val: Any, path: str) -> None:
        if isinstance(val, str):
            if "\u2014" in val:
                hits.append(path)
        elif isinstance(val, list):
            for idx, item in enumerate(val):
                _walk(item, f"{path}[{idx}]")
        elif isinstance(val, dict):
            for k, v in val.items():
                _walk(v, f"{path}.{k}" if path else str(k))

    _walk(obj, "")
    return hits


def query_research_summary(
    concept: str,
    limit_outliers: int = 8,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Read research.db benchmarks and top outlier reels matching the concept."""
    path = db_path or DB_PATH
    if not path.exists():
        return {"available": False, "benchmarks": {}, "outliers": []}

    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    try:
        td_rows = conn.execute(
            "SELECT duration_sec, cuts_per_min, words_per_min FROM teardowns WHERE duration_sec IS NOT NULL"
        ).fetchall()
        durs = [float(r["duration_sec"]) for r in td_rows if r["duration_sec"]]
        cuts = [float(r["cuts_per_min"]) for r in td_rows if r["cuts_per_min"]]
        wpms = [float(r["words_per_min"]) for r in td_rows if r["words_per_min"]]
        benchmarks = {
            "teardown_count": len(td_rows),
            "median_duration_sec": round(statistics.median(durs), 1) if durs else 0.0,
            "median_cuts_per_min": round(statistics.median(cuts), 1) if cuts else 0.0,
            "median_wpm": round(statistics.median(wpms), 1) if wpms else 0.0,
        }

        rows = conn.execute(
            """
            SELECT p.id, p.shortcode, p.creator_handle, p.niche, p.view_count, p.outlier_score,
                   p.caption, t.hook_text, t.cta_text, t.duration_sec, t.cuts_per_min, t.words_per_min,
                   d.hook_type, d.method_primary
            FROM posts p
            LEFT JOIN teardowns t ON t.post_id = p.id
            LEFT JOIN reel_dna d ON d.post_id = p.id
            ORDER BY COALESCE(p.outlier_score, 0) DESC, COALESCE(p.view_count, 0) DESC
            LIMIT 60
            """
        ).fetchall()
    finally:
        conn.close()

    kws = set(re.findall(r"[a-z0-9]{3,}", (concept or "").lower()))
    scored: list[tuple[float, dict[str, Any]]] = []
    for r in rows:
        item = dict(r)
        hay = " ".join(
            str(item.get(k) or "") for k in ("niche", "caption", "hook_text", "hook_type", "method_primary")
        ).lower()
        kw_hits = sum(1 for k in kws if k in hay)
        base = float(item.get("outlier_score") or 0.0)
        rank = (kw_hits * 10.0) + min(base, 20.0) + (1.0 if item.get("hook_text") else 0.0)
        scored.append((rank, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    outliers = [item for _, item in scored[:limit_outliers]]
    return {"available": True, "benchmarks": benchmarks, "outliers": outliers}


def select_reference_dna(
    concept: str,
    ref_ids: list[str] | None = None,
    max_refs: int = 4,
    dna_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Select ReelDNA cards from research/dna/, always keeping explicit ref_ids and ref_2 if present."""
    ddir = dna_dir or DNA_DIR
    if not ddir.exists():
        return []

    wanted: list[str] = []
    for r in ref_ids or []:
        if r and r not in wanted:
            wanted.append(r)
    if (ddir / "ref_2.json").exists() and "ref_2" not in wanted:
        wanted.append("ref_2")

    cards: list[dict[str, Any]] = []
    seen: set[str] = set()
    for rid in wanted:
        p = ddir / f"{rid}.json"
        if p.exists():
            data = read_json(p)
            if isinstance(data, dict):
                data.setdefault("shortcode", rid)
                cards.append(data)
                seen.add(rid)

    kws = set(re.findall(r"[a-z0-9]{3,}", (concept or "").lower()))
    candidates: list[tuple[float, dict[str, Any]]] = []
    for p in sorted(ddir.glob("*.json")):
        if p.stem in seen:
            continue
        data = read_json(p)
        if not isinstance(data, dict):
            continue
        struct = data.get("structure") or {}
        vis = data.get("visual") or {}
        hay = " ".join(
            [
                str(struct.get("hook_text") or ""),
                str(struct.get("hook_type") or ""),
                str(vis.get("method_primary") or ""),
                str(struct.get("transcript") or "")[:300],
            ]
        ).lower()
        hits = sum(1 for k in kws if k in hay)
        has_hook = 1.0 if struct.get("hook_text") else 0.0
        candidates.append((hits * 3.0 + has_hook, data))

    candidates.sort(key=lambda x: x[0], reverse=True)
    for _, card in candidates:
        if len(cards) >= max_refs:
            break
        cards.append(card)
    return cards


def _summarize_dna_card(card: dict[str, Any]) -> dict[str, Any]:
    struct = card.get("structure") or {}
    vis = card.get("visual") or {}
    audio = card.get("audio") or {}
    shots = card.get("shot_list") or []
    out: dict[str, Any] = {
        "id": card.get("shortcode") or f"post_{card.get('post_id')}",
        "hook_type": struct.get("hook_type"),
        "hook_text": (struct.get("hook_text") or "")[:140],
        "duration_sec": struct.get("duration_sec"),
        "cuts_per_min": struct.get("cuts_per_min"),
        "wpm": audio.get("words_per_min"),
        "method_primary": vis.get("method_primary"),
        "hex_palette": card.get("hex_palette") or vis.get("hex_palette") or [],
        "lighting": card.get("lighting") or vis.get("lighting"),
        "shot_count": len(shots),
    }
    if card.get("production_bar"):
        out["production_bar"] = card["production_bar"]
    return out


def build_workorder(
    client_slug: str,
    concept: str,
    goal: str = "leads",
    route_id: str | None = None,
    ref_ids: list[str] | None = None,
    out_dir: Path | None = None,
    db_path: Path | None = None,
    dna_dir: Path | None = None,
    index_path: Path | None = None,
) -> dict[str, Any]:
    """Generate WORKORDER_BRIEF.md and brief_template.json from research, DNA cards, and usable assets."""
    cfg = load_client(client_slug)
    settings = load_settings()
    cls = decide_mod.classify_concept(concept, lang=cfg.get("language", "hi-en"), goal=goal)
    if not route_id:
        dec = decide_mod.decide(concept, lang=cfg.get("language", "hi-en"), goal=goal, ref_dna=ref_ids, client=client_slug)
        route_id = dec["primary_route"]["route_id"]

    research_summary = query_research_summary(concept, db_path=db_path)
    dna_cards = select_reference_dna(concept, ref_ids=ref_ids, dna_dir=dna_dir)
    dna_summaries = [_summarize_dna_card(c) for c in dna_cards]

    usable_assets = asset_index.select_usable_assets(index_path=index_path)
    client_assets = [
        a["path"]
        for a in usable_assets
        if client_slug.replace("-", " ") in a["path"].lower()
        or client_slug in a["path"].lower()
        or "logo" in a.get("tags", [])
    ][:12]

    client_brief = read_json(ROOT / "clients" / client_slug / "brief.json", {}) or {}
    history = planner.load_history(client_slug)
    recent_topics = [h.get("topic") for h in history[-8:] if h.get("topic")]

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = re.sub(r"[^a-z0-9]+", "-", concept.lower()).strip("-")[:36] or "brief"
    target_dir = out_dir or (ROOT / "runs" / "briefs" / f"{stamp}_{slug}")
    target_dir.mkdir(parents=True, exist_ok=True)

    reg = REGISTRY.get(cfg.get("renderer", "ww_v3"), REGISTRY["ww_v3"])
    bm = research_summary.get("benchmarks") or {}

    lines = [
        f"# WORKORDER_BRIEF: {concept}",
        "",
        f"- **Client**: `{cfg.get('name', client_slug)}` (`{client_slug}`)",
        f"- **Goal**: `{goal}` | **Language**: `{cfg.get('language', 'hi-en')}` | **Route**: `{route_id}` | **Format**: `{cls['format']}`",
        f"- **Duration Target**: `{cfg.get('min_duration_sec', 20)}-{cfg.get('max_duration_sec', 60)}s` | **Max Words**: `{cfg.get('max_words', 150)}`",
        f"- **CTA Keywords**: `{', '.join(cfg.get('cta_keywords', ['DEMO']))}`",
        "",
        "## 1. Research Benchmarks (`research.db`)",
        f"- Teardowns analyzed: `{bm.get('teardown_count', 0)}`",
        f"- Median duration: `{bm.get('median_duration_sec', 0)}s` | Median cuts/min: `{bm.get('median_cuts_per_min', 0)}` | Median WPM: `{bm.get('median_wpm', 0)}`",
        "",
        "### Top Matching Outliers",
    ]
    for o in research_summary.get("outliers", [])[:5]:
        lines.append(
            f"- `{o.get('shortcode')}` ({o.get('creator_handle') or 'ref'}, views={o.get('view_count')}, outlier={o.get('outlier_score')}): "
            f"hook_type=`{o.get('hook_type')}`, hook=\"{(o.get('hook_text') or '')[:90]}\""
        )

    lines += ["", "## 2. Reference ReelDNA Cards (`references_used`)"]
    for d in dna_summaries:
        lines.append(
            f"- **`{d['id']}`**: method=`{d['method_primary']}`, hook_type=`{d['hook_type']}`, "
            f"dur=`{d['duration_sec']}s`, cuts/min=`{d['cuts_per_min']}`, wpm=`{d['wpm']}`, palette={d['hex_palette']}"
        )
        if d.get("production_bar"):
            pb = d["production_bar"]
            lines.append(f"  - Production bar: {pb.get('summary') or pb}")

    lines += [
        "",
        "## 3. Brand Proof & Guardrails",
        f"- USPs: {json.dumps(client_brief.get('usps', [])[:5], ensure_ascii=False)}",
        f"- Proof points: {json.dumps(client_brief.get('proof_points', [])[:5], ensure_ascii=False)}",
        f"- Forbidden claims: {json.dumps(settings.get('forbidden_claims', []), ensure_ascii=False)}",
        f"- Recent topics (do not repeat): {json.dumps(recent_topics, ensure_ascii=False)}",
        "- Rule: NEVER use em dashes anywhere. Use `-` instead.",
        "- Rule: NEVER copy script, footage, voice, or music from references (must stay <= 35% ngram overlap).",
        "",
        "## 4. Usable Assets (`assets/INDEX.json`, quarantined excluded)",
    ]
    if client_assets:
        for ap in client_assets:
            lines.append(f"- `{ap}`")
    else:
        lines.append("- None matched; generate bespoke assets per scene.")

    lines += [
        "",
        "## 5. Required `brief.json` Rubric (Score 1-10 each; pass >= 7.0 avg, min >= 6)",
        "- `hook_power`: 0-3s scroll-stop clarity, concrete stakes/curiosity/number",
        "- `story_escalation`: beat-to-beat tension, zero filler, clear payoff",
        "- `visual_specificity`: bespoke scene/shot plan, visual change every 2-4s",
        "- `originality_and_brand_fit`: <= 35% overlap with refs, grounded in client proof points",
        "- `cta_and_conversion`: single clear CTA matching client `cta_keywords`",
        "",
        f"## 6. Renderer Allowed `vis` Types (`{cfg.get('renderer', 'ww_v3')}`)",
        f"- Allowed: `{', '.join(reg['allowed_vis'])}`",
        f"- CTA vis: `{', '.join(reg['cta_vis'])}`",
    ]

    workorder_path = target_dir / "WORKORDER_BRIEF.md"
    workorder_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    starter_brief = {
        "version": 1,
        "client": client_slug,
        "concept": concept,
        "goal": goal,
        "route_id": route_id,
        "language": cfg.get("language", "hi-en"),
        "references_used": [
            {"id": d["id"], "borrowed_pattern": f"{d['hook_type']} / {d['method_primary']} pacing"}
            for d in dna_summaries
        ],
        "hook_options": [],
        "selected_hook": "",
        "visual_direction": {
            "palette": (dna_summaries[0]["hex_palette"] if dna_summaries else []),
            "cut_cadence_sec": "2-4",
            "style": cls["format"],
        },
        "beat_outline": [],
        "assets_used": client_assets[:3],
        "rubric_scores": {dim: 0 for dim in RUBRIC_DIMENSIONS},
    }
    write_json(target_dir / "brief_template.json", starter_brief)

    return {
        "ok": True,
        "work_dir": str(target_dir),
        "workorder_path": str(workorder_path),
        "brief_template_path": str(target_dir / "brief_template.json"),
        "route_id": route_id,
        "references_used": [d["id"] for d in dna_summaries],
        "usable_assets_count": len(client_assets),
    }


def score_brief(brief: dict[str, Any], dna_dir: Path | None = None, index_path: Path | None = None) -> dict[str, Any]:
    """Score and validate a Creative Director brief.json against the Phase 3 rubric."""
    errors: list[str] = []
    warnings: list[str] = []
    ddir = dna_dir or DNA_DIR

    if not isinstance(brief, dict):
        return {"ok": False, "overall_score": 0.0, "errors": ["brief must be a JSON object"], "warnings": []}

    em_hits = _no_em_dash(brief)
    if em_hits:
        errors.append(f"em dash found at: {', '.join(em_hits[:5])}")

    refs = brief.get("references_used") or []
    if not refs:
        errors.append("references_used must list at least 1 ReelDNA card")
    else:
        for r in refs:
            rid = r.get("id") if isinstance(r, dict) else str(r)
            if ddir.exists() and not (ddir / f"{rid}.json").exists():
                errors.append(f"reference ReelDNA card not found: {rid}")

    hooks = brief.get("hook_options") or []
    if len(hooks) < 2:
        errors.append(f"need at least 2 distinct hook_options (got {len(hooks)})")
    if not (brief.get("selected_hook") or "").strip():
        errors.append("selected_hook is empty")

    beats = brief.get("beat_outline") or []
    if not (5 <= len(beats) <= 16):
        errors.append(f"beat_outline needs 5-16 beats (got {len(beats)})")

    idx = read_json(index_path or asset_index.INDEX_PATH, {}) or {}
    quarantined = {a["path"]: a.get("quality_reason", "quarantined") for a in idx.get("assets", []) if a.get("quarantined")}
    for ap in brief.get("assets_used") or []:
        if ap in quarantined:
            errors.append(f"quarantined asset used in brief: {ap} ({quarantined[ap]})")

    raw_scores = brief.get("rubric_scores") or {}
    scores: dict[str, float] = {}
    for dim in RUBRIC_DIMENSIONS:
        val = float(raw_scores.get(dim, 0) or 0)
        scores[dim] = val
        if val < 6.0:
            errors.append(f"rubric dimension {dim} scored {val} (< 6.0 minimum)")

    avg = round(sum(scores.values()) / len(RUBRIC_DIMENSIONS), 2) if scores else 0.0
    if avg < 7.0:
        errors.append(f"rubric overall_score {avg} (< 7.0 minimum)")

    # Originality check on selected_hook + beat intents
    text = " ".join(
        [str(brief.get("selected_hook") or "")]
        + [str(b.get("vo_intent") or b.get("visual_idea") or "") for b in beats if isinstance(b, dict)]
    )
    if text.strip() and ddir.exists():
        dna_mod = gen_mod._load_dna_module()
        for r in refs:
            rid = r.get("id") if isinstance(r, dict) else str(r)
            p = ddir / f"{rid}.json"
            if p.exists():
                card = read_json(p)
                if isinstance(card, dict):
                    res = dna_mod.originality_check(text, card)
                    if res.get("blocked"):
                        errors.append(f"brief overlaps too closely with {rid} ({res.get('overlap_score')})")

    return {
        "ok": len(errors) == 0,
        "overall_score": avg,
        "scores": scores,
        "errors": errors,
        "warnings": warnings,
    }


def table_read_doctor(
    script: dict[str, Any],
    cfg: dict[str, Any],
    topic: str | dict[str, Any],
    brief: dict[str, Any] | None = None,
    settings: dict[str, Any] | None = None,
    out_dir: Path | None = None,
    llm: Any = None,
) -> dict[str, Any]:
    """Run Phase 3 table-read script doctor: structural, originality, hygiene, and beat-by-beat critique."""
    st = settings or load_settings()
    renderer = cfg.get("renderer", "ww_v3")
    reg = REGISTRY.get(renderer, REGISTRY["ww_v3"])
    errs, warns = validate_script(script, reg["allowed_vis"], st)

    ti = check_topic_integrity(topic, script)
    if not ti["ok"]:
        errs.append(ti["reason"])

    orig = gen_mod.check_originality(script)
    if not orig["ok"]:
        errs.append(f"originality check failed against {orig.get('closest_shortcode')} ({orig.get('max_overlap')})")

    em_hits = _no_em_dash(script)
    if em_hits:
        errs.append(f"em dash found at: {', '.join(em_hits[:5])}")

    beats = script.get("beats") or []
    beat_notes: list[dict[str, Any]] = []
    score = 10.0

    # Hook punch check
    if beats:
        hook_words = words(beats[0].get("vo", ""))
        if len(hook_words) > 14:
            warns.append(f"beat 0 hook has {len(hook_words)} words (target <= 14 for punchy 0-3s open)")
            score -= 0.5
        if re.match(r"^(hey guys|hello everyone|namaste dosto|hi friends)\b", (beats[0].get("vo") or "").strip(), re.I):
            errs.append("beat 0 uses a generic greeting instead of an immediate hook")
            score -= 1.5

    prev_vis = None
    distinct_vis: set[str] = set()
    for idx, b in enumerate(beats):
        vis = b.get("vis", "")
        distinct_vis.add(vis)
        vo = (b.get("vo") or "").strip()
        wc = len(words(vo))
        notes: list[str] = []
        if vis == prev_vis and vis != "end":
            notes.append(f"repeats previous vis '{vis}' consecutively")
            warns.append(f"beat {idx}: repeats vis '{vis}'")
            score -= 0.4
        if wc > 28:
            notes.append(f"long beat ({wc} words; split or tighten)")
            warns.append(f"beat {idx}: {wc} words (> 28)")
            score -= 0.4
        if not (b.get("cap") or onscreen_text({"beats": [b]})):
            notes.append("no on-screen caption or visual text")
            score -= 0.3
        beat_notes.append({"beat": idx, "vis": vis, "words": wc, "notes": notes or ["ok"]})
        prev_vis = vis

    if len(distinct_vis) < min(4, max(1, len(beats) - 1)):
        warns.append(f"low visual variety: only {len(distinct_vis)} distinct vis types")
        score -= 0.8

    if brief:
        brief_res = score_brief(brief)
        if not brief_res["ok"]:
            warns.extend([f"brief: {e}" for e in brief_res["errors"]])
            score -= 0.5

    # Optional LLM table-read critique when caller injects an LLM
    llm_notes = None
    if llm is not None:
        try:
            reply = llm(
                "You are a ruthlessly honest Creative Director doing a table-read on a short-form reel script. Return JSON: {\"pass\":bool,\"notes\":[str]}.",
                json.dumps({"topic": topic, "script": script}, ensure_ascii=False),
            )
            llm_notes = gen_mod.parse_json(reply)
        except Exception as e:
            warns.append(f"llm table-read skipped: {e}")

    score = round(max(0.0, min(10.0, score - (len(errs) * 1.5))), 2)
    passed = len(errs) == 0 and score >= 6.5

    report = {
        "pass": passed,
        "score": score,
        "word_count": sum(len(words(b.get("vo", ""))) for b in beats),
        "beat_count": len(beats),
        "distinct_vis_count": len(distinct_vis),
        "topic_integrity": ti,
        "originality": orig,
        "blocking_issues": errs,
        "polish_suggestions": warns,
        "beat_notes": beat_notes,
        "llm_notes": llm_notes,
    }

    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        write_json(out_dir / "table_read_report.json", report)
        md_lines = [
            f"# Table-Read Script Doctor Report ({'PASS' if passed else 'FAIL'} - {score}/10)",
            "",
            f"- **Words**: `{report['word_count']}` | **Beats**: `{report['beat_count']}` | **Distinct `vis`**: `{report['distinct_vis_count']}`",
            f"- **Originality max overlap**: `{orig.get('max_overlap', 0.0)}` (closest: `{orig.get('closest_shortcode')}`)",
            "",
            "## Blocking Issues",
            *(["- None"] if not errs else [f"- {e}" for e in errs]),
            "",
            "## Polish Suggestions",
            *(["- None"] if not warns else [f"- {w}" for w in warns]),
            "",
            "## Beat-by-Beat Notes",
            *[f"- Beat {bn['beat']} (`{bn['vis']}`, {bn['words']}w): {'; '.join(bn['notes'])}" for bn in beat_notes],
        ]
        (out_dir / "table_read_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    return report
