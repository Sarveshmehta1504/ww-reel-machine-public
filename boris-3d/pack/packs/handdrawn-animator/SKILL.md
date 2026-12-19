---
name: handdrawn-animator
description: Turn narration audio (a video or audio file) into a fully hand-drawn, word-synced animated explainer rendered frame by frame in pure JavaScript (Node + canvas), up to 4K. Transcribes with whisper.cpp for word-level timestamps, then Claude authors procedural scenes (wobbly "boiling" ink lines, watercolor washes, cross-hatching, handwritten labels, simulations like flocking, physics, cellular automata, fractals) that react to each spoken word. Two looks: "sketchbook" (clean ink + watercolor on paper) and "illustrated" (full-bleed engraved backgrounds, hatching, drop shadows, print grain, construction lines). Use when the user asks to animate a video/podcast/voiceover, "hand draw every frame", make a JavaScript-drawn animation from audio, or re-render an animation in a different style.
---

# Hand-drawn Animator

Audio in → word timestamps → procedurally drawn scenes → parallel 4K render with the original audio.
Everything visual is code: no images, no stock, no generative video. Every frame is drawn by `lib.js` primitives.

## Requirements
- Node 18+ and `npm i @napi-rs/canvas` in the skill's `scripts/` folder (run once).
- ffmpeg on PATH (NVENC encoder for speed; set `"encoder": "libx264"` in anim.json if no NVIDIA GPU).
- whisper.cpp build + a ggml model (large-v3-turbo recommended). CUDA build makes transcription take seconds.
- Fonts: Windows' Ink Free / Segoe Print are used by default. On macOS/Linux set `FONT_INK`, `FONT_PRINT`, `FONT_PRINTB` to any handwriting .ttf files.

## Workflow

### 1. Transcribe (word-level, frame-accurate)
```bash
node scripts/transcribe.js "<input video or audio>" <project-dir> --duration 300 --whisper "<whisper.cpp dir>"
```
Options: `--start <sec>`, `--duration <sec>` (omit for full length), `--model <ggml.bin>`, `--lang en`.
Produces `words.json`, `transcript.txt` (sentences with start times plus every word timed), `audio.m4a`.
**Read `transcript.txt` fully before designing anything.** The script's sentence starts are your scene boundaries.

### 2. Create `<project>/anim.json`
```json
{ "name": "my_video", "style": "illustrated", "captions": false, "fps": 30, "encoder": "hevc_nvenc" }
```
`style`: `"sketchbook"` or `"illustrated"`. `duration` is optional (defaults to the scenes' `DURATION` or the last word).

### 3. Author `<project>/scenes.js`
Start from `examples/scene-template.js`.
Read `references/api.md` for every drawing primitive.

Design rules that make it good:
- **One scene per sentence or idea**, typically 3 to 15 s. Every scene is a small visual metaphor for what is said, not a slideshow of text.
- **Sync to words.** Look up exact times in `transcript.txt` (or with `T(/regex/, after)`) and trigger each reveal with `appear(t, wordTime, dur)`. Nouns get drawn the instant they are spoken; lists pop in item by item.
- **Draw on, don't fade in.** Pass `prog` to strokes, icons and text so they visibly draw themselves. `easeBack` pops for objects.
- **Something is always moving**: simulations (`ballsSim`, `boidsSim`, Game of Life, ant trails, orbiting atoms), slow rotation, bobbing, cascades. Static frames look dead.
- **Emergence-style payoffs**: show parts first, then have them combine (lerp from scattered positions to a formation, then draw bonds).
- Text is sparing: short handwritten labels and headlines, never paragraphs. Leave the bottom ~120 px clear if captions are on.
- Keep content inside x 80-1840, y 60-900 of the 1920×1080 logical canvas (rendered at 2× for 4K).
- Illustrated style: export `KIND = [[startSec, 'navy'|'cream'|'peach'|'sky'|'wood'|'tile'|'map'], ...]` to pick each scene's background. Alternate light and dark settings for rhythm. Ink automatically flips to cream on `navy`.
- Everything must be **deterministic from `t`** (seeded `rng`, `nz` noise, `sim()` wrappers). Workers render chunks out of order.

### 4. Preview stills, look at them, fix, repeat
```bash
node scripts/render.js png <project> 6,26,44,51,74.5 1
```
Writes `<project>/preview/f_<t>.png` at 1080p. Tile many into one contact sheet with ffmpeg `xstack` and Read it. Check every scene at a moment after its key reveals. Look for overlaps, off-frame elements, empty frames and broken simulations.

### 5. Render
```bash
node scripts/main.js <project> --workers 6 --scale 2
```
`--scale 2` = 3840×2160, `1` = 1080p. A 5-minute 4K render takes about 2-4 minutes on a modern GPU/CPU.
Output goes to `<project>/<name>_<style>_2160p.mp4`. **It never overwrites**: an existing file gets a `_v2`, `_v3`... suffix. Keep every version.

## Files
- `scripts/lib.js`: drawing toolkit (noise, strokes, washes, hatching, handwriting, 40+ icons, paper)
- `scripts/bg.js`: illustrated-style backgrounds, construction lines, print grain
- `scripts/render.js`: frame renderer (preview PNGs or encoded segments), crossfades, camera push, captions
- `scripts/main.js`: parallel render + concat + audio mux
- `scripts/transcribe.js`: ffmpeg + whisper.cpp → words.json
- `references/api.md`: primitive reference
- `examples/scene-template.js`: minimal starting scenes.js

