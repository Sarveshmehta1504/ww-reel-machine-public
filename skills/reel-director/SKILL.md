---
name: reel-director
description: Orchestrate the full ww-reel-machine Director pipeline (learn, routes --check, decide, make, schedule, review-week, docs-sync) with zero paid API keys, human-paced Instagram browsing, ElevenLabs web voice priority, and insta-p8 keyword CTA wiring.
---

Run from `/path/to/ww-reel-machine`.

## Non-Negotiable Rules
1. **Zero paid API keys**: Use `eleven_web.py` (Account 1 -> Account 2 -> Account 3 -> Edge -> macOS `say`), `research/ig_saved.py` (`.ig_session.json`), `agent-reach`, and local `faster-whisper`.
2. **Instagram safety**: Calm human-paced delays (`2-5s`), incremental `research.db` checkpoints, stop immediately on login/2FA/CAPTCHA prompts. Never auto-post (`POSTING_ENABLED=false`).
3. **Secrets**: Never print, log, commit, or zip `.env`, `.ig_session.json`, or `.eleven_session*.json`.

## Voice Rules
- All routes use `eleven_web.py` (`elevenlabs_web` -> `edge` -> `say`) with `eleven_v3` for Gujarati (`assert_gujarati()`).
- On `R7 flow_agent`, native `Omni 1.2 Flash` audio is supported; whenever dubbed via `eleven_web.py`, Flow ambience is ducked underneath (`-14 LUFS`).

## Route Selection (`R1`..`R9`)
- `R1 code_motion` (`render_v3.py`): UI cards, stats, charts, product demos.
- `R2 toon_2d` (`render_toon.py`): 2D cartoon characters & dialogue.
- `R3 town_3d` (`town.py`), `R4 boris_3d` (`boris.py`), `R5 astra_3d` (`astra.py`): 3D story, dialogue, and product montage.
- `R7 flow_agent` (`google-flow-agent`): Google Flow Character Assets + `1x` `9:16` `omni1.2 flash` `720p` `<=15s` audio ON + `reelmachine/watermark.py` (runs right before final encode & QC). Fallback to `R2`/`R4`/`R3` on cooldown/credits/CAPTCHA.

## Director Workflow
1. **Reference Intake (`learn`)**:
   - `python3 reel.py learn research/inbox/reference_urls.txt --max-per-profile 4`
   - Saved posts: `python3 research/ig_saved.py --username followkar.ai --max-items 25`
2. **Route Health (`routes --check`)**:
   - `python3 reel.py routes --check` — never pick an `unavailable` route.
3. **Decision Engine (`decide`)**:
   - `python3 reel.py decide --concept "<concept>" --lang hi --goal leads`
   - Read `decision.md` / `decision.json`. Override only if owner requests a specific route or Flow is on cooldown.
4. **Orchestrated Build (`make`)**:
   - `python3 reel.py make --concept "<concept>" --client web-wizard --lang hi --tts elevenlabs`
   - Produces `decision.json`, `final.mp4`, `contact_sheet.png`, `post.md`, `insta-p8` keyword CTA rule, and Telegram approval message.
5. **Schedule & Review**:
   - `python3 reel.py schedule --client web-wizard --concept "<concept>" --publish-at "2026-12-14T10:00:00"`
   - `python3 reel.py review-week`
6. **Living Docs (`docs-sync`)**:
   - Run `python3 reel.py docs-sync` whenever `config/routes.json`, `reel.py` CLI, or `skills/` change, and append an entry to `docs/DECISIONS.md`.
