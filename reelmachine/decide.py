"""Phase C - The Director Decision Engine (reelmachine decide)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from . import routes as rt_mod
from .util import ROOT, read_json, write_json

WEIGHTS_PATH = ROOT / "config" / "decision_weights.json"

_FORMAT_BEATS = {
    "stat_explainer": ["hook", "problem_stat", "solution_ui", "proof_compare", "cta"],
    "dialogue_comedy": ["hook_setup", "escalation_1", "escalation_2", "twist_payoff", "cta"],
    "true_story_thriller": ["hook_stakes", "story_beat_1", "story_beat_2", "revelation", "cta"],
    "product_showcase": ["hero_hook", "feature_1", "feature_2", "demo_proof", "cta"],
    "tutorial_walkthrough": ["hook_promise", "step_1", "step_2", "result_screen", "cta"],
}


def load_weights(path: Path | None = None) -> dict[str, Any]:
    data = read_json(path or WEIGHTS_PATH, {}) or {}
    return {
        "weights": dict(data.get("weights") or {
            "concept_fit": 0.30,
            "quality_ceiling": 0.16,
            "character_consistency": 0.14,
            "browser_availability": 0.12,
            "latency": 0.08,
            "route_health": 0.10,
            "past_performance": 0.05,
            "originality_safety": 0.05,
        }),
    }


def classify_concept(concept: str, lang: str = "hi", goal: str = "leads") -> dict[str, Any]:
    """Classify concept format, emotional core, and production requirements."""
    t = concept.lower()
    dialogue = any(k in t for k in ("dialogue", "comedy", "skit", "parody", "claude", "conversation", "two "))
    true_story = any(k in t for k in ("story", "history", "thriller", "mystery", "true", "case", "vault", "died", "secret"))
    data_heavy = any(k in t for k in ("stat", "roi", "crm", "dashboard", "cost", "number", "%", "₹", "$", "checklist", "explainer"))
    tutorial = any(k in t for k in ("tutorial", "walkthrough", "how to", "screen", "setup", "install"))
    showcase = any(k in t for k in ("3d", "montage", "launch", "jewel", "product", "brand"))

    if dialogue:
        fmt, core = "dialogue_comedy", "humor_relatability"
    elif true_story:
        fmt, core = "true_story_thriller", "curiosity_tension"
    elif tutorial:
        fmt, core = "tutorial_walkthrough", "clarity_utility"
    elif showcase and not data_heavy:
        fmt, core = "product_showcase", "desire_status"
    else:
        fmt, core = "stat_explainer", "urgency_proof"

    return {
        "concept": concept,
        "language": lang,
        "goal": goal,
        "format": fmt,
        "emotional_core": core,
        "needs_recurring_characters": dialogue,
        "data_heavy": data_heavy,
        "true_story": true_story,
        "dialogue": dialogue,
        "local_business": any(k in t for k in ("shop", "retail", "business", "dukaan", "client", "jewel", "restaurant", "lead")),
    }


def _concept_fit(route_id: str, beat_role: str, cls: dict[str, Any]) -> float:
    fmt = cls["format"]
    if route_id == "R15":
        return .99 if fmt == "dialogue_comedy" else .28
    if route_id == "R16":
        return .99 if fmt == "product_showcase" else .28
    if fmt == "stat_explainer":
        if route_id == "R1":
            return 0.96
        if route_id == "R5":
            return 0.72
        if route_id == "R9":
            return 0.68
        return 0.45
    if fmt == "dialogue_comedy":
        if route_id == "R4":
            return 0.94
        if route_id == "R3":
            return 0.91
        if route_id == "R7":
            return 0.89
        if route_id == "R2":
            return 0.88
        return 0.40
    if fmt == "true_story_thriller":
        if route_id == "R1" and "stat" in beat_role:
            return 0.85
        if route_id == "R7" and ("hook" in beat_role or "revelation" in beat_role):
            return 0.86
        if route_id == "R4":
            return 0.82
        if route_id == "R5":
            return 0.78
        if route_id == "R2":
            return 0.75
        return 0.42
    if fmt == "product_showcase":
        if route_id == "R5":
            return 0.94
        if route_id == "R7":
            return 0.88
        if route_id == "R1":
            return 0.75
        return 0.45
    # tutorial_walkthrough
    if route_id == "R9":
        return 0.95
    if route_id == "R1":
        return 0.86
    return 0.45


def _latency_score(lat: str) -> float:
    return {"fast": 1.0, "medium": 0.7, "slow": 0.35}.get(lat or "medium", 0.6)


def score_route_for_beat(
    route: dict[str, Any],
    beat_role: str,
    cls: dict[str, Any],
    weights: dict[str, float],
    past_perf: dict[str, float] | None = None,
) -> dict[str, Any]:
    rid = route["id"]
    avail = route.get("status", "available") != "unavailable"
    if not avail:
        return {
            "route_id": rid,
            "route_name": route["name"],
            "score": -1.0,
            "available": False,
            "loss_reason": f"unavailable ({route.get('reason', 'doctor failed')})",
        }

    fit = 1.0 if route.get("reference_profile") else _concept_fit(rid, beat_role, cls)
    qual = float(route.get("quality_ceiling", 7)) / 10.0
    char = float(route.get("character_consistency", 5)) / 10.0 if cls["needs_recurring_characters"] else 0.75
    browser = 0.70 if route.get("browser_session_required") else 1.0
    lat = _latency_score(route.get("latency", "medium"))
    health = float(route.get("last_qc_pass_rate", 0.9))
    perf = float((past_perf or {}).get(rid, 0.5))
    orig = 0.9

    total = (
        weights["concept_fit"] * fit
        + weights["quality_ceiling"] * qual
        + weights["character_consistency"] * char
        + weights["browser_availability"] * browser
        + weights["latency"] * lat
        + weights["route_health"] * health
        + weights["past_performance"] * perf
        + weights["originality_safety"] * orig
    )
    return {
        "route_id": rid,
        "route_name": route["name"],
        "score": round(total, 4),
        "available": True,
        "fit": round(fit, 3),
        "loss_reason": "",
    }


def _loss_reason(winner: dict[str, Any], runner: dict[str, Any], cls: dict[str, Any]) -> str:
    if not runner["available"]:
        return runner["loss_reason"]
    gap = round(winner["score"] - runner["score"], 3)
    if runner["fit"] < winner["fit"]:
        return f"lower concept fit for {cls['format']} ({runner['fit']} vs {winner['fit']}, -{gap} total)"
    return f"lower weighted score (-{gap}) due to latency/browser-session or character consistency trade-off"


def decide(
    concept: str,
    lang: str = "hi",
    goal: str = "leads",
    ref_dna: list[str] | None = None,
    verified_sources: list[str] | None = None,
    out_dir: Path | None = None,
    routes_list: list[dict[str, Any]] | None = None,
    client: str | None = None,
    reference: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run deterministic Director decision engine; returns decision dict and writes decision.json + decision.md."""
    w_cfg = load_weights()
    weights = w_cfg["weights"]

    if routes_list is None:
        routes_list = rt_mod.check_all_routes()["routes"]

    cls = classify_concept(concept, lang=lang, goal=goal)
    summary = {}
    signals = {}
    if client:
        if Path(client).name != client or client in (".", ".."):
            raise ValueError("Invalid client slug")
        summary = read_json(ROOT / "data" / client / "performance_summary.json", {}) or {}
        signals = summary.get("route_signals", {}).get(cls["format"], {}).get(goal, {})
    perf = {rid: row["score"] for rid, row in signals.items()}
    tags = set(ref_dna or [])
    routes_list = [r for r in routes_list if not r.get("requires_tag") or (r["requires_tag"] in tags and client in (None, "web-wizard") and lang.startswith("hi"))]
    # Only routes with verified production capabilities can accept an exact brief.
    # Legacy decisions without a reference keep their original route pool.
    hooks = []
    if reference is not None:
        from .learning import duration_band
        if not isinstance(reference, dict) or not all(isinstance(reference.get(k), str) and
                reference[k].strip() for k in ("medium", "aspect")):
            raise ValueError("Reference requires medium and aspect")
        band = duration_band(reference.get("duration_sec"))
        hooks = summary.get("hook_signals", {}).get(cls["format"], {}).get(band, [])
        checked = []
        for route in routes_list:
            profile = route.get("reference_profile", {})
            mismatch = [k for k in ("medium", "aspect") if profile.get(k) != reference[k]]
            if cls["format"] not in profile.get("formats", []):
                mismatch.append("format")
            if profile.get("voice") != "elevenlabs":
                mismatch.append("voice")
            if mismatch and route.get("status") != "unavailable":
                route = dict(route, status="unavailable", reason="unverified or incompatible " + ", ".join(mismatch))
            checked.append(route)
        routes_list = checked
    else:
        routes_list = [r for r in routes_list if not r.get("reference_profile")]
    if not any(r.get("status") != "unavailable" for r in routes_list):
        raise ValueError("No available production route")
    beat_roles = _FORMAT_BEATS[cls["format"]]

    chosen_beats = []
    downgrades = []
    aggregate_scores: dict[str, list[float]] = {}

    for i, role in enumerate(beat_roles):
        scored = [score_route_for_beat(r, role, cls, weights, perf) for r in routes_list]
        scored.sort(key=lambda x: x["score"], reverse=True)
        for s in scored:
            if s["available"]:
                aggregate_scores.setdefault(s["route_id"], []).append(s["score"])

        pick = scored[0]

        chosen_beats.append({
            "beat": i + 1,
            "role": role,
            "route_id": pick["route_id"],
            "route_name": pick["route_name"],
            "score": pick["score"],
        })

    # Overall runners-up across available routes
    avg_board = []
    for r in routes_list:
        rid = r["id"]
        if r.get("status", "available") == "unavailable":
            avg_board.append({"route_id": rid, "route_name": r["name"], "score": -1.0, "available": False, "fit": 0.0, "loss_reason": f"unavailable ({r.get('reason', 'doctor failed')})"})
        else:
            vals = aggregate_scores.get(rid) or [0.0]
            avg_fit = 1.0 if r.get("reference_profile") else sum(_concept_fit(rid, br, cls) for br in beat_roles) / len(beat_roles)
            avg_board.append({"route_id": rid, "route_name": r["name"], "score": round(sum(vals) / len(vals), 4), "available": True, "fit": round(avg_fit, 3), "loss_reason": ""})
    avg_board.sort(key=lambda x: x["score"], reverse=True)

    primary = avg_board[0]
    runners_up = []
    for cand in avg_board[1:3]:
        runners_up.append({
            "route_id": cand["route_id"],
            "route_name": cand["route_name"],
            "score": cand["score"],
            "reason_lost": _loss_reason(primary, cand, cls),
        })

    sys.path.insert(0, str(ROOT))
    import voices as v_mod
    voice_cfg = v_mod.select_voice(lang=lang, route_id=primary["route_id"])

    est_sec = sum(20 if b["route_id"] in ("R3", "R4", "R5") else 8 for b in chosen_beats)
    risks = list(downgrades)
    if cls["true_story"] and not verified_sources:
        risks.append("true-story format requires verified sources before asset generation")
    if lang.lower().startswith("gu"):
        risks.append("Gujarati requires assert_gujarati() and eleven_v3 model")

    decision = {
        "concept": concept,
        "classification": cls,
        "chosen_beats": chosen_beats,
        "primary_route": {"route_id": primary["route_id"], "route_name": primary["route_name"], "score": primary["score"]},
        "runners_up": runners_up,
        "voice_choice": {
            "primary_backend": "eleven_web.py -> edge -> say",
            "web_voice": voice_cfg.get("web_voice"),
            "voice_id": voice_cfg.get("voice_id"),
            "model_id": voice_cfg.get("model_id"),
            "edge_fallback": voice_cfg.get("edge_voice"),
            "target_wpm": voice_cfg.get("target_wpm"),
            "why": f"Matched lang={lang} and route={primary['route_id']} with ElevenLabs priority",
        },
        "estimated_render_time_sec": est_sec,
        "browser_session_usage": {"eleven_web": True},
        "ref_dna": ref_dna or [],
        "client": client,
        "route_signals": signals,
        "evaluated_routes": [{"route_id": r["route_id"], "score": r["score"], "available": r["available"]} for r in avg_board],
        "risks": risks,
        "confidence": round(min(0.95, 0.72 + (primary["score"] - max(0.0, runners_up[0]["score"])) * 1.5), 2) if runners_up else 0.85,
        "what_would_change_decision": "If the primary route doctor fails, beats fall back to the highest-scoring available route.",
    }

    if primary["route_id"] in {"R15", "R16"}:
        decision["voice_choice"] = voice_cfg = {
            "primary_backend": "kokoro_onnx", "web_voice": "hm_omega",
            "model_id": "kokoro-v1.0", "why": "Episode uses a local Hindi narrator"}
        decision["browser_session_usage"] = {}
        decision["estimated_render_time_sec"] = None
    if reference is not None:
        decision["reference"] = dict(reference)
        decision["reference"]["target_frames_30fps"] = round(reference["duration_sec"] * 30)
        decision["voice_choice"] = voice_cfg = {
            "primary_backend": "elevenlabs", "web_voice": "Script cast",
            "model_id": "eleven_v3", "edge_fallback": None,
            "why": "Only ElevenLabs recordings may be used for this production."}
        decision["estimated_render_time_sec"] = None
        decision["browser_session_usage"] = {}
        decision["excluded_routes"] = {r["id"]: r.get("reason", "unavailable")
                                        for r in routes_list if r.get("status") == "unavailable"}
        decision["hook_review"] = {
            "duration_band": band, "selected": reference.get("hook_formula"),
            "comparisons": hooks,
            "next_test": hooks[0]["hook"] if hooks and
                (hooks[0]["median_completion"], hooks[0]["median_hold"]) >
                (hooks[1]["median_completion"], hooks[1]["median_hold"]) else None,
        }
        decision["what_would_change_decision"] = "If no compatible route is available, stop and report the mismatch."
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        write_json(out_dir / "decision.json", decision)
        md = [
            f"# Director Decision: {concept}",
            f"- **Format**: `{cls['format']}` | **Goal**: `{goal}` | **Language**: `{lang}` | **Confidence**: `{decision['confidence']}`",
            f"- **Primary Route**: `{primary['route_id']} {primary['route_name']}` (score {primary['score']})",
            f"- **Voice**: `{voice_cfg.get('web_voice')}` (`{voice_cfg.get('model_id')}`, fallback `{voice_cfg.get('edge_voice')}`)",
            f"- **Estimated Render**: ~{est_sec}s" if decision["estimated_render_time_sec"] else "- **Render** depends on local CPU speed.",
            "",
            "## Beat Plan",
        ]
        if reference is not None:
            md[3] = "- **Voice** ElevenLabs v3 only. See the production cast for each role."
            md[5:5] = [
                f"- **Reference** {reference['medium']} · {reference['aspect']} · {reference['duration_sec']} s",
                f"- **Opening to test** {decision['hook_review']['next_test'] or 'No measured winner yet'}",
            ]
        for b in chosen_beats:
            md.append(f"- Beat {b['beat']} (`{b['role']}`): **{b['route_id']} {b['route_name']}** (score {b['score']})")
        md.append("\n## Runners-Up")
        for ru in runners_up:
            md.append(f"- **{ru['route_id']} {ru['route_name']}** (score {ru['score']}): {ru['reason_lost']}")
        if risks:
            md.append("\n## Risks & Guardrails")
            for rk in risks:
                md.append(f"- {rk}")
        md.append(f"\n## What Would Change This Decision\n- {decision['what_would_change_decision']}")
        (out_dir / "decision.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    return decision
