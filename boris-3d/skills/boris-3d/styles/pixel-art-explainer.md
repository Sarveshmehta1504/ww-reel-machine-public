# S01. Pixel art explainer

Real 3D dioramas rendered tiny (640x360, 480x270 or 320x180), snapped to a fixed palette, outlined and dithered, then upscaled with hard pixels to 1920x1080. A smooth retro-font HUD (headings, stats, labels, photo cards) sits on top at full resolution. Every animation lands on a spoken word. Good for history-of-tech, "how it works" and science explainers from 40 s to 15 min, 16:9. Real things named in the voiceover (a person, a machine, a place) appear as real public-domain or CC photos; concepts are built as 3D dioramas.

**Best route:** three.js (palette snapping, dithered fog, outline and HUD all live in one deterministic page, and renders run 5 to 15x faster than realtime on a GPU).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 16:9 only |
| Master resolution | 1920x1080, 30 fps |
| Internal art resolution | Hi-Bit look: 640x360 (upscale x3). Default: 480x270 (x4). Legacy 16-colour look: 320x180 (x6). 1920 must divide by the art width |
| HUD space | Laid out in 320x180 "art units", drawn at x6 on the 1080p layer (1 unit = 6 px) so text stays smooth |
| Palette, 16-colour look | bg/ink #1a1c2c, plum #5d275d, red #b13e53, orange #ef7d57, yellow #ffcd75, lime #a7f070, green #38b764, teal #257179, navy #29366f, blue #3b5dc9, sky #41a6f6, cyan #73eff7, white #f4f4f4, silver #94b0c2, slate #566c86, dark #333c57 |
| Palette, Hi-Bit look | about 100 colours (99) built as 5-step ramps [deep, shadow, mid, lit, top]. Examples: blue #141d4a #29366f #3b5dc9 #5b8ff0 #8ec5ff; red #2a1028 #5d275d #b13e53 #e05a5a #ff8a7a; orange #5d275d #b13e53 #ef7d57 #ff9e6b #ffcd75; yellow #8a4a22 #d9822b #ffcd75 #ffe7a8 #fff6dc; green #12303a #1d5e44 #38b764 #6fd36a #a7f070; teal #12303a #1e4f63 #257179 #2e9a7f #4fc78d; cyan #1e4f63 #257179 #2fa3b0 #73eff7 #c8fbff; grey #1a1c2c #333c57 #566c86 #94b0c2 #c3d2dd; white #566c86 #94b0c2 #c3d2dd #e6edf2 #ffffff; skin #4a2c1e #8a5235 #c47f5a #e8a87c #f8d0ac; wood #2a1a14 #4a2c1e #6e4128 #9a5f38 #c4864f; sand #6e4128 #b0703c #d9a066 #eec691 #fff0c8; concrete #3a3d47 #5b5f6b #80848f #a9adb5 #d0d3d8; asphalt #0d0f1a #14161f #22252f #30343f #454a57; purple #1f1a3f #3d2a6f #6447a8 #8f6fd8 #c2a8ff; neonPink #5d275d #b02a8a #ff3ea5 #ff8fd0 #ffe0f2; neonCyan #0e3a4a #0f7a8c #19d3e8 #8ff6ff #e6ffff; gold #5a3a12 #9a6a1c #d9a62a #f5d25a #fff2b0; metal #262b40 #454a57 #80848f #c3d2dd #e6edf2. Deepest ink #0d0f1a |
| Colour roles | Fix per video in the storyboard, e.g. blue = data/positive, red/orange = limits/errors, yellow = active signal, lime = success, cyan = machine work |
| Shading | No smooth lighting. Each surface picks a ramp step by its angle to the key light: 3 steps (16-colour) or 5 steps (Hi-Bit). Step edges dithered over a narrow band (about 8% of the light range) |
| Key light | Directional from upper-left-front, direction (-0.5, 1, 0.7) normalised. One per shot, changeable per shot |
| Shadows | Cast, from a 4096 px shadow map, 4-tap PCF, penumbra dithered. A shadowed pixel drops 2 ramp steps (Hi-Bit) or 1 step (16-colour) |
| Outline | 1 art pixel (3 px at 1080p for 640 art), colour #1a1c2c, from depth edges plus object-ID edges. Outlines dissolve with fog so distance reads |
| Rim light | Edge pixels facing the light get the next-lighter palette entry (1 px) |
| Sky | Dithered gradient. 16-colour: 2 colours, band near the horizon (from 42% to 64% of frame height). Hi-Bit: up to 4 stops top to horizon. Day navy to sky, sunset plum to orange, night bg to navy |
| Fog | Linear to the horizon colour, default near 30, far 80 units; ordered-dithered (pure palette, never blended). Raise far beyond the farthest important object (115 fixed a flat mountain range) |
| Dither | 4x4 Bayer everywhere a gradient would be: shading steps, shadow edge, fog, transparency (dithered discard), sky |
| Post | Vignette 0.35, dither noise 0.05 limited to gradients and edges, palette snap last. No bloom, no chroma, no grain, no shake |
| Camera | FOV 40 deg vertical (about 33 mm on full frame). Automatic slow push: FOV shrinks 4% across each shot. Max turn speed 24 deg/s, any move at least 0.8 s, a push at least 2.5 s |
| Scale | 1 unit = 1 m; a person about 1.7 (legacy scenes used 0.5); a building 3 to 30; a giant 8 |
| Shot length | 3 to 8 s in long videos, 4 to 15 s for a mechanism; about 4 to 6 shots per minute |
| Transitions | 0.42 s dithered (dither dissolve, diagonal dithered wipe, iris, pixelate up to 12x, glitch for chapter openings); chapter transitions 0.5 s |
| Fonts | Headings Orbitron 700 to 900; body Share Tech Mono 400 (both open licence; any similar geometric display + monospace pair). No pixel fonts |

