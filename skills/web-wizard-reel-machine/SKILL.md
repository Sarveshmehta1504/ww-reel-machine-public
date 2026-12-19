---
name: web-wizard-reel-machine
description: Daily Instagram reel production for Web Wizard and its clients (research viral reels, script, voice, render, quality gate, Telegram approval). Use when asked to run the reel machine, make today's reel, research viral reels, or add a client.
---
Run from the project root. Stop and tell the owner if anything fails; never guess a command.

## Daily (what cron runs)
1. `python reel.py doctor` - fix every FAIL first.
2. `python reel.py daily --all` (or `--client <slug>`). It plans the topic (no repeat in 14 days), writes + validates + self-critiques the script, voices each scene, renders, runs the quality gate (auto-fixes up to 3 times) and sends the reel to Telegram with Approve / Redo / Change-topic.
3. Read `runs/<client>/<date>/slot0/check.json`. If `pass` is false, report exactly which check failed (`python reel.py status` lists the latest runs). Do not send failed reels on.

## Weekly research (agent job - needs the owner's logged-in Chrome)
1. `python reel.py research-task --client <slug>` writes `research/<slug>/TASK.md` with the exact data schema and watchlist.
2. Install and verify Agent Reach from its own docs (`uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip`, `agent-reach setup`, `agent-reach add instagram`); read `agent-reach --help` and its installed skill for the real Instagram commands. Collect public reels only, randomised delays, stop on any login challenge or rate limit.
3. Save the JSON as `research/<slug>/raw/<date>.json`, then `python reel.py research-ingest --client <slug>` (ranks by outlier score).
4. Download the top reels to `references/<slug>/` (Agent Reach, fallback `yt-dlp --cookies-from-browser chrome`). For each write a teardown JSON to `research/<slug>/teardowns/<id>.json` with: url, outlier_score, duration_sec, wpm, hook_text, hook_formula, structure, cta, caption_style, topic. Then `python reel.py teardown --client <slug>` merges them into `playbooks/<slug>.json`.

## Other commands
`plan --client X --days 14` (preview calendar) | `brief --client X` | `voices` (ElevenLabs voices/models on the account) | `listen` (Telegram buttons) | `learn-perf --client X --file posts.json`.
Test voice without keys: `--tts silent` (placeholder tones, never sent for approval). Free real voice: `--tts edge`.

## Google Flow (`R7 flow_agent`)
See `skills/google-flow-agent/SKILL.md` and `docs/VEO_FLOW_GUIDE.md`. Always enforce `9:16`, `omni1.2 flash`, `with_audio=True`, `720p`, `<=15s`, `1x` clip count, clean images immediately after download, and run `reelmachine/watermark.py` on video as the second-to-last step before final encode & QC.

## Add a client
Create `clients/<slug>/client.json` (copy royal-roots or web-wizard) and `clients/<slug>/growth.json` (pillars + topics). Put logos/products under assets/<name>/. `python reel.py doctor`, then `python reel.py daily --client <slug> --tts silent --no-send` to dry run.
