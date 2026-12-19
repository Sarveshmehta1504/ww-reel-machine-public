---
name: in-this-town
description: Render a vertical "In this town" 3D cartoon with block characters, animal reveals, coins, one-word captions and narration (`in-this-town/` + `in_this_town_system/` + `town.py`). Runs locally with Three.js, Chrome and FFmpeg.
---

Run from the `ww-reel-machine` root.

## 1. Health Check
```bash
python3 town.py doctor
```
Verifies `in-this-town/`, Node.js 20+, `node_modules` (`puppeteer-core`, `three`), Chrome with WebGL 2, `ffmpeg`, `ffprobe`, `edge-tts`, and `eleven_web.py` session status.

## 2. Quick Preview, Contact Sheet & Still
```bash
python3 town.py init my-town --template payday
python3 town.py sheet my-town
python3 town.py still my-town --time 5.9 --width 540
python3 town.py render my-town --preview --silent
```

## 3. Full 1080x1920 Render (Native / Edge / Human-like ElevenLabs Web)
```bash
# Built-in macOS say + melody (default)
python3 town.py render my-town

# Free Microsoft Edge Neural TTS
python3 town.py render my-town --tts edge

# Human-like real-browser ElevenLabs Web UI (requires `python3 eleven_web.py login`)
python3 town.py render my-town --tts elevenlabs_web --voice Vikram

# Web Wizard branded episode
python3 town.py web-wizard --tts edge
```

See `in-this-town/SKILL.md` for all shot types (`street`, `aerial`, `training`, `hero`, `best`, `shrug`, `pitch`, `flight`, `pet`, `garage`, `lineup`, `walk`, `door`, `timer`, `coins`, `reward`, `pool`, `flock`, `rest`, `gym`, `clouds`), cast IDs (`0..5`), and story JSON rules.
