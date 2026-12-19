# S07. 3D cartoon shorts (three.js)

Fast, dry explainer shorts told to "you": a big-headed cartoon hero acts out the story in small, densely dressed 3D sets lit by warm practical lamps. Every clause is a literal picture, every spoken number is an object that changes on its word, the painted face swaps on the stressed word, the camera never stops creeping. Matte shading, warm ink outlines, depth of field, bloom, 6-frame dissolves, bold white captions. 35 to 45 s (range 30 to 70), 9:16 first, 16:9 too. Two looks: Cinema (default: strong focus fall-off, warm bloom, vignette, faint grain) and Clean (brighter, flatter, for map and diagram explainers).

**Best route:** three.js, because faces swapped per frame, word-keyed acting and the post chain are all pure functions of t and render headless with the shipped tools.

### Fingerprint

| Property | Value |
|---|---|
| Aspect / master | 9:16 at 1080x1920 (primary), 16:9 at 1920x1080; 3D rendered at full size (outlines must stay crisp); drafts only at `--scale 0.5` |
| Frame rate | 30 fps on ones (the camera moves every frame); F = 1/30 s |
| Units | metres, floor y = 0, characters face +z |
| Ink | #2a1d17 warm brown-black, never pure black |
| Skin | pale #f8e2cc, light #f1d3b3, warm #e8bd93, tan #d29b6c, brown #a66d43, deep #6e4529, white-head palette #f4f3ef |
| Core colours | red #e2432f, orange #f08a2a, yellow #f6c945, green #5fae4a, teal #2f9c95, blue #3f6fd1, navy #1d2b4f, purple #7a4fc4, pink #ee7fa6 |
| Materials, lights | cream #f6ecd9, wood #a46a3c, dark wood #6e4325, steel #c9d0d8, gold #e9b44c, glass #bfe3f2, lamp glow #ffd28a, fire #ff8a2a, neon #ff3fa4 / #33c7ff; sky #7ec4ef, sea #1f8ccf, sand #efd19a, grass #79b64a |
| Colour rule | saturated, never neon on surfaces; 2 to 3 tones per object; one complementary accent per set; the hero in one strong colour that contrasts with the set; always 6-digit hex |
| Line weights | world: head and torso 0.017 m (3.5 % of the 0.49 m head), limbs 0.0045, small parts 0.0055, fine 0.0035, props 0.6 to 1 % of their size. Screen: characters 4 to 14 px at 1080 wide; props 2 to 4 px |
| Fonts | captions Inter ExtraBold 800 (or any similar open-licence heavy sans) |
| Camera | vertical FOV 40 deg default (about 50 mm on the 36 mm side of a portrait full-frame sensor); 34 deg for ECU/CU (59 mm); 60 deg for corridors, low arrivals, aerials (31 mm); 22 deg tele two-shot over a blurred foreground (93 mm). Tilt 6 deg above the subject (18 for extreme wides, 70 for aerials). Roll 0. Never shake |
| Framings (9:16) | head width / frame width, head centre from top: ECU 128 % / 44 %, CU 57 / 40, MCU 40 / 36, MS 27 / 32, MWS 19 / 33, WS 11 / 40, EWS 4 / 46, aerial 1.7 / 50 |
| Light rig | directional key + directional fill + rim from behind + hemisphere; per-mood numbers in Route A step 5 |
| Shadows | soft PCF from the key only, 2048 map over 12 m (28 to 40 m outdoors) |
| Fog | exteriors only, linear #cfe8f6 from 40 to 160 m |
| Post, Cinema | DOF aperture 0.12 (amount 1), bloom 0.32 over threshold 0.82, vignette 0.28, grain 0.006, chroma fringe 0, sharpen 0.12, camera micro-drift 1 |
| Post, Clean | DOF amount 0.45, bloom 0.20 over 0.88, vignette 0.12, grain 0, fringe 0, sharpen 0.10, micro-drift 0.6 |
| Tone curve | linear light, soft shoulder `c / (1 + max(c - 0.8, 0) * 0.85)`, then sRGB; no filmic curve |
| Shot length | one shot per sentence, 2.5 to 5 s (travelling shots up to 10 s), a beat every 1.1 to 1.5 s, 10 to 13 shots in 40 s |
| Transitions | dissolve 6 frames (4 to 8; 11 for a slow change of place) on every sentence; match dissolve 7; zoom-through 9; whip 12 to 16 (same set only); flash 4; dip to black 16 (one time skip); hard cuts only in the five allowed cases |

### Cast

