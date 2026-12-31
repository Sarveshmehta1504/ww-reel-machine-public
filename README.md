> **Public Mirror Notice:** This is a sanitized public mirror of `ww-reel-machine` for code inspection, architecture review, and learning. All `.env` secrets, session files, client briefs/assets, scraped research databases, and personal contact details have been removed or anonymized.

# Web Wizard Reel Machine (`ww-reel-machine`)

Multi-account Instagram Reels, YouTube Long-Form/Shorts, and 3D/Cartoon video production monorepo with automated quality-gating, Telegram human approval, viral research and teardown, and Instagram DM automation. Each client lives under `clients/<slug>/` with its own branding, voice, content pillars, topics, and renderer. Automatic Instagram posting is disabled by default (`POSTING_ENABLED=false`).

---

## Live Status: What Is Working, In Process, and Needs Keys

> Full verification evidence and command logs live in [NOTES.md](NOTES.md), [STATE.md](STATE.md), and [LEDGER.md](LEDGER.md).

### Working & Verified
- **Core Pipeline & CLI (`reel.py` + `reelmachine/`):** `doctor`, `plan`, `brief`, `daily`, `status`, `selftest`, `art-check`, `review`, `listen`, and `learn-perf` all run. Unit test suite passes (`python3 -m unittest discover -s tests` - 103 tests OK).
- **Web Wizard v3 Renderer (`render_v3.py`):** 11 data-driven `1080x1920` scenes verified end-to-end with quality gate pass.
- **Toon Episode Renderer (`render_toon.py` + `ww-series`):** 2D cartoon characters (`aarav`, `priya`), lip-sync, 0.25x offscreen blur, and `final.mp4` quality gate pass.
- **Google Flow Pool (`flow-mcp` + `reelmachine/flow_pool.py` / `flow_render.py`):** Multi-account Chrome CDP pool (`acc1`, `acc2`, `acc3`) verified end-to-end (`approved_ready: true`).
- **Quality Gate (`reelmachine/quality.py`):** Checks resolution, fps, duration, audio presence, loudness, silence gaps, blank/frozen frames, hook visibility, end card, and text hygiene.
- **Telegram Approval (`reelmachine/approve.py`):** Live `send_for_approval` tested with `final.mp4`, caption, hashtags, first comment, and Approve / Redo / Change-topic inline buttons.
- **Viral Research & Teardown (`research/`):** `research/ig_saved.py` (12 IG saved items checkpointed), `research/viral_collect.py` (`agent-reach web search` + `yt-dlp`, 15 ranked items), `research/teardown.py` (`ffprobe`, `ffmpeg` scene cuts + 1fps contact sheets, `faster-whisper` `small`), `research/perf_ingest.py`, and `research/report.py` -> `research/report.md` + `research/research.db`.
- **YouTube Long-Form & Shorts (`yt.py` + `yt_system/` + `youtube-agent-skill/`):** `doctor`, `init-voice`, `plan`, `hook-score`, `package`, `bundle`, `shorts candidates`, `shorts clip` (16:9 to 9:16 `1080x1920`), and `shorts create` verified. All 11 `yt-*` skills installed in `.claude/skills/`.
- **Astra 6.3 3D & Montage (`astra.py` + `astra_system/` + `astra-edits/`):** `doctor`, `preview.mp4`, and `1080x1920` 60fps branded 3D reel verified with zero paid API keys.
- **Boris 3D + Sculta (`boris.py` + `boris_system/` + `boris-3d/` + `sculta/`):** `doctor` and end-to-end 3D cartoon story reel (`boris.py viral-reel --slug late-night-fix`) verified using pure-Rust/WASM `sculta-3d` 0.4.6 (no Blender required).
- **In This Town 3D Cartoon (`town.py` + `in_this_town_system/` + `in-this-town/`):** `doctor` and Three.js + Puppeteer pipeline verified with `say`, Edge TTS, and `eleven_web.py`.
- **Oracle Cloud Ubuntu Server:** `ww-reel-listener.service` active 24/7 via systemd and daily `04:00` cron configured alongside existing POS/Web Wizard services.

