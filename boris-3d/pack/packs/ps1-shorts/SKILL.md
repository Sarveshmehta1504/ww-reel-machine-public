---
name: ps1-shorts
description: Make PS1-style (low-poly, vertex-wobble, 15-bit dither) vertical educational shorts with a deterministic Three.js engine, end to end. Covers project setup, script writing to a measured reference standard, TTS voice-over + word timing, building sets and characters in code, mocap animation retargeted onto any rigged GLB, VO-anchored editing, automated cinematography QA, the render loop, and self-review iteration until the short meets the bar. Use whenever someone wants to create, animate, fix, review, or render a PS1/PSX/low-poly style short, explainer, or 9:16 video with this engine, or set the engine up for the first time.
---

# PS1 Shorts: the whole workflow

You are running a production pipeline, not writing a one-off scene. The output is a 25-45 s, 9:16, 2160×3840 short that looks like a PlayStation 1 game and explains ONE strange thing as ONE cause-and-effect chain. Everything is code: sets, characters, cameras, edits, and QA. Every frame is a pure function of time, so stills, QA and the final video always agree.

The quality bar is a measured standard for fast, bright PS1-style explainer shorts (median 34 s, 115 words, 3.44 words/s, first word at 0.04 s, median shot 2.3 s, hard cuts, bright readable lighting). The numbers in `references/` came from measuring 83 shorts in this style. Match them, don't guess.

## 0. Non-negotiables (read before anything else)
1. **Read `references/FAILURES.md` first** on any new task. It holds 78 real failures with their causes and prevention. Most mistakes you are about to make are already in it.
2. **Never overwrite a finished version.** New attempt = new slug (`topic_v2`) or new output file. Keep the old one so you can compare.
3. **Log every new failure** in `docs/FAILURES.md` of the project: symptom, cause, fix, where the fix lives, and how it is now prevented. Give it the next free F-number.
4. **Original assets only** for anything published: procedural textures, fictional brands, original characters. Don't use real logos, game covers or film characters. Only use downloaded models with a license that allows it (CC0 / CC-BY with credit), and record the license in `docs/ASSETS.md`.
5. **A QA pass is not a quality pass.** The validator catches geometry and framing. Only looking at the frames catches "the joke doesn't read". Do both, every time (§6).
6. **Look at what you render.** After every stills or preview command, open the PNG/frames and critique them, then fix and re-render. Never report a render as good without viewing it.
7. Phone share copies must be **under 30 MB** (720×1280 H.264).

## 1. Setup (first time on a machine)
Full detail: `references/SETUP.md`.
```bash
node scripts/new-project.mjs <target-folder>     # copies template/ into a fresh project (run from this skill folder)
cd <target-folder> && npm install
node tools/doctor.mjs                            # node, ffmpeg + encoders, Chrome, three, fonts, mocap pack, whisper
node render/render.mjs gpu                       # must name the real GPU (not SwiftShader)
node render/render.mjs stills hello_ps1 mid --cols 4 --sheet 0.5   # smoke test -> out/hello_ps1/stills/contact.png
```
- No NVIDIA GPU: set `ENCODER=cpu` (libx264/libx265), or `ENCODER=videotoolbox` on a Mac.
- Chrome not found: set `CHROME=/path/to/chrome`.
- Interactive player: `node render/serve.mjs`, then open `http://127.0.0.1:8123/render/player.html?v=videos/<slug>/scene.js` (scrub, shot list, QA button).

## 2. The pipeline (one short)
| Step | Do | Check (must pass before moving on) | Reference |
|---|---|---|---|
| 1 Topic | Pick ONE phenomenon with a visual hook | Can the hook be filmed in the first second? | COPYWRITING §2 |
| 2 Script | `node tools/new-video.mjs <slug>`, write `vo.txt` (90-135 words), fill in the clause→shot map in `script.md` | `node tools/lint-script.mjs videos/<slug>/vo.txt` passes | COPYWRITING |
| 3 Fact check | A SEPARATE pass: every claim goes in `script.md` with [yes] / [partly] softened / [no] removed | No unsourced claim is left | PRODUCTION_V2 §1 |
| 4 Voice | Generate TTS, then `ingest-vo` (or `fake-words` to block the edit first) | 3.2-3.6 words/s, first word < 0.1 s, whisper got every script word | VOICE |
| 5 Sets & cast | Build sets from the asset library at real-world measurements, dressed, lit with the two-temperature rule | `stills` debug angles show no empty rooms and no floating props | STYLE_GUIDE, MEASUREMENTS, ASSETS |
| 6 Beats | One `E.beats` entry per clause, anchored to the spoken phrase, `E.camFor` framing, `do()` sets the state | Every beat shows the noun or verb being said | PRODUCTION_V2 §3, CINEMATOGRAPHY, VISUAL_STANDARD |
| 7 Animation | Mocap clips via `glbCharacter` + motion library, or procedural poses on the cast | Feet planted, no pose leaks between beats, no mirrored limbs | ANIMATION |
| 8 Self-iterate | Loop stills → QA → preview strips → fix, until clean | 0 QA errors, every warning judged, the review checklist passes | SELF_ITERATION |
| 9 Final | `node render/render.mjs video <slug>` (QA-gated) + a phone copy | Final review on the actual master | SELF_ITERATION §5 |

