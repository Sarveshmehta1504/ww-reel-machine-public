---
name: 3d-science-shorts
description: Plan, narrate, animate (living stills or procedural 3D), and edit vertical 1080x1920 30fps explainer shorts with word-timed captions and animated counters (`3d-science-shorts/` + `science_shorts_system/` + `science_shorts.py`).
---

Run from the `ww-reel-machine` root.

## 1. Health Check
```bash
python3 science_shorts.py doctor
```
Verifies `3d-science-shorts/`, Python 3.10+, Chrome, FFmpeg/FFprobe, OpenCV (`cv2`), Kokoro ONNX + models, `faster-whisper`, `edge-tts`, and `eleven_web.py` session status.

## 2. Living Stills & Story-Ad Route (`plan.json` + `script.txt` -> `edit.py`)
```bash
# Initialize from harbour example or Web Wizard viral story ad
python3 science_shorts.py init-stills my-short --example harbour
python3 science_shorts.py voice-plan my-short
python3 science_shorts.py prompts my-short
python3 science_shorts.py alive my-short --masks
python3 science_shorts.py alive my-short
python3 science_shorts.py edit my-short
```

## 3. Local Procedural 3D Route (`story.json` -> `render.py`)
```bash
python3 science_shorts.py init-3d my-3d --example harbour
python3 science_shorts.py render-3d my-3d --stills
python3 science_shorts.py render-3d my-3d --draft
python3 science_shorts.py render-3d my-3d
```

## 4. Web Wizard Viral Instagram Story Ad
```bash
python3 science_shorts.py web-wizard --tts kokoro
# Or with Edge / human-like ElevenLabs Web:
python3 science_shorts.py web-wizard --tts edge
python3 science_shorts.py web-wizard --tts elevenlabs_web --voice Vikram
```

See `3d-science-shorts/SKILL.md` and `3d-science-shorts/reference/` for full options (`overlays` counters, `alive` motion masks, `avoid` boxes, `--cuts hard`, `--fx whoosh.wav`, and 30 procedural 3D blocks).