### In Process / Partial
- **Series Bible (Task 2 in [STATE.md](STATE.md)):** Next step is proposing three series ("Kaka ni Dukaan", "Brand Dubyo Kem?", "60 Second Website") from `research/report.md` and `research/research.db` for owner selection.
- **ElevenLabs Web** supports three dedicated browser profiles. Check each login with `python3 eleven_web.py check --account N`.
- **Account Performance Ingest (`research/perf_ingest.py`):** Ready, awaiting Meta Business Suite CSV/JSON export dropped into `research/inbox/`.
- **Render Polish:** `render_v3.py` lower-middle spacing, transparent end-card logo cleanup, and Whisper word-level caption timing (`timing.from_whisper`).

### Needs Keys / External Setup
- **Instagram Auto-Reply & DM (`insta-p8/`):** TypeScript and Next.js production build pass (26 routes), `./scripts/dm_system.sh` ready. Needs Supabase (`schema.sql` + URL/keys) and Meta Instagram Business Login credentials in `insta-p8/.env.local`.
- **Automated LLM Script Generation & IG Graph Posting:** `POSTING_ENABLED` stays `false` until approved; IG Graph posting requires `IG_USER_ID`, `IG_ACCESS_TOKEN`, and a public video URL.

---

## Architecture Overview

```
research/ (ig_saved + viral_collect + teardown) ──▶ research.db + report.md + playbooks
clients/<slug>/client.json + growth.json        ──▶ [planner] ──▶ [generate] ──▶ script.json
script.json ──▶ [voices.py / eleven_web.py / Edge / say / silent] ──▶ [timing] ──▶ per-beat audio
script.json + audio ──▶ [ww_v3 / toon / flow / client / astra / boris / town] ──▶ final.mp4
final.mp4 ──▶ [quality gate] ──▶ [Telegram approve] ──▶ [posting (OFF)]
                                         │
                                   [learning] ◀── metrics
```

---

## Full Repository & Folder Structure

