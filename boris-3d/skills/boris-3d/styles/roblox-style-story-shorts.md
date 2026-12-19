# S15. Roblox-style story shorts (block characters)

Vertical 9:16 story shorts acted by blocky toy-like avatars: six-part block bodies (head, torso, two arms, two legs), flat face decals, simple bright block worlds, and a fast narrator ("In this world, every time you sneeze, you teleport..."). Every clause is acted literally, a cut lands every 1 to 1.5 s on the words, the camera never stops moving, white captions sit in the upper fifth, and a deep boom lands on each punchline. Typical length 30 to 50 s, 25 to 45 shots.

**Originality rule:** "Roblox-style" here is only a plain description of a blocky look. Every character, face and asset in this chapter is original geometry and original drawings made in code. Use no platform logos, no catalogue faces, no catalogue items or avatars, no platform UI, fonts or sounds. This skill is not affiliated with, endorsed by or connected to the platform or its owner.

**Best route:** three.js (boxes, three lights and a canvas-drawn face texture are all this look needs, and 40 cuts on word times are easiest to script in one page).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 9:16 only |
| Master resolution | 1080x1920, rendered at full size (no low-res pass) |
| Frame rate | 30 fps; continuous motion (no on-twos rule) |
| Units | 1 unit (u) = one block step; avatar 5.3 u tall with hair, 4 u wide arm to arm; floor y = 0; room ceilings y = 10 |
| Skin tones | #f2c99b (default), #f7e0cc, #e0b48a, #c98d5e, #7a4a2e, #5a3622 |
| Shirts | red #d12b2b, blue #2b62d9 (default), green #2bb04a, yellow #f2c933, purple #6a3fc9, pink #ff7aa8, sky #1f9fd1, charcoal #3a3a3a, white #ffffff, orange #e05a1a |
| Trousers | navy #1d2a44, black #2a2a2a, denim #4d79b8, grey #3b3b44, brown #6b4a2b, ink #1d1f2a (default) |
| Hair | dark brown #3b2416 (default), black #111111, blond #f2c933, wine #7a1a2a, ginger #e05a1a, brown #5a3a20, grey #dddddd |
| Face ink | #111111 strokes on a transparent face texture; whites #ffffff; tears #7fc8ff; blush #ff8a8a (my own picks for the extras) |
| Set colours | classroom wall #ece4d2 with low wall #9cc3d6, tiles #e9e4d8 / #c9c1ae; bedroom wall #dfe7d2; kitchen wall #f1e6cf, tiles #f2efe8 / #d8d2c4; living room wall #e4dccb, wood floor #7a4a2a; hallway wall #e9e6df, tiles #f3f5f8 / #9fb8d8, lockers #3a6fd8 with every fourth #c83a3a; grass #5e9a3c; concrete #b9b9b4; brick #aa4a34 |
| Sky | day gradient #3d8ff0 top to #9ccaf7 at 70 % with 5 white cloud blobs; night #060b24 to #1b2b5c with 40 single-pixel stars; fog day #cfe6fb from 60 to 160 u |
| Materials | MeshStandardMaterial, roughness 0.5 (skin) to 0.6 (clothes), 0.85 to 0.9 (floors, grass), metalness 0; boxes with rounded edges (radius 0.08 limbs, 0.1 torso, 0.3 head) |
| Camera | Perspective, vertical FOV 50 deg (full-frame equivalent about 26 mm vertical); close-up at head height 4.6 u, 4.4 u in front of the face; every shot moves by itself (see Motion law) |
| Light rig (day) | Hemisphere sky #dfeeff / ground #8a7a64 at 1.25; sun (directional) #fff6e8 at 2.4 from offset [12, 30, 16]; ambient #ffffff 0.40; exposure 1.05 |
| Light rig (indoor) | Hemisphere #fffaf0 / #9a8c78 at 1.35; sun 1.6; ambient 0.50; exposure 1.05; ceiling point lights #fff1d8 intensity 30, distance 30, decay 1.6 at y 9; emissive white ceiling panels 3 x 0.2 x 1.4 |
| Light rig (night) | Hemisphere #5a6fb0 / #1a1d2e at 0.55; sun #9fb4ff 0.5; ambient 0.20; background #0a1030; exposure 1.0; cool point lights #b8c8ff intensity 20, distance 26 |
| Shadows | Sun casts PCF soft shadows: map 2048, bias -0.0004, normal bias 0.03, radius 4, shadow box +-30 u (40 outdoors) |
| Tone | ACES filmic tone mapping, sRGB output |
| Post | Soft vignette always on: radial from 0.30 H to 0.75 H, black at alpha 0.28. No grain. Optional per-range grade (bloom, tint, contrast) only for a deliberate mood beat |
| Shot length | 0.3 to 2.0 s, median about 1.15 s; 25 to 45 shots per 30 to 50 s |
| Cuts | Hard cuts on word starts; optional whip on a cut (0.16 s, blur 22 px, zoom +8 %); white flash 0.25 s; fades only at the very end |

### Cast

**The block body (units u, origin between the feet, +z = the side the face looks at).**

| Part | Size (w x h x d) | Pivot / position |
|---|---|---|
| Hips pivot | - | y 2.0 |
| Torso | 2 x 2 x 1, edge radius 0.1 | centre y 3.0 (hips + 1); front face carries the shirt print |
| Arms (2) | 1 x 2 x 1, edge radius 0.08 | shoulder pivots at x +-1.5, y 3.5; the block hangs from y 4.0 down to 2.0 |
| Legs (2) | 1 x 2 x 1, edge radius 0.08 | hip pivots at x +-0.5, y 2.0; the block hangs to the floor |
| Neck pivot | - | y 4.0 (top of the torso) |
| Head | 1.25 x 1.2 x 1.2, edge radius 0.3 | head group 0.62 above the neck, box centred 0.6 below that group (head spans about y 4.0 to 5.2) |
| Face decal | flat square 1.08 x 1.08 | on the head front, 0.606 in front of the head centre, 0.02 below it; drawn with a small polygon offset so it never flickers |
| Hair / hat | built on the head, adds about 0.1 to 0.3 u | total height about 5.3 |

