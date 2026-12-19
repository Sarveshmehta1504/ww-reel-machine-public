# Architecture Decision Records (Append-Only)

## 2026-12-13 - Director Overhaul (Phases A-H)
- **Decision**: Unify all reel production behind `config/routes.json` (`R1 code_motion` .. `R9 screen_talk`), `reelmachine/decide.py` per-beat scoring, `eleven_web.py` -> `edge` -> `say` keyless voice chain, `research/dna.py` ReelDNA intake, `reelmachine/director.py` (`add-client`, `make`, `schedule`), and `insta-p8` keyword CTA rules.
- **Alternatives**: Single monolithic renderer or paid-API-only pipeline.
- **Why**: Zero paid API keys required; supports hybrid beat routing (e.g., `R7` hero hook + `R6` stills + `R1` stat cards) and automatic fallback when a browser session is on cooldown.
- **Evidence**: `research/research.db` (108 posts, 96 teardowns, 96 ReelDNA cards), `python3 reel.py routes --check` (9/9 routes available).

## 2026-12-13 - Truthful Telegram, Topic Integrity & Flow Agent Mode (Phases 1-3)
- **Decision**:
  - Telegram listener enforces `fcntl.flock` singleton lock (`data/telegram_listen.lock`), `deleteWebhook`, `REEL_ENV=dev|prod` token selection, and exponential backoff + stop after 5 consecutive `409 Conflict` errors (`reelmachine/approve.py`).
  - Every run writes `manifest.json` (`run_id`, `route_id`, `route_name`, `renderer`, `voice_backend`); `scriptcheck.check_topic_integrity()` blocks stale template leaks; `send_for_approval()` probes the exact sent `.mp4` and dedupes by `run_id`.
  - Google Flow Agent Mode (`reelmachine/flow_render.py`) enforces `9:16`, `Omni 1.2 Flash`, `with_audio=True`, `720p`, `<=15s`, `1x` clip count only (`preflight_agent_settings`), loads Character Bibles (`clients/<slug>/cast/<name>/`), caches 3-view character refs, and caches clips in `cache/flow/`.
- **Why**: Fixes 409 polling loops, stale `parchi` script leaks, zero-duration sends, and ensures character-consistent Flow videos with native audio or `eleven_web.py` fallback.

## 2026-12-14 - Google Flow + Veo Watermark Remover Architecture (Phase 1)
- **Decision**:
  - Standardize on `reelmachine/watermark.py` wrapping `/path/to/external-ssd/code/veo-watermark-remover/` for both **video** (`wmr-macos-arm64/wmr video` default for speed + `libx264` CRF 14 + audio copy, with `GeminiWatermarkTool-Video --veo` / `video_watermark_remover.py` available as backends) and **image** (`GeminiWatermarkTool-Video --no-banner -i <in> -o <out>` with graceful no-watermark passthrough when `[SKIP]` is returned, plus `wmr remove` fallback).
  - Enforce SHA-256 content-hash caching in `cache/clean_flow/` and `ffprobe` pre/post checks (video stream, audio stream preservation, resolution, fps, duration `+/- 0.2s` tolerance).
  - Run image watermark removal immediately after Flow image download; run video watermark removal as the **second-to-last step right before final encode & QC**.
- **Evidence**:
  - `wmr video` tested on `Bharat_Kaka_reveals_BWP_product_b2c0407b.mp4` (`720x1280`, `24fps`, `8.04s`, H.264+AAC): completed in `15.0s`, `ffprobe` confirmed exact `720x1280`, `24/1` fps, `aac` audio preserved, `8.042667s` duration.
  - `GeminiWatermarkTool-Video --no-banner -i ... -o ...` tested on PNG frame: verified `[SKIP]` exit code 1 behavior when no image watermark is present.
  - Cloned & audited `vendor_skills/google-flow-scripting-skill`, `vendor_skills/google-flow-browser-mcp`, and `~/flow-mcp/src/flow.ts` -> documented in `docs/VEO_FLOW_GUIDE.md`.

## 2026-12-14 - Google Flow Character Builder, Agent Mode & Unified QC (Phases 2-4)
- **Decision**:
  - Added `reelmachine/flow_character.py` for Flow `/character` + `"Customize performance"` custom voice automation, `clients/<slug>/cast/<name>/bible.json` persistence with `--unlock` lock guard, and Telegram Character Info Card delivery.
  - Added `reelmachine/flow_pool.py` (CDP/Studio reachability + cooldown tracking + `FlowFallbackRequired` to `R2`/`R4`/`R3`) and `reelmachine/flow_render.py` (`preflight_agent_settings` enforcing `9:16`, `omni1.2 flash`, `with_audio=True`, `720p`, `<=15s`, `1x` only; watermark removal chained as second-to-last step before `1080x1920` `30fps` `-14 LUFS` encode).
  - Re-enabled `R7 flow_agent` in `config/routes.json`, `reelmachine/decide.py`, `reelmachine/director.py`, and Telegram `route_keyboard`, and added `manifest_route_check`, `watermark_region_check`, and `send_contact_sheet` in `reelmachine/quality.py`.
  - Created `skills/google-flow-agent/SKILL.md` (symlinked in `.claude/skills/`) and `docs/VOICE_EXPERIMENT.md`; ran `reel.py docs-sync`.

## 2026-12-15 - Phase 3: Research-driven Creative Director
- **Decision**:
  - Built `reelmachine/brief.py` to aggregate `research/research.db` outlier benchmarks, `research/dna/*.json` ReelDNA cards (including `ref_2`), and non-quarantined `assets/INDEX.json` assets into `WORKORDER_BRIEF.md` + `brief_template.json`.
  - Added 5-dimension `score_brief()` rubric validation (`hook_power`, `story_escalation`, `visual_specificity`, `originality_and_brand_fit`, `cta_and_conversion`), quarantined-asset rejection, em-dash blocking, and `<= 35%` originality checking.
  - Added `table_read_doctor()` to run structural, topic-integrity, originality, and beat-by-beat table-read checks (`table_read_report.json` + `table_read_report.md`), plus `send_brief_for_approval()` in `reelmachine/approve.py` for dev Telegram bot approval.
  - Wired `reel.py brief --concept ...` / `--score-brief ...` and `reel.py table-read ...`, and synced `docs/SYSTEM_MAP.md`.
- **Evidence**: `tests/test_phase3_brief.py` + `test_phase0_clean.py` + `test_dna.py` + `test_docs_sync.py` + `test_telegram_phase1.py` (17 tests OK) and CLI smoke test in `runs/briefs/phase3_smoke/`.