```
ww-reel-machine/
├── reel.py                      # Main CLI: doctor, daily, plan, brief, research-*, teardown, learn-perf, voices, listen, status
├── yt.py                        # YouTube Long-Form & Shorts CLI
├── astra.py                     # Astra 6.3 3D & Montage CLI
├── boris.py                     # Boris 3D + Sculta CLI
├── town.py                      # In This Town 3D Cartoon CLI
├── voices.py                    # Unified TTS router (ElevenLabs API -> eleven_web.py -> Sarvam -> Edge -> macOS say)
├── eleven_web.py                # Human-like real-Chrome CDP ElevenLabs Web UI TTS (accounts 1, 2, 3)
├── voice_engine.py              # Voice synthesis engine wrapper
├── machine.py / client_reel.py  # Legacy & client reel orchestrators
├── ig_research.py / research.py # Legacy Instagram research helpers
├── render_v3.py                 # Data-driven Web Wizard v3 renderer (11 scenes, 1080x1920)
├── render_toon.py               # Cartoon/episode renderer
├── render_zach.py               # 3D Zach-style cafe/character renderer bridge
├── render_v2.py / render_client.py / render.py / render_*.py # Legacy & experimental renderers
│
├── reelmachine/                 # Core 10-station pipeline modules
│   ├── config.py                # Paths, env loading, client config loaders
│   ├── state.py                 # Resumable run state per client/date/slotN
│   ├── planner.py               # Multi-day calendar & pillar/topic/layout rotation (14-day no-repeat)
│   ├── generate.py              # Script generation + self-critique loop
│   ├── scriptcheck.py           # Schema, word-count, and claims validation
│   ├── tts.py / timing.py       # ElevenLabs, Edge TTS, silent fallback, Whisper/beat timing
│   ├── renderers.py             # Renderer dispatch (ww_v3, toon, flow, client)
│   ├── flow_pool.py / flow_render.py # Google Flow (flow-mcp) multi-account pool & video render
│   ├── quality.py               # FFmpeg/PIL quality gate
│   ├── approve.py               # Telegram approval delivery + inline button listener
│   ├── posting.py               # Instagram Graph API posting (gated by POSTING_ENABLED=true)
│   ├── learning.py              # Performance scoring by hook/topic/pillar/layout
│   ├── research.py / scoring.py # Outlier scoring & playbook merge
│   └── daily.py / tools.py / util.py # Daily runner & shared utilities
│
├── research/                    # Viral Research & Teardown Layer (Station 1)
│   ├── db.py                    # SQLite schema & helpers (research.db)
│   ├── ig_saved.py              # Calm human-paced Playwright crawl of IG Saved Posts & Collections
│   ├── viral_collect.py         # agent-reach web search + yt-dlp viral Shorts/Reels collector
│   ├── teardown.py              # ffprobe, ffmpeg scene cuts + 1fps contact sheets, faster-whisper transcripts
│   ├── perf_ingest.py           # Account performance CSV/JSON importer
│   ├── report.py / report.md    # Markdown research report generator
│   └── inbox/                   # Local drop folder for exports & downloaded clips (gitignored)
│
├── astra_system/ + astra-edits/ # Astra 6.3 3D & Montage system (Three.js + Playwright, zero paid APIs)
├── boris_system/ + boris-3d/    # Boris 3D cartoon story reel system
├── sculta/                      # Pure-Rust/WASM sculta-3d (0.4.6) 3D engine replacing Blender
├── in_this_town_system/ + in-this-town/ # In This Town 3D cartoon reel system (Three.js + Puppeteer)
├── yt_system/ + youtube-agent-skill/    # YouTube Long-Form & Shorts pipeline + 11 yt-* skills
├── insta-p8/                    # Instagram Auto-Reply & DM System (Next.js App Router + Supabase + Meta API)
│
├── clients/                     # Per-account configs (client.json + growth.json)
│   ├── web-wizard/              # Web Wizard (renderer: ww_v3 + youtube/ config)
│   ├── ww-series/               # Web Wizard Series (renderer: toon)
│   ├── krishna-jewellers/       # Krishna Jewellers (renderer: client)
│   └── royal-roots/             # Royal Roots (renderer: client)
│
├── skills/                      # Project-local agent skills
│   ├── web-wizard-reel-machine/ # Core reel machine skill
│   ├── astra-edits/             # Astra 6.3 skill
│   ├── boris-3d/                # Symlink to ../boris-3d/skills/boris-3d
│   ├── sculta/                  # Sculta 3D skill
│   ├── in-this-town/            # In This Town 3D skill
│   ├── dark-history-reel/       # Dark History Reel skill & examples
│   └── youtube-system/          # YouTube system skill
├── .claude/skills/              # Claude/Antigravity skill symlinks & 11 yt-* skills
├── vendor_skills/               # Third-party animation/video skills (animate, forma, Gravitas, rea-video, etc.)
│
├── config/                      # Global settings, watchlist.txt, routes.json, voices.json, decision_weights.json
├── deploy/                      # Oracle Ubuntu systemd (ww-reel-listener.service), macOS LaunchAgent, deploy/README.md
├── docs/                        # AGENT_PROMPT.md, TOON_STYLE_SPEC.md
├── samples/                     # Example scripts (ww_v3_example.json, flow_example.json, toon_episode_example.json)
├── scripts/                     # Curated JSON scripts, batch generators, and dm_system.sh
├── styles/                      # Style templates (halfscreen/, talkinghead/)
├── tools/                       # Media utilities (bgm_mix.py, breakdown.py, captions.py, deadspace.py, make_cover.py, probe.py, safezone_check.py)
├── tests/                       # Unit test suite (test_core.py, test_eleven.py, test_flow.py, test_voices.py, test_yt_system.py)
├── assets/ / brand/ / music/    # Brand logos, fonts, BGM, and client media assets
├── data/ / review/              # Runtime non-secret data & contact sheet review artifacts
├── zips/                        # Local storage for source .zip archives (binaries gitignored; see zips/README.md)
│
├── AGENTS.md                    # Non-negotiable workspace safety & verification rules
├── NOTES.md                     # Honest station-by-station verification status
├── STATE.md                     # Current task checkpoint & gotchas
├── LEARNINGS.md                 # Confirmed project-wide rules & lessons
└── LEDGER.md                    # Autonomous verification & check log
```

---

## System-by-System CLI Reference

### 1. Core Reel Machine (`reel.py`)
```bash
python3 reel.py doctor
python3 reel.py daily --client web-wizard --script samples/ww_v3_example.json --tts silent --no-send
python3 reel.py daily --client web-wizard
python3 reel.py daily --all
python3 reel.py plan --client web-wizard --days 14
python3 reel.py listen
```

### 2. Viral Research & Teardown (`research/`)
- `python3 research/ig_saved.py` - Crawl saved Instagram posts and collections using `.ig_session.json`
- `python3 research/viral_collect.py` - Collect and rank viral Shorts/Reels via `agent-reach web search` + `yt-dlp`
- `python3 research/teardown.py` - Extract `ffprobe` metadata, `ffmpeg` scene cuts + 1fps contact sheets, and `faster-whisper` transcripts into `research/research.db`
- `python3 research/perf_ingest.py` - Ingest Meta Business Suite exports from `research/inbox/`
- `python3 research/report.py` - Generate `research/report.md`

