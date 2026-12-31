---
name: cpp-3d-reels
description: Route R10 (cpp_3d) - Produce scene-by-scene 9:16 C++20 3D animated Instagram Reels using cpp-3d-styles (`studio.hpp` software rasterizer, shadow maps, SSAO, filmic finish) and ElevenLabs Web (`eleven_web.py`) voiceover ONLY.
---
Run from the `ww-reel-machine` root.

## 1. Health Check
```bash
python3 cpp3d.py doctor
```
Verifies `cpp-3d-styles/`, `clang++`, `ffmpeg`, `ffprobe`, `PIL`, `numpy`, and `eleven_web.py` session files.

## 2. Voice Policy (ElevenLabs Web ONLY)
This route uses `eleven_web.py` (`--voice "Ayush M" --account 1`, `--account 2` or `--account 3`) **only**. Never fall back to `edge-tts` or `say` on Route `R10`.
- Verify login: `python3 eleven_web.py check` (or `--account 2` / `--account 3`).
- If not signed in, run `python3 eleven_web.py login` once manually in Chrome.

## 3. Find a Visual Style
```bash
python3 cpp3d.py styles "warm cozy cafe steam"
```
Wraps `cpp-3d-styles/styles.py` to inspect any of the 630 C++20 3D styles.

## 4. Render Scene-by-Scene `@steamedstartup` Episode
```bash
python3 cpp3d.py render-steamed --voice "Ayush M" --account 1
```
- Compiles and runs `runs/cpp3d_steamed/steamed_episode.cpp` (`540x960` -> `1080x1920` lanczos @ `24 fps`, 648 frames).
- Synthesizes each scene's Hindi/Hinglish dialogue exclusively via `eleven_web.py speak`.
- Composites `@steamedstartup`-style hook text, floating IG comment card, commission drain badge, hero pill, A/B vote buttons, speaker tags, and word-synced captions.
- Runs `reelmachine/quality.py` (`check.json`) and writes `contact_sheet.png` + `final.mp4`.

## 5. Quality Gate
Always verify `runs/cpp3d_steamed/check.json` has `"pass": true` and `"approved_ready": true`, and visually inspect `contact_sheet.png` before sending to Telegram or Postiz.