## 3. Scene anatomy (what you write in `videos/<slug>/scene.js`)
The full API is in `references/SCENE_API.md`. The working example is `template/videos/hello_ps1/scene.js`: copy it, don't start from a blank file.
```js
import { office90s, voidSet, POSES } from '../_kit/v2kit.js';
import { seated } from '../../engine/assets/people.js';
export default {
  meta: { title: 'Why X', fps: 30, res: [540, 960], snap: 1.5, audio: 'vo.wav' },
  async build(E) {
    const of = office90s(E); const hu = of.hero.userData;           // sets are built ONCE in build()
    E.beats([                                                         // one beat per VO clause, hard cuts
      { at: 0, set: 'office', cam: E.camFor(of.hero, 'MS', { az: 70, move: 'push' }), subjects: [of.hero], do: (lt) => hu.pose(seated(POSES.type)) },
      { at: 'you see', set: 'office', cam: E.camFor(of.crt, 'CU', { az: -55 }), subjects: [of.crt], do: (lt, u, t) => { /* state for this beat */ } },
    ]);
    return {
      update(t) { /* RESET shared state every frame (runs before the beat's do) */ },
      overlay(ctx, t, info) { E.text.captionsShort(ctx, caps, t, E.W, E.H); return true; },
    };
  },
};
```
**Per-frame order (memorise this):** `update()` resets → the beat's `do(lt, u, t, info)` sets state → `set.onUpdate()` consumes it (live screens, rig commits) → render → `overlay()`. Anything that *reads* beat state must redraw in `set.onUpdate`, or every cut shows one stale frame (F-054). `update()` only resets. If it applies a default pose, every beat that needs a different base pose must reset first (F-074).

## 4. Look (the PS1 signature, lit for clarity)
- Internal 540×960, `snap: 1.5`, nearest ×4 upscale to 2160×3840. Vertex snap, affine warp, Gouraud lighting, 15-bit dither and low-res posterised textures all live in the shader and post stack (`references/STYLE_GUIDE.md`).
- **Bright, not moody** (v1 failed here): `LOOKS.day | interior | night | void`, bloom ≤ 0.3, vignette ≤ 0.2, grain ≤ 0.015. One cool and one warm motivated light per set. Key lights near-white.
- Real dimensions in metres (`references/MEASUREMENTS.md`): counters 0.90 m, tables 0.75, eye line 1.6, people 1.75. Dress every set: no empty rooms.
- Textures are procedural (`T.*`, `T.draw`) at ~64 texels/m, posterised. Brands are fictional.

## 5. Editing & camera (the reference standard)
- A hard cut on every clause, 1-3.5 s shots (median 2.3 s). The cut lands 0.05 s before the anchor word. No fade in, no fade out, no black dips. Use `cut:'dissolve'` only for a same-framing state change, and `flash:0.4` for impacts.
- Frame 1 is a composed, busy image with action already happening. End on irony, a moral or a mid-sentence cutoff. No outro.
- `E.camFor(subject, 'ECU'|'CU'|'MCU'|'MS'|'FS'|'WS'|'INSERT', {az, el, move, fov})` solves the distance from the subject's real bounding box, so the subject fills 40-80% of the frame. `az` is relative to the subject's facing: a seated hero facing a desk needs `az` 60-100 to see his face past the monitor.
- Compose vertically. Captions sit at ~0.665 H (small, yellow, lowercase, 1-4 words). Keep subjects out of the bottom 20% (platform UI).
- **Prove it on screen:** for every claim, would the frame look different if the claim were false? Use literal gags: "ticket to jail" shows a ticket.

## 6. Self-iteration (do this loop until it's clean; details in `references/SELF_ITERATION.md`)
```bash
node render/render.mjs stills <slug> mid --cols 6 --sheet 0.5   # 1. one frame per beat -> LOOK at contact.png
node render/render.mjs qa <slug>                                 # 2. validator -> out/<slug>/qa.md, fix every error
node render/render.mjs video <slug> --preview                    # 3. fast preview
ffmpeg -ss 10 -t 3 -i out/<slug>/preview.mp4 -vf "fps=4,scale=180:-1,tile=6x2" -frames:v 1 out/<slug>/strip.png   # 4. strips on animated beats
node render/render.mjs stills <slug> 12.3 --cam 2,1.6,3 --look 0,1,0 --fov 60 --dir debug   # 5. debug any angle
```
On every sheet, ask for each beat: (a) is the noun or verb being said on screen right now? (b) is the subject unblocked, uncropped, above the caption band? (c) does something move? (d) does the hook frame read in 0.5 s? (e) does the payoff show the literal thing? Fix, re-render, and look again. Then do an **independent review**: spawn a fresh reviewer (a subagent, if available) with only the contact sheets, strips and script, and ask it to find what's wrong. Your own eyes stop seeing problems after a few passes (F-062, F-073). Fix what it finds, re-render, and review the re-render.