### 3. Voice Engine (`voices.py` & `eleven_web.py`)
- Fallback chain: ElevenLabs API (`ELEVEN_API_KEY`) -> `eleven_web.py` (accounts 1, 2, 3 via real Chrome CDP) -> Sarvam -> Edge TTS (`hi-IN-MadhurNeural`) -> macOS `say`.
- Use `python3 eleven_web.py login --account 3` to sign in manually in the dedicated browser. Verify the editor with `python3 eleven_web.py check --account 3`.
- `python3 eleven_web.py speak "Sample" sample.mp3 --account 3` uses only that account. With no flag, the shared web backend prefers slot 3 after its first saved login, then tries slots 1 and 2 if available. Before sign-in it keeps the existing order. Sign-in is manual even when `ELEVEN_EMAIL_3` is configured.
- To select account 3 for a client, set `tts.web_account` to the number `3` in its client JSON and use `--tts elevenlabs_web`. A pinned slot fails if unavailable and does not silently switch providers.

### 4. YouTube Long-Form & Shorts (`yt.py`)
```bash
python3 yt.py doctor
python3 yt.py init-voice --client web-wizard
python3 yt.py plan --client web-wizard
python3 yt.py shorts create --client web-wizard --tts edge
python3 yt.py shorts candidates --srt transcript.srt
python3 yt.py shorts clip --video long.mp4 --srt transcript.srt --framing blur --onscreen-hook "STOP LOSING LEADS"
```

### 5. Astra 6.3 3D & Montage (`astra.py`)
```bash
python3 astra.py doctor
# On a fresh clone: (cd astra-edits && npm ci)
```

### 6. Boris 3D + Sculta (`boris.py`)
```bash
python3 boris.py doctor
python3 boris.py viral-reel --slug late-night-fix
```

### 7. In This Town 3D Cartoon (`town.py`)
```bash
python3 town.py doctor
# On a fresh clone: (cd in-this-town && npm ci)
```

### 8. Instagram Auto-Reply & DM (`insta-p8/`)
```bash
./scripts/dm_system.sh check   # or build, dev, start
```
Configure `insta-p8/.env.local` and apply `insta-p8/schema.sql` in Supabase before starting.

---

## Multi-Device Setup (Fresh Clone)

```bash
git clone https://github.com/Sarveshmehta1504/ww-reel-machine.git
cd ww-reel-machine

# 1. Python dependencies (+ system ffmpeg)
pip3 install -r requirements.txt

# 2. Node dependencies for subprojects you use
(cd astra-edits && npm ci)
(cd in-this-town && npm ci)
(cd insta-p8 && npm ci)

# 3. Environment secrets (never commit .env)
cp .env.example .env
chmod 600 .env

# 4. Verify & test
python3 reel.py doctor
python3 -m unittest discover -s tests
```

---

## Oracle Cloud Ubuntu & macOS Deployment

- **Oracle Cloud Ubuntu:** Deployed at `/home/ubuntu/ww-reel-machine` with `ww-reel-listener.service` (`active` via systemd) and daily `04:00` cron, sharing the host cleanly alongside existing Docker/Web Wizard POS services. See [deploy/README.md](deploy/README.md) for setup and sync instructions.
- **macOS:** Run `./deploy/install_macos.sh` to install the LaunchAgent and `crontab.txt`.

---

## Security & Zero-Leak Rules

- Secrets live strictly in `.env`, `insta-p8/.env.local`, `.ig_session.json`, `.eleven_session.json`, `.eleven_session_2.json`, `.eleven_session_3.json`, and local SSH keys stored outside the repository (`chmod 600` on `.env`, session files, and private keys).
- Never commit, zip, or log `.env`, session files, Chrome profiles, or SSH keys/IPs.
- Large `.zip` archives live locally in `zips/` (`zips/*.zip` is gitignored); only extracted, runnable code is committed to GitHub.
- `POSTING_ENABLED` remains `false` by default; every reel requires owner approval in Telegram.

The public checkout includes source code and pinned dependencies. Client artwork, account data, rendered media, and production audio are omitted. Run `git submodule update --init` after cloning to populate the optional external tools.
