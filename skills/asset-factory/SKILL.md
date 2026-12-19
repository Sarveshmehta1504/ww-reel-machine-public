---
name: asset-factory
description: Bespoke 2D Puppet & Sculta 3D Asset Factory for ww-reel-machine. Generates Cast Bibles, rembg transparent PNG layers, 3-layer parallax locations, 2 camera angles, 3+ bespoke props, and validates via WORKORDER_ASSETS.json.
---

Run from `/path/to/ww-reel-machine`.

## Rules
- Every stand-alone reel must introduce at least 1 new location (3 parallax depths + alt angle), 1 new supporting look/character, and 3 new transparent props.
- Official Web Wizard logo only from `assets/tm_logo.png` or `assets/tm_logo_black.png`.
- Never select quarantined assets (`quality_score <= 2` in `assets/INDEX.json`).
- Never use `krishna-jewellers` / `krishna_2d_animated_reel`.

## Workflow
1. Cast: `python3 reel.py assets --client <slug> --cast-init <name>` -> generate cast sheet -> `rembg` layers -> `python3 reel.py assets --client <slug> --send-cast <name>` -> lock on approval with `--cast-lock <name>`.
2. Run assets: `python3 reel.py assets <run_dir> --client <slug> --route <R2|R4>`.
3. Generate each asset in `WORKORDER_ASSETS.json` (2D PNGs via `image-generator` + `rembg`; 3D props via `boris_system.project.build_bespoke_sculta_prop`).
4. Verify: `python3 reel.py assets <run_dir> --check`.
