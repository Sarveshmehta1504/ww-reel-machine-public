# Reference code — a working mini studio (Three.js + @react-three/fiber + Remotion, TypeScript)
Tested: installs, type-checks, passes the checkers and renders the example video.

## Run it
1. Install Node.js (LTS) from nodejs.org.
2. Mac: double-click `render.command` (installs once, runs the checks, asks LIGHT: Lite / Full / Both, renders to `out/`).
   Any OS: `npm install` → `npm run gates` → `npm run still` (one frame, Lite) / `npm run still:full` → `npm run preview` / `npm run preview:full`.
   Windows: run `.\render.ps1` in PowerShell (same questions as render.command). Or set the light with `$env:REMOTION_LOOK="full"` before the npx command.
3. Edit live: `npm run studio`.
Rendering happens on your own computer (fast). Don't render on a cloud machine.

## Make your own video
Copy `src/videos/01_example` to `src/videos/02_my_story`, then edit:
timeline.ts (words + shots; generated from your voice with `src/engine/tools/timeline.py`), stage.ts (who stands where),
takes.ts (camera), set.tsx (which sets/props), look.ts (story mood). Then run render.command (Mac) or render.ps1 (Windows) and pick it.

| path | what |
|---|---|
| src/engine/chars/charparts.ts | 27 characters (LOOKS, SHAPES; + teen, judge, gamer, boss, george×3, prof, anne), body parts, faces, 16 expressions |
| src/engine/chars/rig.tsx | character rig: poses, walk, grips (cart handle), type, phone, carrying, gaze, mouth |
| src/engine/kits/grocery/store.tsx | grocery interior + shop front + shopping cart + extras |
| src/engine/kits/downtown/* | 1930s street block (28 shops), cars, parking meters, street clock |
| src/engine/look/draw.ts | procedural textures (brick, tiles, wallpaper, signs, labels, coins, clock…) |
| src/engine/look/look.ts, premium.ts, ink.ts | Premium light + colour (Lite): sun shadows over the whole frame, grade, sunsets, AO (off on faces), outlines |
| src/engine/chars_full/* | Full light: sun-following ball face shading, brush line weight, wedge brows, black glasses (swapped in when REMOTION_LOOK=full) |
| src/engine/render/Video.tsx | Render: lights, post chain (AO > bloom > ink > lens > tone > colour > grade > grain), captions |
| src/engine/core/* | clock (shots/words → frames), staging (paths, cars, seats, auto-gaze) |
| src/engine/camera/* | framing solver + continuous camera "takes" |
| src/engine/check/* | logic checker, framing checker, hard gates |
| src/videos/<id>/look.ts | story mood + optional look hooks: TONE, INK, DOF, VIG, SH/HI/MD, WORLD, AO/AOR, LAMP, GRADE/COLOUR overrides (see references/09_AFTER_V6.md) |
| tools/measure.py, tools/colour.py | numbers vs the reference: brightness, shadow area, contrast, ink lines / saturation p50+p90, chroma per tone, colour cast |
| tools/music.py | procedural music bed template → public/<id>/bed.wav (set AUDIO.bed in set.tsx) |
| src/engine/tools/* | timeline.py (voice words → timeline), sheet.py (contact sheets), align.py, sbs.py |

Light tiers: see `../references/08_PREMIUM_LIGHT.md`.

## Added after video 3 (see references/10_RICKS_CRAFT.md)
- `chars/rig.tsx`, `chars_full/rig.tsx`: expression changes inside `seq()` cross-fades are staggered (brows 10 %, mouth 45 %, eyes 75 %) with a blink and a small head bob. Poses carry optional `exB/exM/exE`.
- `charparts.ts`: two new characters, `gamer` (young office worker, red tie) and `boss` (grey parted hair, glasses, dark suit).
- `KICKS` in a story's `takes.ts`: `{t: T(shot, word), a: 1, z: 0.02}` = a small camera hit on a punch word.
- `tools/sfx.py`: template that places real CC0 SFX (Kenney Impact Sounds) on exact story frames and mixes them into a copy of the bed (`bed_sfx.wav`). See references/10_RICKS_CRAFT.md §C.
- `tools/detail.py`: set detail vs the reference (edges, flat area, fine detail, complexity, repeated %). `src/videos/03_example_dressing/`: office + bedroom dressing from video 3 (one-off desks, many-part monitors/chairs, wall/floor dressing, 2013 vs 2026 rooms). See references/10_RICKS_CRAFT.md §D.

## Added after video 4 (engine v3, see references/11_VIDEO4_LESSONS.md)
- `chars/rig.tsx`, `chars_full/rig.tsx`: `REST` free arm; calmer `talk` (one hand talks, the other eases in/out); `POSTURE` per expression (torso, head, gaze, tilt, stance); `TAKE` hop/flare on shock/surprised/grin/rage; seated knee bend with dangling legs; slow `type` drift (no arm shake); bigger idle weight shift and talking nods.
- `charparts.ts` (both): squarer RC-style heads for youngman/youngwoman/teen; new cast george, georgepj, george47, prof, anne.
- `render/Video.tsx`: a story's `look.ts` may export `BLACK` (black point), e.g. `[0, 0, 0.006]` for pitch black.
- `src/videos/04_example_campus/`: classroom/apartment/office sets (drawn wall patterns, additive light `Patch`es, unlit painted ceiling, glossy small props, chair 0.3 m behind the sitter) + the v7 `look.ts` grade. Imports its story's stage/office modules: read it as an example, copy the parts you need.
- `tools/sfx_dense.py`: dense SFX template (swish on every cut/camera move from `data/<id>/keys.json`, room tone, one sound per action, synthesised flyby). Paths are video 4's: change `04_dantzig` to your id.

## Added after video 5 (see references/12_POLYHAVEN.md)
- `tools/polyhaven.py`: Poly Haven sizes (default) or download (`--get`) into assets/polyhaven. Ask the user first.
- `src/engine/look/ph.tsx`: `usePH()` loader (delayRender), `phMat()` photo texture with colour gain to an authored hex, `<Prop>` toon-converted glTF props.
- `src/engine/render/Video.tsx`: `<Redraw>` repaints the canvas when set data swaps on the same frame (async assets).
- `tools/voice.py` (Kokoro, now with per-line delivery: speed, parts, pitch, energy, voice, say, pre, gain, breath, clause, room, vary) + `tools/words.py` (Whisper word times). Example: `tools/voice_example_script.json`. Guide: references/13_VOICE_DELIVERY.md.
