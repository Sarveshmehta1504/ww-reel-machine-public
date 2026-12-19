---
name: ps1-lowpoly-video
description: Turn a narration/voiceover (or the audio of an existing video) into a fully procedural, character-driven PS1-style low-poly animated film rendered with Three.js - word-synced shots, a cast of expressive low-poly characters with pixel-art faces, detailed procedural sets and props, cinematic camera moves, retro pixel-font captions, rendered at 1080p with parallel GPU workers and encoded at high bitrate. Use this whenever someone wants to "animate a video from scratch", re-animate a short or explainer from its narration in "PS1 style", "PlayStation 1 / retro low poly / N64-era" look, "Three.js video", "procedural animation from audio", or wants storytelling scenes (people, rooms, props) generated from a transcript - even if they only hand over an mp4/mp3 and say "make it PS1". Also use to continue, improve (v2, v3…) or re-render a project built with this skill.
---

# PS1 Low-Poly Video from Audio

Build a narrated short film entirely in code. Nothing is downloaded or drawn by hand. Every mesh, texture, face, font glyph and camera move is generated procedurally from the narration's word timings.

![preview](assets/preview.jpg)

## Why the pieces are the way they are

- **Everything is a pure function of time.** Frames render in parallel across many headless Chrome workers, in any order. A shot's `update(lt)` therefore has to compute everything from `lt`: no accumulated state, no `Math.random()`. Use `rng(seed)` from `engine.js`.
- **The PS1 look comes from the renderer, not from post effects.** It rests on four things:
  - vertex snapping (wobble)
  - per-vertex lighting on faceted low-poly geometry
  - a 960×540 render scaled up with nearest-neighbour filtering to 1920×1080
  - 15-bit colour with a 4×4 Bayer dither
  Keep post-processing at that. Heavy CRT, scanline or bloom filters look cheap and compress badly.
- **Captions use a built-in 5×7 pixel font** drawn on an overlay canvas at full 1080p resolution: 2-3 words at a time, a thick black outline, and the current word highlighted. There's no font file to license or download.
- **Verification is visual.** Contact sheets of rendered frames catch most problems: cameras inside geometry, faces hidden, mirrored text, a pillar blocking the subject. Look at them after every batch of shots.

## Requirements

Node 18+, ffmpeg/ffprobe on PATH, Chrome/Chromium/Edge (`CHROME_PATH` overrides detection), and a Whisper implementation for word timestamps: whisper.cpp, openai-whisper, faster-whisper or WhisperX. A GPU is strongly recommended. The renderer uses ANGLE (D3D11 on Windows, Metal on macOS, Vulkan on Linux) and prints the GPU it got, so confirm it's not SwiftShader.

## Workflow

### 1. Create the project
```bash
node <skill>/scripts/new_project.mjs <projectDir> <narration.mp3|.wav|video.mp4>
```
This copies `assets/template/`, extracts `audio.wav` (for the final mux) and `vo16.wav` (16 kHz mono, for Whisper), sets `DURATION` in `scenes.js`, and runs `npm install`.

### 2. Get word-level timestamps
Use whatever Whisper the user has. Examples:
```bash
# whisper.cpp - one word per segment, DTW token timing for frame accuracy
whisper-cli -m ggml-large-v3-turbo.bin -f vo16.wav -l en -ml 1 -sow -dtw large.v3.turbo -ojf -of words
# openai-whisper
whisper vo16.wav --model medium --word_timestamps True --output_format json
```
Then run:
```bash
node <skill>/scripts/whisper_to_words.mjs words.json <projectDir>/words_clean.json
```
It also prints the transcript sentence by sentence as `word@seconds`, which is the raw material for the shot list.

### 3. (Optional) Study a reference video
If the user supplies the original video and wants you to look at it, run:
```bash
node <skill>/scripts/ref_sheets.mjs original.mp4 ref
```
Read the resulting `sheetN.png` files (1 tile = 1 second). Write down:
- the cast (who, what they wear, hair, build)
- the recurring sets and their palette
- the shot types (close-ups, inserts, top-down shots, POV shots)
- the camera behaviour
Then rebuild those ideas procedurally rather than copying frames.

If the user says not to look at the video, work from the audio and transcript only.