### Cast

- This style is diorama-first: the "characters" are machines, buildings, vehicles and objects. People appear as small articulated figures doing one clear action (walk in, hold a phone, point at a diagram, celebrate).
- Person, Hi-Bit scale: 1.7 units tall. Head box 0.22, torso 0.45x0.55x0.25, upper arm and forearm 0.28 each, thigh and shin 0.42 each, hands 0.08 cubes. Ramps: skin, hair, denim or one clothing ramp, rubber shoes. 4 to 8 parts min, pivots at shoulder, elbow, hip, knee.
- Faces at this resolution are 2 dark pixels for eyes; no mouths unless the shot is a close-up. Expression comes from pose (shrug, point, arms up).
- Machines and creatures: silhouette first (antenna, horns, cape, tail), then 2 to 3 material zones (stone vs metal vs glow), then glowing eyes or LEDs in cyan or yellow (unlit, full bright) as the focal point.
- Hardware: chips with pins and a die, boards with traces and moving data pulses, labels as HUD tags anchored to the 3D point.
- Real people: never modelled as a likeness. Use a real photo (Wikimedia Commons, credited) or a plain name card (name + role) when no free photo exists.
- Never: smooth-shaded Lambert or Standard materials (they dither into grey mush after palette snap), hex colours outside the palette, characters standing in for a real person's face, a hand that floats away from what it holds.

### Stages

- Every shot is a small set: a ground plane with detail, the subject in the middle 60% of the frame, a dithered sky or a dark backdrop, and fog to separate foreground from distance.
- Ground planes: use a dark ramp for large areas (grass navy/teal/green, not lime tops; asphalt; concrete). Bright tops over large faces glare.
- Scatter detail: 30 to 120 rocks, tufts, trees (3 seeded variants) per outdoor set; buildings get a shopfront band, awning, mixed lit windows (warm plus a few cyan, unlit material), cornice and rooftop clutter (AC box, water tank, antenna).
- Kit sets worth building once and reusing: city block, highway, beach, hills, room, office, lab, chip macro, server aisle, phone macro, stage, grid floor (for "hero object on a plinth" shots). Each returns named stand spots and 2 to 3 camera spots.
- Light per chapter: day, sunset, night (unlit windows and neon), interior, dramatic. Change light between chapters so a long video never feels samey.
- Screens are never black unless the narration says "off": put a picture, code text or a boot screen on them.
- Flat diagram shots (a graph, a timeline) may switch shadows and outline off.

### Motion law