QA codes (full list in FAILURES): V-CLIP/INSIDE/UNDER (camera in geometry), V-OFFSCR/CROP/TINY/OCCL/SAFE (the subject promise), V-FG (foreground hog), V-FEET/FLOAT/SINK/ISECT (placement), V-JUMP/SHORT/WHIP (editing), V-DARK/HOT (exposure). Errors block the final render. Every warning must be fixed or declared intentional with `allow: {...}` on that beat.

## 7. Animation (details in `references/ANIMATION.md`)
- **Procedural cast** (`castMember('hero'|'friend'|'woman'|'doctor'|'scientist'|'kid'|'worker')`): `pose(POSES.x)`, `pose(seated(...))`, `pose(walkPose(phase, amt))`, `face('shock'|'smug'|...)`, `look(x,y)`, `hold(obj,'R')`. 24 poses and 12 expressions. `engine/core/anim.js` adds `act`/`react`/`alive` for anticipation and settle.
- **Any rigged GLB** (Meshy / Tripo / Mixamo / Rigify / Quaternius): `glbCharacter(E, set, {url, height, lib})` re-materials it with the PS1 shader, and `loadMotionLibrary()` retargets mocap **by limb direction**, so T-pose clips drive A-pose rigs with no per-rig axis work. `play`, `blend`, `over` (layer a wave over idle), `look`, `lean`, and `speed(clip)`: move at exactly that m/s and the feet don't skate.
- New rig? Run `videos/_cliplab` on it first: it prints the canonical bone map (every limb must be found) and one second per clip.
- Never use three's `AnimationMixer` in videos: it isn't a pure function of t (F-066). Every commit restores the bind pose first, so commits are idempotent.

## 8. Voice (details in `references/VOICE.md`)
- Default recipe: xAI/Grok TTS, voice **Altair**, 1.1-1.2×, WAV. Any TTS works; the ingest step only needs a WAV/MP3.
- `python tools/densify.py vo_raw.mp3 vo_dense.wav` closes dead air without touching voiced audio (self-checking). Then `node tools/ingest-vo.mjs <slug> vo_dense.wav --lead 0.03` loudness-normalises it and writes whisper word timings to `words.json`.
- There's no music or SFX by default (VO only). `tools/synth.mjs` and `mix.mjs` exist if a video opts in.

## 9. Delivery
- Final: `node render/render.mjs video <slug>` → `out/<slug>/<slug>.mp4` (2160×3840 HEVC, QA-gated; `--force` only with a written reason).
- Phone copy (< 30 MB): `ffmpeg -i out/<slug>/<slug>.mp4 -vf scale=720:1280:flags=neighbor -c:v libx264 -crf 24 -preset slow -c:a aac -b:a 128k out/<slug>/<slug>_phone.mp4`, then check the size.
- Report to the user: the file paths, duration, words/s, shot count, median shot length, QA result, and anything you knowingly left imperfect.

## Reference index
| File | Read when |
|---|---|
| `references/SETUP.md` | first install, environment problems, folder layout |
| `references/FAILURES.md` | **always, first**. The 78 logged failures with their prevention |
| `references/COPYWRITING.md` | writing or reviewing a script (hooks, arc, lint) |
| `references/VOICE.md` | TTS, densify, whisper timing, words.json |
| `references/SCENE_API.md` | writing scene.js: E API, beats, camFor, sets, props, text |
| `references/ASSETS.md` | which builders exist (rooms, props, city, people, voids, voxel, lab) |
| `references/STYLE_GUIDE.md` | shader and post parameters, lighting, textures, palettes |
| `references/MEASUREMENTS.md` | real-world sizes for placement and camera distances |
| `references/CINEMATOGRAPHY.md` | shot rules and the validator's codes |
| `references/VISUAL_STANDARD.md` | the measured editing, camera, lighting and caption standard |
| `references/ANIMATION.md` | procedural poses, GLB rigs, mocap retargeting, clip lab |
| `references/SELF_ITERATION.md` | the review loop, reviewer prompts, checklists, final delivery |
| `references/PRODUCTION_V2.md` | the original step-by-step workflow the rest was distilled from |
| `references/ENGINE.md` | frame lifecycle, render pipeline internals |