### 4. Write the shot list before any code
Go sentence by sentence. For each beat, write: start time (a word's start, a few frames early), shot type, set, cast, action, expression, camera move, and any on-screen props or text. The narration drives the edit:
- Cut on sentence or clause boundaries, and put visual "hits" on the key word (a card appears on "VIP", chips vanish on "tokens").
- Aim for 1.5-4s per shot. Mix wides, mediums, close-ups and inserts: hands, objects, top-down shots, a POV shot. A run of medium shots feels flat.
- Literal and metaphorical beats both work. Floating "?" sprites, a rain cloud, spinning clocks and a "RISK MGMT" meter draining were all effective in the example project.
- Keep one consistent cast and a few reusable sets. That reads as a real film and saves build time.

### 5. Build sets, cast and props
Read `references/engine-api.md` for the full API. The template ships with:
- `engine.js`: the PS1 shader and materials, geometry helpers, canvas textures, pixel font, signs, camera keys, poses, disposal.
- `char2.js`: a realistic-proportion rig built from:
  - a sculpted head with a 64×64 pixel face texture and about 20 expressions
  - hair styles made of strands
  - fabric textures
  - jacket, tie, dress and fur options
  - five-finger hands, blob shadows, breathing and eye darts
- `assets.js` / `assets2.js`: a big prop library, including:
  - tables, a roulette wheel, chips, bills, slot machines
  - lamps with glow halos and light pools
  - a bar, plants, beds, plates, glasses, a ladder, speakers
  - a full parameterised interior (`hallSet`) with seated extras, dealers and background walkers
- `shotkit.js`: helpers such as `wp()` (world position of a hand, to attach props), `floaters()` (hearts, sparkles, notes), `armProp()` (hand inserts), `smoke()`, `hallShot()`.

Reuse and restyle these, but build new props and sets for the new story in the same style: primitives, faceted normals, small nearest-filtered canvas textures, a few hundred triangles each. `references/example-casino/` holds a complete 37-shot film (`sc_a.js`, `sc_b.js`) that shows every pattern in context.

What makes it look good rather than like a prototype:
- Characters have faces that act. Change `setFace` on the words, and give every pose a little idle motion (`P.idle`).
- Light is motivated. Put a point light where the lamp is. `hall.light(focus, …)` picks the lamps nearest the action. Add halos to bulbs, pools of light under lamps, and blob shadows under everything.
- Sets are dressed: carpet pattern, wall trim, art, plants, background people walking.
- The camera always moves a little (`camKeys` plus `handheld`). Push in on key lines, and use whip pans (`whipIn`/`whipOut`) or motion blur (`blur`) for energy.

### 6. Write shots in `scenes.js`
Each shot looks like this:
```js
const Shot = { start: 12.9, whipIn: 1, build() {
  const { scene, cam, h } = hallShot({ seed: 9 });        // or base(fov, clearColor)
  const w = makeWoman(); scene.add(w.root);
  return { scene, camera: cam, update(lt) {               // lt = seconds since shot start
    h.light(V(0.5, 1, 3), { warm: 0.2 }); h.update(lt);   // or setLights({...}) - call EVERY frame
    pose(w, { ...P.idle(lt), ny: Math.sin(lt * 2.5) * 0.6 });
    w.setFace(lt < 0.5 ? 'confused' : 'dizzy', lt);
    camKeys(cam, lt, [[0, [2, 1.8, 3], [0.5, 1.5, 3.2], 42], [1.5, [1.6, 1.7, 2.6], [0.5, 1.55, 3.2], 40]]);
    return { blur: 3, shutter: 0.05 };                    // optional: fade, flash, blur, shutter
  } };
} };
```
Split long files by act (`sc_a.js`, `sc_b.js`) and combine them in `scenes.js`. Shots are sorted by `start`, and each lasts until the next one begins.

### 7. Verify with contact sheets, and iterate
```bash
node render.mjs snap 0.8,2.0,3.5,5.5,6.8,7.9
```
This writes `snaps/tX.png` and `snaps/sheet.png`. Look at the sheet for every new batch of shots, and fix things before moving on. The usual defects, with fixes, are in `references/lessons.md`. Common ones: the camera inside a wall, table or head; a pillar or chair back blocking the subject; faces seen from behind; signs clipped at the frame edge; billboards mirrored; windows showing daylight after they were "blocked"; a scene too dark.

Also sample the whole timeline every ~3 seconds once, to judge pacing and variety.

### 8. Render and encode
```bash
node render.mjs full 10              # 10 parallel Chrome workers -> frames/f00000.png ...
node render.mjs full 4 35.9 37.1     # re-render just a time range after a fix
node <skill>/scripts/encode.mjs <projectDir> final.mp4
```
The encoder tries NVENC, then VideoToolbox, QSV and AMF, and falls back to libx264 CRF 14. It targets about 40 Mbps, because PS1 dither and vertex jitter turn blocky at low bitrates. On an RTX-class GPU, 90 s at 30 fps renders in about 30 s without motion blur and about 4 minutes with it. Scale workers to your CPU cores.

### 9. Versions
When the user asks for "v2 / better", copy the project to a new folder, keep the old render, and upgrade in layers: rig and assets first, then lighting, then shots. Re-verify with contact sheets.

## Captions
Configure them in the `CAPTIONS` block at the top of `captions.js`: `position` ('bottom' | 'middle' | 'top'), `px` (8 gives about 56 px caps at 1080p), `outline`, `maxWords`, and the colours. Chunks break on punctuation, pauses, and 3 words or 15 characters. Set `enabled: false` for a clean plate.

## Files
- `assets/template/`: the project skeleton copied by `new_project.mjs` (engine, rig, props, renderer, demo `scenes.js`).
- `scripts/`: `new_project.mjs`, `whisper_to_words.mjs`, `ref_sheets.mjs`, `encode.mjs`.
- `references/engine-api.md`: the API for every module, the pose-sign conventions, expressions and material options. Read it before writing shots.
- `references/lessons.md`: the defect checklist and the craft notes that made the example film work.
- `references/example-casino/`: a complete worked example (an 89 s casino explainer film, V3) to copy patterns from.
