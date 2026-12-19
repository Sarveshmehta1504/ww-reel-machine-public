"""Phase 0.3 - Repo asset inventory (assets/INDEX.json) and quarantine enforcement."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from PIL import Image
import numpy as np

from .util import ROOT, read_json, write_json

INDEX_PATH = ROOT / "assets" / "INDEX.json"

_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
_VIDEO_EXTS = {".mp4", ".mov", ".webm"}
_AUDIO_EXTS = {".wav", ".mp3", ".m4a"}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def _dhash(path: Path, size: int = 8) -> str | None:
    try:
        im = Image.open(path).convert("L").resize((size + 1, size), Image.Resampling.LANCZOS)
        arr = np.asarray(im)
        diff = arr[:, 1:] > arr[:, :-1]
        val = sum(1 << i for i, v in enumerate(diff.flatten()) if v)
        return f"{val:016x}"
    except Exception:
        return None


def _classify_asset(rel: str, path: Path) -> tuple[str, list[str], int, str]:
    low = rel.lower()
    ext = path.suffix.lower()
    tags = [p.strip().replace(" ", "_") for p in Path(rel).parts[:-1] if p not in ("assets",)]

    if "krishna" in low:
        return "legacy_excluded", tags + ["excluded"], 1, "excluded legacy krishna-jewellers asset"

    if ext in _IMAGE_EXTS:
        atype = "image"
        try:
            with Image.open(path) as im:
                w, h = im.size
                mode = im.mode
        except Exception:
            return atype, tags + ["corrupt"], 1, "unreadable or corrupt image file"

        if "toon/" in low:
            return atype, tags + ["toon_sprite"], 2, "legacy fixed toon sprite; quarantined in favor of bespoke cast sheets"
        if "tm_logo" in low and ext in (".jpg", ".jpeg"):
            return atype, tags + ["logo", "opaque"], 2, "opaque JPG logo leaves rectangle edge; use transparent PNG"
        if "logo" in low and ext == ".png" and mode in ("RGBA", "LA", "P"):
            return atype, tags + ["logo", "transparent"], 5, "official transparent brand logo"
        if "logo" in low:
            return atype, tags + ["logo"], 3, "brand logo (non-transparent or legacy format)"
        if min(w, h) < 300:
            return atype, tags + ["low_res"], 2, f"low resolution ({w}x{h}) below 300px minimum"
        if "ref2_plates" in low or "photobooth_plates" in low:
            return atype, tags + ["legacy_plate"], 2, "legacy fixed plate asset; quarantined for bespoke generation"
        return atype, tags + ["photo"], 4, f"usable image asset ({w}x{h})"

    if ext in _VIDEO_EXTS:
        if "referance" in low or "reference" in low:
            return "reference_video", tags + ["reference"], 4, "reference video for ReelDNA study (never copy footage)"
        return "video", tags + ["past_output"], 2, "legacy rendered video; quarantined from reuse"

    if ext in _AUDIO_EXTS:
        return "audio", tags + ["voice_ref"], 4, "audio reference or voice sample"

    if ext in (".json", ".md", ".pdf", ".txt"):
        return "doc_or_meta", tags, 3, "metadata, rig, or context document"

    return "other", tags, 3, "miscellaneous asset"


def build_index(assets_dir: Path | None = None, out_path: Path | None = None) -> dict[str, Any]:
    """Scan assets/ and write assets/INDEX.json with quality scores and quarantine flags."""
    base = assets_dir or (ROOT / "assets")
    out = out_path or INDEX_PATH
    items: list[dict[str, Any]] = []
    seen_hashes: dict[str, str] = {}

    for p in sorted(base.rglob("*")):
        if not p.is_file() or p.name.startswith("."):
            continue
        rel = p.relative_to(ROOT).as_posix()
        digest = _sha256(p)
        atype, tags, score, reason = _classify_asset(rel, p)
        if digest in seen_hashes:
            score = min(score, 2)
            reason = f"exact duplicate of {seen_hashes[digest]}"
        else:
            seen_hashes[digest] = rel

        entry: dict[str, Any] = {
            "id": hashlib.sha1(rel.encode("utf-8")).hexdigest()[:12],
            "path": rel,
            "type": atype,
            "tags": sorted(set(tags)),
            "size_bytes": p.stat().st_size,
            "sha256": digest,
            "where_used": [],
            "quality_score": score,
            "quality_reason": reason,
            "quarantined": score <= 2,
        }
        if atype == "image":
            ph = _dhash(p)
            if ph:
                entry["phash"] = ph
        items.append(entry)

    payload = {
        "version": 1,
        "total": len(items),
        "quarantined_count": sum(1 for x in items if x["quarantined"]),
        "usable_count": sum(1 for x in items if not x["quarantined"]),
        "assets": items,
    }
    write_json(out, payload)
    return payload


def select_usable_assets(tag: str | None = None, asset_type: str | None = None, index_path: Path | None = None) -> list[dict[str, Any]]:
    """Return non-quarantined assets (score >= 3) matching optional tag/type."""
    data = read_json(index_path or INDEX_PATH, {}) or {}
    out = []
    for item in data.get("assets", []):
        if item.get("quarantined") or int(item.get("quality_score", 0)) <= 2:
            continue
        if tag and tag not in item.get("tags", []):
            continue
        if asset_type and item.get("type") != asset_type:
            continue
        out.append(item)
    return out
