---
name: animated-shorts-kit
description: Make viral-style 2D-character / 3D-world animated story shorts (YouTube Shorts, TikTok, Reels) with Claude, Three.js and Remotion. Use when someone wants to plan, script, build, check or improve an animated short — story formula, 20 ready characters, grocery-store and 1930s-downtown sets, camera rules, agent team, logic/framing checkers and a version workflow.
---

# Animated Shorts Kit

A starter kit from a real 2-video project (a 1930s shopping-cart story and a parking-meter story).
It gets you to roughly 80% of a finished short on day one; your own taste and the last round of fixes do the rest.

## What is inside
| Folder | What | Read it when |
|---|---|---|
| `references/01_WORKFLOW.md` | The 4-step method + versions, render, checks | Always first |
| `references/02_STORY_FORMULA.md` | Topic test (hidden mechanism), hook, the 8 story beats, script voice, ending, captions, sound | Picking an idea, writing the script |
| `references/03_CAMERA_GRAMMAR.md` | Measured camera rules (push-ins, travel instead of cutting, framing) | Planning shots |
| `references/04_SHAPE_GUIDE.md` | Character shapes, proportions, line weight | Building/editing characters |
| `references/05_AGENT_TEAM.md` | Ready prompts for the agent team, the director and the judge | Improving a version |
| `references/06_CHECKS.md` | Logic + framing checklists and hard gates | Before every render |
| `references/07_BASIC_LIGHT.md` | Simple light rules | Lighting a scene |
| `references/08_PREMIUM_LIGHT.md` | Premium light: the measure → compare → prompt method, the two light tiers (Lite / Full) and every prompt we used | Making it look premium (always, after v1) |
| `references/09_AFTER_V6.md` | After premium light: more ink lines, natural contact shadows, colour vs the reference, story look hooks, the background music bed, the Shorts/Reels thumbnail, measuring tools | Polishing (v4+), adding music, making the thumbnail |
| `references/10_RICKS_CRAFT.md` | The reference channel's craft mapped to the kit (staggered expressions, camera follows the words, creative angles, the world reacts, real SFX), set detail (one-off objects, dressing, `detail.py`), plus video-3 lessons (type-check, set colours drive the look, bright+colourful metric) | Planning shots, polishing (v4+), before adding SFX |
| `references/11_VIDEO4_LESSONS.md` | Video-4 lessons (approved v7): body acting (REST arm, POSTURE, TAKE hop), seated knee bend + chair behind the cut-out, no fast jitter (arm shake), squarer RC heads, pitch black (`BLACK`) + S-curve grade + light pools (`Patch`), painted unlit ceiling, dense CC0 SFX on every cut/move/action (`tools/sfx_dense.py`), thumbnail recipe | Acting/sitting fixes, colour vs reference, SFX pass, thumbnail |
| `references/12_POLYHAVEN.md` | Poly Haven CC0 photo textures + 3D props for the sets: pick → ask (sizes via `tools/polyhaven.py`) → download → wire in with `engine/look/ph.tsx` (`phMat`, `<Prop>`), colour gains, the ThreeCanvas redraw fix, gotchas | Building every set (step 4) |
| `references/13_VOICE_DELIVERY.md` | Make the Kokoro voice sound human: per-line pace, phrase stress (`parts`), pitch, energy blend, character voices, beats, breaths, room; A/B with the user; keeping ~45 s | Making the voiceover (before timing) |
| `library/characters/` | 20 characters (JSON + description) | Casting |
| `library/environments/` | Grocery store, workshop, downtown street, cars, props, base palette | Building the set |
| `code/` | A working mini studio (tested): characters/rig, sets, camera, checkers, premium render with two light tiers (Lite / Full), `render.command` | Building the video — read `code/CODE_README.md` |

