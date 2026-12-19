---
name: smooth-recut
description: Package any talking-head or voiceover video with Apple-style, buttery-smooth animated text and graphics synced to the speech, on a HyperFrames 4K canvas. Use when the user wants their footage "edited like my intro", wants smooth/Apple/clean motion graphics on real footage, or invokes /smooth-recut. Topic-agnostic. Encodes a house doctrine (three speed graphs, overlapping nulls, word ramps, subtle zooms, no shake). Overrides generic HyperFrames motion advice.
---

# Smooth Recut

Turn a recorded clip into a finished piece with animated text and graphics that support
what is being said, in the house style: SF Pro/Inter type, Apple palette, three speed
graphs, overlapping movement, word-by-word ramps, subtle camera zooms, footage untouched.

**The doctrine is `references/editing-style.md`. Read it fully before touching HTML.**
It overrides `/hyperframes-animation`, `/talking-head-recut` motion tables and every
generic ease. Generic defaults (power2 fades, back.out pops, big blurs, crossfades,
idle wobble, camera shake) are banned.

## Inputs
- A local video file (any topic, any length). Talking head, screen recording with VO,
  or B-roll with narration all work; the face-safe rules apply only when a face is present.
- Optional: a brief, brand colors, a reference cut. Never ask a style question that the
  doctrine already answers.

## Workflow

### 1. Project
```bash
HYPERFRAMES_SKIP_SKILLS=1 npx hyperframes init <name> --video <clip> --skip-transcribe --non-interactive --resolution landscape-4k
cd <name>
mkdir -p motion fonts vendor
cp "<SKILL_DIR>/assets/motion/smooth.js" motion/
cp "<SKILL_DIR>/assets/fonts/"* fonts/
cp "<SKILL_DIR>/assets/vendor/gsap.min.js" vendor/
cp "<SKILL_DIR>/references/editing-style.md" .
```
Append the "HOUSE STYLE" block from `templates/CLAUDE-house-style.md` to the project's
`CLAUDE.md` so every later session reads the doctrine first.

Re-encode a render copy with a keyframe every frame (the original stays untouched):
```bash
ffmpeg -y -i <clip> -c:v libx264 -preset fast -crf 18 -g 30 -keyint_min 30 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k input-video.mp4
```
Use `--resolution landscape` (1080p) only if the source is below 4K.

### 2. Transcript (word-level)
Fast path, GPU: a local whisper.cpp build with `ggml-large-v3-turbo.bin`:
```bash
ffmpeg -y -i input-video.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le vo.wav
"<whisper.cpp>/build/bin/whisper-cli.exe" -m "<whisper.cpp>/ggml-large-v3-turbo.bin" -f vo.wav -ojf -of transcript -t 8 -np
```
Fallback: `python` + `faster_whisper` with `word_timestamps=True`. Save `transcript.json`.
Correct proper nouns; keep timestamps.

### 3. Frame study
Extract 6 frames across the clip (`ffmpeg -ss T -frames:v 1`), look at them, and write
the **safe zone** into `storyboard.json`: where the face/subject sits, which columns are
free, where the chest band is. Text goes beside the subject, never on it (one scripted
joke is the only exception).

### 4. Storyboard
Plan one card per spoken thought, landing on the **stressed word** (word start − 0.08 s).
Pace: ~5 s per card for dense scripts, 8-12 s for reflective ones, minimum 5 cards.
Each card gets: id, start/end, column (left/right/chest), content, the motion recipe
(`ramp` / `maskUp` / `cardIn` / `react` / `grow` / `count`), any zoom, and its exit.
Plan **clean-footage moments** deliberately for personal beats.

### 5. Build `index.html`
Start from `templates/composition-skeleton.html`. Rules that matter most:
- Structure: `#cam-drift > #cam-snap > #stage > (video, #gfx > scenes)`. Every scene is a
  `.scene.clip` with `data-start`/`data-duration`; inside it, nulls `.n` wrap content.
- Only `window.SMOOTH` helpers for motion: `ramp`, `rampOut`, `maskUp`, `cardIn`,
  `cardOut`, `scaleAway`, `drift`, `move`, `react`, `grow`, `count`, `punchIn`, `zoomOut`.
  Never call `S.wiggle`.
- Every card: entrance (`snapOut`) → `drift` on its parent null while it holds → exit
  (`exitIn`). Next movement starts at the midpoint of the previous one.
- Zooms: punch 5-9 % with 1.5-2 % drift, origin between the subject and the active
  column; zoom-out with `mid`; opening push 3 %; final push 12 % into the cut.
- Type: Inter 700 headlines 150-190 px (4K), Inter 500 labels, white, shadow
  `0 6px 24px rgba(0,0,0,.45)`, letter-spacing −0.02 em. Palette: `#007AFF #34C759 #FF9500 #FF3B30 #E5E5EA #8E8E93 #1C1C1E`. Pick one accent that matches the footage's light.
- Masks: `.mask { overflow:hidden; padding:6px 400px; margin:0 -400px }` so sideways
  exits are not clipped.

### 6. Verify with stills, not renders
```bash
npx hyperframes check
npx hyperframes snapshot . --at <every landing moment>,<every mid-transition moment> --no-end
```
Read the contact sheets. Fix collisions, empty cards, clipped exits, edge-crowding at
zoom, then re-snapshot. Only then render.

### 7. Render
```bash
PRODUCER_BROWSER_GPU_MODE=hardware HF_DE_SINGLE_MIN_FRAMES=0 npx hyperframes render . -o output.mp4 --fps 30 --workers 8 --gpu
```
Deliver `output.mp4`; list the cards and zooms in one short table.


## Files in this skill
- `references/editing-style.md` - the doctrine, with the source reference for each rule.
- `references/transcripts/ref1..9.srt` - transcripts of the nine AE tutorials it came from.
- `assets/motion/smooth.js` - eases and helpers (`window.SMOOTH`).
- `assets/fonts/`, `assets/vendor/gsap.min.js` - local, no CDN.
- `templates/composition-skeleton.html` - empty composition wired for the doctrine.
- `templates/example-intro.html` - a finished 52 s reference build (a talking-head intro).
- `templates/CLAUDE-house-style.md` - block to append to a project's CLAUDE.md.
