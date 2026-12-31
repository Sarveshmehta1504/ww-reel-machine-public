---
name: web-wizard-reel-machine
description: Daily Instagram reel production for Web Wizard and its clients (research viral reels, script, voice, render, quality gate, Telegram approval). Use when asked to run the reel machine, make today's reel, research viral reels, or add a client.
---
Run from the project root. Stop and tell the owner if anything fails; never guess a command.

## Krishna Jewellers originality

Before writing a new Krishna reel, review `clients/krishna-jewellers/story_history.json`, saved scripts, earlier Flow runs and exports. Compare the relationship, conflict, reveal and ending across the entire archive. A different product, actor or hook does not make the same story new. Skip all first-salary stories. Assign a descriptive `concept_id` and run `python3 -m reelmachine.story_history krishna-jewellers <run-dir>/script.json` before spending credits. Check the premise manually too. Add the finished concept and its source to the history, including rejected concepts.

### Krishna jewellery close-ups

Use one angle and one action per source. Never return to a previous take in a short product edit, even with a new crop. Use the original product on the closing card. Check the generated design against the original before release.

Run `python3 -m reelmachine.reference_audit LINKS references/krishna-jewellers DEST --live` from the project root. LINKS contains one Instagram post or Pinterest pin per line. Provide the Instagram reference exports as SHORTCODE.mp4. Review the sheets and sources.json manually. Agent Reach web reads and public engagement labels describe the page only. Report login pages and missing sources. Stop on challenges or rate limits.

In the edit manifest set `distinct_shots` to true, specify `fps`, and give every edit a source, angle, seconds (start), and stop_frame. Call `reelmachine.shot_guard.check(manifest)` before encoding and pass the same manifest as script to `quality.run_gate` after encoding. Inspect the final contact sheet for similar angles that pixel matching can miss.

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

### Instagram research checks

Run `python3 -m reelmachine.instagram_search HANDLE --client CLIENT --live search` for public accounts. Verify the handle before using `--live profile` or `--live posts`. Without a live flag the command searches saved references and the client's watchlist. Keep these sources separate. Stop on login challenges and rate limits. OpenCLI 2.2.0 was tested with Agent Reach 1.6.3 on this host.

## Original anime films

For an explicit anime request, use the local R14 anime workflow in scripts/anime/README.md. The command `python3 scripts/scene_routes.py R14 render` rebuilds the existing Sun Relay film. Create a new episode folder for a different story and supply original characters, cels, shot timing, movement and sound. Verify the new episode with proof frames and a full decode. The local route has no posting step.

## Web Wizard logo

For web-wizard, including custom R12 builds, source the logo from clients/web-wizard/brand. Check the originals with `(cd clients/web-wizard/brand && shasum -a 256 -c SHA256SUMS)`. Use tm_logo.png on dark surfaces and tm_logo_black.png on light surfaces. Keep tm_logo.jpg as the opaque reference. Preserve all visible pixels including TM. Check the actual output at phone scale. Never substitute a drawn W or typeset the brand in place of its logo.
