---
name: editorial-mind-reel
description: Turn a voiceover (or an existing reel) into a 9:16 "editorial print" motion reel - monochrome paper & dark-pitch worlds, halftone + grain, Archivo Black hero words over Libertine italic lead-ins, magazine HUD, and fully procedural assets (brain, eye, backlit player card, volumetric spotlight, tactical pitch) - rendered with HyperFrames. Use when the user wants a viral-style reel "in the editorial / mind reel style", wants to recreate or rebuild a reference reel from scratch without its footage, or provides audio and asks for a kinetic, word-synced vertical video.
---

# Editorial Mind Reel

Builds a 1080×1920 reel entirely from code: every visual is generated procedurally in canvas/SVG, every word is synced to a whisper.cpp word-level transcript. The bundled `template/` is a complete, working 14-second example ("A true footballer doesn't just play with his feet, he plays with his mind…") - adapt it, don't start from a blank page.

Read `references/style-guide.md` before building. It holds the palette, type system, asset recipes, motion vocabulary, seams and pitfalls.

## Requirements
- Node 18+, ffmpeg/ffprobe, HyperFrames CLI (`npx hyperframes`).
- whisper.cpp built locally (`build/bin/whisper-cli`) + a model (large-v3-turbo recommended).

## Workflow

### 1. Set up the project
Copy `template/` to a new project folder (e.g. `reel/`). Keep only ONE composition HTML at the project root.

### 2. Transcribe (frame-accurate words)
```bash
bash <skill>/scripts/transcribe.sh input.mp4 reel/assets /path/to/whisper.cpp
```
Produces `assets/vo.m4a` (the audio track) and `assets/words.min.json`, and prints a `start  word` table. Every reveal time in the composition comes from this table.

### 3. (Optional) Study a reference reel
If the user gives a reference video to recreate:
```bash
bash <skill>/scripts/analyze.sh reference.mp4 reel/ana
```
Read the `sheet*.jpg` (overview) and `fine*.jpg` (10 fps, one row = one second) sheets and `k*.jpg` keyframes. Write down for each scene: time range, background world, hero asset, camera move, text placement, and the seam into the next scene. Rebuild the look procedurally. Never copy footage, and never recreate a real person's likeness (use the generic backlit silhouette).

### 4. Plan the beats
Split the transcript into phrases. For each phrase pick **one hero word** (big Archivo Black); the rest is the Libertine italic lead-in. Group phrases into 2-4 scenes (worlds). Pick a seam per scene change: zoom-through, pupil/object dive, or rack-in (see the style guide).

Template scene map (retime/replace these):
| Scene | Time | World | Hero asset | Words |
|---|---|---|---|---|
| s1 | 0-4.75 | paper | player card → split → brain + callouts | a true footballer / doesn't just play with his FEET / he plays with his MIND |
| s2 | 4.75-6.75 | paper | eye + focus rings | he thinks QUICKLY / has VISION |
| s3 | 6.75-14 | dark pitch | brain disc, spotlight cone, players, passes | and uses his INTELLIGENCE / to CONTROL / not only his SPACE / but the entire FIELD |

### 5. Adapt the composition
In `index.html`:
- Set root `data-duration`, the `<audio>` duration and the scene `.clip` `data-start`/`data-duration`.
- Change text blocks (`data-words` for word reveals, `data-chars` for letter reveals) and their times: `wordsAt(id, [t...])`, the `HIDE` map (the time each block becomes visible), and the hero `fromTo` calls.
- Retime camera/asset tweens to the new word times. Every move must land on a word.
- Swap or re-seed assets: all generators are pure functions of seeds (`rng(seed)`, `hash(x,y,seed)`), so change seeds or shape constants for variety. New topics need new hero assets; follow the same recipe pattern (SDF silhouette → procedural detail → normal-mapped lighting → halftone shadows).
- Update HUD text (issue mark, series, figure labels).

### 6. Verify, then render
```bash
npx hyperframes check
npx hyperframes snapshot --at 0.7,2.4,4.3,5.9,8.0,10.6,13
npx hyperframes render -o reel_9x16.mp4
```
Read the snapshot contact sheet(s) before rendering. Look for: text visible before its time, text overlapping the HUD, stuck layers at t=0, dead frames between seams. Overlap/occlusion warnings from intentional layering are expected. Fix lint **errors**.

## Deliverable
A 1080×1920 30 fps MP4 with the original voiceover. Report the scene map, the procedural assets built, and anything not verified (e.g. a render not watched end to end).

## Licensing notes
Bundled fonts: Archivo Black (SIL OFL), Linux Libertine italic (SIL OFL / GPL), DejaVu Sans Mono (free license). GSAP is loaded from jsDelivr. The template contains no third-party footage or likenesses.
