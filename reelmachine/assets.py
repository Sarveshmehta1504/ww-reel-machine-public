"""Phase 4 - Bespoke 2D & 3D Asset Factory (Cast Bibles, Work Orders, rembg, and Asset Checks)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from . import asset_index
from .util import ROOT, read_json, write_json

CAST_EXPRESSIONS = ("neutral", "happy", "angry", "shocked", "worried")
CAST_POSES = ("idle", "talk", "point", "shock", "laugh", "think")
CAST_MOUTHS = ("closed", "open", "wide", "O", "smile")

FORBIDDEN_LEGACY_REFS = ("krishna-jewellers", "krishna_2d_animated_reel", "krishna jewellers")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def _dhash_image(path: Path, size: int = 8) -> int | None:
    try:
        im = Image.open(path).convert("L").resize((size + 1, size), Image.Resampling.LANCZOS)
        arr = np.asarray(im)
        diff = arr[:, 1:] > arr[:, :-1]
        return sum(1 << i for i, v in enumerate(diff.flatten()) if v)
    except Exception:
        return None


def _hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def cast_dir(client: str, name: str) -> Path:
    slug = "".join(c for c in name.lower().replace(" ", "_") if c.isalnum() or c in ("_", "-"))
    return ROOT / "clients" / client / "cast" / slug


def init_cast_bible(client: str, name: str, bible: dict[str, Any]) -> Path:
    """Create or update clients/<slug>/cast/<name>/bible.json (refuses if locked)."""
    cdir = cast_dir(client, name)
    lock_path = cdir / "cast_lock.json"
    if lock_path.exists():
        lock = read_json(lock_path, {}) or {}
        if lock.get("locked"):
            raise RuntimeError(f"Cast '{name}' for '{client}' is locked; pass --unlock to modify.")
    cdir.mkdir(parents=True, exist_ok=True)
    payload = {
        "name": name,
        "client": client,
        "age": bible.get("age", "28"),
        "face": bible.get("face", "expressive rounded 2D cartoon face"),
        "hair": bible.get("hair", "neat dark hair"),
        "build": bible.get("build", "medium"),
        "wardrobe": bible.get("wardrobe", "smart casual Indian founder attire"),
        "personality": bible.get("personality", "sharp, relatable"),
        "voice": bible.get("voice", {}),
        "languages": bible.get("languages", ["hi-en", "en"]),
        "expressions": list(bible.get("expressions") or CAST_EXPRESSIONS),
        "body_poses": list(bible.get("body_poses") or CAST_POSES),
        "mouth_shapes": list(bible.get("mouth_shapes") or CAST_MOUTHS),
        "blink_eyes": True,
    }
    out = cdir / "bible.json"
    write_json(out, payload)
    return out


def remove_bg(src_png: Path, dst_png: Path) -> Path:
    """Remove background from an asset image using local rembg -> transparent RGBA PNG."""
    import rembg
    dst_png.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src_png) as im:
        out = rembg.remove(im.convert("RGBA"))
        out.save(dst_png, format="PNG")
    return dst_png


def lock_cast(client: str, name: str) -> dict[str, Any]:
    """Hash bible.json, cast_sheet.png, and layers/*.png into cast_lock.json."""
    cdir = cast_dir(client, name)
    bible = cdir / "bible.json"
    if not bible.exists():
        raise FileNotFoundError(f"Missing bible.json for {client}/{name}")
    hashes: dict[str, str] = {"bible.json": _sha256_file(bible)}
    sheet = cdir / "cast_sheet.png"
    if sheet.exists():
        hashes["cast_sheet.png"] = _sha256_file(sheet)
    layers_dir = cdir / "layers"
    if layers_dir.exists():
        for p in sorted(layers_dir.glob("*.png")):
            hashes[f"layers/{p.name}"] = _sha256_file(p)
    lock_data = {"client": client, "name": name, "locked": True, "hashes": hashes}
    write_json(cdir / "cast_lock.json", lock_data)
    return lock_data


def unlock_cast(client: str, name: str) -> dict[str, Any]:
    """Unlock a locked cast so it can be updated."""
    cdir = cast_dir(client, name)
    lp = cdir / "cast_lock.json"
    data = read_json(lp, {"client": client, "name": name}) or {}
    data["locked"] = False
    write_json(lp, data)
    return data


def verify_cast_lock(client: str, name: str) -> tuple[bool, str]:
    cdir = cast_dir(client, name)
    lp = cdir / "cast_lock.json"
    if not lp.exists():
        return True, "unlocked (no cast_lock.json)"
    lock = read_json(lp, {}) or {}
    if not lock.get("locked"):
        return True, "unlocked"
    for rel, expected in (lock.get("hashes") or {}).items():
        fp = cdir / rel
        if not fp.exists():
            return False, f"locked cast file missing: {rel}"
        if _sha256_file(fp) != expected:
            return False, f"locked cast file modified: {rel}"
    return True, "cast lock verified"


def build_asset_workorder(
    run_dir: Path,
    client: str = "web-wizard",
    brief: dict[str, Any] | None = None,
    route_id: str = "R2",
) -> dict[str, Any]:
    """Write WORKORDER_ASSETS.json and WORKORDER_ASSETS.md for a run's bespoke 2D/3D assets."""
    if any(f in client.lower() for f in FORBIDDEN_LEGACY_REFS):
        raise ValueError(f"Client '{client}' is excluded from production asset workorders; use pro repo skills.")
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    assets_out = run_dir / "assets"
    assets_out.mkdir(parents=True, exist_ok=True)

    b = brief or read_json(run_dir / "brief.json", {}) or {}
    chosen = b.get("chosen") or b
    concept = str(b.get("concept") or chosen.get("title") or run_dir.name)
    setting = str(chosen.get("setting") or "modern Indian retail counter interior")
    characters = list(chosen.get("characters") or ["Founder", "Customer"])
    props = list(chosen.get("key_props") or ["POS tablet", "paper bill stack", "smartphone alert"])
    while len(props) < 3:
        props.append(f"bespoke prop {len(props) + 1} for {concept[:24]}")

    style_desc = str(chosen.get("visual_style") or "solid rounded 2D vector cartoon, clean outlines, warm studio lighting")
    refs = list(b.get("references_used") or ["ref_2"])

    items: list[dict[str, Any]] = []
    # 3-layer parallax location (far / mid / near)
    for layer_name, depth_desc in (
        ("bg_far", f"distant out-of-focus backdrop for {setting}, soft atmospheric depth"),
        ("bg_mid", f"main interior midground of {setting}, clean architectural shapes, no text"),
        ("bg_near", f"foreground framing elements (desk edge, counter silhouette) for {setting}, transparent PNG"),
    ):
        items.append({
            "id": layer_name,
            "kind": "location_layer",
            "prompt": f"Vertical 9:16 {style_desc}, {depth_desc}, no text, no logos, no watermark",
            "size": [1080, 1920],
            "transparent": layer_name == "bg_near",
            "references_to_match": refs,
            "output_path": str(assets_out / f"{layer_name}.png"),
        })

    # Alternate camera angle
    items.append({
        "id": "bg_angle_close",
        "kind": "location_angle",
        "prompt": f"Vertical 9:16 tight over-the-shoulder / counter-level angle of {setting}, {style_desc}, no text",
        "size": [1080, 1920],
        "transparent": False,
        "references_to_match": refs,
        "output_path": str(assets_out / "bg_angle_close.png"),
    })

    # 3+ bespoke props (transparent RGBA)
    for idx, prop_name in enumerate(props[:4], 1):
        items.append({
            "id": f"prop_{idx}",
            "kind": "prop",
            "name": prop_name,
            "prompt": f"Isolated {prop_name}, {style_desc}, centered on plain solid background for clean alpha extraction, no text",
            "size": [512, 512],
            "transparent": True,
            "references_to_match": refs,
            "output_path": str(assets_out / f"prop_{idx}.png"),
        })

    # Optional bespoke 3D Sculta GLB when 3D route is targeted
    if route_id in ("R3", "R4", "R5"):
        items.append({
            "id": "sculta_hero_prop",
            "kind": "sculta_3d",
            "prompt": f"Procedural Sculta-3D hero object for '{concept}': {props[0]} with rounded bevels and PBR materials",
            "size": [0, 0],
            "transparent": False,
            "references_to_match": refs,
            "output_path": str(assets_out / "sculta_hero_prop.glb"),
        })

    logo_path = ROOT / "assets" / "tm_logo.png"
    logo_variants = {}
    if client == "web-wizard":
        brand = ROOT / "clients" / "web-wizard" / "brand"
        supplied = brand / "tm_logo.png"
        if supplied.is_file():
            logo_path = supplied
            logo_variants = {key: str(brand / filename) for key, filename in [
                ("white_on_dark", "tm_logo.png"),
                ("black_on_light", "tm_logo_black.png"),
                ("opaque_reference", "tm_logo.jpg"),
            ] if (brand / filename).is_file()}
    ui_cards = ["phone_screen", "chat_bubble", "counter", "bar_chart", "comment_card"]
    workorder = {
        "version": 1,
        "run_dir": str(run_dir),
        "client": client,
        "concept": concept,
        "route_id": route_id,
        "setting": setting,
        "characters": characters,
        "variety_check": {
            "new_location": True,
            "supporting_character_or_look": len(characters) >= 2,
            "new_props_count": len([x for x in items if x["kind"] == "prop"]),
        },
        "official_logo": str(logo_path) if logo_path.exists() else "",
        "ui_card_specs": ui_cards,
        "items": items,
    }
    if logo_variants:
        workorder["official_logo_variants"] = logo_variants
    write_json(run_dir / "WORKORDER_ASSETS.json", workorder)

    md_lines = [
        f"# Asset Work Order: {concept}",
        f"- **Client**: `{client}` | **Route**: `{route_id}` | **Setting**: `{setting}`",
        f"- **Characters**: {', '.join(str(c) for c in characters)}",
        f"- **References to Match**: {', '.join(str(r) for r in refs)}",
        f"- **Official Logo**: `{workorder['official_logo']}` (never redraw or recolor)",
        f"- **Code-Built UI Cards**: {', '.join(ui_cards)}",
        "",
        "## Required Bespoke Assets",
    ]
    for it in items:
        md_lines.append(
            f"- `{it['id']}` ({it['kind']}, {it['size'][0]}x{it['size'][1]}, transparent={it['transparent']}): "
            f"`{it['output_path']}`\n  - Prompt: {it['prompt']}"
        )
    (run_dir / "WORKORDER_ASSETS.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return workorder


def check_asset_workorder(
    run_dir: Path,
    check_uniqueness: bool = True,
    index_path: Path | None = None,
) -> dict[str, Any]:
    """Validate every generated asset in WORKORDER_ASSETS.json (exists, size, alpha, non-blank, non-duplicate)."""
    wo = read_json(Path(run_dir) / "WORKORDER_ASSETS.json")
    if not wo:
        return {"ok": False, "checked": 0, "passed": 0, "failed": [{"id": "workorder", "reason": "WORKORDER_ASSETS.json missing"}]}

    idx_data = read_json(index_path or asset_index.INDEX_PATH, {}) or {}
    existing_phashes: list[tuple[str, int]] = []
    quarantined_hashes: set[str] = set()
    for a in idx_data.get("assets", []):
        if a.get("quarantined"):
            quarantined_hashes.add(str(a.get("sha256", "")))
        if a.get("phash"):
            try:
                existing_phashes.append((a["path"], int(a["phash"], 16)))
            except ValueError:
                pass

    failed: list[dict[str, str]] = []
    passed = 0
    seen_local_phashes: list[tuple[str, int]] = []

    for it in wo.get("items", []):
        iid = it["id"]
        fp = Path(it["output_path"])
        if not fp.exists() or fp.stat().st_size == 0:
            failed.append({"id": iid, "reason": f"missing or empty file: {fp}"})
            continue

        if it["kind"] == "sculta_3d":
            if fp.suffix.lower() != ".glb" or fp.read_bytes()[:4] != b"glTF":
                failed.append({"id": iid, "reason": "invalid GLB header"})
            else:
                passed += 1
            continue

        digest = _sha256_file(fp)
        if digest in quarantined_hashes:
            failed.append({"id": iid, "reason": "matches quarantined asset sha256"})
            continue

        try:
            with Image.open(fp) as im:
                w, h = im.size
                exp_w, exp_h = it["size"]
                if (w, h) != (exp_w, exp_h):
                    failed.append({"id": iid, "reason": f"size mismatch {w}x{h} != expected {exp_w}x{exp_h}"})
                    continue
                if it.get("transparent"):
                    if "A" not in im.getbands():
                        failed.append({"id": iid, "reason": "missing alpha channel (transparent=true required)"})
                        continue
                    alpha = np.asarray(im.getchannel("A"))
                    if int(alpha.min()) >= 250:
                        failed.append({"id": iid, "reason": "alpha channel is opaque (no background removed)"})
                        continue
                rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
                if float(np.std(rgb)) < 4.0:
                    failed.append({"id": iid, "reason": "blank or solid-color image (std < 4.0)"})
                    continue
        except Exception as e:
            failed.append({"id": iid, "reason": f"unreadable image: {e}"})
            continue

        if check_uniqueness:
            ph = _dhash_image(fp)
            if ph is not None:
                dup_local = next((name for name, h0 in seen_local_phashes if _hamming(ph, h0) <= 4), None)
                if dup_local:
                    failed.append({"id": iid, "reason": f"perceptual duplicate of {dup_local} in same run"})
                    continue
                dup_idx = next((p for p, h0 in existing_phashes if _hamming(ph, h0) <= 4), None)
                if dup_idx:
                    failed.append({"id": iid, "reason": f"perceptual duplicate of existing asset {dup_idx}"})
                    continue
                seen_local_phashes.append((iid, ph))
        passed += 1

    vc = wo.get("variety_check") or {}
    if int(vc.get("new_props_count", 0)) < 3:
        failed.append({"id": "variety_rule", "reason": "stand-alone reel requires at least 3 bespoke props"})

    return {
        "ok": len(failed) == 0,
        "checked": len(wo.get("items", [])),
        "passed": passed,
        "failed": failed,
    }