- Key visual lands ON the spoken word (the word's start time), supporting text 0.2 to 0.5 s later, and leaves when the narration moves on.
- Fades 0.3 s in, 0.25 s out. Pops: scale 0.9 to 1.0 with ease-out over 0.35 s.
- Inside a long shot, something changes every 2 to 4 s (an element lands, a label appears, the camera moves) while the set stays the same.
- Easing: smoothstep for moves, cubic ease-out for counters and pops. Counters count up to the spoken number and land on it.
- Camera: slow orbit of a few degrees, dolly in when the narration focuses, crane up to reveal scale, drop to "player view". All moves start and end at rest, max 24 deg/s, pushes at least 2.5 s, plus the automatic 4% FOV push per shot.
- Things build (pop in staggered 0.08 to 0.15 s apart, draw on, fill up), flow (pulses along paths), transform (random to sorted, ghost to solid).
- Cut on sentence starts. Every shot has something to look at from frame 1 (the transition shows the first frames).
- Banned: camera shake, zoom punches, white flashes, chromatic aberration, red stamp or verdict overlays ("DENIED", "CASE CLOSED"), any on-screen notice that the voice is synthetic, cutting faster than a shot can be read.

### Words on screen

- No burned-in subtitles in this style by default: deliver `captions.json` converted to an .srt beside the mp4. Burned captions fought the HUD and were judged disruptive. If the user insists, use K4 with Share Tech Mono 44 px, white #f4f4f4 with a 6 px #1a1c2c outline, at 86% of height, max 4 words.
- Headline: Orbitron 700, 8 to 16 units (48 to 96 px), white, outline stroke width 0.3x font size in #1a1c2c. Headlines "decode in": 0.4 s of scrambled glyphs resolving left to right while rising 3 units. Dimmed or static headlines skip the scramble.
- Body and labels: Share Tech Mono 6 to 7 units (36 to 42 px), white or silver #94b0c2. Never below 4.4 units (26 px).
- Big numbers: Orbitron 900, 16 to 24 units, unit text at 0.45x size in Share Tech Mono, coloured by role.
- 3D-anchored tags: a thin silver line (0.5 unit) from the object to a label 14 units above.
- Safe margins: 18 units (108 px) left and right, 26 units (156 px) top, keep text above y = 165 units (990 px). Keep x < 110, y < 24 units free for the chapter tag.
- One headline plus at most 2 to 3 supporting lines. Text never overlaps text, a card or the 3D focal point; text holds at least 1.5 s after it settles.
- Chapter opening: letterbox bars slam in to 22 units (132 px) over 0.3 s, a full-width band sweeps in, chapter number plus title (Orbitron 900, 9 units) and subtitle (6 units, silver); everything leaves at 1.6 to 2.1 s; a small corner tag stays for the rest of the chapter. Under 45 s: no chapters. Under 2 min: 0 to 2.
- Photo cards: box art 44 units wide, screenshots 90 to 120, portraits 60 to 85, logos 24 to 40 (on white for dark marks). Frame: 1.2 unit #1a1c2c outer stroke plus 0.4 unit silver inner stroke. Label 5.5 units white, credit line 4.6 units silver ("photo: Author, CC BY-SA 4.0"). Cards are true colour, not palette-snapped.
- Full-screen b-roll for anything real the voice names: the photo fills the frame with a slow Ken Burns move (zoom 1.0 to 1.15), fine scanlines, lower-third label at the bottom (title 7 units Orbitron, credit 4.8 units). A source image under about 900 px wide is redrawn in the palette at art resolution (never a blurry upscale); a portrait image stands as a poster over a dark pixelated copy of itself, offset left or right so a stat fits beside it. At least one b-roll every 30 to 45 s when the script names real things.

### Sound

- Voice: one calm explainer narrator, 150 to 170 wpm. Long uniform pauses in synthetic voiceovers get tightened to 110 to 200 ms (cut only silence, 20 ms equal-power crossfades, never inside a word); keep pauses if the pacing is deliberate.
- Bed per section, crossfaded over 2.5 s, covering 0 to the end with no gap: soft pad (root 49 to 82 Hz, a different root per section) for intro and diagrams; hum for hardware; city traffic; wind for open land; ocean; room tone plus soft typing for offices; crackle for fire; space drone for vastness. Bed level -29 to -32 dBFS RMS before mixing.
- SFX map: every cut = whoosh at -29 dB peaking at the cut; chapter opening = riser plus thud at -24 dB; photo card = tick at -30 dB; accent on a key number = ding (soft chime) at -30 dB, at most one per 1.5 s; elements popping in = blip at about -32 dB.
- Music: optional, under the bed, never melodic over speech. Voice must sit at least 16 dB above the bed while speaking (duck 4 to 5 dB). Loudness about -16 to -14 LUFS, true peak at most -1 dB.
- You cannot listen: make a spectrogram of a busy 40 s (ffmpeg `showspectrumpic`) and look for thin lines above 1 kHz (whine) or repeated broadband columns that are not cuts (hiss pulses). Tell the user which timestamps to check by ear.

### Route 0: the shipped engine

This style ships with its own engine: `pixel` (runtime in `engines/pixel/` of the engines folder, its own skill folder in `engine-skills/pixel-explainer-video/`). When `node TOOLS/engine.mjs where` finds the engines, use this route for whole videos: the cast, sets, faces, fonts and finishing passes described in this file are already built. Read `guides/engines.md` first, then the engine skill folder's SKILL.md.

```
node TOOLS/engine.mjs new pixel my-video          # project from the engine's sample
node TOOLS/engine.mjs timeline my-video          # after captions.mjs: word cues for the engine
node TOOLS/engine.mjs frame my-video --t 1.5     # one still
node TOOLS/engine.mjs check my-video             # every frame drawn once, errors listed
node TOOLS/engine.mjs render my-video --audio out/mix.m4a
```

**Engine id:** `pixel` (3D pixel art with a retro HUD, 16:9 only; runs on the host page: `engine.mjs frame / sheet /
check / render` all work). Sample: `samples/pixel`. Long reference project: `engine-skills/pixel-explainer-video/examples/ps2`.

**project.json settings that matter**
- `format`: `landscape` (the output is always 1920 x 1080; the HUD is drawn in 320 x 180 units).
- The Hi-Bit look (use it for new videos): `"art": { "width": 640, "height": 360 }, "color": { "palette": "hibit" }`
  (about 100 colours, five shading steps, four-stop skies). Without these you get the legacy 480 x 270, 16-colour look.
- Optional: `outline` (depth, rim, objectId, color), `shadows` (enabled, mapSize), `post` (dither, vignette),
  `transitions` (duration, chapterDuration, pixelateMax), `camera` (fov, push), `brand.color`, `palette` overrides.
- `timeline`: `"audio/timeline.json"`. `images`: `{ key: file }` under `assets/` for `card()` and `brollShot()`.

**Read first (paths in the pack)**
1. `engine-skills/pixel-explainer-video/references/hibit.md` (the v10 look, lib/ kits, b-roll, the layout rules: wins over older advice)
2. `engine-skills/pixel-explainer-video/references/engine_api.md` (shot, cue, S, HUD drawing, cards)
3. The headers of `engines/pixel/lib/sets.js`, `camera.js`, `anim.js`, `props.js` (import them as `'../lib/<file>.js'`)
4. `engine-skills/pixel-explainer-video/references/style_guide.md`, `scene_design.md`, `qa_checklist.md`

**Scene shape:** `shot({ t0, chapter, build(S), update(st, t, S), draw(st, t, S) })`. Times come from
`cue('words', near)`. Set and light from a kit (`citySet(S, { time: 'sunset' })`), people from `person2()` with
`walkTo()` / `pose()`, the camera from `camera(S).move('follow', {...})` with `cam.update(t)` LAST in update.

**App-only steps in the skill docs, and what to use instead**
- `scripts/setup.py`, `init_project.py`, `audio_prep.py`, `transcribe.py`, `align.py`: use `captions.mjs` on the voice,
  then `engine.mjs timeline <dir>` for `audio/timeline.json`.
- `render.mjs <project> stills` + `scripts/sheet.py`: `engine.mjs frame --times a,b,c --scale 0.5` and `engine.mjs sheet`.
- `render.mjs <project> video` / `serve`: `engine.mjs render <dir>` (add `--audio out/mix.m4a`). No live preview server.
- `check_layout`: `node TOOLS/engine.mjs check <dir> --layout` runs the engine's own layout pass and prints its findings
  (cut-off text, overlaps, hidden faces and so on). Still look at a still of every shot.
- Sound events: `node TOOLS/engine.mjs events <dir>` writes what the scenes scheduled to `out/events.json` and a draft
  `cues.engine.json` already mapped to the built-in sounds of `mix.mjs`; review it, then use it as `cues.json`.
- `fetch_images.py` (Wikipedia / Commons): fetch images yourself, check the licence, put them in `assets/`, list them
  in `project.json` `images`. Thumbnails (a paid connector): skip.
- Sound design (`render.mjs events`, `beds.json`, `sound_design.py`, `mix.py`): the shot starts and `st.hits` are the
  accent times; write `cues.json` from them and run `mix.mjs` (`--lufs -16` for 16:9 films). No burned-in captions:
  this style never draws them (`captions.srt` from `captions.mjs` is for the upload).

**Limits hit**
- `camera.follow` at size `FS` with the default side looked down at the pavement; `size: 'WS', side: -60, pitch: 3`
  shows the walker against the street.
- None of the engine's files were missing (its own Orbitron and Share Tech Mono fonts load).

### Route A: three.js

1. Make the project: `node TOOLS/new.mjs my-video --size 1920x1080 --fps 30 --dur 60`. Put the voice at `my-video/audio/voice.wav`, fonts (Orbitron, Share Tech Mono .woff2) and credited photos in `my-video/assets/`.
2. Words: `node TOOLS/captions.mjs my-video --audio audio/voice.wav --script script.txt --max-words 3`. Proofread the script first and write numbers and units as spoken ("four megahertz") so alignment matches. In `shots.js`, `fetch('words.json')` inside `FILM.ready` and write a `cue(word, near)` helper that returns the start time of the occurrence of `word` nearest to `near` seconds; log a warning on a miss and fall back to `near`.
3. Renderer: `new THREE.WebGLRenderer({ canvas: filmCanvas, antialias: false, preserveDrawingBuffer: true })`, `THREE.ColorManagement.enabled = false`, `renderer.outputColorSpace = THREE.LinearSRGBColorSpace` so every hex is a literal sRGB value. Art target: `new THREE.WebGLRenderTarget(640, 360, { minFilter: NearestFilter, magFilter: NearestFilter, depthTexture })`. Second small target for object IDs (render the scene again with a flat ID colour per mesh) for clean outlines between touching objects.
4. Materials: one ShaderMaterial for all 3D ("ramp material") with uniforms ramp colours c0..c4, light direction, fog near/far/colour, shadow map, opacity. Shading picks a ramp step from N.L; dither between steps; fog and opacity use Bayer thresholds, never blending. Emissive things (screens, LEDs, lit windows) use a flag that returns the top colour unlit. Pictures on 3D screens may use MeshBasicMaterial; the final palette snap pulls them into the look.
5. Geometry: boxes and low-segment cylinders, flat normals. `BoxGeometry` with `toNonIndexed()` and `computeVertexNormals()` gives the faceted read. Name every object, tag animatable parts.
6. Shadows: own depth pass from an orthographic light camera 120 units back along the light direction, near 1, far 260, map 4096. Shadow test with a 0.0015 bias and 4 taps 1/2048 apart; if more than (Bayer x 0.98) of taps are shadowed, drop 2 ramp steps.
7. Post pass (full-screen quad, art resolution), in this order: sky fill where depth = far (dithered stops); outline where a neighbour pixel is nearer by a depth threshold or has another object ID, colour #1a1c2c, faded by fog distance; rim (edge pixels facing the light get the next-lighter palette entry); vignette 0.35 with dither 0.05; palette snap (nearest palette entry in RGB). Then the shot transition (dither dissolve at 0.42 s).
8. Upscale: draw the art target onto the 1920x1080 `film` canvas with a full-screen quad sampling with NearestFilter, or `ctx.imageSmoothingEnabled = false` on a 2D copy. Integer scale only (x3 for 640).
9. HUD: a 1920x1080 2D canvas stacked over `film`, cleared each frame, `ctx.scale(6, 6)` so you lay out in 320x180 units. Load fonts with `document.fonts.load('700 48px Orbitron')` in `FILM.ready`. Photo cards and b-roll draw here in true colour.
10. Shots: an array of `{ t0, build(), update(st, t), draw(st, t) }`. `renderAt(t)` finds the shot, builds it once (dispose the previous), runs update and draw with local time, applies FOV push `fov = 40 * (1 - 0.04 * smoothstep(progress))`. Seeded PRNG only. Preview with `node TOOLS/preview.mjs my-video --t 2.0` and `--sheet 12`.
11. Mix and render: write `cues.json` from your shot list (whoosh at every t0, tick at every card, ding on accents, thud plus riser at chapter openings), `node TOOLS/mix.mjs my-video --voice audio/voice.wav --music audio/bed.mp3 --cues cues.json`, then `node TOOLS/render.mjs my-video --audio out/mix.m4a` (draft with `--scale 0.5`, parts with `--from/--to`).

Ramp shading fragment (illustrative, write your own variant):

```js
const rampFrag = /* glsl */`
uniform vec3 c0, c1, c2, c3, c4, fogColor; uniform vec3 lightDir;
uniform float fogNear, fogFar, unlit;
varying vec3 vN; varying float vDepth;
float bayer2(vec2 p){ p = mod(floor(p), 2.0); return p.x * 2.0 + p.y * 3.0 - 4.0 * p.x * p.y; }
float bayer4(vec2 p){ return (4.0 * bayer2(p) + bayer2(floor(p * 0.5))) / 16.0 + 1.0 / 32.0; }
void main(){
  float d = max(dot(normalize(vN), normalize(lightDir)), 0.0);
  float e = d + (bayer4(gl_FragCoord.xy) - 0.5) * 0.08;   // dithered step edges
  vec3 c = e < 0.12 ? c0 : e < 0.35 ? c1 : e < 0.6 ? c2 : e < 0.85 ? c3 : c4;
  if (unlit > 0.5) c = c4;
  float f = smoothstep(fogNear, fogFar, vDepth);
  if (f > bayer4(gl_FragCoord.xy + 1.0)) c = fogColor;     // dithered fog, pure palette
  gl_FragColor = vec4(c, 1.0);
}`;
```

Palette snap at the end of the post pass (illustrative):

```js
const snapGLSL = (n) => /* glsl */`
uniform vec3 pal[${n}];
vec3 snapToPalette(vec3 c){
  vec3 best = pal[0]; float bd = 1e9;
  for (int i = 0; i < ${n}; i++){ vec3 d = c - pal[i]; float k = dot(d, d);
    if (k < bd){ bd = k; best = pal[i]; } }
  return best; }`;
// pal = the 16 hex values (or all Hi-Bit ramp entries, about 99) as THREE.Vector3 in 0..1
```

HUD headline with decode-in (illustrative):

```js
function headline(ctx, str, x, y, t, t0, size = 12) {
  const k = Math.min(Math.max((t - t0) / 0.4, 0), 1), n = Math.floor(k * str.length);
  const G = 'ABCDEFGHKMNPRSTUVXZ0123456789#%';
  let s = ''; for (let i = 0; i < str.length; i++)
    s += i < n || str[i] === ' ' ? str[i] : G[Math.floor(hash01(i * 13 + Math.floor(t * 30)) * G.length)];
  ctx.globalAlpha = k; ctx.font = `700 ${size}px Orbitron`; ctx.textAlign = 'center';
  ctx.lineWidth = size * 0.3; ctx.lineJoin = 'round'; ctx.strokeStyle = '#1a1c2c';
  const yy = y + 3 * (1 - k);
  ctx.strokeText(s, x, yy); ctx.fillStyle = '#f4f4f4'; ctx.fillText(s, x, yy); ctx.globalAlpha = 1;
}
// hash01(n) = a seeded hash in 0..1 (pure function, no Math.random)
```

### Route B: Blender MCP

Blender is a fair fit for the 3D layer (sets, shadows, outlines, toon steps) and a poor fit for the HUD, decode-in headlines, photo cards and word-synced keys. Use it when the user wants to hand-edit the dioramas afterwards; do the palette snap and HUD after the Blender render.

1. Scene: `scene.render.engine = 'BLENDER_EEVEE_NEXT'` (named 'BLENDER_EEVEE' in 4.1 and earlier and again in 5.x; check the name in your version). EEVEE because toon steps and Freestyle are fast there and Cycles noise ruins flat ramps.
2. Resolution 640x360, `resolution_percentage = 100`, fps 30. `scene.render.filter_size = 0.0` (no anti-alias blur; edges stay hard). Disable bloom/ambient occlusion/motion blur.
3. Colour management: view transform "Standard", look None, exposure 0, gamma 1. AgX or Filmic shift every palette hex; Standard keeps them literal.
4. Camera: `sensor_fit = 'VERTICAL'`, `sensor_height = 24`, lens 33 mm (2 x atan(12/33) = 40 deg vertical). Animate a 4% lens increase (33 to 34.4 mm, Bezier ease in and out) across each shot for the push.
5. Key light: Sun, strength 3.0, colour #ffffff, rotation pointing along (0.5, -1, -0.7), angle 0.5 deg (hard shadow). World colour = the horizon colour of the sky, strength 0.3.
6. Materials: Principled is wrong here. Use Diffuse BSDF > Shader to RGB > Color Ramp with interpolation Constant and 5 stops at 0.0, 0.12, 0.35, 0.6, 0.85 filled with the ramp hexes (deep to top) > Material Output. Emissive parts: Emission strength 1.0 with the top colour.
7. Outline: Freestyle on, line thickness 1.0 px (at 640 wide = 3 px at 1080p), colour #1a1c2c, edge types Silhouette, Border, Crease (crease angle 134 deg), Material boundary.
8. Sky: a large inverted sphere with an Emission material driven by a Gradient Texture (Z) through a Constant Color Ramp (2 to 4 stops), plus the post palette snap to dither it.
9. Fog: Mist pass (start 30, depth 50) mixed toward the horizon colour in the compositor, then palette snap dithers it.
10. Render to PNG sequence (RGB, 8 bit, compression 15). Palette and upscale with ffmpeg: build `palette.png` (one pixel per palette colour), then `ffmpeg -framerate 30 -i f%04d.png -i palette.png -lavfi "paletteuse=dither=bayer:bayer_scale=2,scale=1920:1080:flags=neighbor" -c:v libx264 -crf 14 -pix_fmt yuv420p body.mp4`.
11. HUD and words: burn headlines, stats and photo cards with the overlay page from K4 over `body.mp4` (or Blender text objects with Orbitron, only for a few static titles). Then `node TOOLS/mix.mjs my-video --voice audio/voice.wav --cues cues.json --mux body.mp4`.

Toon ramp material (illustrative):

```python
import bpy
def ramp_mat(name, hexes):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    d = nt.nodes.new('ShaderNodeBsdfDiffuse')
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    stops = [0.0, 0.12, 0.35, 0.6, 0.85]
    while len(cr.color_ramp.elements) < len(stops): cr.color_ramp.elements.new(0.5)
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    for el, p, h in zip(cr.color_ramp.elements, stops, hexes):
        el.position = p
        el.color = [lin(int(h[i:i+2], 16) / 255) for i in (1, 3, 5)] + [1]
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(d.outputs[0], s2r.inputs[0]); nt.links.new(s2r.outputs[0], cr.inputs[0])
    nt.links.new(cr.outputs[0], out.inputs[0]); return m
ramp_mat('blue5', ['#141d4a', '#29366f', '#3b5dc9', '#5b8ff0', '#8ec5ff'])
```

Ramp colours set from Python are linear values, hence the sRGB-to-linear conversion above (hex typed into the UI picker is converted for you). With view transform Standard the render then shows the exact hex: verify one rendered pixel per ramp.

### Which route when

three.js is better for this style: palette snap, dithered fog/shadows, outlines, HUD decode-ins, photo cards and word cues are all one deterministic page, and renders are faster than realtime. Pick Blender only when the user wants editable .blend dioramas or is reusing an existing Blender model; budget extra time for the ffmpeg palette pass and the separate HUD overlay, and expect less exact dithering.

### Shot cards

#### P01 Lighthouse lens explainer
- Makes: a complete 60 s pixel art explainer video with voiceover, HUD and sound
- Route: three.js
- Settings: 1920x1080, 30 fps, 60 s, art 640x360 upscaled x3, about 100-colour 5-step palette, outline + rim + dithered fog, no burned captions

~~~text
Make a 60 second pixel art explainer video about [TOPIC: how a lighthouse lens throws a beam 40 km out to sea].

Look: real 3D dioramas rendered at 640x360 and upscaled x3 with hard nearest-neighbour pixels to 1920x1080, 30 fps. Every surface shaded in 5 flat steps from fixed ramps (for example blue #141d4a #29366f #3b5dc9 #5b8ff0 #8ec5ff, orange #5d275d #b13e53 #ef7d57 #ff9e6b #ffcd75, stone #262b40 #3a3d47 #5b5f6b #80848f #a9adb5). Final frame snapped to that palette with 4x4 Bayer dither. 1-pixel outline #1a1c2c on every silhouette, a 1-pixel lighter rim on edges facing the key light from upper-left-front. Cast shadows, dithered fog (near 30 m, far 110 m), dithered sky gradient, vignette 0.35. Camera FOV 40 degrees.

Scene / Shots: write the script first (about 150 words, calm narrator), then 9 to 12 shots of 3 to 8 s: a rocky headland at sunset (sky plum to orange) with the tower; a cutaway of the lamp room; the lens as glass rings bending rays drawn as yellow pixel lines; a ship 40 km away as a tiny light on the horizon; a diagram comparing a bare bulb vs a focused beam; a full-screen photo of a real historic lens from Wikimedia Commons with its credit; an ending wide at night (bg #1a1c2c to navy) with the beam sweeping.

Motion: each key visual lands on its spoken word, labels 0.3 s later. Slow orbits, dolly-ins of at least 2.5 s, crane up for scale. No shake, no flashes, no zoom punches.

Words on screen: headlines in Orbitron 700 at 60 to 90 px, white #f4f4f4 with a dark outline, decoding in over 0.4 s; labels in Share Tech Mono 40 px; one big stat counting up to "40 km". Margins 108 px sides, 156 px top. No subtitles burned in: deliver an .srt.

Sound: soft pad bed, then ocean bed from the headland shot, whoosh on cuts, tick on the photo, one chime on the stat. Voice 16 dB above the bed.

Checks: show me one test frame at 2.0 s and a 12-frame contact sheet before the full render; list photo credits.
~~~

#### P02 Data pulses on a board
- Makes: a 10 s hardware close-up where a circuit board explains one data path
- Route: three.js
- Settings: 1920x1080, 30 fps, 10 s, art 480x270 upscaled x4, 16-colour palette, outline on, interior light

~~~text
Make a 10 second pixel art shot that explains [IDEA: why a phone's memory sits right next to its processor] using an invented circuit board.

Look: 3D rendered at 480x270, upscaled x4 with hard pixels to 1920x1080, 30 fps. Use only these 16 colours: #1a1c2c #5d275d #b13e53 #ef7d57 #ffcd75 #a7f070 #38b764 #257179 #29366f #3b5dc9 #41a6f6 #73eff7 #f4f4f4 #94b0c2 #566c86 #333c57. Shading in 3 flat steps per surface (shadow side, lit side, top), key light from upper-left-front. 1-pixel outline #1a1c2c, cast shadows dithered at the edges, background dark #1a1c2c fading to navy #29366f near the horizon.

Scene: a green board (teal #257179 / green #38b764 / lime top only on thin traces) with a square processor chip (silver pins, dark die with a cyan #73eff7 glowing core), a memory chip 3 cm away, and a second memory chip far off at the board edge. Gold-yellow traces connect them.

Shots: one continuous shot. 0 to 3 s: camera high and wide, slow orbit of 8 degrees. 3 to 6 s: dolly in 2.5 s toward the processor while cyan data pulses (2x1 pixel blocks) run along the short trace, 6 per second. 6 to 10 s: pulses to the far chip move 4 times slower and a counter shows the delay.

Words on screen: headline "SHORT WIRES, FAST ANSWERS" in Orbitron 700, 72 px, white with a dark outline, decoding in on the word "next". Tag lines in Share Tech Mono 38 px anchored to each chip ("PROCESSOR", "MEMORY"). A stat "0.4 ns" vs "1.6 ns" in orange #ef7d57. Nothing inside 108 px of the sides.

Sound: low hum bed at -31 dBFS, a soft blip each time a pulse arrives, one chime when the stat lands.

Checks: show me one test frame at 2.0 s and one at 7.0 s before rendering; confirm every pixel is from the 16 colours.
~~~

#### P03 Night city streaming reveal
- Makes: an 8 s establishing shot that rises from street level to reveal a whole night city
- Route: either (better: three.js)
- Settings: 1920x1080, 30 fps, 8 s, art 640x360 upscaled x3, Hi-Bit palette, night light, dithered fog 20 to 90 m

~~~text
Make an 8 second pixel art establishing shot that explains [IDEA: why a big city never runs out of tap water at night] by revealing an invented city called Varrow Bay.

Look: 3D at 640x360, upscaled x3 to 1920x1080 with hard pixels, 30 fps, palette of about 100 colours in 5-step ramps. Night light: sky dithered from #0d0f1a at the top to #29366f at the horizon. Buildings in concrete (#3a3d47 #5b5f6b #80848f #a9adb5 #d0d3d8) and asphalt streets (#14161f to #454a57). Windows unlit-emissive: most warm #ffcd75, 1 in 6 cyan #73eff7, 30% dark. A water tower on every third roof. Neon sign in #ff3ea5 with an invented name ("KELLO NOODLES"). 1-pixel outline #1a1c2c, rim light one step lighter, dithered fog to the horizon colour from 20 m to 90 m. FOV 40 degrees.

Shot: 0 to 2 s: street level, camera 1.6 m high, a small figure walks past a fire hydrant. 2 to 7 s: smooth crane up to 60 m (smoothstep, no shake), slight 10 degree orbit, revealing 9x7 blocks with blue #3b5dc9 pipes glowing faintly under the streets toward a reservoir on a hill. 7 to 8 s: hold.

Motion: water pulses (lighter blue #8ec5ff pixels) start flowing along the pipes on the word "pressure". Cars as 3-box shapes with yellow headlights move on two avenues.

Words on screen: on the hold, headline "VARROW BAY, 2 A.M." in Orbitron 700, 66 px, top right, 108 px from the edge; nothing else.

Sound: city bed (distant traffic) at -30 dBFS, rising soft pad under the crane, whoosh into the next shot.

Checks: show me a test frame at 2.0 s and at 7.5 s; the camera must never pass through a building and the far edge must fade into fog, not end in a hard border.
~~~

#### P04 Real photo poster beat
- Makes: a 6 s b-roll beat that shows a real historic object as a pixel poster beside a counting stat
- Route: three.js
- Settings: 1920x1080, 30 fps, 6 s, photo redrawn at 640x360 in palette, true-colour frame, Ken Burns zoom 1.0 to 1.12

~~~text
Make a 6 second pixel art b-roll beat for the line [LINE: "The first public telephone exchange had just 21 subscribers."].

Look: 1920x1080, 30 fps. Find one real, freely licensed photo that matches the line on Wikimedia Commons (public domain or CC BY / CC BY-SA), record author, licence and source URL. If the photo is under 900 px wide, redraw it at 640x360 in a fixed palette (navy #29366f, blue #3b5dc9, sky #41a6f6, cream #fff6dc, sand #d9a066, brown #6e4128, ink #0d0f1a, slate #566c86) with 4x4 Bayer dither and upscale x3 with hard pixels; never a blurry upscale. If it is portrait shaped, stand it as a poster on the left third over a darker, pixelated, full-frame copy of itself.

Shot: 0 to 6 s: slow Ken Burns zoom from 1.00 to 1.12 toward the switchboard, smoothstep, no shake. Fine scanlines on the background copy only.

Words on screen: on the right half, a stat "21" in Orbitron 900 at 140 px, orange #ef7d57, counting up from 0 with a cubic ease-out and landing exactly on the spoken word "21"; under it "SUBSCRIBERS" in Share Tech Mono 40 px silver #94b0c2. Lower third at the bottom: a dark #1a1c2c bar with the label in Orbitron 42 px white and the credit line "photo: [AUTHOR], [LICENCE]" in Share Tech Mono 29 px silver. Keep text 108 px from the sides; text never covers the poster.

Sound: a tick when the photo appears, a soft chime when the stat lands, otherwise only the bed under the voice.

Checks: show me a test frame at 2.0 s and at 5.5 s, and print the credit you recorded before rendering. If no free photo exists, show a plain name card instead of guessing.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| Lit Lambert or Standard materials plus palette snap turned surfaces into grey checkerboard mush | Shade by ramp steps chosen from N.L; snap only colours that are already on the palette |
| Yellow came out orange, colours slightly off everywhere | Colours compared in linear space while pixels were sRGB: turn colour management off and keep every colour as a palette hex |
| Big fields of lime or yellow tops glared across the frame | Use a darker ramp for large ground planes (navy/teal/green for grass, asphalt, concrete) |
| Distant mountains became flat pale cut-outs | Fog far was 75: raise fog far beyond the farthest important object (115 fixed it) |
| Checkerboard noise on flat colours | Vignette and dither pushed colours between palette entries: limit dither to edges and gradients, add no gradients inside 3D surfaces |
| Labels stayed scrambled forever | The decode-in effect triggered on intentionally dimmed text: give dimmed or static labels a no-decode switch |
| Text overlapped text or a photo card | Move it to another corner, shrink it, or fade one out before the other arrives; one headline + 2 to 3 lines max |
| The thing being talked about was hidden | Camera sat inside or behind a building row: raise or offset the camera, re-check a frame |
| Viewers said scenes were hard to understand | Abstract cubes on a grid stood in for a concept: rebuild as a concrete diorama (a screen drawing a frame, a map, a machine) |
| First frames of a shot were blank, the transition showed nothing | Content only appeared on a later word: give every shot something from frame 1 |
| A spinning disc showed its blank back | Spin was on the wrong axis after a tilt: spin around the object's own symmetry axis |
| One missing ramp name blacked out the whole section | Validate ramp names at build time and log the shot that failed |
| Animations were 0.1 to 0.3 s off or never fired | A word was not found: proofread the transcript, write units as spoken, log every cue miss and fix it |
| Sync looked late on review frames | Elements fade in over 0.3 s, so check frames 0.35 s after the word start, not 0.08 s |
| Burned subtitles, shake, zoom punches, flashes, chroma fringe | Viewers found them disruptive: no burned captions (ship .srt), calm camera, dithered transitions only |
| Pixel fonts were hard to read at video size | Use smooth retro fonts (Orbitron headings, Share Tech Mono body) on the 1080p HUD |
| Small Wikipedia images looked blurry full screen | Images around 250 to 400 px: use them as cards 44 to 120 units wide, or redraw them in the palette; full screen only for large photos |
| Render was slower than realtime | Software WebGL was used: check the GPU string is not SwiftShader or llvmpipe before a long render |

### Ship check

- [ ] Test frame at 2.0 s: every 3D pixel is a palette entry (sample 20 pixels away from HUD and cards).
- [ ] Hard pixels: one art pixel = exactly 3 (640), 4 (480) or 6 (320) screen pixels, no blur at edges.
- [ ] Outline present on every silhouette, 1 art pixel, colour #1a1c2c; outlines fade into fog.
- [ ] Shadows visible under every standing object; no flat empty ground plane.
- [ ] No large glaring flat area of a bright top colour (more than about 15% of the frame).
- [ ] The subject sits in the middle 60%, is visible and not cut; the camera is never inside geometry.
- [ ] Headline + at most 3 lines on screen; no text overlaps; all text inside 108 px sides, 156 px top, above 990 px.
- [ ] No text smaller than 26 px; no label stuck scrambled.
- [ ] Spot-check 6 words: the frame 0.35 s after each word start shows its visual beat.
- [ ] Counters land exactly on the spoken number.
- [ ] Every real thing named has a photo or name card; every photo has a credit recorded and shown.
- [ ] No camera shake, flash, zoom punch, chroma fringe, red stamp or "synthetic voice" text anywhere.
- [ ] Shots 3 to 8 s (mechanisms up to 15 s); no two consecutive shots with the same set + angle + size.
- [ ] Voice at least 16 dB over the bed; mix about -16 to -14 LUFS, true peak at most -1 dB.
- [ ] Final file: 24 evenly spaced frames extracted from the mp4 on a contact sheet, inspected, nothing regressed.
- [ ] Delivered: mp4, .srt, mix, credits list, one line per section describing what is shown.