**Body plan.** A sphere head sits directly on a bean torso (no neck: the head's bottom sinks into the shoulder dome), thin stick limbs, mitten hands, tiny rounded shoes. Law: head diameter 1 : torso 1.2 to 1.4 : leg 1.2 to 1.3 : limb thickness 0.05 to 0.07.

| Body | head r | torso h | hip r | waist r | chest r | arm r | leg | arm | height |
|---|---|---|---|---|---|---|---|---|---|
| regular | 0.245 | 0.60 | 0.168 | 0.158 | 0.148 | 0.0115 | 0.60 | 0.50 | 1.63 |
| slim | 0.236 | 0.64 | 0.138 | 0.128 | 0.128 | 0.0105 | 0.68 | 0.54 | 1.74 |
| round | 0.250 | 0.60 | 0.232 | 0.236 | 0.198 | 0.0130 | 0.50 | 0.48 | 1.54 |
| strong | 0.240 | 0.64 | 0.168 | 0.182 | 0.214 | 0.0145 | 0.62 | 0.56 | 1.69 |
| kid | 0.228 | 0.38 | 0.122 | 0.116 | 0.110 | 0.0098 | 0.34 | 0.34 | 1.13 |
| elder | 0.240 | 0.56 | 0.170 | 0.166 | 0.142 | 0.0110 | 0.54 | 0.48 | 1.53, stoop 0.12 |

Leg = floor to torso bottom; arm = shoulder to wrist; leg radius = arm radius x 1.08; height = leg + torso + 1.65 x head r + 0.03.

**Build (regular, metres).**
1. Torso: `LatheGeometry` bean from y 0.60 to 1.20 (56 segments): hip radius at about 20 % of its height, waist at 50 %, chest at 75 %, then a round shoulder dome. Pear when hip > chest, V when chest > hip. Clothes are painted flat on a canvas texture (collar, placket, pockets, tie); the trouser line sits at 30 % of the torso height.
2. Head: `SphereGeometry(0.245, 64, 48)` scaled (1, 0.97, 0.98), centre y = 0.60 + 0.60 + 0.68 x 0.245 + 0.03 = 1.40, top 1.63; its bottom (1.16) sinks 4 cm into the torso.
3. Shoulders at 84 % of the torso radius sideways, 75 to 80 % up the torso. Arms and legs: two-bone tubes (arm 0.25 + 0.25, leg 0.30 + 0.30), solved with simple 2-bone IK toward hand and foot targets; push any limb point inside the torso back to its surface.
4. Hands: palm radius rp = 0.025 x (head r / 0.245), a unit sphere scaled per grip: mitt (1, 1.18, 0.78) x rp, fist (0.96, 0.94, 0.9), open (1.16, 1.3, 0.58), point = fist + one finger capsule (r 0.34 rp, length 1.05 rp). Thumb capsule r 0.36 rp, length 0.5 rp. A held prop's grip point: 0.9 rp down the fingers, 0.55 rp in front of the palm.
5. Shoes: ellipsoid half-sizes 0.030 wide, 0.027 high, 0.056 long, centred 0.32 x length forward of the ankle, on a 0.012 m sole in the shoe colour darkened 40 %. Ankle height 0.045.
6. Hair: a shell at 1.03 R cut at a hairline (forehead 0.29 pi from the top, ears 0.5 pi, nape 0.58 pi), plus spheres for buns (0.3 R) or puffs (0.36 R). Hats are lathes at 1.0 to 1.1 R.
7. Materials: `MeshStandardMaterial`, skin roughness 0.78, clothes 0.82, hands 0.7, metalness 0.

**Identity and count.** Same body recipe for everyone; a character is told apart by top type and colour, a hair cap or hat and ONE accessory (round glasses, moustache, beard, scarf, backpack). 2 to 4 characters per short: the hero ("you", one strong colour, identical in every shot), 1 to 2 supporting roles named by job, optional extras with one calm face. Objects can be characters (a coin, a pill, a gate) with the same faces and stick limbs.

**The face system.** A face is a 512x512 transparent canvas texture holding only the features in ink #2a1d17, projected flat onto the front of the head along +z (1 texture px = head diameter / 512), so it turns with the head and wraps in three-quarter view; never a billboard. Layout (origin top left, head centre 256, 256): eye centres x 184 and 328, y 254; eye white ellipse rx 41, ry 45, fill #ffffff, 11 px ink ring; pupil r 28 with a white catch-light r 7 up-left; brows 70 px long, 10 px thick, round caps, at y 196; mouth centred at x 256, y 352. Pupils look: offset = look (-1 to 1) x (eye radius - pupil radius), 2 frames to get there, leading the head by 2 frames. Lids: a skin-coloured fill from the top of the white with an ink edge: 0 open, 0.45 sleepy, 0.5 half, 1 shut (the white vanishes, one closed curve with ends up is drawn just below the middle).

| Expression | Eyes (white rx x ry, centre y, pupil r) | Brows | Mouth |
|---|---|---|---|
| neutral | 41x45 at 254, pupil 28 | flat at 196 | soft line 60 px, 4 px upward curve |
| happy | 41x45, 28 | raised 6 px | open D 110 wide, 50 deep, fill #5a1e1e, tongue #e2727a |
| laugh | no whites: upturned arcs 46 px, 13 px line | raised 12 | open D 130x70, top teeth band 14 px white |
| smug | half-lid 41x21 at 278, flat lid line, 26 | one up 14 px | smirk 70 px rising to one side |
| bored (deadpan) | half-lid 43x29 at 300, 27 | flat, low at 214 | flat line 50 px |
| skeptical | one squinted 41x25, one 40x47, 26 | open eye's brow up 18 | flat line pushed to one side |
| shocked (rings) | 44x63 at 266, pupil 8 | high at 150, arched | O 40x55 |
| surprised | 44x63, pupil 20 | high at 160 | o 26x30 |
| angry | 41x34, 26 | 25 deg down to the nose, 12 px thick | trapezoid 100x40, tooth grid 5 x 2 |
| sad | 42x34 at 268, pupil 35 | 20 deg up to the nose | arc down 70 px |
| scared | 41x45, pupil 16 | inner ends up 15 deg | wobbly line 80 px, 3 waves |
| pain / effort | no whites: chevrons > < 40 px tall, 17 px line | up to the nose | gritted zigzag or tooth grid 100 px |
| asleep / dead | closed arcs / X eyes 50 px | relaxed / none | small o 18 px / wavy line |

Extras are separate small textures over the face: sweat drop #bfe3f2 30x42 px at the temple, blush ovals #ee7fa6 at 45 % alpha 60x26 under the eyes, 3 stress dashes that slide down 20 px when they end, tears, gloom lines at 50 % alpha.

**Face rules.** Swaps are instant: between different emotions show half-lid then shut (1 frame each), then the new face; shock faces (shocked, surprised, scared, terrified) skip that and pop at 85 % size for 1 frame. Each big swap tips the head about 6 deg of roll, alternating sides. Never lip-sync the narrator; only an on-screen character saying one short quoted line moves its mouth. A face carrying an expression is at least 8 % of the frame width (subtle ones 15 %). Faces without whites (laugh, pain, asleep, dead) cannot blink or look.

**Never:** breathing or idle sway; squash and stretch on heads or bodies (except a 2 to 3 frame +24 % torso stretch in a startle); morphing faces; real people; a copy of a known show's character; a deep-skin face carrying a beat in a dim room (light it well).

### Stages

- **Density:** 12+ distinct story props per interior; exteriors get a dressed midground and a far layer (skyline, tree line, sea). No bare floor or wall over a third of the frame. A sparse room only when one swinging bulb does all the work (strong vignette, bold patterned floor).
- **Three depth layers** from MS outward: a blurred foreground piece within about 1 m of the lens, the character plane, a soft background.
- **Practicals:** 2+ glowing sources per set (lamps, screens, windows, signs) with emissive materials so they bloom; about 6 real lights per shot, the rest glow only.
- **One ticking element** per set (a fan, a creeping counter, a lamp swinging 3 to 5 deg on a 2.7 s period, a scrolling screen, drifting dust or clouds) and **one joke sign** per short (original, deadpan, 4 words or fewer, where the camera lingers).
- **Room shell:** typical 7 m wide, 6 deep, 3 high; floor, side walls and ceiling run 6 m past the front so a pulled-back 9:16 camera never sees the void; skirting, patterned surfaces (wood grain, bordered carpet, terrazzo, tiles), never a grey default floor.
- **Sizes:** chair seat 0.45, sofa seat 0.49, table top 0.75, worktop 0.92, door 0.9 x 2.1, pictures at 1.55, wall clock at 2.0, mug 0.1, phone 0.17, tree about 5.
- **Shapes:** rounded and chunky (bevelled boxes, capsules, lathes), slightly exaggerated, nothing razor-thin; give objects their telltale features (a bag gets a tied top and crinkles, tape a roll and a torn edge).
- **Placement:** props rest on something; wall items 1 cm off the wall; rugs and posters lifted 1 cm (no flicker); dress the side THIS camera sees.
- **Facts are props:** counters, calendars, gauges, stacks of real objects, documents with a marker highlight. A screen-style view (map with a YOU marker, x-ray, thermal) is its own 1.5 to 3 s insert, followed by a reaction shot. At most one 2D label with a leader line per short.

### Motion law

**Pose to pose.** A move takes 2 to 6 frames on outCubic with no overshoot, the body follows 3 frames later, then the body is dead still. Life in holds comes only from the camera, the face, blinks, lights and particles.

| Event | Lands at |
|---|---|
| Gesture | end pose reached 4 frames before the stressed word (3 to 5) |
| Face swap | fully on 2 frames before the stressed word (0 to 6 before, never more than 3 after) |
| Startle (jolt, hop) | the impact + 4 to 6 frames, never a word |
| Reaction to a touch / a finished reveal | 2 to 4 / 6 to 10 frames after |
| A number's object | ON its word (a counter lands exactly on the spoken value) |
| A concrete noun's picture | within 0 to 10 frames of the word |
| Camera move / reaction push | within 3 frames of its word / 5 to 7 frames after the swap |

- One thing at a time: a gesture lands and holds 15+ frames before the next; the second arm starts about 10 frames after the first; back to rest over 8 frames. Gestures take 4 to 6 frames; arms out ("this big") 11.
- A new face on the subject about every 1.2 s; an emotional beat is a chain of 2 to 3 faces. A dry line gets a deadpan held 20 to 40 frames with a nod as the button (up 4 % of the head in 1 frame, down 6 % over 4, settle over 4).
- **Blinks:** most come free from swaps. A CU/MCU/MS subject whose face holds over 2 s gets seeded blinks every 1.5 to 4 s, 3 frames (lid 0.5, 1, 0.5); none in the 10 frames before a swap, none on shock, terror, asleep or dead faces, extras, or faces under 8 % of the width. Nervous: every 8 to 10 frames. Double blink (4 to 6 frames apart) buttons a deadpan ending.
- **Look:** pupils on what the character touches, wants or fears; head turns 5 frames, at most about 63 deg sideways and 20 up or down, beyond that turn the body (180 deg in 4 frames). In close shots move pupils, not the head, away from the lens.
- **Walks:** feet plant, start accelerates over 9 frames, stop eases over 7, body low just after each contact. Walk 5.5 frames a step at 1.42 m/s (stride 0.26); stroll 8.5 frames, 0.81 m/s; run 4 frames, 3.45 m/s; sneak 10 frames, 0.54 m/s. Start 0.3 s before the shot for a mid-stride first frame. Never glide.
- **Sit:** dip 3, rise 5, descend 11, contact, hold 2, rebound 3, settle 5 frames. Stand: lean 4, hold 3, rise 8. **Jolt:** up in 2 frames, eyes pop 1 frame later, down over 11. **Hop:** 4-frame squat, arc 0.32 m over 0.36 s, 3-frame landing squash. **Fall:** plank topple 90 deg quadIn over 24 frames, one bounce, stays down. Falling props: y = y0 - 4.9 t^2, spinning, ending on the impact frame.
- **Hands:** reach arrives in 4 frames; a press is 3 in, 1 cm push for 1 frame, 7 back; held props are parented to the grip point.

**Camera, every shot:** arrive moving (decelerating out of the dissolve over 0.7 to 1.2 s); live (creep 6 % of the distance per second after a 0.4 s ease-in, capped at 35 %, plus a wander of 0.4 % of the distance at 0.35 Hz); leave accelerating (cubic ease-in over the last 0.6 to 1.0 s, peak speed on the dissolve's middle frame).

| Beat | Move |
|---|---|
| a reaction | push +6 to 13 % over 19 frames, sine |
| a punchline | gag punch-in +15 % (MCU to CU) over 12 frames, ENDING on the swap frame |
| a big move lands / an impact | bump +2.4 % over 9 frames / flinch, pull back 12 % over 9 |
| "the whole street" | reveal pull-out CU to WS over 1.0 to 1.6 s, starting 0.55 s before the place word |
| next subject, same set | whip 12 to 16 frames, or a re-aim of 18 frames cubic-out |
| going inside a thing | fly-through: the door opens AHEAD of the lens, inCubic, then a zoom transition |
| full stop | at most 2 per short, each under 1 s |

A creep on a close-up pushes the head down toward the caption band: check every shot's last frame.

**Shot planner.** New sentence = new shot, its transition starting 0 to 3 frames before the first word; a clause inside it = a beat (a move, a swap, a prop pop, a light change). 2 to 4 beats per shot. Frame 1 is mid-action; the hook pays off by 2 to 3 s. Framings: CU for reactions and gags, MCU the default delivery, MS for hands and two-shots, MWS/WS for walks and sets, EWS/aerial for "where", top-down for tables, POV (the hero's hands at the bottom) for "you see". One analogy built as a real place per short; the last shot loops into the first or bookends it.

**The five allowed hard cuts:** match on action; the same prop filling both shots; the end of a rush from outside to inside (or out of a zoom-through hole); under a 3 to 4 frame white flash; one quick jump in the same set (once).

**Light is a beat:** an alarm turns the world red over 3 to 6 frames on its word; going deeper cools the key over 1 s; a day passing slides sunset to night over 0.6 s.

**Banned:** static shots beyond the 2 stops, shake, idle breathing, lip-sync to the narrator, 2D panels over a character shot, rubber stamps and red verdict plaques, any notice that the voice is synthetic, smiles in a death or disaster beat (effort, fear, grief; the comedy stays in the objects).

### Words on screen

- Inter ExtraBold 800 (or similar), white #ffffff, 72 px at 1080x1920, 86 px at 1920x1080.
- Black #000000 outer stroke 0.2 x size (14 px), round joins; a thin white stroke 0.055 x size on top; shadow rgba(0,0,0,0.45), blur 0.18 x size, offset down 0.06 x size.
- Centred; middle at 70.5 % of the height (9:16) or 80 % (16:9). The band 66 to 76 % of the height, 20 to 80 % of the width, never holds a face, eyes or key prop.
- 1 to 2 words, max 15 characters; a short function word ("a", "the", "to") glues to the next; break at sentence ends and commas.
- On 3 frames before the first word, swapped instantly (no animation), held to the next caption if the gap is under 0.7 s, else cleared 0.35 s after the last word. No highlight colour: emphasis comes from the face and the picture. Drawn over transitions too.
- In-world signs: 4 words or fewer, dark text on a light board, labels fade in over 3 to 6 frames.

### Sound

- Narrator: warm, dry, a little mischievous, about 215 words a minute (205 to 240), 125 to 160 words for 35 to 45 s; pauses 0.2 s at sentence ends, 0.18 s at commas, never over 0.3 s; one 0.5 s beat per short, filled with an effect. The hero never speaks.
- SFX only on visible events: 3 to 5 in the first 5 to 8 s, then one every 3 to 5 s (12 to 20 a minute). Under the voice: impacts about 10 LU, pops and whooshes 15, foley 16, landing dings 20, UI ticks 22.
- Built-in cue names map well: `pop` (a prop appears), `thud` (landings), `whoosh` (real camera rushes, throws, whips, zooms), `click` (buttons), `tick` (under a rolling counter), `ding` (a counter lands), `blip` (screens), `riser` (rare build into a reveal). Splashes, coins, doors, glass: CC0 files in `assets/`.
- No music by default; if asked, a bed about 18 LU under the voice, constant. Final mix about -14 LUFS.

### Route 0: the shipped engine

This style ships with its own engine: `toon` (runtime in `engines/toon/` of the engines folder, its own skill folder in `engine-skills/toon-shorts/`). When `node TOOLS/engine.mjs where` finds the engines, use this route for whole videos: the cast, sets, faces, fonts and finishing passes described in this file are already built. Read `guides/engines.md` first, then the engine skill folder's SKILL.md.

```
node TOOLS/engine.mjs new toon my-video          # project from the engine's sample
node TOOLS/engine.mjs timeline my-video          # after captions.mjs: word cues for the engine
node TOOLS/engine.mjs frame my-video --t 1.5     # one still
node TOOLS/engine.mjs check my-video             # every frame drawn once, errors listed
node TOOLS/engine.mjs render my-video --audio out/mix.m4a
```

**Engine id:** `toon` (runs on the host page: `engine.mjs frame / sheet / check / render` all work once the tool waits for
the page to finish loading, see Limits). Sample: `samples/toon` (a dressed kitchen, two characters, face swaps on words).

**project.json settings that matter**
- `format`: `vertical` (default, 1080 x 1920) or `landscape` (1920 x 1080). Any value other than `landscape` is vertical.
- `look`: `cinema` (default: soft key + rim light, depth of field on every shot, warm bloom, vignette, light grain) or
  `clean` (brighter and flatter: less depth of field, no grain, for map and diagram heavy videos).
- Optional, normally left to the look: `post` (bloom, threshold, dof, vignette, grain, ca, sharpen), `captions` (on, size,
  y, words), `camera.drift`, `transitions.duration`, `quality` (0.5 to 1, internal render scale), `brand.color`.
- `characters`: `main` (a cast id or an own character id: who `S.char('main')` is), `custom` (own looks:
  `{ "c_ab12": { name, role, body, skin, hair, top, bottom, shoes, hat, acc } }`), `palette: "white"` (white heads).
- The engine draws captions from `audio/timeline.json` by itself; keep faces out of the band at 66 to 76 % height.

**Read first (paths in the pack)**
1. `engine-skills/toon-shorts/references/engine_api.md` (shot, S.place / S.room / S.prop, S.char + the Actor timeline,
   S.camera framings, S.fx, S.info; section 12 has worked examples to copy)
2. `engine-skills/toon-shorts/references/catalog.md` (cast, poses, gestures, expressions, places) and `references/props.md`
3. `engine-skills/toon-shorts/references/sop.md`, `references/motion.md`, `references/style.md`, then `PITFALLS.md`

**Scene shape:** `shot({ say: 'first words', build(S) {...; return st} })`; `S.at('word')` for every time. Shots are
placed from their `say` words, so the timeline must contain them, in order.

**App-only steps in the skill docs, and what to use instead**
- `check_preview`, `render_frames`, motion frames: `engine.mjs frame <dir> --t <s> --scale 0.5` and `sheet --n 6`;
  several `frame` calls 1/30 s apart for a motion strip. `list_shots`: `engine.mjs info <dir>` (the `shots` list).
- `check_layout`: `node TOOLS/engine.mjs check <dir> --layout` runs the engine's own layout pass and prints its findings
  (cut-off text, overlaps, hidden faces and so on). Still look at a still of every shot.
- Sound events: `node TOOLS/engine.mjs events <dir>` writes what the scenes scheduled to `out/events.json` and a draft
  `cues.engine.json` already mapped to the built-in sounds of `mix.mjs`; review it, then use it as `cues.json`.
- The face pictures ship as images inside the engine (`lib/faces/`): no image generation step is needed.
- "New project" character maker: write `settings.characters.custom` by hand (colours always 6-digit hex).
- Sound (`S.sfx` + `scripts/sound_design.py`, which needs the app's event pass, numpy, scipy and a sound library): the
  host page's `window.suite.events()` returns every scheduled sfx (`{ t, type, gain, pan }`); turn them into a
  `cues.json` for `mix.mjs` (map swish to whoosh, door and impact to thud, sparkle to ding). No music unless asked.
- Crew parts, Ultraedit, `Project settings > Music`: not needed; music is `mix.mjs --music`.

**Limits hit**
- `S.char` look overrides replace whole parts; a second character placed in front of the camera subject hides it: a
  two-shot reads best with `S.camera('creep', { on: [x, 1.2, z], frame: 3.4 })` on a point between them.
- `--verbose` lists `fonts/orbitron.woff2` and `fonts/share-tech-mono.woff2` as missing: the host only probes them. Harmless.

### Route A: three.js

1. **Project.** `node TOOLS/new.mjs my-video --size 1080x1920 --fps 30 --dur 40` (16:9: `--size 1920x1080`). Voice in `audio/voice.wav`, then `node TOOLS/captions.mjs my-video --audio audio/voice.wav --script script.txt --max-words 2` (K3, K4). Write the storyboard table first: one row per clause with time, words, literal picture, set, framing, camera move, faces, the event on the stressed word, transition, sfx.
2. **Renderer.** In `shots.js`: `WebGLRenderer({ canvas: document.getElementById('film'), antialias: false, preserveDrawingBuffer: true })`, `setPixelRatio(1)`, `setSize(FILM.width, FILM.height, false)`, `shadowMap.type = THREE.PCFSoftShadowMap`, `toneMapping = THREE.NoToneMapping`. Render into a `WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 })` with a `DepthTexture`, then the post chain to the canvas. `FILM.ready` awaits `document.fonts.load('800 72px Inter')`, `words.json`, `captions.json` and all face textures.
3. **Materials and ink.** `MeshStandardMaterial` roughness 0.82 (plastic 0.3 to 0.5, metal metalness 0.4 to 0.7), smooth shading (never `flatShading`), shared per colour. Emissive only on real light sources, emissiveIntensity 1 to 2 so they pass the bloom threshold. Patterns from small seeded `CanvasTexture`s, never photos. Outlines: an inverted hull child per solid mesh, `MeshBasicMaterial({ color: '#2a1d17', side: THREE.BackSide })`, vertices pushed out along normals by the world width (`transformed += normal * width;` in `onBeforeCompile`). Skip glass, particles and parts under 2 cm; use rounded boxes or merged vertices so hulls do not split at corners.
4. **Cast.** One build function per spec (Cast numbers), posed every frame from keyed poses: a sorted list of { t, pose, dur } blended with outCubic, constant between keys. Draw every expression once (open, half-lid and shut variants) into its own canvas at load; the face layer is a second sphere at 1.004 R with planar UVs (snippet 1) whose `map` the timeline sets each frame.
5. **Lights per mood** (key directional from dir, fill from the opposite front side, rim from behind and above, `HemisphereLight(sky, ground, int)`; only the key casts shadows):

| Rig | key hex / int / dir | fill hex / int | rim hex / int | hemi sky / ground / int |
|---|---|---|---|---|
| neutral | #fff1dc / 2.4 / [3, 6, 4] | #bcd2ff / 0.55 | #ffffff / 1.1 | #dfe9ff / #8a7a6a / 0.55 |
| interior | #ffd9a8 / 2.2 / [2.5, 5, 3] | #9fb4e8 / 0.5 | #ffe6c0 / 1.2 | #d9d2c4 / #5a4636 / 0.5 |
| day | #fff4e0 / 2.9 / [6, 9, 5] | #a9cfff / 0.6 | #ffffff / 0.9 | #bfe3ff / #c9b48a / 0.75 |
| sunset | #ffb46b / 2.6 / [-6, 3, 4] | #7f8fe0 / 0.55 | #ffd0a0 / 1.4 | #ffcf9e / #5a3c4a / 0.45 |
| night | #a8c4ff / 1.1 / [-3, 6, 4] | #3c4f9a / 0.45 | #9fd8ff / 1.3 | #28356b / #141020 / 0.35 |
| one bulb | 0, plus a warm #ffc985 spot from the bulb with a visible cone | #3a4670 / 0.18 | #ffd7a0 / 0.6 | #3a3530 / #141010 / 0.16 |
| neon | #c9b6ff / 0.6 / [2, 6, 4] | #3a2a7a / 0.4 | #ff5fc0 / 1.6 | #3b2a6a / #0c0818 / 0.3 |
| alarm | #ff5a4a / 2.2 / [2, 6, 3] | #6a1a2a / 0.5 | #ff8a7a / 1.2 | #5a1a22 / #200808 / 0.4 |

   The hero is lit by the scene, never by a private spotlight. Sky domes are gradient spheres: day #4a9be0 to #cfeaff, dusk #2c3a78 to #ff9e6b, night #060a1c to #1d2b58 with 600 stars. Shadow box half-width 6 m indoors, 14 to 20 m outdoors.
6. **Sets.** Room shell, then dress what this camera sees: 12+ rounded props, 2+ emissive practicals, about 6 real `PointLight`s at most, one ticking element as a pure function of t, a blurred foreground piece, a joke sign on a `CanvasTexture`. One set function shared by the shots that use it.
7. **Camera.** `PerspectiveCamera`, near 0.05, far 400. From the framing table: frame width at the subject = head diameter / head-width %, frame height = width x 16/9, distance = (height / 2) / tan(FOV / 2); shift the look-at so the head centre sits at the table's % from the top. Add creep, pushes, exit push and drift as functions of t.
8. **Transitions.** Render outgoing and incoming shots into two targets and mix in the final pass (dissolve 6 frames ending on the sentence's first word, both cameras moving); whip = both images slide one frame width with a horizontal smear over 12 frames; flash = white overlay 4 frames.
9. **Post chain, in order:**
   1. DOF: circle of confusion c = clamp(aperture x |z - focus| / z, 0, 1), aperture 0.12 (Clean x 0.45), focus = distance to the subject's eyes; gather at half size with about 40 golden-angle taps; blur radius = 64 x c px at 1920 tall. That gives about 15 px on a far background in a CU (1 to 1.5 % of the width) and heavy blur within 1 m of the lens. Wides: aperture 0.04 to 0.06. Rack focus 2 to 5 frames (10 for a slow pull).
   2. Bloom: bright pass `c * smoothstep(th, th + 0.3, max(r, g, b))`, th 0.82 (Clean 0.88); Gaussian blurs at 1/2 and 1/4 size; add (half x 0.65 + quarter x 0.55) x bloom (0.32 / 0.20).
   3. Sharpen: `c + 1.5 x 0.12 x (c - mean of 4 neighbours)`.
   4. Soft shoulder, then grade (saturation, tint, lift; alarm wash tint [1 + 0.35k, 1 - 0.25k, 1 - 0.25k], k ramping over 4 frames).
   5. Vignette: darken by vignette x smoothstep(0.1, 0.78, 1.7 r^2), r = aspect-corrected distance from the centre.
   6. sRGB, then grain: per-pixel hash noise centred on 0 x 0.006, seeded by frame number.
   Shortcut: `EffectComposer` with `BokehPass`, `UnrealBloomPass` (strength 0.35, radius 0.4, threshold 0.82 as untested starting values) and one `ShaderPass` for steps 3 to 6.
10. **Captions.** A 2D canvas exactly FILM.width x FILM.height over `#film`, cleared each frame, drawing the caption active at t from `captions.json` (snippet 3); split entries longer than 2 words.
11. **Check and render.** `node TOOLS/preview.mjs my-video --t 2.0`, then `--sheet 12` (K7). Stills per shot at start + 0.25 s, each stressed word + 2 frames, end - 0.1 s; six frames 1/30 s apart around every gesture, walk, swap and transition. Then `cues.json`, `node TOOLS/mix.mjs my-video --voice audio/voice.wav --cues cues.json`, `node TOOLS/render.mjs my-video --audio out/mix.m4a` (K5, K6).

Snippet 1: a painted face and its planar projection (illustrative).

```js
function drawFace(spec, lid = 0) {                    // 512x512, numbers from the face table
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d'); g.lineCap = g.lineJoin = 'round'; g.lineWidth = 11; g.strokeStyle = '#2a1d17';
  for (const [i, x] of [[0, 184], [1, 328]]) {
    const e = spec.eyes[i] || spec.eyes[0], y = e.y ?? 254;
    if (lid >= 1) { g.beginPath(); g.ellipse(x, y + 6, e.rx * .9, 10, 0, .15, Math.PI - .15); g.stroke(); continue; }
    g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(x, y, e.rx, e.ry, 0, 0, 7); g.fill();
    g.fillStyle = '#2a1d17'; g.beginPath(); g.arc(x, y, e.p, 0, 7); g.fill();
    g.fillStyle = '#ffffff'; g.beginPath(); g.arc(x - e.p * .36, y - e.p * .36, e.p * .26, 0, 7); g.fill();
    if (lid > 0) { g.fillStyle = spec.skin; g.fillRect(x - e.rx - 6, y - e.ry - 6, 2 * e.rx + 12, (2 * e.ry + 6) * lid); }
    g.beginPath(); g.ellipse(x, y, e.rx, e.ry, 0, 0, 7); g.stroke();
  }
  spec.brows?.(g); spec.mouth?.(g);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function faceShell(R) {                               // front half only, UV = planar projection along +z
  const geo = new THREE.SphereGeometry(R * 1.004, 64, 48, 0, Math.PI);   // phi 0..pi = the +z half
  const p = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, .5 + p.getX(i) / (2 * R), .5 + p.getY(i) / (2 * R));
  return new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ transparent: true, roughness: .78, depthWrite: false }));
}
```

In three.js the sphere's phi range 0 to pi is the +z half; check it on a test frame anyway. A swap at time T shows the half-lid texture at T - 2F, shut at T - F, the new face at T. Moving pupils: draw them as small ink discs parented to the head instead of baking them.

Snippet 2: the caption layer (illustrative). Acting keys follow the same pattern: compute each word time once from `words.json`, then key the gesture end at word - 4F and the face at word - 2F; between keys the pose is constant.

```js
function drawCaption(ctx, t, W, H) {
  ctx.clearRect(0, 0, W, H);
  const c = CAPS.find(c => t >= c.start - 3 / 30 && t < c.until); if (!c) return;
  const v = H > W, size = v ? 72 : 86, y = H * (v ? .705 : .80);
  ctx.font = `800 ${size}px Inter`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(0,0,0,.45)'; ctx.shadowBlur = size * .18; ctx.shadowOffsetY = size * .06;
  ctx.strokeStyle = '#000000'; ctx.lineWidth = size * .2; ctx.strokeText(c.text, W / 2, y);
  ctx.shadowColor = 'transparent'; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = size * .055;
  ctx.strokeText(c.text, W / 2, y); ctx.fillStyle = '#ffffff'; ctx.fillText(c.text, W / 2, y);
}
```

### Route B: Blender MCP

S08 ("3D cartoon shorts (Blender)") is the full Blender recipe for this look; keep this chapter's Cast, Stages, Motion law, Words on screen and Sound unchanged (same metres, same face table, same frame timings at 30 fps). What differs from the three.js build:
1. EEVEE, 30 fps, view transform "Standard" (not AgX or Filmic: the palette must land on its hex values).
2. Outlines: Solidify modifier with flipped normals, thickness 0.017 m on head and torso (0.0045 limbs), an ink #2a1d17 material with backface culling; or Line Art at 2 to 4 px for props.
3. Faces: the same 512x512 drawings saved as PNGs, planar-mapped along the head's local +z, swapped by keyframing the image with constant interpolation.
4. DOF: camera DOF focused on an empty at the eyes, f-stop about 2.0 to 2.8 for CU/MCU, 8 to 11 for wides (Clean: double it).
5. Bloom: EEVEE Legacy Bloom (threshold 0.82) or, in newer versions, the compositor Glare node (Bloom or Fog Glow, threshold 0.82); check the name in your version. Vignette via Ellipse Mask + Blur + multiply in the compositor.
6. Keys: Bezier ease-out for the 2 to 6 frame moves, Constant for every hold.
7. Captions burnt afterwards with the overlay page (K4), then `node TOOLS/mix.mjs` with `--mux`.

### Which route when

three.js is better for this style: faces, word-keyed acting, the creep and the post chain are code that runs as a pure function of t, so a fix is one edit and one preview frame, and nothing beyond the tools must be installed. Pick Blender (S08) when the user already runs Blender with MCP, wants richer shadows and ambient occlusion, or owns assets to reuse.

### Shot cards

#### P28 Whole cartoon explainer short
- Makes: a complete 40 s vertical 3D cartoon explainer with a big-headed hero, dense sets, captions and sound effects
- Route: three.js
- Settings: 1080x1920, 30 fps, 40 s, full-size render, Cinema look (DOF aperture 0.12, bloom 0.32, vignette 0.28, grain 0.006)

~~~text
Make a 40 second vertical 3D cartoon explainer short about [TOPIC: why bread goes stale faster in the fridge], told to "you".
Look: 1080x1920, 30 fps. Big-headed cartoon characters built from primitives: head sphere radius 0.245 m sitting on a bean torso 0.6 m tall, no neck, stick limbs 0.023 m thick, mitten hands, tiny rounded shoes, 1.63 m tall. Faces are ink drawings (#2a1d17) painted on the head that swap instantly, never morph, never lip-sync. Warm ink outlines 4 to 14 px, saturated colours, the hero in a teal #2f9c95 hoodie against warm sets. Cinema look: background melting into bokeh in close-ups, bloom 0.32 on lamps, vignette 0.28, faint grain.
Scene / Shots: write a 140 to 155 word script at about 215 words a minute: a hook in the first sentence, one analogy built as a real place, 3 to 5 numbers each in its own clause, an ending that loops into the first shot. One sentence = one shot (10 to 13 shots), a beat every 1.1 to 1.5 s. Every interior: 12+ story props, three depth layers, 2 glowing practicals, one always-moving thing; one original deadpan joke sign of 4 words or fewer.
Motion: gestures land 4 frames before the stressed word, faces fully on 2 frames before it, holds dead still with no breathing. The camera never stops: creep 6 % a second, 10 % reaction pushes, accelerating into every 6-frame dissolve. Every spoken number changes an object on its word.
Words on screen: 1 to 2 white words, heavy sans 72 px, black stroke 14 px, centred at 70.5 % of the height; no face between 66 and 76 %.
Sound: 12 to 20 effects a minute on visible events (3 to 5 in the first 6 s), no music, mix about -14 LUFS.
Checks: show me the storyboard table and one test frame at 2.0 s before rendering, then a 12-frame contact sheet.
~~~

#### P29 Counter-top two-character dialogue
- Makes: a 7 s two-shot where a shop owner answers the hero across a counter with one quoted line
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 7 s, full-size render, Cinema look, 22 deg tele FOV over a blurred foreground

~~~text
Make a 7 second vertical 3D cartoon dialogue shot: the hero shows a broken umbrella to a repair-shop owner, who answers with one short quoted line.
Look: 1080x1920, 30 fps. Two big-headed cartoon characters (head radius 0.245 m, bean torso, no neck, stick limbs, mitten hands). Hero: teal #2f9c95 tee, navy #2b3a52 trousers. Owner: round body (hips 0.232 m, short 0.5 m legs), mustard #f6c945 apron over a cream #f6ecd9 shirt, round glasses. Faces are ink drawings on the heads (white eye ovals 41x45 px with 28 px pupils on a 512 px face). Interior light: warm key #ffd9a8 from the window, cool fill #9fb4e8, warm rim #ffe6c0. Cinema look: depth of field, bloom on the desk lamp, vignette 0.28.
Scene / Shots: an original shop, "Drip and Mend": a 0.92 m counter with the open umbrella on it, a tool wall, a glowing desk lamp, jars of springs, 12+ props. The two stand within 1.2 m, staggered in depth (owner nearer the lens), both three-quarters to the camera. 22 deg FOV from behind a blurred stack of umbrella handles; both pairs of eyes at 30 to 40 % of the height.
Motion: the hero points at the umbrella, the gesture landing 4 frames before "this"; at 2.4 s the owner swaps to skeptical; at 3.2 s he says "Wind wins, every time." (only his mouth moves, 3 mouth shapes); at 5.0 s the hero swaps to a deadpan held 30 frames, then a nod. Rack focus to the owner over 5 frames on his line; slow creep.
Words on screen: 1 to 2 white words, 72 px heavy sans, black stroke, centred at 70.5 %; both faces above 66 %.
Sound: a click as the umbrella opens, a small ding on the bell.
Checks: show me a test frame at 3.3 s and 6 consecutive frames around the point before rendering.
~~~

#### P30 Reaction close-up gag
- Makes: a 4 s close-up where the hero's deadpan snaps to ring eyes on the punchline with a gag punch-in
- Route: three.js
- Settings: 1080x1920, 30 fps, 4 s, full-size render, Cinema look, 34 deg FOV, DOF aperture 0.12

~~~text
Make a 4 second vertical 3D cartoon reaction close-up: the hero reads a parking ticket and the amount makes the face snap.
Look: 1080x1920, 30 fps. Big-headed hero (head sphere radius 0.245 m, no neck, light skin #f1d3b3, brown hair cap #5b3a24, orange #f08a2a raincoat). The face is an ink drawing on the head that swaps instantly: first a bored deadpan (half-lid eyes 43x29 px, flat low brows, flat 50 px mouth, on a 512 px face), then shocked rings (eye whites 44x63, pupils shrunk to 8 px, brows high, O mouth). Night street: moonlight key #a8c4ff, blue fill #3c4f9a, cyan rim #9fd8ff, a magenta shop sign glowing behind, wet ground reflecting it. Cinema look: background bokeh about 15 px, bloom 0.32 on the sign, vignette 0.28.
Scene / Shots: MCU (head 40 % of the frame width, head centre 36 % from the top), the ticket held up in both mitten hands at the bottom of the frame, its big printed amount original: "TOWN OF BRELL 380".
Motion: 0 to 1.6 s the deadpan holds dead still, one blink at 0.9 s (3 frames). From 1.6 s a gag punch-in MCU to CU (+15 %, 12 frames, ease in-out) that ENDS exactly on the swap at 2.0 s; the shocked face pops in at 85 % size for 1 frame, the head tips 6 deg; a sweat drop appears 10 frames later and holds 35. A 10 % reaction push starts 5 frames after the swap; the creep runs to the end. Eyes stay above 66 % of the height on the last frame.
Words on screen: 1 to 2 white words, 72 px, black stroke 14 px, centred at 70.5 %.
Sound: a pop on the swap frame, quiet rain underneath.
Checks: show me frames at 1.9, 2.0 and 2.1 s and the last frame before rendering.
~~~

#### P31 Number lands on word
- Makes: a 6 s shot where a wall counter rolls and lands exactly on a spoken number while the hero reacts
- Route: three.js
- Settings: 1920x1080, 30 fps, 6 s, full-size render, Clean look (DOF amount 0.45, bloom 0.20, vignette 0.12, no grain)

~~~text
Make a 6 second landscape 3D cartoon shot where a number becomes an object, on the line "a dripping tap wastes fifteen litres a day".
Look: 1920x1080, 30 fps, Clean look: bright and flat, light depth of field, bloom 0.20 only on screens and lamps, vignette 0.12, no grain. Big-headed hero (head radius 0.245 m on a bean torso, stick limbs, mitten hands) in a green #5fae4a cardigan. Morning kitchen: key #ffd9a8 from a window on the left, fill #9fb4e8, rim #ffe6c0, soft shadows, wood #a46a3c cabinets, cream #f6ecd9 tiles, ink outlines #2a1d17.
Scene / Shots: MS of the hero by the sink with a dripping tap; on the tiled wall a chunky original LED meter labelled "DRIP-O-METER" with red seven-segment digits. 12+ props (kettle, dish rack, mugs, spice jars, calendar, radio, fridge with notes). A blurred plant in the near foreground. Joke note on the fridge: "PLEASE STOP. LOVE, SINK".
Motion: the counter rolls from 0, starting 0.7 s before "fifteen", in accelerating per-frame steps with two 1-frame holds, and lands on 15 exactly at the start of "fifteen", flashing 8 frames. The hero's pupils go to it first, the head 2 frames later; surprised rings 2 frames before "fifteen", then annoyed with crossed arms on "day" (gesture landing 4 frames early). A 10 % push toward the meter starts within 3 frames of "fifteen", then a creep, then an accelerating exit into a dissolve.
Words on screen: 1 to 2 white words, 86 px heavy sans, black stroke, centred at 80 % of the height.
Sound: a tick under the roll, a ding on the landing, one soft drip per second.
Checks: show me the frame on "fifteen" and the one 2 frames before it, before rendering.
~~~

#### P32 Dive into the machine
- Makes: a 9 s travelling shot that pushes into a vending machine, flies through its opening panel and settles on the part that decides
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 9 s, full-size render, Cinema look, 40 deg then 60 deg FOV, 9-frame zoom transition

~~~text
Make a 9 second vertical 3D cartoon travelling shot for the line "Your coin drops in, rolls past a little gate, and the gate decides."
Look: 1080x1920, 30 fps. Big-headed hero (head radius 0.245 m, bean torso, stick limbs, mitten hands) in a purple #7a4fc4 jacket. An original chunky vending machine "SNAKKO", 1.85 m, glowing front, rounded edges, ink outlines #2a1d17. Night hallway: cool fill #3c4f9a, the machine as the warm key. Cinema look: depth of field, bloom 0.32 on the glow, vignette 0.28, faint grain.
Scene / Shots: 0 to 2.5 s, MS of the hero glaring at the machine (angry face: brows 25 deg down, tooth-grid mouth), coin in the right hand; it goes in on "drops". 2.5 to 3.3 s, the camera dives at the slot with an accelerating push (ease in-cubic) while the front panel swings open toward the lens in 4 frames; a 9-frame zoom-through at full speed. 3.3 to 9 s, inside, built as a tiny lit factory at 60 deg FOV: a brass ramp, turning gears, a gate with a small ink face, a sign "TOO LIGHT? BYE". The coin, with a worried face, rolls and spins down the ramp; the camera rides alongside and decelerates; the gate swaps to smug 2 frames before "decides" and its arm flips.
Motion: holds dead still, no camera stops.
Words on screen: 1 to 2 white words, 72 px heavy sans, black stroke 14 px, centred at 70.5 %; the gate's face above 66 % of the height.
Sound: a click as the coin goes in, a whoosh on the dive, a thud when the gate flips.
Checks: show me 6 consecutive frames around the panel opening and one frame at 7.0 s before rendering.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| A face slid into the caption band as the creep or push moved the head down | Eyes at 25 to 45 % of the height; check each shot's LAST frame; never move the captions |
| A 9:16 two-shot cut both characters at the edges (the frame is only about 2 m wide there) | Stand them within 1.2 m, staggered in depth, both three-quarters to the lens |
| Empty frames: ceiling, floor or sky filling the tall frame, or the camera facing the undressed side | Extend floor, walls, ceiling 6 m past the front; a far layer outdoors; dress what this camera sees |
| Small props (a 13 cm bulb, a 9 cm dish, a pill) vanished in medium shots | Frame them in CU, or scale them 3x on purpose as a gag |
| A close-up cut the brows and eyes at the top | A close-up may cut the skull, never the eyes: widen or lower the subject 10 % |
| A face hidden behind a cabinet or under a cap brim, with no automatic check catching it | Look at every still; move the camera, the prop or the face drawing (down about 6 % of the head radius) |
| Faces and gestures late, keyed to the word's end or the clause start | Face on 2 frames before the word start, gesture landed 4 frames before |
| Everyone frozen for a whole shot, or an idle sine bob added "for life" | A gesture or face change every 1.2 s; holds dead still, life from camera and face |
| A counter read 29,584 as the voice said "thirty thousand"; a pushed-in number lost its first digit | Land on the spoken value on its word; every digit in frame on its word, then push |
| Grinning characters right before a line about people dying | Effort, fear or grief in grave beats; keep the comedy in the objects |
| Steam or smoke drifted over a face | Put the pot or fire beside or behind the character as the camera sees it |
| About 80 effects a minute turned the mix to mush | 12 to 20 a minute, only on visible, important events |
| Black squares from zero-size geometry feeding NaN into the blurs | Never build zero-size pieces; clamp NaN before the DOF and bloom passes |
| A camera parked right before the dissolve | End every shot on an accelerating push peaking on the dissolve's middle frame |
| A red stamp, an X or a "warning box" slammed over the picture | Banned: show the limit inside the thing (a needle in its red zone, a marker highlight) |

### Ship check

- [ ] Storyboard: every clause has a literal picture, no stretch over 1.5 s without a change, the hook pays off by 2 to 3 s.
- [ ] Contact sheet (a frame every 1.2 s): no face or eyes inside 66 to 76 % of the height, including each shot's last frame.
- [ ] The subject's face is at least 8 % of the frame width when it carries an expression, lit, frontal or three-quarters.
- [ ] Interior stills: 12+ props, three depth layers, 2+ glowing practicals, no bare surface over a third of the frame.
- [ ] Ink #2a1d17 outlines on every solid; character lines 4 to 14 px at 1080 wide.
- [ ] Swaps instant (half-lid and shut frames, or the 85 % pop); no morph, no lip-sync to the narrator.
- [ ] Faces on 0 to 6 frames before their words (never more than 3 after); gestures landed 3 to 5 frames before.
- [ ] Every spoken number has its object event exactly on its word.
- [ ] Six frames around each gesture: 2 to 6 frames of move, then a dead hold; feet never slide, hands stay on held props, nothing floats or intersects.
- [ ] The camera moves in every shot; at most 2 planned stops, each under 1 s.
- [ ] Dissolves 4 to 8 frames with both shots moving; every hard cut is one of the five allowed.
- [ ] Cinema: CU background blur 1 to 1.5 % of the width, near-lens objects heavily blurred; Clean: wides mostly sharp, no grain.
- [ ] No blown whites except lamp glows; no surface flicker; grain invisible at phone size.
- [ ] Captions 1 to 2 words, 72 px (86 px in 16:9), centred at 70.5 % (80 %), on 3 frames before the word.
- [ ] 12 to 20 effects a minute, 3 to 5 in the first 6 s, each on a visible event; mix about -14 LUFS.
- [ ] The last shot loops into the first or bookends it; the last word ends about 0.25 s before the final frame.
- [ ] Every name, sign and character is original; no stamps, no verdict plaques, no synthetic-voice notice.
