# State

## Decisions
- **Google Flow & Telegram Phases 1-4 untouched**: `reelmachine/flow_pool.py`, `reelmachine/flow_render.py`, `reelmachine/flow_character.py`, `R7`, `core/watermark.py`, and Telegram dev bot approval/QC truth remain intact.
- **Legacy `krishna-jewellers` / `krishna_2d_animated_reel` excluded**: Recorded in `LEARNINGS.md`, quarantined in `assets/INDEX.json` (138 quarantined / 35 usable out of 173), blocked in `reelmachine/assets.py`, and removed from `config/routes.json` `R2`.
- **Phase 1 (15-Creator Deep Viral Research) complete**: `research/watchlist.json`, `research/dna.py`, `research/research.db` (149 `posts`, 148 `teardowns`, 139 `reel_dna` cards), `research/report.md`, `research/viral_playbook.md`.
- **Phases 2-7 verified & complete**: Template lockout (`allow_template=False`), `docs/WHY_SAME.md`, `assets/INDEX.json`, `brief.py`, `assets.py`, `render_puppet.py` (fixed `frozen_frames` via continuous subtle parallax + UI card float), `novelty.py`, 11 skills + 33 evals in `evals/`, `docs/SKILL_EVALS.md`, `docs/REFERENCES.md`, `docs/SYSTEM_MAP.md`.
- **15 Reference-Modeled Reels Generated (`runs/ref15/`)**:
  - `scripts/build_ref15_reels.py` generated 15 bespoke `R2` (`render_puppet.py`) reels (`01_justmates_tv` through `15_steamedstartup`), one modeled on each of the 15 target Instagram creators' `ReelDNA` cards.
  - All 15/15 passed `brief.score_brief()`, `brief.table_read_doctor()`, `assets.check_asset_workorder()`, `quality.run_gate()` (`gate_pass=True`), `novelty.check_novelty()` (`0.0%` asset overlap), and `novelty.check_reference_gate()`.
  - Voice used `edge-tts` fallback because `eleven_web.py` Account 1 & 2 are not signed in.

## Current Task
- Original 5-scene C++20 3D `@steamedstartup` episode generated and verified in `runs/cpp3d_steamed/` (`steamed_episode.cpp` + `scripts/build_steamed_episode.py`, `pass=True`, `approved_ready=True`).
- Earlier 15-style C++ 3D batch also in `runs/cpp3d_15/` (`scripts/build_cpp3d_15_reels.py`).

## Exact Next Step
- Inspect `runs/cpp3d_15/*/contact_sheet.png` + `final.mp4` and send approved reels to Telegram / Postiz (`POSTING_ENABLED=true` when ready). Sign in manually to ElevenLabs (`python3 eleven_web.py login` and `python3 eleven_web.py login --account 2`) if you want ElevenLabs web voices instead of `edge-tts`.

## Gotchas
- `eleven_web.py check` (Account 1 & Account 2) currently reports `NOT READY: ElevenLabs is NOT signed in for this profile` (requires one-time manual browser login).
- `goatingai` (`n=3` reels analyzed) did not expose numeric view counts in its `/reels/` tile text (`view_count=None`).
