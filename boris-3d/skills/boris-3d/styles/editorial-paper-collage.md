# S10. Editorial paper collage

A magazine page being assembled on a desk while the camera floats over it: textured boards (paper, graph grid, dotted grid, wood, cork, newsprint), cards and stickers at real heights with soft shadows, halftone and duotone printed photos, pushpins, tape, red string, hand-drawn marker notes and animated editorial type. Shots connect by motion-matched slides, rack focus, push-throughs and paper wipes. Good for business, money, science and history explainers and for vertical shorts. Typical length 20 to 60 s, 9:16 (16:9 also works).
**Best route:** three.js (a real 3D board with props and shadows, but all art is canvas-drawn and every landing is word-timed; one post shader does the print texture).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 9:16 master 1080x1920 (16:9 1920x1080 also) |
| Frame rate | 30 fps, full motion |
| World units | the board is the XY plane at z 0; at zoom 1 the frame shows exactly 9 x 16 units (16 x 9 landscape). Cards and text drawn at 190 px per unit |
| Theme "editorial" (explainers, money) | paper #efe8d8, paper2 #e3d8c1, ink #1f1d1a, accent yellow #f5c518, accent2 marker red #e2462c, muted #8d8472, dark card #242220, sticker white #fbf7ee, grid lines #b8c4c8, board #e6dcc6 |
| Theme "archive" (history) | paper #e9d7b1, paper2 #d7bd8c, ink #2a1c10, accent wax red #b3322a, accent2 gold #c89b3c, muted #8a6f4d, dark #261a10, light #f3e7ca, line #a88b62, board wood #5e4027 |
| Theme "newsroom" (tech, data) | paper #fbfaf6, paper2 #efede7, ink #141414, accent red #e10f1c, accent2 #1c1c1c, muted #97948e, dark #161616, light #ffffff, line #d6d3cb, board #f5f3ee (white dotted grid) |
| Theme "tabletop" (finance, contrasts) | paper #f2ede1, paper2 #e2d9c6, ink #161616, accent #ffcf24, accent2 #e5322d, muted #6d6a63, dark #1b1b1b, light #ffffff, line #c9d2bf, board felt green #2f6b40 |
| Fonts (SIL OFL, any similar open-licence font) | Playfair Display (headlines), League Gothic and Oswald (numbers, punch words), Archivo Black (sticker words), Space Mono (counters, data), EB Garamond (archival labels), Inter (small print) |
| Camera | perspective, vertical FOV 28 deg (about 48 mm on full frame), top-down; distance D0 = 8 / tan(14 deg) = 32.1 units in 9:16 (4.5 / tan(14 deg) = 18.0 in 16:9); zoom z = D0 / z; optional tilt 0.2 to 0.6 rad to see 3D props from the front |
| Drift | the camera never holds still: +4.5% zoom over every shot by default, optional x/y creep 0.1 units |
| Light rig "desk" (default) | hemisphere sky #fffaf2 / ground #c9bda6 at 1.05; directional key #fff0da at 2.1 from direction (-0.5, 0.62, 1) (upper left) |
| Other rigs | neutral: key #ffffff 1.95, hemi #ffffff/#cfcbc3 1.02, dir (-0.3, 0.55, 1). spot (archive): spotlight #ffd29a, cone 0.3 rad, penumbra 0.9, hemi #ffe4c0/#2e2016 0.38. flat (diagrams): key #ffffff 1.3, hemi 1.6. window: key #eaf2ff 2.05 from the right (0.6, 0.38, 1) |
| Shadows | PCF soft, map 2048, radius 6, 16 blur samples, bias -0.0004; shadow frustum about 1.8 x frame width, re-centred on the camera every frame |
| Object heights | cards 0.05 to 0.3 above the board, stickers and tags 0.3 to 1.0, props on top; one out-of-focus foreground object at z 2.5 to 4 when you want depth |
| Depth of field | 0 to 1 (0.4 to 1.0 when a foreground object is used); circle of confusion = blur + dof x 3 x distance-from-focus / focus |
| Tone | no tone mapping; grade in display space: blacks lifted 0.06 (towards #0f0f0e warm grey, never pure black), whites pulled down 2% |
| Post amounts | grain 0.045, halftone 0.14 (screen cell 5.2 px at 45 deg, applied at 60%), paper texture 0.3, vignette 0.3 (from 35% to 95% of the half-diagonal), chromatic aberration 0, warmth 0 |
| Shot length | 1.5 to 3.5 s in shorts (one shot per sentence or idea); 3 to 6 s in 16:9 |
| Transitions | default 0.42 s (whip 0.30 s): slide left/up/right/down (cut the curve with motion blur), rack-focus blur, push-through, paper wipe, cut. Rotate through them; never the same one three times in a row |

### Cast

No animated characters. People appear as:
- printed photos: a public-domain photo from Wikimedia Commons (credits in `assets/credits.csv`), or a small 3D figure built from primitives, rendered to a canvas and printed as halftone (cell 6 to 7 px) or duotone (dark = ink, light = paper), cut out with a white sticker border 0.09 to 0.1 units;
- an anonymous engraving bust in an oval card (2.6 x 3.2 units: oval keyline, diagonal hatch lines at 28% alpha, head ellipse, shoulders) with a name label in Garamond, for "a person from history" without a usable photo;
- a flat silhouette sticker: head circle 0.2 of the width, rounded torso, two leg bars, width 0.45 x height.
Never an invented photo of a real person, brand or product; if the story needs one, leave a framed space and say so in the storyboard. If the session has an image generator connected, you may use it for generic objects; otherwise draw them in canvas or build them from primitives, which is always enough.

Props (all built from primitives, all cast shadows): pushpin (head sphere r 0.16 squashed to 0.75 z, collar, disc r 0.19, steel needle), masking tape 1.2 x 0.38 at 88% opacity with torn ends, paperclip, red string between pins (#b3261e, 0.15 sag), pencil 3 units (#f2b705), coins and coin stacks, banknotes (invented designs), calendar page, keycaps, a picture frame (gilt or wood), index cards.

### Stages

- Every shot has a textured board, never flat colour: paper, graph grid, dotted grid, wood, felt, cork, plaster, chalkboard, or newsprint tinted into the palette (blacks lifted to dark grey, whites pulled down so it stays quiet).
- Sparse shot: add a second layer on the board, a torn clipping, a document or an index card.
- Composition: frame the hero big, in the middle 60% of a 9:16 frame; text in the upper or lower third, never across the hero; in 9:16 keep everything inside x -4 to +4 (the frame is 9 units wide).
- Density per shot: 1 hero, 1 to 3 supporting pieces, 1 text element, 0 to 3 props (pins, tape, clip).
- Paper material: matte `MeshStandardMaterial`, roughness about 0.9, metalness 0, the paper grain as a bump map so the key light shows the fibres, env intensity 0.05.

### Motion law

- The incoming shot's hero is on the board at the shot's first frame; only secondary pieces land on cue. An empty board during a transition reads as a glitch.
- Entrances (then hold still): drop 0.42 s (falls from 3.2 units above, shadow tightens, small settle rotation), slide 0.5 s (from off-frame, 1.1 frame widths), pop 0.38 s (overshoot, back-ease 1.7), flip 0.45 s, rise 0.5 s (0.5 units up + fade), fade 0.4 s, grow 0.6 s. Exits: lift (towards camera 6 units and up 1.5, 0.4 s), slide, fade, drop.
- Land on the spoken word, 0 to 0.1 s before it.
- Camera: drift every shot; eased moves (0.9 s default) to the next element as it lands; a push lasts at least 2.5 s.
- Slide transition ("cut the curve"): outgoing camera accelerates (ease-in), the cut happens at peak speed with motion blur of about 0.9 of a frame, the incoming camera decelerates in the same direction. Travel 1.15 frame widths (whip 1.7 with extra blur 0.25).
- Rack focus: outgoing blurs to full while zooming +5%, incoming starts blurred at 105% and sharpens. Push: outgoing zooms 1 to 2.6x with blur 0.55, incoming starts at 0.62 and settles to 1. Paper wipe: a sheet crosses the frame, cut at its middle.
- One text animation at a time. Objects never wobble while idle; the camera carries the motion.
- Banned: camera shake, zoom punches, flashes, verdict stamps, any notice that the voice is synthetic.

### Words on screen

- Headlines: Playfair Display 700 to 900, 0.9 to 1.4 units (170 to 270 px in 9:16).
- Numbers and punch words: League Gothic or Oswald, huge in shorts: 2 to 3 units (380 to 570 px).
- Sticker words: Archivo Black on a white sticker. Archive labels: EB Garamond. Counters: Space Mono (no width jitter).
- Text animations: fill (the word sweeps in in the accent colour, then settles to ink, 0.7 s), odometer (letters roll like a slot machine, 0.9 s, staggered over the first half), random order (0.8 s), typewriter with caret (0.045 s per letter, minimum 0.4 s), rise word by word (0.6 s), decode scramble (0.7 s).
- Highlight: a marker swipe in the accent colour behind one key word. Scribbles: circle, underline, arrow, cross, check, box, bracket in marker red, drawn on the spoken word in 0.3 to 0.5 s.
- Tags: torn paper strip, dark plaque with gold keyline, white sticker, masking-tape label, dark chip.
- Accent colour once per shot. Text held at least 1.5 s after it settles.
- Running captions are not part of the source look. For shorts that need them, use K4: Oswald 700 caps 64 px, ink on a paper plate #fbf7ee, centred at 78% of height, 2 to 3 words, the spoken word filled with the accent; keep collage type out of that band (own choice).

### Sound

- Voice: brisk explainer, about 160 to 175 words per minute in shorts (own choice). See K3.
- Every visual event makes a small sound: drop = paper, slide = slide, pop = pop, flip = flip, grow = grow, lift = lift; typewriter text = clacks; odometer and random = ticks; fill = soft pop; highlight, underline and scribbles = marker for their length; slide and push transitions = whoosh, rack focus = film-camera snap, paper wipe = swish; pins = pin, tape = tape, coins = coin.
- With the shipped mixer: built-ins `pop`, `tick`, `whoosh`, `click` (snap, pin), `thud`, `blip`; put CC0 paper, marker, tape and coin recordings in `assets/sfx/` for the rest. SFX peaks about -23 to -31 dBFS; marker the quietest (about -30).
- Music bed by theme: editorial = plucked, light shaker, about 96 bpm; archive = music box in minor plus vinyl crackle about 10 dB under the music; newsroom = brisk pluck pulse; tabletop = warm or tense. Room tone 13 to 17 dB under the music. Voice at least 16 dB above the bed after ducking. See K5.

### Route 0: the shipped engine

This style ships with its own engine: `paper-editorial` (runtime in `engines/paper-editorial/` of the engines folder, its own skill folder in `engine-skills/paper-editorial-video/`). When `node TOOLS/engine.mjs where` finds the engines, use this route for whole videos: the cast, sets, faces, fonts and finishing passes described in this file are already built. Read `guides/engines.md` first, then the engine skill folder's SKILL.md.

```
node TOOLS/engine.mjs new paper-editorial my-video          # project from the engine's sample
node TOOLS/engine.mjs timeline my-video          # after captions.mjs: word cues for the engine
node TOOLS/engine.mjs frame my-video --t 1.5     # one still
node TOOLS/engine.mjs check my-video             # every frame drawn once, errors listed
node TOOLS/engine.mjs render my-video --audio out/mix.m4a
```

**Engine id:** `paper-editorial` (alias `paper`; runs on the host page: `engine.mjs frame / sheet / check / render` all
work). Sample: `samples/paper-editorial` (a cork board, a halftone print of a lighthouse built in code, a pin, tape, an
odometer year, a counter with a marker ring, a slide transition).

**project.json settings that matter**
- `format`: `vertical` (default, 1080 x 1920; the board is 9 x 16 units) or `landscape` (16 x 9 units). Any value other
  than `landscape` is vertical. Keep content inside x -4 .. 4 in 9:16.
- `theme`: `editorial` (cream paper, charcoal ink, yellow + red marker), `archive` (sepia, wood and cork, garamond labels,
  history), `newsroom` (white dotted grid, red keylines, data and tech), `tabletop` (felt, money, condensed yellow type).
- Optional: `palette` (colour overrides `{ accent: '#..' }`), `post` (grain, halftone, paper, vignette, aberration, lift,
  warmth), `camera` (fov, drift), `transitions.duration`, `light` (shadows, softness, mapSize).
- No captions: the type on the boards carries the words.

**Read first (paths in the pack)**
1. `engine-skills/paper-editorial-video/references/engine_api.md` (shots, boards, S.add entrances, card / photo / cutout,
   words and its animations, tag, scribble, the props in models.js)
2. `engine-skills/paper-editorial-video/references/style_guide.md` (layered boards, depth, drift, cut-the-curve, type, checklist)
3. `engine-skills/paper-editorial-video/SKILL.md` (the non-negotiables: the hero is on the board at the shot's first frame)

**Scene shape:** `shot({ t0: cue('word', near) - .1, trans: 'slide-left', build(S) {...; return st} })`. Place an object
first (`obj.position.set(x, y, z)` with z = height above the board), then `S.add(obj, { at, in: 'drop' })`.
`photo({ build(sub) {...}, style: 'halftone' })` prints any three.js subject you build as a halftone sticker.

**App-only steps in the skill docs, and what to use instead**
- `check_preview`, `render_frames`: `engine.mjs frame <dir> --t <s> --scale 0.5` and `sheet`; look just after each key
  word, mid-shot and in the middle of each transition. The engine has no layout check: the stills are the check.
- `audio/clean.wav` and `audio/script_timed.txt` from the app: record or bring the voice, run `captions.mjs`, then
  `engine.mjs timeline <dir>`.
- Sound (`audio/beds.json`, `scripts/sound_design.py`): every drop, pin, marker and counter schedules a sound
  (`window.suite.events()` lists them: paper, pop, tick, marker, whoosh). Map them to `mix.mjs` built-ins (paper to
  thud, marker to tick) in a `cues.json`; music with `--music`.
- Real people or brands: no image generation; build an anonymous subject in `photo()` or use `image(key)` with your own file.

- Sound events: `node TOOLS/engine.mjs events <dir>` writes what the scenes scheduled to `out/events.json` and a draft
  `cues.engine.json` already mapped to the built-in sounds of `mix.mjs`; review it, then use it as `cues.json`.

**Limits hit**
- `card({ curl })` lifts the sheet's corners above things laid on it at z 0.2: the curl hid the text and the tape and
  cropped the print. Without curl (or with items higher than the curl) everything shows.
- A bright colour in a `photo()` subject prints as almost paper under the halftone: give the subject mid to dark tones.
- `--verbose` lists `fonts/orbitron.woff2` and `fonts/share-tech-mono.woff2` as missing: the host only probes them. Harmless.

### Route A: three.js

1. `node TOOLS/new.mjs paper-desk --size 1080x1920 --fps 30 --dur 30`, voice into `audio/voice.wav`, then `node TOOLS/captions.mjs paper-desk --audio audio/voice.wav --script script.txt --max-words 3` for `words.json`.
2. `storyboard.md`: one shot per sentence or idea; per shot the words it covers, the board, the hero, what lands on which word, the transition in.
3. Renderer: `WebGLRenderer({ canvas: film, antialias: true, preserveDrawingBuffer: true })`, `toneMapping = NoToneMapping`, `shadowMap.enabled = true`, `shadowMap.type = VSMShadowMap` (or PCFSoft), `outputColorSpace = SRGBColorSpace`. Render each shot into a `WebGLRenderTarget(1080, 1920, { samples: 4, depthTexture })`; post pass to the canvas.
4. One `THREE.Scene` per shot, built lazily when `t` enters it and disposed after; during a transition render both shots (outgoing and incoming) and combine as described in Motion law.
5. Board: a 60 x 60 plane at z 0, `MeshStandardMaterial` with a tiled canvas texture (paper noise, grid lines #b8c4c8 every 0.5 units at 1.5 px, dots, wood grain) and the grain as `bumpMap` (bumpScale about 0.6), `receiveShadow`.
6. Cards: `PlaneGeometry` with a canvas texture drawn at 190 px per unit (paper base + whatever the card shows), `castShadow`, positioned at z 0.05 to 0.3. Stickers: draw on a transparent canvas, grow the silhouette 0.09 units in white, use `alphaTest 0.5` plus a custom depth material so the shadow has the sticker's shape.
7. Printed photos: render a small 3D subject (built from primitives) into an offscreen target with hemisphere 1.6 + key #fff6ea 2.6 from (-3, 4, 5) + rim #dfe8ff 1.2 from (4, 2, -3), read it into a canvas, then halftone or duotone it (snippet 2). Or use a Commons photo with credits.
8. Lights per shot from the rig table; key light shadow camera re-centred on the camera target each frame.
9. Animations: every object stores its rest pose; `renderAt(t)` recomputes all entrances from `t` (snippet 1).
10. Post: depth-based blur (two downsampled copies, half and quarter, mixed by circle of confusion), directional motion blur from the transition speed, lift 0.06, paper overlay 0.3, halftone 0.14 x 0.6, grain 0.045 seeded by frame, vignette 0.3.
11. Check with `node TOOLS/preview.mjs paper-desk --t 2.0` and `--sheet 12`, write `cues.json` from every entrance, `node TOOLS/mix.mjs ...`, `node TOOLS/render.mjs paper-desk --audio out/mix.m4a`.

Snippet 1, word-timed entrances as a pure function of `t`:
```js
const easeOut = x => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const backOut = (x, s = 1.7) => { x = Math.min(1, Math.max(0, x)); const c = s + 1; return 1 + c * (x - 1) ** 3 + s * (x - 1) ** 2; };
const DUR = { drop: 0.42, slide: 0.5, pop: 0.38, rise: 0.5, none: 0 };
function pose(o, t) {                 // o.rest = { x, y, z, rz }, o.at from words.json, o.seed in 0..1
  const k = o.in === 'none' ? 1 : (t - o.at) / DUR[o.in];
  o.mesh.visible = k > 0;
  const { x, y, z, rz } = o.rest, m = o.mesh, f = 1 - easeOut(k), r = o.seed - 0.5;
  m.position.set(x, y, z); m.rotation.z = rz; m.scale.setScalar(1);
  if (o.in === 'drop') { m.position.z += f * 3.2; m.position.x += f * r * 0.6; m.rotation.z += f * r * 0.5; }
  if (o.in === 'slide') { m.position.x += (o.from === 'left' ? -1 : 1) * f * 9 * 1.1; m.position.z += f * 0.6; }
  if (o.in === 'pop') m.scale.setScalar(Math.max(0.001, backOut(k)));
  if (o.in === 'rise') { m.position.y -= f * 0.5; m.material.opacity = Math.min(1, Math.max(0, k)); }
}
```

Snippet 2, halftone print of a canvas (45 deg screen, dot size from darkness):
```js
function halftone(src, cell = 7, ink = '#1f1d1a') {
  const w = src.width, h = src.height, out = Object.assign(document.createElement('canvas'), { width: w, height: h });
  const d = src.getContext('2d').getImageData(0, 0, w, h).data, x = out.getContext('2d');
  x.fillStyle = ink; const ca = Math.cos(0.785), sa = Math.sin(0.785), R = Math.hypot(w, h);
  for (let v = -R; v < R; v += cell) for (let u = -R; u < R; u += cell) {
    const px = u * ca - v * sa + w / 2, py = u * sa + v * ca + h / 2;
    if (px < 0 || py < 0 || px >= w || py >= h) continue;
    const i = ((py | 0) * w + (px | 0)) * 4; if (d[i + 3] < 128) continue;
    const lum = (0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]) / 255;
    const r = cell * 0.72 * Math.sqrt(1 - lum); if (r < 0.35) continue;
    x.beginPath(); x.arc(px, py, r, 0, Math.PI * 2); x.fill();
  }
  return out;          // put a paper-coloured silhouette under it, then the 0.09-unit white sticker border
}
```

Snippet 3, the cut-the-curve slide (offset and blur for the outgoing and incoming shot, p = 0..1 within each half):
```js
function slideFx(side, p, D, zoom, dir = [1, 0]) {           // D = 0.42 s total, half on each side of the cut
  const L = 1.15 * 9 / zoom, half = D / 2;                  // 9 = frame width in units (9:16)
  const off = side === 'out' ? L * p ** 3 : -L * (1 - easeOut(p));
  const speed = side === 'out' ? 3 * L * p * p / half : 3 * L * (1 - p) ** 2 / half;   // equal at the cut
  const blurUv = speed / 30 * 0.9 * zoom / 9;               // shutter about 0.9 of a frame
  return { dx: dir[0] * off, dy: dir[1] * off, vel: [-dir[0] * blurUv, -dir[1] * blurUv] };
}
```

### Route B: Blender MCP

Blender suits this style better than most print styles: real paper on a real desk under a lamp, true depth of field and contact shadows. The cost is the type: every animated word has to be a text object or a pre-rendered PNG.
1. Scene: EEVEE (fast soft shadows; switch to Cycles 64 to 128 samples with denoise for a hero still), 1080x1920, 30 fps. Colour management Standard (paper hexes stay true; AgX lowers contrast of the ink), exposure 0.
2. Camera: 48 mm lens, sensor fit Vertical, sensor height 24 mm (vertical FOV 28.1 deg, same as Route A), 32.1 m above the board looking straight down; depth of field on, f-stop 2.8 to 4 for a foreground rack, focus object = the hero card.
3. Board: plane 60 x 60 m, Principled BSDF roughness 0.9, base colour from a tiled paper or grid image, Bump node strength 0.15 from a noise texture (scale 400). World colour #e6dcc6 at strength 0.3.
4. Lights: Sun for the key, strength 3 to 4, colour #fff0da, rotated so it comes from upper left (about 50 deg elevation), angle 3 to 5 deg for soft shadow edges; fill = world. Archive look: Spot 600 to 1000 W, #ffd29a, spot size 35 deg, blend 0.9.
5. Cards: planes 0.002 m thick (Solidify) at z 0.05 to 0.3, image textures from canvas-like PNGs you generate in Python with PIL; stickers with alpha (material render method dithered; check the property name in your version).
6. Props: pushpin from UV sphere + cylinders, glossy red roughness 0.35; tape = plane with 0.88 alpha.
7. Text: Text objects (Playfair, League Gothic), extrude 0, a material in ink; "fill" = animate a Mix shader factor; "type" = keyframe the body text per frame with a frame-change handler or pre-render.
8. Camera: keyframe per shot; drift = a 4.5% move of the camera z over the shot; transitions = a fast camera move with motion blur (shutter 0.9) cut on the peak frame.
9. Compositor: Glare off; Mix Overlay 0.06 with a paper image; Mix Multiply 0.08 with a 45 deg dot pattern; Ellipse Mask + Blur for vignette 0.3; noise image with per-frame offset for grain 0.045.
10. Render PNGs or mp4, then the shipped mix tool with `--mux`.

```python
import bpy, math
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.render.fps = 1080, 1920, 30
s.view_settings.view_transform = 'Standard'
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); bpy.context.object.name = 'BOARD'
sun = bpy.data.objects.new('KEY_sun', bpy.data.lights.new('KEY_sun', 'SUN'))
sun.data.energy, sun.data.color, sun.data.angle = 3.5, (1.0, 0.94, 0.85), math.radians(4)
sun.rotation_euler = (math.radians(40), math.radians(-25), math.radians(-30)); s.collection.objects.link(sun)
cam = bpy.data.objects.new('CAM_desk', bpy.data.cameras.new('CAM_desk'))
cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 48, 'VERTICAL', 24
cam.data.dof.use_dof, cam.data.dof.aperture_fstop = True, 3.2
cam.location = (0, 0, 32.1); s.collection.objects.link(cam); s.camera = cam
```

### Which route when

three.js wins for shorts with 10 to 20 word-timed shots: scenes rebuild per shot in code, text animations are canvas redraws, and a test frame takes seconds. Blender wins for a slow 16:9 piece with few shots where real lamp light, paper relief and true depth of field are the point; plan the typography as pre-rendered PNGs.

### Shot cards

#### P41 Whole desk-collage short
- Makes: a complete 30 s vertical editorial collage explainer
- Route: three.js
- Settings: 1080x1920, 30 fps, 30 s, theme editorial, FOV 28 deg, drift 4.5%, halftone 0.14, grain 0.045

~~~text
Make a 30 second vertical editorial paper-collage explainer about [TOPIC: why most supermarket bananas are one single variety], 1080x1920, 30 fps.
Look: a magazine page being assembled on a desk, filmed from above with a 28 degree lens. Theme editorial: paper #efe8d8 and #e3d8c1, ink #1f1d1a, accent yellow #f5c518, marker red #e2462c, sticker white #fbf7ee, grid lines #b8c4c8. Warm desk light from the upper left (key #fff0da), soft shadows under every card. Post: halftone screen 0.14 at 45 degrees, paper texture 0.3, grain 0.045, vignette 0.3, blacks lifted to warm dark grey.
Scene / Shots: one shot per sentence, 1.5 to 3.5 s each, about 12 shots. Boards rotate between graph grid, plain paper, cork and tinted newsprint, never flat colour. Each shot: one hero (a halftone printed photo from Wikimedia Commons with credits, or a cut-out drawn in code) in the middle 60% of the frame, 1 to 3 supporting pieces, pins, tape or a paperclip. Stay inside x -4 to +4.
Motion: the hero is on the board at each shot's first frame; secondary pieces drop (0.42 s) or pop (0.38 s) on their spoken words. The camera always creeps in 4.5% and eases to new elements. Transitions rotate: slide-left, slide-up, rack focus, slide-right, push-through, paper wipe; slides cut at peak speed with motion blur.
Words on screen: one text animation at a time: numbers in League Gothic rolling like an odometer, headlines in Playfair that fill yellow then settle to ink, a marker circle in red on the key number. Text in the upper or lower third, held 1.5 s after it settles. No verdict stamps.
Sound: paper drops, pops, marker squeaks, whooshes on slides, a snap on rack focus, a plucked bed 16 dB under the voice.
Checks: show me frames at 2.0 s and a 12-frame sheet before rendering; no empty board during a transition.
~~~

#### P42 Odometer stat on grid
- Makes: a 3.5 s stat shot, a huge number rolling in on an index card on graph paper
- Route: three.js
- Settings: 1080x1920, 30 fps, 3.5 s, board grid, odometer 0.9 s, zoom 1.1, drift 5%

~~~text
Make a 3.5 second vertical editorial collage shot, 1080x1920, 30 fps, showing the number [STAT: 47%] for the line [LINE: nearly half of all bananas sold are one variety].
Look: graph-grid board (paper #efe8d8, grid lines #b8c4c8 every 0.5 units), warm key light from the upper left, soft shadows. A cream index card 7.4 x 5.2 units at height 0.18 with a faint torn top edge, held by a red pushpin (#e2462c) at its top centre and a strip of masking tape at 88% opacity on one corner. Post: halftone 0.14, grain 0.045, vignette 0.3, lifted blacks.
Scene / Shots: the card and pin are present at frame 0. On the card, the number in League Gothic 2.4 units tall, ink #1f1d1a, left of centre; to its right a small Playfair italic caption [CAPTION: of all bananas sold], 0.45 units. Frame at zoom 1.1, camera centred 0.5 units above the card centre.
Motion: on the spoken number the digits roll in like a slot machine (0.9 s, digits staggered over the first half), with a tick sound. On the word [WORD: one] a red marker underline draws under the caption in 0.35 s. The camera drifts +5% zoom and 0.1 units right over the shot. Nothing else moves.
Words on screen: only this one text animation at a time; the underline starts after the roll has settled.
Sound: odometer ticks, a marker squeak, soft room tone.
Checks: show me the frame at 0.3 s (card visible, digits not yet rolled) and at 3.0 s (number readable, underline complete) before rendering.
~~~

#### P43 Rack focus to cork board
- Makes: a 6 s sequence, a rack-focus change of topic into a cork board with pins and red string
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 6 s, rack focus 0.42 s, DOF 0.7, board cork, light desk

~~~text
Make a 6 second vertical editorial collage sequence, 1080x1920, 30 fps, about [TOPIC: three countries that grow most of the world's cocoa], with invented place cards only (no real logos).
Look: theme editorial, paper #efe8d8, ink #1f1d1a, yellow #f5c518, red #e2462c. Warm desk key from the upper left, soft shadows, depth of field. Post: halftone 0.14, grain 0.045, vignette 0.3.
Scene / Shots: shot A (0 to 2.2 s): a torn newspaper clipping on plain paper with a Playfair headline [HEADLINE: Where cocoa grows]; a pencil lies diagonally in the foreground at height 3, out of focus (DOF 0.7). Rack-focus transition at 2.2 s, 0.42 s: A blurs out while zooming 5%, B starts blurred at 105% and sharpens. Shot B (2.2 to 6 s): a cork board with a hand-drawn outline map card (no names inside), three index cards with country names in EB Garamond, each held by a red pushpin; red string (#b3261e, slight sag) runs from each card to a pin on the map.
Motion: B's map card is present at its first frame. The three name cards drop in on their spoken names (0.42 s each, shadow tightens), each pin pops 0.1 s after its card, then its string draws from card to map in 0.4 s. Camera drifts 4.5% and eases 0.6 units towards the last card as it lands.
Words on screen: one text animation at a time; country names readable on a phone (at least 0.45 units tall).
Sound: film-camera snap on the rack focus, paper drops, a pin click for each pin.
Checks: show me the middle of the rack focus and the last frame before rendering; nothing cut by the edge, strings never cross a card.
~~~

#### P44 Archive spotlight document
- Makes: a 5 s history shot, an old document under a spotlight on a wood desk with a wax-red highlight
- Route: either (better: Blender MCP for the lamp light, three.js for speed)
- Settings: 1080x1920, 30 fps, 5 s, theme archive, spot light, duotone photo, push-in 2.5 s

~~~text
Make a 5 second vertical editorial collage shot in the archive look, 1080x1920, 30 fps, for the line [LINE: in 1854 the first ledger recorded every shipment].
Look: theme archive: dark wood board #5e4027 with visible grain, paper #e9d7b1 and #d7bd8c, ink #2a1c10, wax red #b3322a, gold #c89b3c. A warm spotlight (#ffd29a, narrow cone, very soft edge) makes a pool of light in the middle; the frame edges fall to dark. Post: halftone 0.14, grain 0.045, vignette 0.3, blacks lifted to warm dark brown, never pure black.
Scene / Shots: in the pool, an aged ledger page card 6 x 7.5 units at height 0.1 with ruled lines and invented handwritten entries; above it, a duotone printed photo (dark #2a1c10, light #e9d7b1) of [PHOTO: a 19th century harbour warehouse], a public-domain Wikimedia Commons image with credits in assets/credits.csv, with a white sticker border, held by a gold paperclip. A dark plaque tag with a gold keyline reads the year in EB Garamond.
Motion: all present at frame 0 except the plaque and highlight. The camera pushes in slowly from zoom 1.0 to 1.12 over 2.5 s with strong ease in and out, tilted 0.25 rad to show the paperclip's depth. On the spoken year the plaque pops in (0.38 s); on [WORD: every] a wax-red marker swipe highlights one ledger line from left to right in 0.4 s.
Words on screen: one animation at a time; the year at least 0.6 units tall.
Sound: a soft pop, a marker swipe, vinyl crackle under a music-box bed.
Checks: show me the first and last frame before rendering; the photo and ledger stay lit and readable.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| Flat solid backgrounds lost the editorial identity | Always a textured board; add a clipping or card when a shot is sparse |
| The board was empty during a transition and read as a glitch | Put the incoming hero on the board at its first frame (`in: none`); only details land on cue |
| Two text animations at once, the viewer did not know what to read | One text animation at a time; next one starts after the last settles |
| Type too small on a phone in 9:16 | The frame is only 9 units wide: numbers 2 to 3 units, headlines 0.9 units or more, stay inside x -4 to +4 |
| Text ran across the hero | Text in the upper or lower third; hero in the middle 60% |
| Camera held still and the shot felt dead | Drift every shot (+4.5% zoom default); eased moves to each new element |
| Zoom punches, shake and flashes looked cheap | Only the transitions in the table: slide, whip, rack focus, push, paper, cut |
| The same transition three times in a row felt mechanical | Rotate slide-left, slide-up, blur, slide-right, push, slide-down |
| Counting numbers jittered sideways | Use a monospace font (Space Mono) for counters |
| Invented photos of real people or products | Public-domain photo with credits, an anonymous engraving bust with a name label, or a framed empty space |
| Accent colour used everywhere lost its punch | Accent once per shot; the rest is ink and paper |
| Pure black shadows looked digital | Lift blacks 0.06 and pull whites down 2% in the grade |
| Paper colours shifted under tone mapping | No tone mapping; Standard view in Blender |
| Text vanished before it could be read | Hold every settled text at least 1.5 s; never cut faster than a shot can be read |
| Red verdict stamps and slammed plaques looked like slop | Show the fact with a highlight or the action itself |
| On-screen facts drifted from the narration | Copy numbers, dates and names from the script, then compare word for word |

### Ship check

- [ ] `out/preview_2.00.png`: textured board, hero lit and large, one text element readable at phone size.
- [ ] `--sheet 12`: no frame with an empty board, no element cut by the frame edge, everything inside x -4 to +4 in 9:16.
- [ ] Every shot has a visible shadow under its cards (contact shadows, not floating).
- [ ] Hero present at the first frame of every shot; secondary pieces land 0 to 0.1 s before their words (spot-check 5).
- [ ] One text animation at a time, each held 1.5 s after settling.
- [ ] Accent colour appears once per shot.
- [ ] No two consecutive transitions of the same kind three times in a row; rack focus only on topic changes.
- [ ] Post: halftone 0.14, grain 0.045, vignette 0.3, lift 0.06, identical across shots.
- [ ] Shot lengths 1.5 to 3.5 s in shorts (none under 1.5 s).
- [ ] Every Commons picture listed in `assets/credits.csv`; no real people invented, no real logos.
- [ ] Facts on screen match the narration exactly.
- [ ] No shake, no flashes, no verdict stamps, no synthetic-voice notice.
- [ ] Voice at least 16 dB above the bed; mix about -14 LUFS; SFX not louder than the voice.
- [ ] `out/final.mp4` 1080x1920 (or 1920x1080), 30 fps, duration equals the voice plus at most 0.5 s.
