# S02. Newspaper collage

One broadsheet front page built from paper panels, one panel per chapter of the story. Each panel holds cut-out engraving pictures with real transparency, torn paper, ransom-note letters, handwriting that writes itself, typed labels, inked dates and marker circles. The camera whip-pans across the page between chapters with motion blur, and at the end it pulls back to the whole front page and pushes back into panel 1 so the video loops. Good for history, origin stories and "how X spread" explainers. Typical length 45 to 90 s, 16:9 (vertical 9:16 works with 9 x 16 panels).
**Best route:** three.js (everything is flat paper on a plane; a 2D-in-3D page with one post shader is faster to build, check and fix than a Blender scene).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 16:9 master 1920x1080 (vertical 1080x1920 allowed) |
| Frame rate | 30 fps, full motion (no animating on twos) |
| World units | one panel = 16 x 9 units (vertical 9 x 16), origin at its centre, y up. Text/texture density 150 px per unit (crisp at 1.3x zoom) |
| Front page layout | 4 panels per row, 1.1 units gap; slot 0 top-left, left to right; second row may run right to left so neighbours stay neighbours |
| Theme "press" | paper #ede5d2, paper2 #e3d6bb, kraft #c49a68, parchment #e3cfa3, page sheet #e7e2d6, ink #1b1815, red (the one loud colour) #ad2118, blue (rare) #1f55a3, muted captions #6c6456, sticker white #fbf9f2, tape #e8dcbc, outside the page #d9d3c5 |
| Theme "sepia" | paper #e0cca2, paper2 #d3bb8a, kraft #b08350, parchment #d6b983, sheet #d9c69f, ink #3b2614, red #8c2815, blue #2d4f7a, muted #7d6a4f, light #f1e4c4, tape #dcc89a, bg #c2ae88 |
| Theme "broadsheet" | paper #fbfaf7, paper2 #f3f2ee, kraft #cfae82, parchment #efe3c6, sheet #f5f4f0, ink #0d0d0d, red #d11f17, blue #1b4fb0, muted #77736b, light #ffffff, tape #efe8d2, bg #e6e4de |
| Fonts (all SIL OFL, any similar open-licence font) | UnifrakturMaguntia (masthead, place-and-date headlines), Special Elite (typed labels), Pinyon Script (handwriting), Courier Prime 700 (bold typewriter), Anton (big numbers, dates), Abril Fatface (fat display), Playfair Display 900 (headlines), Oswald 700, Archivo Black (poster word), League Gothic, Space Mono, Inter 600 (small print) |
| Camera | perspective, vertical FOV 16 deg (about 85 mm on full frame), looking straight down -Z at the page. Base distance D0 = 4.5 / tan(8 deg) = 32.0 units; zoom z means distance D0 / z. Close framings zoom 1.1 to 1.45 |
| Drift | every shot creeps in 3.5% zoom over its length (finale 2%) |
| Light | none needed: unlit textures; depth comes from drop shadows |
| Shadows | baked soft shadow per piece: black silhouette blurred 10 to 14 px (at 150 px/unit), opacity 0.32, offset (+0.07, -0.10) units; while lifted the offset grows by (1 + 2.2 x lift) and opacity drops 45% |
| Sticker border | 10 px white (#fbf9f2) hand-cut border around every cut-out, grown unevenly (80 to 125% of 10 px around the silhouette) |
| Torn edges | panels and paper pieces 9 px ragged amount, letters 4 px, newspaper pages 6 px |
| Post, in order | motion blur along camera travel (24 samples) > warmth 0.15 (R x1.0075, B x0.9895) > optional sepia tone 0 to 1 > paper texture overlay 0.4 (luminance-adjusted) > halftone screen 0.07 (dot cell 4.6 px, 45 deg) > grain 0.035 (new each frame) > vignette 0.16 (from 40% to 100% of the half-diagonal) |
| Shot length | chapter 5 to 9 s at 1 min; 1 to 3 framings per chapter |
| Transitions | between panels: whip 0.85 s (erf ramp, motion blur, slight pull-out on long pans up to 16%); inside a panel: move 1.6 s; slide 1.3 s; finale pull-back 2.6 s; loop push 1.6 s, landing 0.12 s before the end |
| Pace of pictures | about 12 cut-outs per minute (a new picture every 5 s) |

### Cast

No animated characters. People are cut-out engravings: a monk at a desk, a printer at a press, a newsboy, a sailor, each one isolated figure.
- Hero cut-out per panel: height 5 to 6 units (of 9), on the left or right third, already on the paper when the camera arrives.
- Supporting cut-outs: height 2 to 4 units, in a row or as an "equation" (object + object + object with drawn red plus signs).
- Everything is engraving / etching style, black ink cross-hatching, one subject per image, no text inside the image, no frame. A few coloured subjects are fine when the subject is coloured (an illuminated page).
- Never stand in a drawn shape, emoji, coloured box or big word for a missing picture. No picture, no panel.
- Real named historic people: use a public-domain portrait of that person from Wikimedia Commons, or an anonymous engraving with a typed name label. Never an invented likeness of a real person.

Free picture path (complete, no paid service):
1. Search Wikimedia Commons for public-domain engravings, woodcuts and old photos (search words like "engraving", "woodcut", "lithograph", "19th century illustration" plus the subject). Keep only files whose licence field reads Public domain or CC0. Download the original file into `assets/raw/`.
2. Write one row per file into `assets/credits.csv`: file name, Commons title, author, licence, source URL. Show the credits in the video description.
3. Cut out: for engravings on white or cream paper use a luminance key (pixels lighter than 0.88 luminance become transparent, then grow alpha 1 px and feather 1 px); flood-fill from the image edges so white inside the subject (a gear hole, a shirt) stays when you want it to. For photos or busy backgrounds use a local background-removal tool (for example the open-source `rembg`) on your own machine.
4. Treat in code so every picture shares one look: desaturate, levels (black point 0.12, white point 0.90), then either a hard threshold at 0.55 for line engravings or a 45 deg halftone (cell 6 px) for photos, then ink the darks with the theme ink and leave lights transparent or paper-coloured.
5. If the session has an image generator connected, you may use it for missing subjects (prompt: one isolated subject, vintage engraving, black ink cross-hatching, on pure white, no text, no frame); otherwise stay with step 1, which is always enough.

### Stages

- The front page: all panels sit on one sheet (#e7e2d6 in press), each panel tilted by a random 0 to 0.34 deg, with a sheet shadow.
- Panel papers vary inside one family: paper, paper2, kraft, parchment, newsprint (light grey-cream with faint 5-column text bars), white, or a full-panel public-domain map (kind "background": no labels, no names).
- Layers, bottom to top: panel paper and newspaper pages < cut-outs (0) < type (1) < labels and counters (2) < dates and marker marks (3) < tape (4) < the pen (6, only while it writes).
- Composition per panel: hero on one third, headline or hook on the opposite top, supporting cut-outs smaller, dates next to (never on) what they date, labels directly under what they name, 0.4 units of air at every panel edge and between elements.
- Density: 1 hero + 2 to 4 supporting pieces + 1 to 3 type elements per panel. Nothing half in a framing: each element is fully inside with 0.3 air or fully outside.
- Finale: blackletter masthead across the top of the whole page, two thin rules (thick 18% and thin 8% of a 0.25-unit band), a small-caps kicker, every panel in its finished state. No "THE END".

### Motion law

- Cut-outs are "placed": a short lift with a bigger shadow that settles onto the paper in about 0.4 s, or slide in from outside the panel.
- Every element lands on its spoken word, 0 to 0.15 s before the word starts. One new thing at a time.
- Ransom letters drop one by one, 0.07 s apart, 0.28 s each. Headlines print in left to right with a slight rise or type in. Tape labels are laid down left to right. Dates ink in: they soak into the paper level (rotation within +-2 deg).
- Handwriting writes left to right with a quill cut-out whose nib rides the ink; the quill lifts away 0.08 s after the last letter. A marker circle may start only 0.5 s after the quill has left.
- Exit (rare): lift = rises 1.2 units, scales up 15%, fades, over 0.4 to 0.5 s.
- Camera inside a chapter: open close on the hero (zoom 1.1 to 1.45, still inside the panel), open up to zoom 1 as the supporting pieces land. Moves 1.6 s minimum; whips 0.85 s; never below 0.7 s for a whip or 1.2 s for a move.
- A zoomed shot must stay inside its panel: x within +-(8 - 8/zoom), y within +-(4.5 - 4.5/zoom), and drift makes the frame 3.5% tighter by the end of the shot.
- Banned: shake, snap zooms, anything that "slams", tilted red stamps popping in big, chapter title cards on panels, idle wobble (a gear may spin slowly), a hard cut at the end.

### Words on screen

All type is drawn in code, never inside a picture.
- Opening hook: ransom letters, size 1.1 units (about 165 px at zoom 1 on 1080p), each letter 82 to 118% of that size, cut from 10 chip styles (Abril ink on white, Anton white on ink, Playfair on paper2, blackletter on white, Archivo red on white, Courier on tape, Anton on kraft, Abril white on red, and so on), each rotated up to +-6 deg.
- Place-and-date headline: blackletter or Playfair 900, 1.0 unit (150 px).
- Labels: 0.30 to 0.32 units (45 to 48 px): typed strip (Special Elite on #fbf9f2), black tape (white Oswald caps on ink) or plain muted text. Minimum readable size 18 px on screen at the framing where it is seen.
- Dates and numbers: Anton in the theme red, unboxed and level; on a map or kraft give them a paper chip behind.
- Counters: big condensed numbers on a white torn card counting up over 1.6 s.
- One poster word per chapter at most (Archivo Black, with a red misregistered copy 0.05 units behind).
- Marker: red circle, underline or arrow drawn on over 0.4 to 0.6 s, exactly around its word, crossing nothing else.
- Running captions are not part of this look (the paper type carries the words). If the platform needs captions, use K4 with typed strips: Special Elite 44 px ink on #fbf9f2, bottom at 8% of height, 3 words, and keep panel content above 20% of height (own choice, not from the source).
- Every fact, date and name on screen matches the narration exactly.

### Sound

- Voice: calm documentary narrator, about 150 to 165 words per minute (own choice). See K3.
- Every paper event makes a small physical sound: placed cut-out = paper rustle, slide = paper slide, ransom letter = paper on every other letter, typed label = typewriter clacks, counter = odometer ticks, handwriting and marker = marker scratch for its duration, tape = tape pull, whip = whoosh, finale pull and loop push = soft swish.
- With the shipped mixer use built-ins where they fit (`whoosh` for whips, `tick` for counters and typing, `thud` for a heavy cut-out, `click` for pins, `pop` for letter chips) and put CC0 paper, tape and marker recordings into `assets/sfx/` for the rest.
- Music: for history use a music-box-like minor bed around 92 bpm in D, plus vinyl crackle about 11 dB under the music and room tone about 16 dB under it. Keep the voice at least 16 dB above the bed after ducking. See K5.

### Route 0: the shipped engine

This style ships with its own engine: `newspaper-collage` (runtime in `engines/newspaper-collage/` of the engines folder, its own skill folder in `engine-skills/newspaper-collage-video/`). When `node TOOLS/engine.mjs where` finds the engines, use this route for whole videos: the cast, sets, faces, fonts and finishing passes described in this file are already built. Read `guides/engines.md` first, then the engine skill folder's SKILL.md.

```
node TOOLS/engine.mjs new newspaper-collage my-video          # project from the engine's sample
node TOOLS/engine.mjs timeline my-video          # after captions.mjs: word cues for the engine
node TOOLS/engine.mjs frame my-video --t 1.5     # one still
node TOOLS/engine.mjs check my-video             # every frame drawn once, errors listed
node TOOLS/engine.mjs render my-video --audio out/mix.m4a
```

**Engine id:** `newspaper-collage` (cut-out paper collage on one broadsheet front page: one torn paper panel per
chapter, whip-pans between panels, a front-page finale). Sample: `samples/newspaper-collage`. Runs on the host page:
`engine.mjs frame / sheet / check / render`.

**project.json settings that matter**
- `format`: `landscape` (1920 x 1080, panel 16 x 9 units) or `vertical` (1080 x 1920, panel 9 x 16).
- `theme`: `press` (default, warm newsprint) | `sepia` | `broadsheet` (clean white). `brand.color` replaces the red.
- `post` (grain, paper, halftone, vignette, warmth, tone), `look` (`torn`, `texture`, `masthead`, `titleFont`),
  `sheet` (`cols`, panels per row), `border` (0 = cut-outs without the white sticker edge), `mode` (`front-page`).
- `images`: `{ key: "img/file.png" }`, files under `assets/` (the `assets/` prefix is added). Every cut-out and photo
  is an IMG key; ransom letters, headlines, handwriting, labels, stamps, counters, marks and newspapers are drawn by
  the engine and need no picture.

**Read first (paths in the pack)**
1. `engine-skills/newspaper-collage-video/references/engine_api.md` (panel, shot, finale, every element and its options)
2. `engine-skills/newspaper-collage-video/references/pitfalls.md` and `style_guide.md` (the look and what is banned)
3. Worked projects: `engines/newspaper-collage/scenes-lab` (5 panels, small PNGs) and `engines/newspaper-collage/lab`

**Scene shape:** `const P = panel(slot, { bg })`, then `shot({ at, panel: P, x, y, zoom })` per framing and
`P.cutout('key', { x, y, h, at: cue('word', near) })`, `P.ransom()`, `P.script()`, `P.label()`, `P.mark()`. The last
file calls `finale({ at, title })`. Plan each framing: a shot shows x within `x +- 8/zoom`, y within `y +- 4.5/zoom`.

**App-only steps in the skill docs, and what to use instead**
- `make_image` (engraving cut-outs from an image service, `imageStyle`): not available. Use transparent PNGs you
  have the rights to: public-domain engravings (old book scans, museum open-access collections) with the background
  removed, credited in the description; or pictures drawn in code (the sample's pocket watch is a 30-line Python
  drawing). Any PNG with transparency becomes a sticker with a hand-cut border and a shadow.
- `check_layout`: `node TOOLS/engine.mjs check <dir> --layout` runs the engine's own layout pass and prints its findings
  (cut-off text, overlaps, hidden faces and so on). Still look at a still of every shot.
- Sound events: `node TOOLS/engine.mjs events <dir>` writes what the scenes scheduled to `out/events.json` and a draft
  `cues.engine.json` already mapped to the built-in sounds of `mix.mjs`; review it, then use it as `cues.json`.
- `check_preview` / `render_frames`: `engine.mjs check`, `engine.mjs frame --times a,b,c --scale 0.5`, `sheet`.
- Sound (`beds.json`, `scripts/sound_design.py`): the script needs the app's event pass (`audio/events.json`) and
  `sfxlib.py`, which this skill folder does not ship. Instead write `cues.json` by hand (paper or pop at cut-out
  times, tick at counters, whoosh at whip-pans) and run `mix.mjs` with a music bed you own.

**What a user without any image service can and cannot do**
- Can: everything the engine draws (type, letters, tape, stamps for numbers, counters, marker circles, newspapers,
  paper pieces, the finale), with their own or public-domain cut-outs, or code-drawn ones.
- Cannot: generate the matching engraving cut-outs on demand; without pictures a panel is type only.

**Limits hit**
- Ransom letters mix fonts per letter: a blackletter V read as B in "ELEVEN". Check short ransom words in a still.
- A first framing wider than the panel shows the sheet edge (keep `|x| + 8/zoom <= 8`).

### Route A: three.js

1. Make the project: `node TOOLS/new.mjs press-page --size 1920x1080 --fps 30 --dur 62`. Voice in `audio/voice.wav`, script in `script.txt`, then `node TOOLS/captions.mjs press-page --audio audio/voice.wav --script script.txt --max-words 3` to get `words.json` (you need it for cues even without captions).
2. Write `storyboard.md`: chapters (one idea or era each, 5 to 9 for a minute), per chapter the panel slot and paper, 1 to 3 framings with a frame comment (`// frame: x -0.9 +- 7.1, y 0.1 +- 4.0`), and which element lands on which word. Then the picture list (`name | what it shows | Commons file`), about 12 per minute, reuse pictures across panels.
3. Fetch and cut the pictures (free path in Cast), save PNGs with alpha into `assets/cut/`, fill `assets/credits.csv`.
4. `shots.js`: `WebGLRenderer({ canvas: film, antialias: false, preserveDrawingBuffer: true })`, `outputColorSpace = SRGBColorSpace`, no tone mapping. Render the scene into a `WebGLRenderTarget(1920, 1080, { samples: 4, type: HalfFloatType })`, then one full-screen post pass into the canvas.
5. Every piece is a `PlaneGeometry` with `MeshBasicMaterial({ map: CanvasTexture, transparent: true, depthWrite: false })`, sorted by `renderOrder` per layer (0 cut-outs, 1 type, 2 labels, 3 marks, 4 tape, 6 pen). Its shadow is a second plane behind it (blurred silhouette canvas, opacity 0.32). Panels are groups placed by slot: `x = (col - 1.5) * 17.1`, `y = -row * 10.1`.
6. Paper canvases: base colour + seeded value noise (fine grain +-8, blotches +-11 in 0 to 255) + 260 dark specks; torn outline by a jittered path along each edge, clipped.
7. Text canvases at 150 px per unit with `document.fonts.load()` awaited in `FILM.ready`. Reveal effects (print, type, handwriting) are a uniform `reveal` 0..1 that clips the texture left to right; the quill position is read from the reveal x and the measured ink centre of that column.
8. Each element: `at`, `in`, `dur`; `renderAt(t)` computes its pose from `t` alone (placed: z lift and shadow offset easing out over 0.42 s).
9. Camera: list of shots `{ at, panel, x, y, zoom }`; blend them with erf ramps (snippet 1), then pass the camera velocity in uv per frame to the post shader for motion blur.
10. Post (snippet 3): motion blur, warmth, optional sepia, paper overlay, halftone, grain seeded by frame number, vignette.
11. Finale: the camera pose is the whole-page fit; masthead and rules print in; in the last 1.6 s blend back to the first shot with a smootherstep, landing 0.12 s early; panel 1 elements that arrived after frame 0 lift off during the push so the last frame equals the first.
12. Check: `node TOOLS/preview.mjs press-page --t 2.0`, then `--sheet 12`, fix, then the mix (`cues.json` from your element list) and `node TOOLS/render.mjs press-page --audio out/mix.m4a`.

Snippet 1, the whip camera (erf ramp, each transition centred on the shot's `at`):
```js
const erf = x => { const s = Math.sign(x); x = Math.abs(x); const q = 1 / (1 + 0.3275911 * x);
  return s * (1 - ((((1.061405429 * q - 1.453152027) * q + 1.421413741) * q - 0.284496736) * q + 0.254829592) * q * Math.exp(-x * x)); };
const Phi = z => 0.5 * (1 + erf(z / Math.SQRT2));
const DUR = { whip: 0.85, move: 1.6, slide: 1.3, cut: 0 };
function camAt(t, shots) {   // shots sorted by at; px/py = panel centre + shot x/y; drift ~3.5% over a 6 s shot
  let x = 0, y = 0, lz = 0;
  const w = shots.map((s, i) => {
    const on = i === 0 ? 1 : (DUR[s.trans] ? Phi((t - s.at) / (DUR[s.trans] / 5)) : +(t >= s.at));
    const nx = shots[i + 1], off = !nx ? 0 : (DUR[nx.trans] ? Phi((t - nx.at) / (DUR[nx.trans] / 5)) : +(t >= nx.at));
    return Math.max(0, on - off); });
  const sum = w.reduce((a, b) => a + b, 0) || 1;
  shots.forEach((s, i) => { const k = w[i] / sum, d = 1 + 0.035 * Math.min(1.4, Math.max(-0.4, (t - s.at) / 6));
    x += s.px * k; y += s.py * k; lz += Math.log(s.zoom * d) * k; });
  return { x, y, zoom: Math.exp(lz) };   // distance = 32.0 / zoom; velocity = camAt(t) - camAt(t - 1/30)
}
```

Snippet 2, the luminance key for an engraving on white (run once in `FILM.ready`):
```js
function keyWhite(img, cut = 0.88, soft = 0.06) {
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
  const x = c.getContext('2d'); x.drawImage(img, 0, 0);
  const d = x.getImageData(0, 0, c.width, c.height), p = d.data;
  for (let i = 0; i < p.length; i += 4) {
    const l = (0.299 * p[i] + 0.587 * p[i + 1] + 0.114 * p[i + 2]) / 255;
    const a = Math.min(1, Math.max(0, (cut + soft - l) / soft));     // white -> 0, ink -> 1
    p[i] = p[i + 1] = p[i + 2] = l < 0.55 ? 27 : 255 * l;            // ink the darks #1b1815-ish
    p[i + 3] = 255 * a;
  }
  x.putImageData(d, 0, 0); return c;     // then add the 10 px sticker border and the shadow canvas
}
```

Snippet 3, the core of the post pass (fragment shader, `vel` = camera travel in uv per frame):
```glsl
vec3 c = vec3(0.);
for (int i = 0; i < 24; i++) c += texture2D(tScene, vUv + vel * (float(i) / 23. - .5)).rgb;
c /= 24.;
c *= vec3(1. + warmth * .05, 1., 1. - warmth * .07);
float pv = texture2D(tPaper, vUv * res / 1024. * .8 + camOff).r - .5;
c += pv * paper * .2 * (1. - abs(c - .5) * 1.1);
vec2 g = mat2(.7071, -.7071, .7071, .7071) * (gl_FragCoord.xy / 4.6);
float lum = dot(c, vec3(.299, .587, .114));
float ht = smoothstep(0., .06, sqrt(1. - lum) * .6 - length(fract(g) - .5));
c = mix(c, c * (1. - ht * .5), halftone);
c += (hash(gl_FragCoord.xy + frameSeed) - .5) * grain;
float v = smoothstep(.4, 1., length((vUv - .5) * vec2(res.x / res.y, 1.) * .82));
gl_FragColor = vec4(c * (1. - v * vignette), 1.);
```
(Render the scene in linear and convert to sRGB before the paper/halftone steps if you use a float target; `frameSeed` = frame index, never a clock.)

### Route B: Blender MCP

Blender can do this, but it is the slower route: every type effect (ransom chips, handwriting reveal, typed labels) must be pre-made as PNG sequences or masked planes, and the halftone screen is a compositor build. Use it if the user insists on Blender or wants real paper relief and raking light.
1. Scene: EEVEE, 1920x1080, 30 fps, colour management view transform Standard (keeps paper hex colours true; AgX/Filmic would grey them), look None, exposure 0.
2. Camera: perspective 85 mm lens, sensor fit Vertical, sensor 24 mm (vertical FOV about 16 deg), pointing straight down at the page (rotation 0,0,0, page in the XY plane), distance 32 units for a 16 x 9 panel to fill the frame.
3. Page: one plane per panel 16 x 9 m, 1.1 m gaps, 4 per row; a big sheet plane under them at z -0.01, colour #e7e2d6.
4. Pictures: import each cut PNG as a plane (the built-in "Image as Planes" importer; check the menu name in your version), material emission strength 1 (unlit, colour exact) with alpha from the PNG; set the material's alpha/render method to blended or dithered (property name changed in 4.2: check `blend_method` vs `surface_render_method` in your version). Stack layers 0.002 m apart in z.
5. Shadows: a duplicate plane per piece, black, opacity 0.32, offset (+0.07, -0.10), with the PNG blurred 12 px beforehand in Python (PIL) or in the compositor; cheaper and more controllable than real light.
6. Type: pre-render text PNGs (ransom chips, labels) in the same import route; reveals = keyframe a mask plane or the plane's X scale with the origin at the left edge.
7. Camera moves: keyframe location per shot; set keyframe interpolation Bezier with auto-clamped handles for moves (1.6 s = 48 frames) and whips (0.85 s = about 26 frames). Enable EEVEE motion blur, shutter 0.5.
8. Compositor: Render Layers > Color Balance (lift/gamma/gain for warmth 0.15) > Mix (Overlay, factor 0.08) with a tiled paper noise image > Mix (Multiply, factor 0.07) with a 45 deg dot-pattern image tiled at 4.6 px > Lens Distortion off > Mix (Add, factor 0.03) with a noise image whose offset is keyframed per frame (grain) > Ellipse Mask + Blur for the vignette 0.16.
9. Render a PNG sequence, then mix and mux with the shipped mix tool (`--mux`).

```python
import bpy
s = bpy.context.scene
s.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
s.render.resolution_x, s.render.resolution_y, s.render.fps = 1920, 1080, 30
s.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('CAM_page', bpy.data.cameras.new('CAM_page'))
cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 85, 'VERTICAL', 24
cam.location = (0, 0, 32.0); s.collection.objects.link(cam); s.camera = cam
for slot in range(6):
    col, row = slot % 4, slot // 4
    bpy.ops.mesh.primitive_plane_add(location=((col - 1.5) * 17.1, -row * 10.1, 0))
    p = bpy.context.object; p.name = f'PANEL_{slot}'; p.scale = (8, 4.5, 1)
```

### Which route when

three.js is better here: the whole look is flat paper, type and one post shader, and every reveal (ransom, handwriting, print) is a few lines of canvas code that stays exact to the word timing. Pick Blender only for a version with real paper relief under a raking lamp, or when the user already works in Blender; budget about twice the build time.

### Shot cards

#### P05 Whole front-page explainer
- Makes: a complete 60 s newspaper-collage explainer with a looping front-page finale
- Route: three.js
- Settings: 1920x1080, 30 fps, 60 s, theme press, 6 panels, halftone 0.07, grain 0.035, FOV 16 deg

~~~text
Make a 60 second newspaper-collage explainer about [TOPIC: how the postage stamp changed letter writing], 16:9, 1920x1080, 30 fps.
Look: one broadsheet front page made of 6 paper panels (4 per row, 1.1 unit gaps, each panel 16 x 9 units). Theme "press": panel paper #ede5d2, second paper #e3d6bb, kraft #c49a68, page #e7e2d6, ink #1b1815, one loud red #ad2118 for dates and marker only. Cut-out engraving pictures with a 10 px hand-cut white border #fbf9f2 and a soft shadow (opacity 0.32). Post: halftone screen 0.07 (4.6 px dots at 45 deg), paper texture 0.4, grain 0.035, vignette 0.16, slight warmth.
Pictures: public-domain engravings and old photos from Wikimedia Commons (licence Public domain or CC0 only), credits written to assets/credits.csv, cut out with a luminance key or a local background-removal tool, inked to one look. About 12 pictures, reused where it helps. No text inside any picture.
Scene / Shots: one panel per chapter, 6 chapters of 8 to 10 s. Panel 1 opens on its hero cut-out with a ransom-letter hook. Each panel: one hero cut-out 5 to 6 units tall on a third, a headline in blackletter or Playfair on the opposite top, 2 to 3 smaller cut-outs, typed labels under what they name, a date in red Anton next to what it dates.
Motion: every element lands 0 to 0.15 s before its spoken word, one at a time. Camera opens each chapter at zoom 1.2 on the hero, opens to zoom 1 as pieces land, creeps in 3.5% per shot. Whip-pans 0.85 s with motion blur between panels, moves 1.6 s inside a panel. Finale: 2.6 s pull back to the whole page with an invented masthead [MASTHEAD: The Harbour Courant] in blackletter, then a 1.6 s push back into the opening frame so the video loops.
Words on screen: all type drawn in code; nothing slams in; no chapter title cards; no stamps with verdict words.
Sound: calm narrator, paper rustles, typewriter ticks, whooshes on whips, a soft music-box bed 16 dB under the voice.
Checks: show me one test frame at 2.0 s and a 12-frame sheet before rendering; nothing cut by the frame edge, first and last frame match.
~~~

#### P06 Ransom hook opening
- Makes: the first 6 s, a ransom-note hook beside a hero cut-out on kraft
- Route: three.js
- Settings: 1920x1080, 30 fps, 6 s, panel paper kraft, zoom 1.3 to 1.0, letters 0.07 s apart

~~~text
Make a 6 second opening shot in newspaper-collage style, 1920x1080, 30 fps, for a video about [TOPIC: the first public library].
Look: one torn paper panel, kraft #c49a68 with paper fibres and specks, on a cream page #e7e2d6. Ink #1b1815, red #ad2118. Halftone 0.07 at 45 deg, grain 0.035, vignette 0.16.
Scene / Shots: the hero is a public-domain engraving of [HERO: a reading room with tall shelves] from Wikimedia Commons, cut out with a white 10 px sticker border and soft shadow, 5.5 units tall on the left third (x -4.8), already on the paper at frame 0. On the right top, the ransom-note hook [HOOK: BOOKS FOR ALL] in letters cut from 10 different papers and fonts (fat serif, condensed caps, blackletter, typewriter), each letter 82 to 118% of 1.1 units, rotated up to 6 degrees, on torn chips. Under the hero a black tape label with white condensed caps naming it. Record the picture's credit in assets/credits.csv.
Motion: frame 0 is a close framing at zoom 1.3 on the hero (stay inside the panel: x within +-(8 - 8/1.3)). The hook letters drop in one by one, 0.07 s apart, 0.28 s each, starting on the first hook word of the voice. At 2.6 s the camera eases out to zoom 1.0 over 1.6 s, creeping in 3.5% across the shot. The tape label is laid down left to right on its word. Nothing wobbles after landing.
Words on screen: letters sit at y +2.6, never over the hero; 0.4 units of air to every edge.
Sound: a paper sound on every other letter, a tape pull for the label, soft room tone.
Checks: show me frames at 0.0, 1.5 and 5.0 s before rendering; every letter fully inside the frame at both framings.
~~~

#### P07 Quill writes, marker circles
- Makes: a 7 s panel where a quill writes a line and a red marker circles one word
- Route: three.js
- Settings: 1920x1080, 30 fps, 7 s, panel paper parchment, script 0.9 units, circle 0.5 s

~~~text
Make a 7 second newspaper-collage panel shot, 1920x1080, 30 fps, about [IDEA: monks copied every book by hand].
Look: parchment panel #e3cfa3 with fibres, torn 9 px edges, on page #e7e2d6. Ink #1b1815, red #ad2118. Halftone 0.07, grain 0.035, paper texture 0.4, vignette 0.16, warm tint.
Scene / Shots: right third: a public-domain engraving of [HERO: a scribe at a slanted desk] from Wikimedia Commons, cut out (luminance key), 5.5 units tall, placed before the shot starts. Left top: a handwritten line [LINE: copied by hand] in an open-licence script font, 0.9 units tall. Below it, two smaller cut-outs 2.5 units tall in a row (an inkwell and a closed book), each with a typed label on a white strip under it (typewriter font, 0.3 units). A date [DATE: c. 1200] in red condensed type, level, unboxed, next to the book. Credits to assets/credits.csv.
Motion: the line writes itself left to right over 1.4 s, starting on the spoken word, and a cut-out quill rides the exact end of the ink, then lifts away 0.08 s after the last letter. 0.5 s after the quill is gone, a red marker circle draws around the word [WORD: hand] in 0.5 s, crossing nothing else. The inkwell and book are placed on their words (a short lift, the shadow settles in 0.42 s). Camera: one framing at zoom 1.12 with 3.5% creep, no moves.
Words on screen: labels directly under their objects, never touching another object, 0.4 units of air.
Sound: marker scratch during writing and the circle, paper sounds on placements, typewriter ticks on labels.
Checks: show me a frame mid-writing to confirm the nib sits on the ink, and the last frame to confirm the circle surrounds only its word.
~~~

#### P08 Front-page finale loop
- Makes: the closing 5 s, pull-back to the whole front page and a seamless loop push
- Route: three.js
- Settings: 1920x1080, 30 fps, 5 s, pull 2.6 s, loop push 1.6 s, masthead blackletter

~~~text
Make the 5 second finale of a newspaper-collage video, 1920x1080, 30 fps, built on top of the existing 6-panel front page in this project (if none exists, build 6 simple finished panels with one cut-out and one headline each first).
Look: theme press, page #e7e2d6, panels on paper #ede5d2 / #e3d6bb / kraft #c49a68, ink #1b1815, red #ad2118. Halftone 0.07, grain 0.035, vignette 0.16.
Scene / Shots: at the start the camera is on the last panel. It pulls back over 2.6 s (smooth erf ramp, slow in, slow out) until the whole front page fits with about 4% margin. During the pull a masthead prints in across the top: [MASTHEAD: The Lantern Ledger] in a blackletter font, 2.2 units tall, with two ink rules under it (one thick, one thin) drawn left to right, and a small-caps kicker [KICKER: Special edition, one penny] in a serif. Every panel shows its final state. Hold the full page 1.0 s.
Motion: in the last 1.6 s the camera pushes back into the exact framing of the video's first frame (smootherstep, landing 0.12 s before the end). Any panel-1 element that arrived after frame 0 lifts away during the push (rises, fades in 0.8 s), so the last frame equals the first.
Words on screen: no "THE END", no stamps, no verdict words.
Sound: one soft swish for the pull, one for the push, music bed resolving on the hold.
Checks: compare the first and last frame after a 2 px blur, they should match at 0.98 SSIM or better; show me the frame at the hold before rendering.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| No pictures could be made, so boxes, emoji and big words stood in for cut-outs, and the video looked poor | Never stand in shapes for pictures. Use the free Commons route; if even that fails, stop and tell the user what is missing |
| A style reference picture leaked its subject (the monk appeared in five other images) | Keep one shared treatment (threshold/halftone + ink) for consistency; never reuse a picture as a "style seed" |
| Generated or downloaded images came without transparency | Always cut out locally: luminance key for engravings on white, background removal for photos; one subject with margin |
| White inside a subject (gear holes) stayed or vanished wrongly | Flood-fill the key from the image edges; key enclosed white only when it is pure white |
| Text inside pictures could not be edited and broke the look | Pictures carry no text; maps with "no labels, no names"; all type is drawn |
| The quill was drawn next to the writing, not on it | Find the nib (furthest down-left opaque pixel) and move it with the measured ink column of the reveal |
| A red circle was drawn over the quill | Start marks at least 0.5 s after the pen has lifted; the pen is the top layer only while it writes |
| Panels carried "I. BEFORE ..." section kickers | No section cards on panels |
| Snappy eased camera moves felt rushed | erf ramps with real velocity: whip 0.85 s, move 1.6 s, finale 2.6 s; never shorter than 0.7 / 1.2 s |
| Elements were half outside the frame during and after moves | Write the frame box as a comment above every shot; every element fully in (0.3 air) or fully out, drift included |
| Tilted red stamps popping in big read as cheap | Dates ink in level and unboxed; headlines print in; no verdict stamps at all |
| A red underline ran across captions and a machine | A mark crosses only its target word |
| A red date on a sepia map was invisible | Check contrast on the rendered frame; on busy grounds put a paper chip behind; remove what is not needed |
| Two caption strips overlapped at the bottom of a panel | Give each label its own row; check the full-panel framing, not only the close one |
| A zoomed shot showed past its panel | x within +-(8 - 8/zoom), y within +-(4.5 - 4.5/zoom), minus the 3.5% drift |
| The incoming panel was empty during the whip | Transitions are centred on the shot's `at`: place the hero at `at - 0.5` or earlier |
| The transcript misheard a word, so a cue missed | Cue with the word as written in words.json, not as in the script |
| Pins drew over cards on a map | Pins on layer 1 under cards, and keep cards off the land that has pins |
| The loop check failed because grain changes every frame | Compare first and last frame after a 2 px Gaussian blur; 0.98+ is clean |

### Ship check

- [ ] `out/preview_2.00.png` shows the panel-1 hero fully inside the frame and the hook readable.
- [ ] `--sheet 12`: every frame has a lit, readable subject; no element cut by the frame edge; no frame shows past a panel.
- [ ] Every cut-out has real alpha, a white border and a shadow; none contains text.
- [ ] `assets/credits.csv` has one row per Commons file with licence Public domain or CC0.
- [ ] About 12 pictures per minute; no panel without a picture.
- [ ] Every element lands 0 to 0.15 s before its word (spot-check 5 cues against words.json).
- [ ] Smallest text on screen is 18 px or larger at the framing where it is seen; contrast at least 3:1 on its ground.
- [ ] Marker marks touch only their target word; marks start after the pen is gone.
- [ ] No stamps with verdict words, no chapter cards, no shake, no slam entrances.
- [ ] Whips are 0.85 s, moves 1.6 s or longer; motion blur visible only during travel.
- [ ] Post amounts: halftone 0.07, grain 0.035, vignette 0.16 (or the chosen theme's numbers), the same in every panel.
- [ ] Every fact, date and name on screen matches the narration word for word.
- [ ] First and last frame match at 0.98 SSIM or better after a 2 px blur.
- [ ] Voice at least 16 dB above the bed; mix at about -14 LUFS; no clipping.
- [ ] `out/final.mp4` is 1920x1080 (or 1080x1920), 30 fps, length equals the voice plus the finale.
