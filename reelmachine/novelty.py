"""Phase 7 - Novelty Gate & Reference Gate (blocks >25% asset reuse or repeated hooks)."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from . import assets as ast_mod
from .util import ROOT, read_json


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]{3,}|[\u0a80-\u0aff]+", (text or "").lower()))


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def check_reference_gate(run_dir: Path, dna_dir: Path | None = None) -> dict[str, Any]:
    """Verify brief/script cites references_used and passes originality_check."""
    run_dir = Path(run_dir)
    brief = read_json(run_dir / "brief.json", {}) or {}
    script = read_json(run_dir / "script.json", {}) or {}
    refs = list(script.get("references_used") or brief.get("references_used") or [])
    if not refs:
        return {"ok": False, "reason": "missing references_used in brief.json/script.json", "references_used": []}

    ddir = dna_dir or (ROOT / "research" / "dna")
    text = " ".join(
        str(b.get("vo") or "") + " " + str(b.get("cap") or "")
        for b in (script.get("beats") or [])
    )
    if not text.strip():
        text = str(brief.get("selected_hook") or brief.get("concept") or "")

    import importlib.util
    spec = importlib.util.spec_from_file_location("research_dna_gate", ROOT / "research" / "dna.py")
    dna_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dna_mod)

    worst = {"overlap_score": 0.0, "ref": None}
    for r in refs:
        rid = r.get("id") if isinstance(r, dict) else str(r)
        card = read_json(ddir / f"{rid}.json")
        if card:
            res = dna_mod.originality_check(text, card)
            if res["blocked"]:
                return {"ok": False, "reason": f"originality_check blocked against {rid} (overlap={res['overlap_score']})", "references_used": refs}
            if res["overlap_score"] > worst["overlap_score"]:
                worst = {"overlap_score": res["overlap_score"], "ref": rid}
    return {"ok": True, "references_used": refs, "max_overlap": worst["overlap_score"]}


def check_novelty(
    run_dir: Path,
    history_runs: list[Path] | None = None,
    max_asset_overlap_pct: float = 25.0,
    max_hook_jaccard: float = 0.65,
    series_home_set: set[str] | None = None,
) -> dict[str, Any]:
    """Compare run_dir's assets (dHash) and hook against up to 20 prior runs."""
    run_dir = Path(run_dir)
    home = series_home_set or set()
    script = read_json(run_dir / "script.json", {}) or {}
    brief = read_json(run_dir / "brief.json", {}) or {}
    hook = (script.get("beats") or [{}])[0].get("vo") or brief.get("selected_hook") or brief.get("concept") or ""
    hook_toks = _tokens(str(hook))

    # Collect current run's image dHashes (excluding series home set)
    cur_assets: list[tuple[str, int]] = []
    adir = run_dir / "assets"
    if adir.exists():
        for p in sorted(adir.glob("*.png")):
            if p.name in home:
                continue
            dh = ast_mod._dhash_image(p)
            if dh is not None:
                cur_assets.append((p.name, dh))

    # Scan prior runs
    if history_runs is None:
        candidates = []
        for base in (ROOT / "runs" / "briefs", ROOT / "runs" / "make", ROOT / "runs" / "batch10"):
            if base.exists():
                candidates.extend([d for d in sorted(base.iterdir()) if d.is_dir() and d.resolve() != run_dir.resolve()])
        history_runs = candidates[-20:]

    prior_hashes: list[tuple[str, int]] = []
    repeated_hooks: list[dict[str, Any]] = []
    for hr in history_runs[-20:]:
        hs = read_json(hr / "script.json", {}) or {}
        hb = read_json(hr / "brief.json", {}) or {}
        hhook = (hs.get("beats") or [{}])[0].get("vo") or hb.get("selected_hook") or hb.get("concept") or ""
        sim = _jaccard(hook_toks, _tokens(str(hhook)))
        if sim >= max_hook_jaccard and hook_toks:
            repeated_hooks.append({"run": hr.name, "similarity": round(sim, 3), "hook": str(hhook)[:80]})
        h_adir = hr / "assets"
        if h_adir.exists():
            for p in h_adir.glob("*.png"):
                dh = ast_mod._dhash_image(p)
                if dh is not None:
                    prior_hashes.append((f"{hr.name}/{p.name}", dh))

    repeated_assets: list[dict[str, str]] = []
    for name, dh in cur_assets:
        match = next((pname for pname, pdh in prior_hashes if ast_mod._hamming(dh, pdh) <= 4), None)
        if match:
            repeated_assets.append({"asset": name, "matches": match})

    overlap_pct = round((len(repeated_assets) / max(1, len(cur_assets))) * 100.0, 1) if cur_assets else 0.0
    ok = (overlap_pct <= max_asset_overlap_pct) and (len(repeated_hooks) == 0)
    return {
        "ok": ok,
        "run": str(run_dir),
        "assets_checked": len(cur_assets),
        "repeated_assets": repeated_assets,
        "asset_overlap_pct": overlap_pct,
        "max_asset_overlap_pct": max_asset_overlap_pct,
        "repeated_hooks": repeated_hooks,
    }
