# Why Every Reel Looks and Sounds the Same (`WHY_SAME.md`)

Audit of the current `ww-reel-machine` pipeline (`reel.py`, `reelmachine/`, `render_v3.py`, `research/`, `skills/`) with executed evidence.

## Hypothesis 1: `build_topic_script()` is a keyless template (CONFIRMED)
- **File & lines**: `reelmachine/generate.py:218-335` (`build_topic_script`) and `reelmachine/generate.py:407-413` (`generate_script`).
- **Proof**: When `llm is None` (the default in `reel.py daily` and `reel.py make`), `generate_script()` calls `build_topic_script()`, which fills a fixed 11-key `beat_bank` (`hook_question`, `zoom_text`, `stat_counter`, `chat`, `phone`, `dashboard`, `before_after`, `compare`, `checklist`, `timeline`, `cta`) using `short_t = t_str[:28]` and `_topic_profile(t_str)`.
- Every `stat_counter`, `chat`, `phone`, `dashboard`, `before_after`, `compare`, `checklist`, and `timeline` uses the same boilerplate Hindi/Hinglish sentence frames regardless of story, audience, or format.

## Hypothesis 2: `render_v3.py` and 3D routes draw from a fixed, unvaried asset library (CONFIRMED)
- **File & lines**: `render_v3.py:3,64-80` and `render_v2.py` (`BG`, `BGI`, `WM`, `LOGO`, `CARD`, `GOLD`).
- **Proof**: `render_v3.py` only renders 11 hardcoded UI-card/counter layouts on the same charcoal-and-gold background with the same `tm_logo` watermark. No bespoke backgrounds, characters, or props are generated per concept.
- **Perceptual-hash (dHash 8x8) comparison of the last 5 `runs/make/` contact sheets**:
  - `20261213_154414_claude-dialogue-comedy-skit` vs `20261213_154500_true-story-thriller-of-a-750m-bank-v`: **hamming=18/64 (71.9% similar)**
  - `20261213_154414_claude-dialogue-comedy-skit` vs `20261213_204914_whatsapp-ai-bot-saves-2-hours-daily`: **hamming=18/64 (71.9% similar)**
  - `20261213_154500_true-story-thriller-of-a-750m-bank-v` vs `20261213_204914_whatsapp-ai-bot-saves-2-hours-daily`: **hamming=18/64 (71.9% similar)**
  - `20261213_204914_whatsapp-ai-bot-saves-2-hours-daily` vs `20261214_010433_true-story-thriller-of-a-750-million`: **hamming=17/64 (73.4% similar)**
  - Completely different concepts (comedy skit, $750M bank thriller, WhatsApp bot) produced 71.9% to 73.4% perceptually identical contact sheets because `make_reel()` fell back to `R1` (`ww_v3`).

## Hypothesis 3: Collected research is never consumed by script generation or planning (CONFIRMED)
- **Research inputs on disk**:
  - `research/inbox/`: 86 files
  - `research/dna/`: 87 `.json` ReelDNA cards
  - `research/teardowns/`: 96 `.json` files
  - `research/research.db`: `posts` (89 rows), `teardowns` (87 rows), `reel_dna` (87 rows)
  - `research/report.md` and `research/CREATOR_PLAYBOOK.md`
- **Code consumption (`grep` across `reelmachine/`, `reel.py`, `render_v3.py`)**:
  - `reelmachine/generate.py` never imports `sqlite3` or reads `research.db`, `research/dna/`, `research/report.md`, or `research/CREATOR_PLAYBOOK.md`.
  - `reelmachine/planner.py` only reads `clients/<slug>/growth.json` and `data/<slug>/history.json`.
  - `reelmachine/decide.py` only reads `research/dna/<id>.json` if `ref_dna` is explicitly passed on the CLI (defaults to `[]`).
  - `reelmachine/learning.py` reads `research.db` only for `reel.py review-week` reporting, not for writing scripts.

## Hypothesis 4: Skills are not invoked by the pipeline (CONFIRMED)
- **Files**: `skills/dark-history-reel/SKILL.md`, `skills/in-this-town/SKILL.md`, `skills/reel-director/SKILL.md`, `skills/web-wizard-reel-machine/SKILL.md`.
- **Proof**: None of `reelmachine/daily.py`, `reelmachine/generate.py`, or `reelmachine/director.py` invoke or validate against any skill's workflow or rubric. `reel-director/SKILL.md` previously referenced Google Flow (removed in Phase 0), and `web-wizard-reel-machine/SKILL.md` references `render_v3` daily loops without creative briefs or bespoke asset checks.

## Hypothesis 5: Voice lacks per-character casting and performance direction (CONFIRMED)
- **Files**: `reelmachine/tts.py:30-108` and `reelmachine/generate.py:238-310`.
- **Proof**: `build_topic_script()` outputs a single flat `vo` string per beat with no `speaker`, `emotion`, `pace`, or `pause_after_ms` fields. `tts.py` synthesizes every beat with one client-level voice (`cfg["tts"]`) and trims silence uniformly (`TRIM`).