## How to work with the user
1. Ask what the story is (or help pick one). Pick a hidden mechanism, not a fact: run the 4-question topic test in `02_STORY_FORMULA.md`. Fact-check the mechanism, and check nobody has already made the same short.
2. Write the script with `02_STORY_FORMULA.md` (~45 s, one-sentence hook, no year/"once upon a time" opening): rival mocks, evidence goes against the hero first, "You see," explains with an everyday analogy, end on impact or a sting line.
3. Plan shots with `03_CAMERA_GRAMMAR.md` and the camera rules in `10_RICKS_CRAFT.md`: write one line per narration line (camera, angle, subject, action) first; every thing the narrator names gets a push-in on that word and an ease-out after; use at least one low and one high angle. Reuse what the kit already has as much as possible: cast from the 20 characters in `library/characters`, build sets from `library/environments` and the code kits (grocery store, 1930s downtown street, cars, parking meters, props). Only build something new when the story really goes somewhere the kit doesn't cover — and build it in the same style.
4. Build with `code/` (see `code/CODE_README.md`): copy `src/videos/01_example`, edit timeline/stage/takes/set. Missing pieces: write them in the same style (flat toon materials, dark ink outlines, white ball heads). **Dress every set with Poly Haven CC0 textures and 3D props** (`12_POLYHAVEN.md`): photo textures on walls and wood, real pots, baskets, crates, lamps and rocks near the action, always with the user's OK on the download list first. Characters stay flat 2D cut-outs.
5. Type-check the story (`npx tsc --noEmit -p src/videos/<id>/tsconfig.json`; the gates don't), then run the checks in `06_CHECKS.md` with code, not by eye. Ask the user where to render: on their own computer (recommended — much faster: `render.command`) or in your cloud sandbox (slow; previews and stills only). Ask which light: Lite, Full, or both to compare (`08_PREMIUM_LIGHT.md`).
6. Watch the WHOLE preview (contact sheets every ~0.5 s), fix, and keep every version (v1, v2, v3…) in an archive. If the sets look plainer than the reference, run the set-detail pass in `10_RICKS_CRAFT.md` §D and `11_VIDEO4_LESSONS.md` §C. Check bodies too (`11` §A): hands, sitting, idle shake, head shapes.
7. Voice: never read the script flat. Give every line a delivery (`13_VOICE_DELIVERY.md`) and let the user A/B it before timing anything. Real sound effects on the exact words (`10_RICKS_CRAFT.md`; one on almost every cut, camera move and action, `11_VIDEO4_LESSONS.md` §D): only after the user OKs each download (filename, source, size). Add the soft background music bed (`code/tools/music.py`). Approved levels on video 5: bed about 13 LU under the voice; bed and SFX together about 8 LU under; effects about +6 dB over the old base; the loudest impacts (−9 dBFS) left alone and make the thumbnail inside the 3:4 safe area — both in `09_AFTER_V6.md`; thumbnail recipe in `11_VIDEO4_LESSONS.md` §E.
8. The user is the final judge: an agent checks everything word for word; cartoon magic (a chair becoming a cart) is fine.

## Light
Version 2 of this kit includes the premium light from our second video: two tiers, **Lite** (premium light + colour) and **Full** (Lite + sun-following face shading + brush line weight). Recommend trying both on the first preview. After v1, use the method in `08_PREMIUM_LIGHT.md`: measure against the reference, fix the biggest difference, measure again. After that, polish with `09_AFTER_V6.md` (ink, shadows, colour, music, thumbnail).

## Sets: Poly Haven CC0 textures + 3D props (every short, from video 5)
Dress every set with real CC0 assets from polyhaven.com. Full guide: `references/12_POLYHAVEN.md`. **Characters stay flat 2D cut-outs**; never use 3D characters.
- **Ask first.** Run `python -I code/tools/polyhaven.py tex <ids> model <ids>` for sizes only, then show the user filename, source, size and total, and wait for a yes before `--get`. Skip anything over about 5 MB.
- **Wire in** with `engine/look/ph.tsx`:
  - `phMat(ph, id, rx, ry, '<old hex>')` lands the photo's average colour on the authored colour. Without that, the set goes muddy and dark.
  - `<Prop ph=… n=… p=… s=…/>` places a toon-converted glTF prop, using real metres.
  - The `<Redraw>` in `Video.tsx` must stay, or stills are captured before the assets load.
- **Where they help:**
  - Photo textures on walls, wood, doors and small ground patches. Not on huge ground planes, where they tile into an obvious grid.
  - Props in the foreground of close-ups, by doors and on stalls.
  - Render a close still of every new prop and check its era and look. `Barrel_01` is a red metal drum.
- **Expect a modest gain.** The bigger gap to Rick's Clips is modelled building detail.

## Voice: performed, not read (every short, from video 5)
Kokoro read flat at one speed sounds robotic. Give every line a delivery in `script.json` and run `code/tools/voice.py`. Full guide: `references/13_VOICE_DELIVERY.md`; example: `code/tools/voice_example_script.json`.
- **Pace:** quick build-up and montage lines (1.3–1.4); slow, louder reveals (0.8–1.0, gain 1.1–1.2) with a 0.3–0.5 s `pre` beat before them.
- **Phrase stress:** `parts` reads a line as phrases with their own pace, pitch and pause, which stresses the key words. This is the strongest lever.
- **Pitch and energy:** `pitch` within ±2.5 semitones (up for surprise, down for weight); `energy` blends toward the livelier `am_puck` voice.
- **Characters:** quoted lines get the character's own `voice`.
- **Texture:** light `breath`s, `"room": 0.1` and `"vary": 0.02`.
- **Workflow:**
  1. Send the user an A/B mp3 (old take, silence, new take) and wait for their verdict. You can't hear it yourself.
  2. Keep the total near **45 s**. If the expressive take runs long, quicken only the non-reveal lines and cut the small pauses.
  3. Then run `words.py`, `timeline.py`, the music bed and the SFX, then the gates. Loosen any close-up that now crops (CU → MCU).
- **Ceiling:** Kokoro's pitch range barely grows. Only with the user's OK, go beyond it with Chatterbox (local, about 3 GB) or ElevenLabs v3.