- Two-colour limbs: sleeves are the shirt colour for the top 0.8 u (short), 1.75 u (long) or 0 (sleeveless), skin below. Trousers cover the whole leg, or the bottom 0.35 u is a shoe colour. Shirt prints on the torso front: plain (most), stripes, a hoodie pocket, a simple invented emblem or a short word; never a real logo.
- Hair styles to build from boxes and spheres on the head: messy, spiky, bun, long, curly, cap, quiff, pigtails, ponytail, buzz, afro, beanie, fedora, bald. Accessories at most one per person (glasses, crown, moustache, headphones).
- Kids: scale the whole avatar 0.75; small kids 0.6. Giants and tiny people: scale and move the camera to their size.
- A main character keeps one look for the whole short; extras get seeded random looks from the palettes above, at least 1.5 u apart and out of furniture.
- One avatar per character PER LOCATION: never let one avatar slide across a cut from one location to another; hide it outside its time window.

**Faces drawn in code (512x512 canvas, transparent background, ink #111111, round caps and joins).** Lines: brows 12 px, eye outlines 10 px, mouths 12 px. Reference grid: eye centres at (176, 210) and (336, 210); brow centres 70 px above the eye centres; mouth centre (256, 360). The texture maps onto the 1.08 u face square, so 100 px is about 0.21 u.

| Expression | Eyes | Brows | Mouth | Extras | Use it when |
|---|---|---|---|---|---|
| smile (default) | filled ovals 24 x 40 (half-axes) | none | arc, centre (256, 280), radius 100, from 0.2 pi to 0.8 pi | none | calm, default, narrator says something normal |
| happy | ovals 26 x 44 with a white 8 px highlight | none | open D: flat top line 200 px wide at y 330, half-ellipse 100 x 80 below, filled ink, pink tongue #ff6b7a | none | excited, good news, winning |
| goofy | ovals, the right one 30 % bigger | none | wide grin arc + tongue tab 40 x 50 hanging out | none | silly, proud of a dumb idea |
| smug | half-lid: oval cut flat at the top, pupils shifted 20 px sideways | one brow raised 20 px | small smirk: an S-curve 120 px rising to the right | none | scheming, lying, "I planned this" |
| neutral / deadpan | flat ovals 24 x 30 | flat 90 px lines | straight line 120 px at y 360 | none | unimpressed, awkward silence |
| sleepy | lower half-ovals (lids closed to 40 %) | none | short line 70 px | none | bored, tired, morning |
| surprised | white circles r 46 with ink pupils r 18 | raised arcs | O: ellipse 44 x 60 filled | none | something odd happens |
| shocked | huge white circles r 62, tiny pupils r 12 | none | tiny o: ellipse 18 x 24 | none | the big reveal, jaw-drop beat |
| scared / nervous | white circles r 50, pupils r 16 pushed to one side | worried (inner ends up 25 deg) | wavy line, 3 waves, 140 px | sweat drop #7fc8ff, 40 x 60, at (420, 150) | fear, being caught, waiting for trouble |
| sad | big ovals 34 x 48 with two white highlights | sad (inner ends up 30 deg) | frown arc, centre (256, 430), radius 80, 1.15 pi to 1.85 pi | a tear drop under one eye | lonely, rejected, pleading |
| sob | squeezed shut: > and < chevrons 60 px | sad | wide open trapezoid 180 x 90 with a white teeth band 16 px | two tear streams 24 px wide down to the chin | bawling, total loss |
| angry | ovals 24 x 34 | V: lines from (120, 140) to (220, 176) and mirrored | flat frown line or tight arc | none | annoyed, arguing |
| furious / yell | white circles r 44, pupils r 14 | thick V brows, 16 px | big open shout: ellipse 110 x 90, teeth bands top and bottom | anger marks: three short ticks at a corner | screaming parent, rage beat |

- Optional extra looks: love (hearts instead of eyes), evil (thin slanted eyes, wide grin with a tooth row), monster (black eyes, jagged mouth). Characters with moustaches or glasses get those as part of their face drawing, the same on every expression.
- Swap faces instantly on the stressed word; the hero gets a new face on almost every beat. No lip-sync: mouths are fixed per expression (the narrator does the talking).

### Stages

- One location per set, each in its own region of the scene at least 300 u apart on x (300, 600, 900...), so cameras in one never see another. Switch the light rig at every cut between locations (each location stores its own hemisphere, sun, ambient, background and fog).
- Room build: floor plane with a tile, carpet or wood canvas texture; three walls (back, left, right) and an optional ceiling at y 10 with ceiling panels; a contrasting low wall band (wainscot) 3 u high; a white skirting strip. Typical sizes: bedroom 18 x 18, kitchen 20 x 18, living room 22 x 18, classroom 26 x 26, hallway 12 wide x 90 deep.
- Outdoor build: a 200 x 200 grass plane, concrete path strips 6 to 14 u wide, round trees (trunk 0.5 to 0.7 radius x 5 tall, three spheres r 2.2 to 3 at y 6 to 7), the gradient sky, fog 60 to 160 u. A school front: a brick block 60 x 16 x 8 with window grids every 6 u, a glass door 8 x 7, an invented name sign.
- Prop sizes (u): door 3 x 7 in a 3.6 x 7.4 frame; desk top 3.2 x 2 at 2.4 high; chair seat 1.8 x 1.8 at 1.5; table 5 x 3.2 at 2.6; bed 4.4 x 8; bunk bed 10 tall; counter 8 x 3 x 2.2; fridge 3 x 7.5 x 2.6; locker 1.9 x 6.4 x 1.6; couch 8 wide; TV screen 5.7 x 3.2 emissive #22324f; whiteboard 12 x 4.5; window 6 x 5 with a bright sky inside; sign 4 x 1 with up to 84 px text.
- Density: 8 to 15 props per room, placed against walls so the middle stays clear for action and cameras. Bright, saturated, toy-clean; no grime, no realistic textures.
- Vehicles and animals are built from the same blocks (a car is a body box, a cabin box, four cylinder wheels r 0.6 to 0.9; a dog is 6 to 8 boxes).
- No text or signs in the top 22 % of the frame in any shot: that band belongs to the captions.

### Motion law

- Poses are named body states blended over 0.22 s (smoothstep): idle (arms swaying +-0.04 rad at 1.7 rad/s, head +-0.04), talk (one arm gesturing at 2 to 3 rad/s), walk (arms and legs swing +-0.8 rad at 1.6 steps a second, body bob 0.05 u), run (+-1.15 rad at 2.4 a second, forward lean 0.12 rad, bob 0.1 u), jump (both arms straight up, -2.9 rad), point (one arm forward -1.55 rad), arms up, wave (forearm swinging at 9 rad/s), sit (legs forward 90 deg, body down 0.5 u; on the floor down 1.5 u), crouch, lie, faint (tips over in 0.45 s), fall and flail (fast limb shakes at 8 to 13 rad/s), hug, cry (arms to the face, a 14 Hz shudder), shove (arms out in 0.18 s), scared (arms up, a fast tremble), shrug, facepalm, float, sleep.
- Turns: body yaw eases over the last 0.35 s before its key; head pitch and yaw over 0.3 s.
- Walks are position keys on the floor with the walk pose; arrive, then switch to idle. Feet do not need IK (the look is toy-like) but the body must not drift through furniture.
- The camera never stops: a shot with no explicit move gets an automatic dolly toward its look point of 17.5 % of the camera-to-subject distance per second of shot, clamped to 12 to 30 %, ease in-out. Shots under 1.0 s get a fixed 12 % ease-out "punch". Every 5th automatic shot pulls OUT instead of in. A small float of 1.2 % of the distance sideways and vertically, a different direction each shot. Measured on reference shorts: 81 % push-ins, 3 % static.
- Explicit moves only for a deliberate beat: a pull-out reveal, a low-angle hero rise, a whip (0.16 s). Shake: amplitude 0.3 u decaying over 0.45 s, only on impacts. Handheld drift 0.06 u only for a creepy beat.
- Shot types: close-up (camera 4.4 u in front of the face at head height 4.6), medium (8 to 10 u away at height 4), wide (15 to 25 u, height 6 to 9), over-the-shoulder (behind one head, 1 u to the side), low angle (height 1 to 2 looking up). The camera always sits on the face side of the character it is about.
- Literal staging: every noun and verb gets its own picture. "You sneeze" = the sneeze close-up; "and land in the cafeteria" = a wide of the cafeteria with a puff and the avatar appearing.
- Banned: a camera inside a wall, a prop or a car; a static camera; the last shot being a wide of a tiny figure (the payoff is big: a face or the gag filling the frame).

### Words on screen

- Captions: Nunito Black (900) or any similar rounded open-licence font, 66 px, white #ffffff fill, #141414 stroke 12 px with round joins, a drop shadow rgba(0,0,0,0.55) blur 10 offset y 5 px. Centred at 22 % of the frame height, max width 80 %, line height 1.08, balanced two-line wrap when a chunk is wider than 42 % of the frame.
- Chunking: up to 7 words (typical 3 to 5); break at punctuation once a chunk has 2 or more words, after any sentence end, and at any gap over 0.45 s. A caption holds to the next one's start, at most 0.7 s after its last word. Optional: one emphasis word per sentence in ALL CAPS.
- Captions follow the spoken words exactly (from `words.json`), sentence case, no highlight colour.
- Labels and floating counters (e.g. "x3" over a head, a money counter) are white rounded text with the same stroke, placed below 25 % of the height and never over a face.
- No title cards; the first spoken line is the hook.

### Sound

- Narrator: one bright, fast, deadpan storyteller voice, about 170 to 190 wpm (my estimate), with dead air removed (no pause longer than about 0.3 s except before a punchline). Characters rarely speak; when they do, the narrator voices the quote.
- The star sound: a deep cartoon boom (about 1.3 s) on each punchline, placed at the end of the punchline word or 0.05 s after, 5 to 10 per short. A heavier bass drop on the single biggest twist, at most once.
- Categories and gains (relative to the boom at 0 dB): meme stingers -6 to -10 dB (a bonk for a hit on the head, a "huh" for confusion, a ding for an idea, a wrong buzzer for a fail, a success chime, a coin sound for money, a bell for a notification); pops -6 dB (things appear or vanish, alternate 3 variants; a small UI ping -10 dB); whooshes -8 to -10 dB (fast camera move, quick cut, big body move or fall, a reverse whoosh that swells INTO a cut, cloth swings for grabs, a slow glide, a power whoosh for flying); impacts -6 to -10 dB (body hits floor, punch, small bump, heavy landing or door slam, a cinematic hit, a crash, breaking glass); risers -10 to -11 dB, 2.6 to 3.9 s long, placed so they END on the twist; fx -9 to -10 dB (glitch for teleport, sparkle for clean or magic, camera shutter, explosion, dizzy spin, slurp for eating).
- Built-in cue names cover the basics (`pop`, `whoosh`, `thud`, `ding`, `riser`, `click`, `tick`, `blip`); for the boom, the bonk and the rest use CC0 sound files saved in the project's assets folder, or synthesize them (a boom = a 45 to 60 Hz sine with a fast pitch drop and 1.2 s decay plus a short noise click).
- Music: an optional light, bouncy bed far under the voice (the mix ducks it); many shorts run with effects only. Loudness about -14 LUFS (K5).
- Script shape (30 to 50 s, about 90 to 150 words): hook line with the rule ("In this world, every time you X, Y happens."), 3 to 5 escalating examples each with a punchline, a twist that turns the rule on the hero, a payoff line. One sentence per beat; 2 to 4 beats per sentence on screen.

### Route 0: the shipped engine

This style ships with its own engine: `roblox` (runtime in `engines/roblox/` of the engines folder, its own skill folder in `engine-skills/roblox-story-shorts/`). When `node TOOLS/engine.mjs where` finds the engines, use this route for whole videos: the cast, sets, faces, fonts and finishing passes described in this file are already built. Read `guides/engines.md` first, then the engine skill folder's SKILL.md.

```
node TOOLS/engine.mjs new roblox my-video          # project from the engine's sample
node TOOLS/engine.mjs timeline my-video          # after captions.mjs: word cues for the engine
node TOOLS/engine.mjs frame my-video --t 1.5     # one still
node TOOLS/engine.mjs check my-video             # every frame drawn once, errors listed
node TOOLS/engine.mjs render my-video --audio out/mix.m4a
```

**Engine id:** `roblox` (block characters with face decals, 9:16 only). Sample: `samples/roblox`.

**It does not run on the host page.** This engine has its own contract (`boot(url)`, scene imports, `ready()`,
`renderAt(t)`), not the shot API the host page expects, and its `vendor/` has no `three.module.js`. So
`engine.mjs frame / check / render` stop with "Failed to fetch dynamically imported module ... engine.js".
What works today: the sample ships an `index.html` runner that defines `window.FILM` and `window.renderAt(t)`, so the
plain film tools render it, once the engine files sit in the project folder:
1. `node engine.mjs new roblox my-short`
2. copy `engines/roblox/{engine.js,models.js,faces,fonts,vendor,sfx,lib}` into `my-short/`, and copy
   `engines/lowpoly/vendor/three.module.js` (three r170) into `my-short/vendor/`
3. `node preview.mjs my-short --times 1.2,3.6` (stills) and `node render.mjs my-short --to 3` (video)

**project.json**
- `settings.format`: `portrait` only (the engine is fixed at 1080 x 1920). `end` = the video length; the runner uses it
  as `FILM.duration`. The engine itself has no other settings: the look is fixed (studs, Nunito captions at 22 % height).
- `scenes`: one or more files that import from `'../engine.js'`. Everything is declared at load time (set, avatars,
  keys, cams), then evaluated at time t. No `shot()`, no `cue()`: write times in seconds from `audio/timeline.json`.

**Read first (paths in the pack)**
1. `engine-skills/roblox-story-shorts/references/api.md` (the whole engine; `engine_api.md` is the same file)
2. `engine-skills/roblox-story-shorts/references/shots.md`, `references/PITFALLS.md`, `references/faces.md`
3. `engine-skills/roblox-story-shorts/examples/sneeze.scene.js` (technique only)

**App-only steps in the skill docs, and what to use instead**
- Captions: the docs use `captions('audio/clean.json')` (a word list `{ words: [{ word, start, end }] }`). With our
  timeline, fetch `../audio/timeline.json` in the scene and pass `captions(null, { words: [...] })` (see the sample).
- `render_frames`: `preview.mjs` with `--times` (full-size PNGs; there is no `--scale`).
- `check_layout` (CLIP / CUT / HIDDEN / CAM): no equivalent. Look at a still in the middle of every shot.
- `check_preview`: `render.mjs` and `preview.mjs` print page errors; an unknown set, prop or face shows there.
- Sound (`sfx()` in the scene, `audio/sfx.json`, `scripts/mix.py`): `sfx()` only records cues. Write `cues.json` with
  the same times and the engine's own files (for example `"sfx": "sfx/boom/vine_boom.wav"`) and run `mix.mjs`.
- `scripts/tighten.py`, `rbxaudio.py`: not needed; write the scene in the voice's own time.

**Limits hit**
- `rel(a, [dx, dy, dz])` cameras at 9 studs still frame one person in 9:16. For a two-shot use world points
  (`pos: [0, 4.6, 17], look: [0, 3.2, 2]`, fov 50) with the two people about 4 studs apart.
- A `label()` over a head lands in the caption zone (top 22 %): leave it out or keep heads low in the frame.

### Route A: three.js

1. `node TOOLS/new.mjs shoe-lies --size 1080x1920 --fps 30 --dur 40`. Put the voice in `audio/voice.wav`, then `node TOOLS/captions.mjs shoe-lies --audio audio/voice.wav --script script.txt --max-words 6` for `words.json` and `captions.json`. Set `FILM.duration` = last word end + 0.5 s.
2. Beat list at the top of `shots.js`: one beat per clause with start time (a word start from `words.json`), location, who, pose, face, camera type, prop, sound. 25 to 45 shots.
3. Renderer: `WebGLRenderer({ canvas: film, antialias: true })`, pixel ratio 1, `shadowMap.enabled = true` with `PCFSoftShadowMap`, `toneMapping = ACESFilmicToneMapping`, `toneMappingExposure` from the rig (1.05 day and indoor, 1.0 night), `outputColorSpace = SRGBColorSpace`.
4. Geometry: `RoundedBoxGeometry` from `three/addons/geometries/RoundedBoxGeometry.js` (segments 3), cached per size. All avatar parts `castShadow` and `receiveShadow`.
5. Avatar: build the table above as nested groups (root -> tilt group -> hips group at y 2 -> torso, arm pivots, leg pivots, neck -> head). A pose is a function of (t, time since the pose started) returning rotations for both arms, both legs and the head plus body offsets; blend from the previous pose over 0.22 s (snippet 1).
6. Faces: one 512x512 canvas per expression, drawn once at load (snippet 2), wrapped in a `CanvasTexture` with `anisotropy = renderer.capabilities.getMaxAnisotropy()`, mipmaps on, `premultiplyAlpha` on; the face plane material is `MeshStandardMaterial({ transparent: true, alphaTest: 0.01, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })`. Swap `material.map` on the face key.
7. Locations: functions that build each room or outdoor area at its x offset and return its light rig; at each cut set the hemisphere, sun (position = location centre + [12, 30, 16]), ambient, background and fog for the shot's location.
8. Camera: per shot `{ t0, pos, look, fov: 50 }` where pos and look may follow an avatar (head position + offset each frame). Apply the auto dolly (snippet 3) unless the shot has an explicit move. Run a camera-inside-geometry test at the shot's first and last frame.
9. Overlay: a 2D canvas over `#film` with the vignette (radial gradient, alpha 0.28), floating counters and labels, then the captions from `captions.json` on top. Load the caption font in `FILM.ready`.
10. Test: `node TOOLS/preview.mjs shoe-lies --t 2.0`, then `--sheet 12` (look at every shot's middle frame: subject in frame, face readable, nothing between camera and face, right room lit). Write `cues.json` (booms at punchline word ends + 0.05 s, pops, whooshes), then `node TOOLS/mix.mjs shoe-lies --voice audio/voice.wav --cues cues.json` (add `--music` if used) and `node TOOLS/render.mjs shoe-lies --audio out/mix.m4a`.

Snippet 1, the six-part avatar (my own code):

```js
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
const std = (c, r = 0.6) => new THREE.MeshStandardMaterial({ color: c, roughness: r });
function block(w, h, d, r, mat, y, parent) {
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, r), mat);
  m.position.y = y; m.castShadow = m.receiveShadow = true; parent.add(m); return m;
}
export function avatar({ skin = '#f2c99b', shirt = '#2b62d9', pants = '#1d1f2a', sleeve = 0.8 } = {}) {
  const root = new THREE.Group(), hips = new THREE.Group(); hips.position.y = 2; root.add(hips);
  block(2, 2, 1, 0.1, std(shirt), 1, hips);                         // torso
  const J = {};
  for (const [k, x] of [['la', 1.5], ['ra', -1.5]]) {               // arms hang from the shoulder
    const g = new THREE.Group(); g.position.set(x, 1.5, 0); hips.add(g); J[k] = g;
    if (sleeve > 0) block(1, sleeve, 1, 0.08, std(shirt), 0.5 - sleeve / 2, g);
    block(0.98, 2 - sleeve, 0.98, 0.08, std(skin, 0.5), 0.5 - sleeve - (2 - sleeve) / 2, g);
  }
  for (const [k, x] of [['ll', 0.5], ['rl', -0.5]]) {               // legs hang from the hips
    const g = new THREE.Group(); g.position.x = x; hips.add(g); J[k] = g;
    block(1, 2, 1, 0.08, std(pants), -1, g);
  }
  const neck = new THREE.Group(); neck.position.y = 2; hips.add(neck); J.hd = neck;
  const head = new THREE.Group(); head.position.y = 0.62; neck.add(head);
  block(1.25, 1.2, 1.2, 0.3, std(skin, 0.5), -0.6, head);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(1.08, 1.08), FACE_MAT());   // see step 6
  face.position.set(0, -0.62, 0.606); head.add(face);
  return { root, hips, J, face };
}
```

Snippet 2, one face drawn in code (the "scared" row):

```js
function drawScared(g) {                     // g = 2D context of a 512x512 canvas
  g.clearRect(0, 0, 512, 512); g.lineCap = g.lineJoin = 'round'; g.strokeStyle = g.fillStyle = '#111';
  for (const [x, s] of [[176, -1], [336, 1]]) {
    g.fillStyle = '#fff'; g.beginPath(); g.arc(x, 210, 50, 0, 7); g.fill();
    g.lineWidth = 10; g.stroke();                                   // eye outline
    g.fillStyle = '#111'; g.beginPath(); g.arc(x + 22, 216, 16, 0, 7); g.fill();   // pupils glance right
    g.lineWidth = 12; g.beginPath();                                // worried brow: inner end up
    g.moveTo(x + s * 55, 140); g.lineTo(x - s * 25, 112); g.stroke();
  }
  g.lineWidth = 12; g.beginPath(); g.moveTo(186, 365);              // wavy mouth, 3 waves over 140 px
  for (let i = 1; i <= 6; i++) g.quadraticCurveTo(186 + i * 23.3 - 11.7, 365 + (i % 2 ? -14 : 14), 186 + i * 23.3, 365);
  g.stroke();
  g.fillStyle = '#7fc8ff'; g.beginPath();                           // sweat drop at the top right
  g.moveTo(420, 120); g.quadraticCurveTo(445, 165, 420, 180); g.quadraticCurveTo(395, 165, 420, 120); g.fill();
}
```

Snippet 3, the automatic camera move:

```js
// shot = { t0, t1, pos: Vector3, look: Vector3 }, index i; numbers from the Motion law
function autoDolly(shot, i, autoCount, t, pos, look) {
  const len = Math.max(0.05, shot.t1 - shot.t0), u = Math.min(1, Math.max(0, (t - shot.t0) / len));
  const punch = len < 1.0, out = !punch && autoCount % 5 === 0;
  const amt = punch ? 0.12 : Math.min(0.30, Math.max(0.12, 0.175 * len));
  const k = punch ? 1 - (1 - u) ** 2 : (u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2);
  const dir = look.clone().sub(pos), d = dir.length(); dir.normalize();
  pos.addScaledVector(dir, d * amt * (out ? 1 - k : k));
  const side = new THREE.Vector3().crossVectors(dir, new THREE.Vector3(0, 1, 0)).normalize();
  const ph = i * 2.399;                                             // a different float per shot
  pos.addScaledVector(side, d * 0.012 * Math.sin(ph) * (u - 0.5) * 2);
  pos.y += d * 0.012 * Math.cos(ph) * 0.5 * Math.sin(u * Math.PI);
}
```

**Clip check (write it into the page as a debug function, run it on each shot's middle frame):** collect the world bounding boxes of every non-avatar mesh. CAM = the camera position inside any box (shrunk 0.05 u). CLIP = an avatar's torso or head box overlapping a prop box by 0.4 u or more on all three axes. CUT = the subject's head centre projects outside x 0.08 to 0.92 or y 0.25 to 0.95 of the frame. HIDDEN = a ray from the camera to the face centre hits a non-avatar mesh first. Fix every CAM, CUT and HIDDEN, and every CLIP of 0.4 u or more.

### Route B: Blender MCP

Blender is a good fit for this look (bevelled boxes, a sun and a sky, clean EEVEE renders), but the 40 word-timed cuts and the captions are more work there. Recipe:

1. `scene.render.engine = 'BLENDER_EEVEE_NEXT'` (or `BLENDER_EEVEE`: check the name in your version), 1080x1920, fps 30. Colour management: view transform AgX (Blender 4.x; Filmic on older versions), look "Medium High Contrast", for the ACES-like toy look; switch to Standard if the shirt colours must match hex exactly. Shadows on, soft shadows on, light threshold 0.01.
2. Units: 1 Blender unit = 1 u. Avatar: cubes with a Bevel modifier (width 0.08 limbs, 0.1 torso, 0.3 head, segments 3), sizes and pivots from the Cast table (set each limb's origin to its shoulder or hip). Principled BSDF, roughness 0.5 skin / 0.6 cloth, metallic 0, base colours from the Fingerprint (enter hex in the colour picker).
3. Face: render each expression to a 512x512 PNG first (run the Route A face drawer once in the page and save the canvases into `assets/faces/`), then a 1.08 x 1.08 plane 0.606 in front of the head with an Image Texture (alpha blend mode "Alpha Clip" or "Dithered", threshold 0.01). One plane per expression, keyframing `hide_render` with CONSTANT interpolation, is the most reliable way to swap.
4. Lights (Blender units are watts and sun strength, so these are starting points tuned to look like the three.js rig): Sun strength 3.0, colour #fff6e8, angle 3 deg, rotation so it comes from [12, 30, 16]; world colour #dfeeff strength 0.8 for day (#5a6fb0, 0.3 at night); indoor ceiling Point lights 300 W #fff1d8, radius 0.5, at y 9; ceiling panels with Emission #ffffff strength 4.
5. Camera: `sensor_fit = 'VERTICAL'`, `sensor_height = 24`, `lens = 25.7` (50 deg vertical). Close-up: 4.4 u in front of the face at height 4.6, Track To constraint on an empty at the head. Animate the auto dolly with two keys per shot (start position, end position 12 to 30 % closer), Bezier ease in-out; keyframe camera cuts with CONSTANT interpolation, or use one camera per shot bound with timeline markers (`marker.camera = cam`).
6. Sets: build each location at x = 300 n; put the world colour per location on keyframes at the cuts (CONSTANT).
7. Vignette in the compositor: Ellipse Mask (width 0.9, height 0.9) -> Blur 300 px -> Mix Multiply with black at factor 0.28. Captions are better burned afterwards with the overlay page (K4): render the PNG sequence, then `node TOOLS/mix.mjs <project> --voice audio/voice.wav --cues cues.json --mux out/blender.mp4`.

```python
import bpy
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.render.fps = 1080, 1920, 30
def part(name, size, loc, bevel, color, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('bevel', 'BEVEL'); b.width = bevel; b.segments = 3
    m = bpy.data.materials.new(name + '_mat'); m.use_nodes = True
    r, g, bl = (int(color[i:i+2], 16) / 255 for i in (1, 3, 5))
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (r ** 2.2, g ** 2.2, bl ** 2.2, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6
    o.data.materials.append(m); o.parent = parent; return o
# Blender is Z-up: the avatar's y (up) becomes Z here
torso = part('HERO_torso', (2, 1, 2), (0, 0, 3), 0.1, '#2b62d9')
head = part('HERO_head', (1.25, 1.2, 1.2), (0, 0, 4.62), 0.3, '#f2c99b', torso)
```

### Which route when

three.js is the better default: the auto dolly, word-timed cuts, face swaps and captions live in one script and render with one command, and the soft shadows and tone mapping already give the toy look. Use Blender when the short needs a big custom set you would rather model by hand (a whole block town, a vehicle chase) or nicer global light; keep faces as the same code-drawn PNGs and burn captions afterwards.

### Shot cards

#### P61 Lie-growing shoes short
- Makes: a complete 40 s vertical block-character story short with captions, booms and a payoff close-up
- Route: three.js
- Settings: 1080x1920, 30 fps, 40 s, full resolution, ACES tone mapping, vignette 0.28, captions at 22 % height

~~~text
Make a 40 second vertical block-character story short about [PREMISE: in this world, every time you tell a lie, your shoes grow one size].
Look: 1080x1920. Original blocky avatars built from six rounded boxes: torso 2x2x1, arms and legs 1x2x1, head 1.25x1.2x1.2 with rounded edges, about 5.3 units tall. Hero Milo: skin #f2c99b, yellow shirt #f2c933 with short sleeves, denim trousers #4d79b8, red shoes that visibly lengthen by 0.4 units per lie. Mum: skin #c98d5e, purple shirt #6a3fc9, bun hair. Faces are flat ink drawings (#111111 lines 12 px on a 512 px texture) made in code: smile, smug, shocked, scared with a sweat drop, sad, sob, angry. Bright simple sets: a kitchen (wall #f1e6cf, check tiles), a classroom (wall #ece4d2, desks), a school hallway with blue lockers #3a6fd8. Soft sun shadows, ACES tone mapping, a soft vignette. No platform logos or catalogue items; all names invented.
Scene / Shots: 30 to 40 shots, 0.3 to 2.0 s each (median about 1.15 s), cut on word starts, one literal picture per clause: the rule, three escalating lies (homework, a broken vase, a fake sick day) each with a punchline, a twist where Milo's shoes jam in the classroom door, and a final big close-up of his face as he finally tells the truth and the shoes shrink with a pop.
Motion: every shot moves: a slow automatic push-in of 12 to 30 % of the distance (every 5th shot pulls out), punchy 12 % pushes on shots under 1 s; poses blend in 0.22 s; faces swap on the stressed word; close-ups at head height 4.4 units from the face, FOV 50.
Words on screen: rounded heavy white captions 66 px with a 12 px dark outline and a soft shadow, centred at 22 % of the height, 3 to 6 words each; no other text in the top 22 %.
Sound: fast deadpan narrator, a deep boom at the end of each punchline (6 total), pops when shoes grow, a riser ending on the twist, whooshes on big moves.
Checks: show me one test frame at 2.0 s and a 12-frame sheet before rendering.
~~~

#### P62 Hallway jaw-drop reveal
- Makes: a 4 s reveal sequence in a school hallway: walk, turn, shocked close-up, boom
- Route: three.js
- Settings: 1080x1920, 30 fps, 4 s, full resolution, indoor light rig, auto push-ins, captions on

~~~text
Make a 4 second vertical block-character sequence for the line [LINE: "You open your locker. It's full of frogs."].
Look: 1080x1920. Original block avatar Juno: torso 2x2x1, limbs 1x2x1, rounded head 1.25x1.2x1.2, skin #e0b48a, green shirt #2bb04a with long sleeves, black trousers #2a2a2a, a ponytail in #5a3a20. Face drawn in code as ink #111111 on a transparent 512 px texture. School hallway 12 units wide: tiles #f3f5f8 / #9fb8d8, wall #e9e6df, rows of lockers 1.9 x 6.4 in blue #3a6fd8 with every fourth one red #c83a3a, ceiling panels glowing white, warm point lights #fff4e0 at y 9, fog to the far end. Frogs are small green block animals (#5e9a3c body 0.6 x 0.4 x 0.8, white eye cubes with ink pupils).
Scene / Shots: (1) 0.0-1.2 s medium shot from 9 units away, camera height 4: Juno walks to the locker (walk pose, 1.6 steps a second) and stops; face smile. (2) 1.2-2.0 s close-up over her shoulder on the locker door swinging open 100 deg in 0.25 s. (3) 2.0-2.8 s insert: eight frogs tumble out with a fast camera punch of 12 %. (4) 2.8-4.0 s close-up of Juno's face, camera 4.4 units in front at height 4.6, FOV 50: face swaps to "shocked" (huge white eyes radius 62 px, tiny pupils, tiny o mouth) exactly on "frogs", a 0.3 unit camera shake decaying over 0.45 s.
Motion: automatic push-in on every shot, poses blend over 0.22 s, door and frogs on gravity.
Words on screen: captions "You open your locker." then "It's full of FROGS." in white 66 px with a 12 px dark outline at 22 % height.
Sound: a locker creak, a short whoosh on the door, a deep boom at the end of "frogs" plus 0.05 s, three quiet pops for frogs landing.
Checks: show me frames at 1.6 s and 3.4 s and confirm nothing sits between the camera and the face.
~~~

#### P63 Kitchen argument two-shot
- Makes: a 5 s kitchen exchange with alternating angry and sob faces and a cut to a wide
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 5 s, full resolution, indoor light rig, vignette 0.28

~~~text
Make a 5 second vertical block-character scene for the line [LINE: "Dad finds the empty cookie jar. Your little brother starts crying before anyone says a word."].
Look: 1080x1920. Original six-part block avatars with rounded edges (torso 2x2x1, limbs 1x2x1, head 1.25x1.2x1.2). Dad: skin #f7e0cc, white shirt #ffffff, grey trousers #3b3b44, a drawn moustache that stays on every face. Little brother Ozzie: scaled 0.75, skin #7a4a2e, orange shirt #e05a1a, spiky hair #111111. Faces are flat ink drawings made in code on a 512 px transparent texture. Kitchen 20 x 18 units: wall #f1e6cf, check tiles #f2efe8 / #d8d2c4, a counter 8 long, a fridge 3 x 7.5, a table 5 x 3.2 with a glass cookie jar (empty) on top, warm ceiling light #fff1d8, sun shadows, ACES tone mapping.
Scene / Shots: (1) 0.0-1.3 s low-angle medium on Dad lifting the jar to eye level (arm up pose), face neutral then angry (V brows, frown) on "empty". (2) 1.3-2.0 s insert on the empty jar turning in his hand. (3) 2.0-3.6 s close-up of Ozzie, camera at his head height (3.5), 3.3 units in front: face swaps to sob (squeezed eyes, wide mouth with a teeth band, two tear streams #7fc8ff) on "crying", cry pose with a fast shudder. (4) 3.6-5.0 s wide from 18 units: both in the kitchen, Dad holding the jar, Ozzie crying, a slow pull-out of 15 %.
Motion: automatic push-ins on shots 1 to 3, punch on the insert, faces swap on the stressed word, poses blend in 0.22 s.
Words on screen: white rounded captions 66 px with a 12 px dark outline at 22 % height, 3 to 5 words each, nothing else in the top band.
Sound: a glass clink, a "huh"-style confused sting on the empty jar, a sad wobbly sting and a deep boom at the end of "word".
Checks: show me frames at 0.9 s, 2.8 s and 4.5 s before rendering.
~~~

#### P64 Park poof payoff
- Makes: a 4 s outdoor payoff: a jump, a teleport puff and a big final face
- Route: three.js
- Settings: 1080x1920, 30 fps, 4 s, full resolution, day light rig with sky gradient and fog

~~~text
Make a 4 second vertical block-character payoff shot for the line [LINE: "So you jump one last time and land on the moon. Worth it."].
Look: 1080x1920. Original six-part block avatar Kip (torso 2x2x1, limbs 1x2x1, rounded head 1.25x1.2x1.2): skin #f2c99b, pink shirt #ff7aa8, navy trousers #1d2a44, a beanie in #7a1a2a. Faces are flat ink drawings made in code. Park: grass plane #5e9a3c, a concrete path #b9b9b4, round block trees (trunk 5 tall, sphere crowns radius 2.2 to 3), sky gradient #3d8ff0 to #9ccaf7, fog #cfe6fb from 60 to 160 units, sun #fff6e8 at 2.4 with soft shadows. Moon set 300 units away on x: a grey #c9c9c9 cratered block ground, black sky with stars, a blue-and-green planet sphere on the horizon, the night light rig (hemisphere #5a6fb0 at 0.55).
Scene / Shots: (1) 0.0-1.4 s low-angle wide from height 1.5: Kip crouches then jumps (arms straight up) and rises 6 units over 0.5 s. (2) 1.4-1.9 s white puff of 8 overlapping spheres where he was, a 0.25 s white flash. (3) 1.9-2.6 s wide on the moon: Kip lands in the jump pose, a dust puff, a 0.3 unit shake. (4) 2.6-4.0 s the payoff: a big close-up, camera 4.4 units in front at head height, the face filling the frame, swapping to "happy" (open D mouth, eye highlights) on "Worth", slow push-in of 20 %.
Motion: auto push-ins, poses blend in 0.22 s, the light rig switches at the cut to the moon.
Words on screen: captions white 66 px with a 12 px dark outline at 22 % height: "So you jump one last time", "and land on the moon.", "Worth it."
Sound: a power whoosh on the jump, a pop on the puff, a heavy landing thud, a deep boom at the end of "it".
Checks: show me frames at 1.0 s and 3.5 s; the final face must fill at least 45 % of the frame width.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| One avatar walked to a new location and slid across the cut, visible through walls | One avatar per character per location; hide it outside its time window |
| Locations built side by side leaked into each other's shots and light | Build locations at least 300 u apart on x and switch the whole light rig at every cut between them |
| The camera sat inside a wall, a prop or a car pillar | Test the camera position against every prop's box on each shot's first and last frame; move it before rendering |
| A character's face was hidden behind a chair back or another person | Raycast from the camera to the face centre; anything hit first is a HIDDEN finding to fix |
| Close-ups showed the back of the head | Put the camera on the face side of the character (in front, +z of its facing), 4.4 u away at head height |
| Static shots felt dead next to the references | Every shot moves: auto push-in of 12 to 30 %, a 12 % punch under 1 s, every 5th pulls out |
| Signs and labels collided with the captions | Keep the top 22 % of the frame free of any sign, label or title |
| The last shot was a wide of a tiny figure and the payoff fell flat | End on a big face or the gag filling the frame; tiny characters get a camera at their own size |
| Unseeded randomness gave a different frame on every render | Use a seeded PRNG for crowds, looks and puffs; the same t must give the same frame |
| Face decals flickered or showed dark fringes at distance | Polygon offset -2 on the face material, premultiplied alpha, mipmaps and max anisotropy; no semi-transparent grey leftovers in the drawings |
| Faces drawn with uneven weights looked like they came from different sets | One line weight family: brows 12, outlines 10, mouths 12 px at 512; same eye grid on every expression |
| Extras stood inside furniture or each other | Place crowds with a minimum 1.5 u spacing and test each against prop footprints |
| A sitting avatar's legs sank into the chair | Sit keys keep legs forward with the body 0.5 u down; seat heights about 1.5 u; check every seated still |
| Booms on every line stopped being funny | 5 to 10 booms per short, only on punchlines, at the word end + 0.05 s; one bass drop at most |
| A riser started on the twist instead of building to it | Align a riser's END to the twist moment (start = twist time - its length) |
| Shots longer than 2 s with one pose dragged | Split into 0.3 to 2.0 s shots; a longer shot only for one continuous action |

### Ship check

- [ ] 1080x1920, 30 fps, duration = last word end + about 0.5 s
- [ ] 25 to 45 shots for 30 to 50 s; no shot over 2.0 s unless it is one continuous action; median near 1.15 s
- [ ] Every cut lands on a word start (within 2 frames)
- [ ] Middle frame of every shot: subject in frame (head centre inside x 0.08 to 0.92, y 0.25 to 0.95), face readable, right location lit
- [ ] Clip check clean: no CAM, CUT or HIDDEN finding; no CLIP of 0.4 u or more
- [ ] No shot has a static camera (frame-to-frame camera position changes on every shot)
- [ ] Captions: 66 px white with a 12 px dark outline at 22 % of the height, at most 7 words, matching the spoken words
- [ ] Nothing but captions in the top 22 % of the frame
- [ ] The hero's face changes on most beats; each face matches the beat (shocked on reveals, sob on loss, smug on schemes)
- [ ] Every face, character, sign and prop is original; no platform logos, catalogue faces or real brand names anywhere
- [ ] 5 to 10 booms, each on a punchline word end; risers end on the twist; every effect has a visible event
- [ ] The final shot is a big readable face or gag, not a tiny wide
- [ ] Final mix about -14 LUFS, voice clear over effects, true peak below -1 dBTP
