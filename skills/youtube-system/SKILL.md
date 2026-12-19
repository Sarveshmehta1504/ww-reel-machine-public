---
name: youtube-system
description: YouTube Long-Form and YouTube Shorts production system powered by youtube-agent-skill and reelmachine. Use when planning, scripting, packaging, editing, clipping, or creating YouTube videos or YouTube Shorts.
---
Run from the project root. Never publish automatically; every workflow ends at the `ship it, or change it?` gate.

## Installed Skills & Tools
- Upstream skills: `youtube-agent-skill/skills/yt-*` (also installed locally in `.claude/skills/yt-*`: `/yt-script`, `/yt-package`, `/yt-edit`, `/yt-comment`, `/yt-plan`, `/yt-viral`, `/yt-retention`, `/yt-shorts`, `/yt-seo`, `/yt-chapters`, `/yt-audit`).
- Unified CLI: `python3 yt.py <command>`.

## Setup & Health Check
1. `python3 yt.py doctor` — verifies `ffmpeg`, `ffprobe`, all 6 `youtube-agent-skill` tools, `.claude/skills/yt-*`, and client `voice.md` profiles.
2. `python3 yt.py init-voice --client <slug>` — creates `clients/<slug>/youtube/voice.md` from `youtube-agent-skill/templates/voice.md`.

## YouTube Long-Form Workflow
- `python3 yt.py plan --client <slug> --days 7` — weekly cadence: 1 anchor long-form, 1 cheap long-form, 3 Shorts.
- `python3 yt.py hook-score --hook "..."` (or `--file hooks.txt`) — scores hooks via `hookscore.py`.
- `python3 yt.py package --title "..." --thumb "..."` — lints title + thumbnail pairing via `title.py`.
- `python3 yt.py edit --srt transcript.srt` — edit decision list (dead air, fillers, retakes) via `deadair.py`.
- `python3 yt.py chapters --srt transcript.srt` — validated YouTube chapters via `chapters.py`.
- `python3 yt.py retention --csv retention.csv --srt transcript.srt` — Studio retention leak analysis.
- `python3 yt.py viral --file collected.json --min 2.0` — niche outliers ranked by own-channel median.
- `python3 yt.py bundle --client <slug> --topic "..." --title "..." --thumb "..." --hooks "h1" "h2"` — writes `runs/youtube/<client>/<date>/<topic>/bundle.json`.

## YouTube Shorts System
- **Create a new 9:16 Short**: `python3 yt.py shorts create --client <slug> --tts edge` (or `--tts silent` for dry run, `--script path.json`, `--onscreen-hook "..."`). Outputs `runs/youtube_shorts/<client>/<date>/slot<N>/final.mp4`, `check.json`, and `metadata.json` (`#Shorts`, hook score, title lint).
- **Find Short candidates in a long video**: `python3 yt.py shorts candidates --srt transcript.srt --top 5`.
- **Clip a long video into a 9:16 Short**: `python3 yt.py shorts clip --video long.mp4 --srt transcript.srt --framing blur --onscreen-hook "..." --new-hook "..."`. Enforces `1080x1920`, `<= 59.5s`, audio loudness, and writes `final.mp4` + `metadata.json`.
