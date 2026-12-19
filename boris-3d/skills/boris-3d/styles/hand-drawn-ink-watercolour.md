# S13. Hand-drawn ink and watercolour

Ink line drawings with loose watercolour washes on warm paper, drawn on stroke by stroke in sync with the narration,
with lines that "boil" at 10 fps like hand-drawn animation. Two variants: sketchbook (clean ink and wash on cream
paper) and illustrated (full-bleed tinted or dark backgrounds, pencil construction lines, hatched shadows, print
grain). Good for idea essays, science and philosophy explainers, podcast visualisers. Typical length 1 to 10 min,
16:9 (1920 x 1080, optionally 3840 x 2160), one scene per sentence or idea, 3 to 15 s each.
**Best route:** three.js harness with a plain 2D canvas (wobbly strokes, wash layers and multiply blending are
native canvas operations; Grease Pencil can approximate the ink but not the washes).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 16:9; logical canvas 1920 x 1080 (for 4K render at 3840 x 2160 and `ctx.scale(2, 2)`) |
| Frame rate | 30 fps. Motion on ones; line boil on threes: the noise seed changes every 3 frames (10 fps), at 60 fps every 6 frames |
| Paper | base `#f4ecdb`; per-pixel grain +-7 levels (blue channel x 0.9); low-frequency mottling at 180 px scale, amplitude 10 levels; 900 fibres 8 to 38 px long, half `rgba(120,95,60,0.07)`, half `rgba(255,255,255,0.18)`, width 0.5 to 1.5 px; warm vignette from 35 % of the height (clear) to 70 % of the width (`rgba(90,60,30,0.22)`) |
| Ink | `#231c18` on light grounds; `#ece5d2` on the dark navy ground |
| Wash palette | coral `#e2624b`, teal `#2f8f8a`, ochre `#e0a53a`, sage `#86a86b`, blue `#4a78b5`, plum `#8a5a8f`, rose `#e79a9a`, sky `#8cc3dd`, sand `#d9c08e`; highlight cream `#fff8ea` |
| Illustrated grounds | cream `#efe3c8`, peach `#e59a68`, sky `#cfe0e3`, wood `#d9ac72`, tile `#eee6d2`, map `#e8d6ac`, navy `#0e1024` (ink flips to cream). Alternate light and dark scenes for rhythm |
| Line weights (at 1920 wide) | default stroke 3.2 px; outlines of big objects 4 to 5 px; underlines 4 to 5 px; hatching 1.4 px; arrow heads 18 px long; second ink pass at 0.45 x width |
| Stroke wobble | path resampled every 6 px; offset = noise(i x 0.09) x 1.5 px plus noise(i x 0.5) x 0.38 px, independent for x and y; 2 passes (main at alpha 0.92, second at alpha 0.45 with its own seed) |
| Washes | resampled every 14 px; 3 layers, each at alpha (0.55 / 3) x 1.4; each layer's edge offset by a static noise of 4 px plus a boiling noise of 1.2 px; composited with multiply over the paper; edges darkened (see Route A) |
| Fonts | handwriting: Caveat or Patrick Hand (open licence) for labels and captions; a bolder hand (Caveat Bold) for headlines; any similar open-licence handwriting font. Avoid sub/superscript characters |
| Camera | 2D only. Slow push-in of 2.5 % across each scene toward (960, 480) |
| Post | sketchbook: paper texture and its vignette only. Illustrated: print grain (6 % of pixels dark specks alpha 0.24 to 0.47, 5 % light specks `#fff8e6` alpha 0.2 to 0.4) at 50 % opacity, re-offset by up to 60 px every boil step; colour pencil construction pass |
| Shot length | one scene per sentence or idea, 3 to 15 s (a 5 min piece has about 35 scenes) |
| Transitions | 0.45 s crossfade between back-to-back scenes; the first scene fades in over 0.3 s; the last 0.8 s fades to blank paper |
| Safe area | content inside x 80 to 1840, y 60 to 900; bottom 120 px kept clear when captions are on |

### Cast

No fixed mascot. The "characters" are drawn ideas: icons, simple ink people, creatures and objects that draw
themselves stroke by stroke and then keep moving.

- Icons are lists of strokes `{ points, fill, fillAlpha, width, colour, closed }`. Fills are washes laid under the
  ink. An icon pops in: scale from 0.6 to 1 with easeBack (overshoot 1.70158) over the first 62 % of its draw
  progress, while its strokes draw on in sequence.
- Starter icon set to build (each about 2 to 6 strokes, size given as half-size s): star (5 points, inner radius
  0.45 s, ochre wash 0.8), planet (circle 0.62 s coral wash 0.6, ring ellipse s x 0.26 s), person (head circle 0.26 s
  rose wash at 0.62 s above centre, spine, arms, legs as 3 single strokes), atom (coral nucleus 0.16 s, three blue
  orbits of aspect 0.34 rotated 0 and +-60 degrees), brain (wavy outline r x (1 + 0.09 sin 9a), aspect 0.72), bulb,
  gear (9 teeth, outer s, inner 0.8 s, sand wash 0.6), magnifier, book, drop, flask, eye, sprout, flag, heart, cloud,
  hammer, scroll, laptop, neuron, ant, snowflake, galaxy (two plum spirals of 1.25 turns).
- Simple people: an ink stick person (head circle with rose wash, 3 to 4 strokes) at 60 to 160 px tall; never
  detailed anatomy. Faces at most two dots and a curve.
- Living simulations count as cast: bouncing balls with elastic collisions, a flock (boids), ant trails, Game of Life
  cells, orbiting electrons, a recursive tree growing. Drawn with the same ink and washes.
- Never: photos, clip art, gradients that look digital, perfect geometric lines, more than 3 to 4 wash colours in one
  scene.

### Stages

- Sketchbook: the paper IS the set. Objects float on it, arranged with generous margins (content inside x 80 to 1840,
  y 60 to 900). Light framing: a hand-drawn box, a ruled underline under a headline.
- Illustrated: each scene gets a full-bleed ground from the list (cream, peach, sky, wood, tile, map, navy) with a
  pattern drawn once per scene: faint diagonal hatching, wood grain lines with 2.2 px plank seams every 240 to 280 px,
  a checker tile grid with 1.4 px lines, contour-map rings, or a 60 px grid with stars on navy.
- Construction layer (illustrated): two sets of 5 concentric pencil circles (radius 90 + 70 n, breathing +-8 px on
  sin(0.7 t)), a ring of 72 ticks at radius 400 slowly rotating (0.15 rad/s), and two long ruler lines with ticks
  every 36 px; pencil colours `#6f7fd0`, `#d0609a`, `#e0a53a`, `#4aa39a` at alpha 0.28 (0.35 to 0.4 on navy).
- Hatched cast shadows (illustrated): the shape offset down-right by 7 % of its width (max 14 px) and 9 % of its
  height (max 16 px), filled with diagonal 1.3 px lines every 4 px at alpha 0.5 plus a 0.12 tint of `#3a1a0c`.
- Composition: one visual metaphor per scene, a headline (90 to 120 px) at the top or none, 1 to 5 objects. Parts
  first, then they combine (scattered dots lerp into a formation, then bonds draw between them).

### Motion law

- Sync to words: every noun is drawn the instant it is spoken; list items pop in one by one on their words.
  `appear(t, wordTime, dur)` = clamp((t - wordTime) / dur), default dur 0.6 s.
- Draw on, never fade in: strokes reveal along their length (`prog` 0 to 1, about 0.4 to 1.0 s per stroke);
  handwriting writes letter by letter (the leading letter fades in over one letter's share); washes fill in after
  their outline is 40 % drawn, fading up over the remaining 60 %.
- Arrows: the shaft draws first (to 87 %), the head draws in the last 15 % of progress; bow 0.15 of the length.
- Pops: easeBack for icons; easeInOutCubic for moves; easeOutCubic for underlines and growth.
- Something always moves: a simulation, slow rotation, a 2 to 4 px bob, the boil. A static frame looks dead.
- Boil: the ink and wash edges re-jitter every 3 frames (the seed includes floor(frame / 3)); positions and draw-on
  progress stay smooth on every frame. Pass a non-boiling seed for paper, backgrounds and anything that must sit still.
- Camera: one slow push of 2.5 % per scene, eased linearly; no pans, no shakes.
- Scenes are back to back; the renderer crossfades 0.45 s at each boundary. A scene ends with an exit only if the next
  idea needs a clean page (scribble-out in coral, 9 zig-zags, is the "wrong" gesture).
- Everything is a pure function of t: simulations are re-run from their start with a fixed step (1/120 s) whenever t
  goes backwards, so any frame can be rendered alone.

### Words on screen

- Sparse: short handwritten labels (36 to 56 px) and headlines (90 to 120 px), never paragraphs.
- Labels sit beside what they name with a small ink leader line; headlines get a 4 to 5 px underline in a wash colour
  that draws on 0.6 s after the text starts writing.
- Captions are optional (off by default). When on: handwriting 48 px, bold, centred at y 1012 (94 % down), ink colour
  with the spoken word in coral `#e2624b`; each word fades and rises 12 px into place over 0.14 s, starting 0.06 s
  before it is spoken; up to 8 words per caption, break at the end of a sentence, or at a comma once 4 words are on;
  a caption appears 0.12 s before its first word, stays at most 1.0 s after its last, and fades out over 0.2 s.
- Letters jitter slightly: y by 1.8 % of the size, rotation by up to 0.03 rad, line rotation 0.006 rad.

### Sound

- Voice: one calm, curious narrator at essay pace, about 140 to 160 words per minute (our choice; the source uses
  the user's own recording). The voice drives every cue.
- Music: optional, a sparse piano or acoustic bed about 30 dB under the voice and ducked; no music is also right
  for this style.
- SFX: optional and very sparse (our choice): `tick` for list items, `blip` for a reveal, a soft `whoosh` on a scene
  change at -12 dB. No pops on every icon.
- Loudness: the shipped mix tool lands near -14 LUFS.

### Route 0: the shipped engine

This style ships as a standalone pack with its own renderer: `packs/handdrawn-animator/` in the engines folder (`node TOOLS/engine.mjs where` prints that folder). Read the pack's own SKILL.md and follow its setup; it brings its template project, scene API and render scripts. Use the pack for whole videos when it is there. The voice, captions and mix steps (K3 to K6) work the same with our tools. Without the pack, build the style from scratch with Route A below.

### Route A: three.js

All drawing happens on the 2D canvas `#film`; three.js is not needed for this look.

1. `node TOOLS/new.mjs my-video --size 1920x1080 --fps 30 --dur 90` (`--size 3840x2160` for 4K; then draw inside
   `ctx.scale(2, 2)` so all numbers here stay valid).
2. `node TOOLS/captions.mjs my-video --audio audio/voice.wav --script script.txt --max-words 8`. Read the timed text
   fully; sentence starts become scene boundaries.
3. In `FILM.ready`: load the handwriting fonts from `assets/`, fetch `words.json`, and build the paper once into an
   offscreen canvas (snippet 3). Build random layouts once with a seeded PRNG.
4. Scenes: `scene(a, b, draw)` entries, back to back (`b` of each = `a` of the next). A word finder
   `T(/regex/, after)` returns the first matching word time after `after`; it should throw if the word is missing so
   a script edit cannot silently break sync.
5. `renderAt(t)`: `frame = Math.round(t * fps)`, `boil = Math.floor(frame / 3)`. Draw the paper, then set
   `globalCompositeOperation = 'multiply'` and draw each active scene into a scene layer (an offscreen canvas,
   cleared each frame), applying the 2.5 % push, and composite it with alpha for the 0.45 s crossfade. Reset to
   `source-over` for captions. In the last 0.8 s draw the blank paper over everything with rising alpha.
6. Strokes (snippet 1), washes with edge darkening (snippet 2), hatching = parallel strokes every 11 px at -0.8 rad
   clipped to the shape, alpha 0.5, 1.4 px, one pass, amp 1.2.
7. Illustrated variant: draw the full-bleed ground and its pattern once per scene (static), construction lines per
   frame, wash layers shifted (+2.5, +2) px, hatched shadows under filled shapes, a third pencil pass on every stroke
   (one of the 4 pencil colours, alpha 0.45, width 0.35 x, wobble 2.6 x), then print grain at 50 %.
8. Check stills with `node TOOLS/preview.mjs my-video --t 6.0` and a `--sheet 12`; look at each scene after its key
   reveals.
9. `node TOOLS/mix.mjs my-video --voice audio/voice.wav` (add `--music` and `--cues` only if used), then
   `node TOOLS/render.mjs my-video --audio out/mix.m4a`.

Snippet 1, seeded value noise with boil and a wobbly draw-on stroke:

```js
const S = { boil: 0 };
function hash(i, s, b) { let h = Math.imul(i | 0, 374761393) ^ Math.imul(s | 0, 668265263) ^ Math.imul(b | 0, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967295 * 2 - 1; }
function nz(x, s = 0, b = S.boil) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
  return hash(i, s, b) * (1 - u) + hash(i + 1, s, b) * u; }
function inkStroke(ctx, pts, { w = 3.2, col = '#231c18', prog = 1, amp = 1.5, seed = 7, passes = 2 } = {}) {
  const R = resample(pts, 6), n = Math.ceil(R.length * Math.min(1, prog)); if (prog <= 0 || n < 2) return;
  ctx.save(); ctx.lineCap = ctx.lineJoin = 'round'; ctx.strokeStyle = col;
  for (let p = 0; p < passes; p++) {
    ctx.globalAlpha = p ? 0.45 : 0.92; ctx.lineWidth = p ? w * 0.45 : w; ctx.beginPath();
    const sd = seed * 13 + p * 101;
    for (let i = 0; i < n; i++) {
      const x = R[i][0] + nz(i * .09, sd) * amp + nz(i * .5, sd + 3) * amp * .25;
      const y = R[i][1] + nz(i * .09, sd + 51) * amp + nz(i * .5, sd + 9) * amp * .25;
      i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    }
    ctx.stroke();
  }
  ctx.restore();
}
// resample(pts, step): points every `step` px along the polyline (write it once: walk segments, carry the remainder)
```

Snippet 2, watercolour wash: layered, multiply, darker pigment edge:

```js
function wash(ctx, pts, col, { alpha = .55, seed = 3, amp = 4, layers = 3, edge = .6 } = {}) {
  const R = resample(pts, 14);
  ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = ctx.strokeStyle = col;
  for (let l = 0; l < layers; l++) {
    const path = new Path2D();
    R.forEach(([x, y], i) => {
      const ox = nz(i * .21, seed * 7 + l * 31, 0) * amp + nz(i * .6, seed + l) * 1.2;      // static shape + boil
      const oy = nz(i * .21, seed * 7 + l * 31 + 5, 0) * amp + nz(i * .6, seed + l + 9) * 1.2;
      i ? path.lineTo(x + ox, y + oy) : path.moveTo(x + ox, y + oy);
    });
    path.closePath();
    ctx.globalAlpha = alpha / layers * 1.4; ctx.fill(path);
    ctx.globalAlpha = alpha / layers * edge; ctx.lineWidth = 2.5; ctx.stroke(path);         // pigment pools at the edge
  }
  ctx.restore();
}
```
(The edge stroke is our addition for the classic dried-edge look; set `edge = 0` for a softer wash. Because each
layer's edge wanders differently, the three edges never coincide and read as a soft, darker rim.)

Snippet 3, paper built once:

```js
function makePaper(W, H, rnd) {
  const c = new OffscreenCanvas(W, H), g = c.getContext('2d');
  g.fillStyle = '#f4ecdb'; g.fillRect(0, 0, W, H);
  const id = g.getImageData(0, 0, W, H), d = id.data;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = (y * W + x) * 4, m = nz(x / 180, 3, 0) * nz(y / 180, 8, 0) * 10 + nz((x + y) / 60, 11, 0) * 3;
    const v = (rnd() - .5) * 14 + m; d[i] += v; d[i + 1] += v; d[i + 2] += v * .9;
  }
  g.putImageData(id, 0, 0);
  for (let k = 0; k < 900; k++) { /* fibres: short quadratic curves 8-38 px, brown 0.07 or white 0.18 alpha */ }
  const gr = g.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, W * .7);
  gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(90,60,30,0.22)'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  return c;
}
```

### Route B: Blender MCP

Grease Pencil gives real ink lines with draw-on and boil, but watercolour washes and paper multiply are weak. Use it
when the user wants a Grease Pencil workflow or hand-drawn tablet strokes; keep it to this recipe:

1. Scene "InkWash": 1920 x 1080, 30 fps, EEVEE. Colour management **Standard** (paper and ink hex values must hold;
   AgX desaturates the washes), look None.
2. Camera "Cam": Orthographic, ortho scale 19.2 (1 unit = 100 px), looking along +Y at the drawing plane y = 0.
3. Paper: a plane "Paper" 19.4 x 11 units behind the drawing (y = 0.5), Emission shader: Noise Texture (scale 3,
   detail 8) and a second Noise (scale 400) mixed into base `#f4ecdb` at 4 % and 3 %, strength 1. A Wikimedia Commons
   public-domain paper scan works too (record the credit).
4. Ink: Grease Pencil object "Ink" with a stroke material in `#231c18`, line radius about 0.016 units (3.2 px wide).
   Draw strokes from Python point lists (the same shapes you would give the canvas route), one layer per scene.
5. Boil: Noise modifier on the GP object, position factor about 0.015 units, noise scale 0.1, with its step / random
   step set to 3 frames (Blender 4.3+ uses Grease Pencil v3 and renamed many modifier properties: check the names in
   your version).
6. Draw-on: Build modifier, mode Sequential, transition Grow, timing by frame range per layer so each stroke starts on
   its word's frame (`round(word.s * 30)`).
7. Washes: Grease Pencil fill materials at alpha 0.35 to 0.5 with a Noise texture on the fill, or mesh planes cut to
   the shape with a Principled shader (alpha 0.5, blend Alpha Blended). True multiply glazing is not available in
   EEVEE materials; overlap two half-alpha fills instead.
8. Render PNG frames, encode, then `node TOOLS/mix.mjs my-video --voice audio/voice.wav --mux out/blender.mp4`.
   Captions, if any, with the overlay page (see K4).

```python
import bpy
gp = bpy.data.objects.get("Ink")
for m in gp.modifiers:                       # report modifier types and property names in this Blender version
    print(m.name, m.type, [p.identifier for p in m.bl_rna.properties][:40])
scene = bpy.context.scene
scene.render.resolution_x, scene.render.resolution_y, scene.render.fps = 1920, 1080, 30
scene.view_settings.view_transform = 'Standard'
```

### Which route when

Route A is clearly better: the wobble, boil, multiply washes with dark edges, paper and simulations are a few
dozen lines of canvas code, any frame renders on its own, and the preview sheet catches overlaps fast. Choose Route B
only if the user wants to draw strokes by hand on a tablet or already lives in Grease Pencil; accept flatter washes.

### Shot cards

#### P53 Whole ink-and-wash essay
- Makes: a complete 90 s hand-drawn ink and watercolour explainer on paper
- Route: three.js
- Settings: 1920x1080, 30 fps, 90 s, sketchbook look, boil every 3 frames, 0.45 s crossfades, captions off

~~~text
Make a 90 second landscape video (1920 x 1080, 30 fps) in a hand-drawn ink and watercolour style about [TOPIC: how a single rule can make a traffic jam out of nothing].
Write a 210 to 230 word script at a calm essay pace, record or synthesise the voice, and time every word.

Look:
Warm paper #f4ecdb with fine grain, soft mottling, faint fibres and a warm vignette. Ink lines #231c18, 3.2 px, wobbly (offset about 1.5 px by smooth noise), drawn twice (a solid pass and a thinner 45 % pass). Watercolour washes laid under the ink in coral #e2624b, teal #2f8f8a, ochre #e0a53a, sage #86a86b, blue #4a78b5: three translucent jittered layers multiplied onto the paper, with slightly darker edges. The ink and wash edges boil: they re-jitter every 3 frames (10 fps) while motion stays smooth.

Scenes:
One scene per sentence, 3 to 15 s each, about 12 scenes. Each is one visual metaphor: a ring road drawn on; little ink cars with ochre washes; one car braking (coral wash pulse); the slowdown travelling backwards around the ring as a wave; a simple rule written as a handwritten headline; the jam dissolving when spacing grows. Content stays inside x 80 to 1840, y 60 to 900.

Motion:
Every noun is drawn the instant it is spoken: strokes draw on along their length in 0.4 to 1 s, washes fill after the outline is 40 % drawn, icons pop from 60 % to full size with a small overshoot. Something always moves: the cars run as a deterministic simulation. Slow 2.5 % push-in per scene, 0.45 s crossfade between scenes, fade to blank paper over the last 0.8 s.

Words on screen:
Few words. Handwritten headlines 90 to 120 px with a coral underline that draws on; labels 40 to 56 px beside what they name. No captions.

Sound:
Voice only, or a sparse piano bed about 30 dB under the voice.

Checks:
Show me one test frame at 2.0 s and a 12-frame sheet before the final render.
~~~

#### P54 Growing ink tree diagram
- Makes: a 10 s shot of a recursive tree drawing itself as the narrator lists its parts
- Route: three.js
- Settings: 1920x1080, 30 fps, 10 s, sketchbook paper, boil on threes, word-synced draw-on

~~~text
Make a 10 second landscape shot (1920 x 1080, 30 fps) in a hand-drawn ink and watercolour style for: [NARRATION: "Every idea starts as one branch, splits into two, then four, until the whole thing looks like a tree."].

Look:
Cream paper #f4ecdb with grain, fibres and a warm vignette. Ink #231c18 lines with a gentle wobble (about 1.5 px of smooth noise) drawn as a 3.2 px pass plus a thinner 45 % pass; the wobble re-jitters every 3 frames. Watercolour washes multiplied onto the paper in sage #86a86b and ochre #e0a53a, three translucent layers each, edges slightly darker than the middle.

Scene:
A recursive tree grows from the bottom centre (trunk base at x 960, y 900, trunk 220 px tall, 6 px ink at the trunk, thinning to 2 px at the tips). Each branch splits into two at angles of +-24 degrees, length x 0.72 per level, 6 levels. Leaves at the tips are small sage wash blobs (radius 14 px) with a 2 px ink outline.

Motion:
On "one branch": the trunk draws upward over 0.8 s. On "two": level 2 draws on. On "four": level 3. On "whole": levels 4 to 6 draw on in a 1.5 s cascade, each branch starting when its parent finishes. On "tree": leaves pop in from 60 % to full size with a small overshoot, 0.04 s apart, then the whole tree sways gently (tips move up to 4 px on a slow sine). A handwritten label "one idea" (48 px) writes on letter by letter beside the trunk at the start, with a small ink leader line.

Words on screen:
Only the label. No captions. Keep everything inside x 80 to 1840, y 60 to 900.

Sound:
Voice only.

Checks:
Show one frame at 2.0 s and one right after "tree" before rendering.
~~~

#### P55 Flock of ink birds
- Makes: an 8 s shot of a flocking simulation drawn in ink and wash
- Route: three.js
- Settings: 1920x1080, 30 fps, 8 s, sketchbook paper, deterministic simulation, boil on threes

~~~text
Make an 8 second landscape shot (1920 x 1080, 30 fps) in a hand-drawn ink and watercolour style for: [NARRATION: "No starling leads. Each one only watches its seven nearest neighbours, and the whole flock turns as one."].

Look:
Warm paper #f4ecdb with grain, faint fibres and a warm vignette. Ink #231c18, 2.4 px wobbly strokes (two passes, the second thinner at 45 % alpha). Washes multiplied onto the paper: sky #8cc3dd as a big pale wash behind the flock (one loose blob 1200 x 500 px, three translucent layers, darker rim), plum #8a5a8f on the bird bodies. Line edges boil every 3 frames.

Scene:
60 small ink birds (each a 3-stroke chevron, 22 px wide, plum wash body) in a deterministic flocking simulation: separation, alignment, cohesion with the 7 nearest neighbours, speed 180 to 260 px/s, kept inside x 120 to 1800, y 100 to 860. Fixed step 1/120 s, re-run from the start whenever time goes backwards, seeded start positions.

Motion:
On "starling": the birds pop in one by one from 60 % to full size in a 0.8 s wave, scattered. On "seven": one bird gets a coral #e2624b ink ring (radius 40 px) that draws on, and 7 thin ink lines draw from it to its nearest neighbours, following them as they move. On "turns": the whole flock banks in one smooth arc to the right. Slow 2.5 % push-in over the shot.

Words on screen:
A handwritten label "7 neighbours" (44 px) writes on beside the highlighted bird with a small leader line, following it smoothly. No captions.

Sound:
Voice only, optional soft wind under it.

Checks:
Show three frames: before "seven", during the neighbour lines, and after the turn; confirm the highlighted bird keeps its lines.
~~~

#### P56 Illustrated navy night chart
- Makes: a 9 s illustrated-variant shot on a dark navy ground with hatching and pencil construction lines
- Route: either (better: three.js)
- Settings: 1920x1080, 30 fps, 9 s, illustrated look, navy ground, cream ink, print grain 50 %

~~~text
Make a 9 second landscape shot (1920 x 1080, 30 fps) in the illustrated ink and watercolour variant for: [NARRATION: "Sailors once crossed oceans with nothing but a clock, a sextant and the angle of one bright star."].

Look:
Full-bleed dark navy ground #0e1024 with a faint 60 px grid in #3a4180 at alpha 0.18 and scattered tiny pale stars. Ink flips to cream #ece5d2 on this ground. Every stroke has a solid pass, a thin 45 % pass and a coloured pencil pass (#7b7fe0, #d05aa8, #58c4a8 or #e6c46a at 0.45 alpha, 0.35 x width, wobble 2.6 x). Pencil construction behind everything: two sets of 5 concentric circles slowly breathing, a ring of 72 ticks at radius 400 slowly rotating, two long ruler lines with ticks every 36 px, at alpha 0.35 to 0.4. Washes: ochre #e0a53a and sky #8cc3dd, offset 2.5 px right and 2 px down, with hatched texture inside. Filled shapes cast hatched shadows down-right. Print grain over the frame at 50 %. Lines boil every 3 frames.

Scene:
Left third: an ink pocket clock (radius 120 px, ochre wash, hands at 10:10). Centre: a sextant (an arc of 60 degrees, radius 240 px, sky wash, a pivot arm). Right top: one bright star (8-point, radius 40 px, ochre wash) with a dashed pencil line down to the sextant.

Motion:
On "clock": the clock draws on stroke by stroke and pops slightly; its second hand ticks once per second. On "sextant": the arc and arm draw on in 1 s. On "angle": the dashed line draws from the star to the sextant, and an angle arc with a handwritten "38 degrees" label (44 px) writes on. On "star": the star pops and twinkles (scale +-4 % on a slow sine).

Words on screen:
Only the angle label. No captions. Content inside x 80 to 1840, y 60 to 900.

Sound:
Voice only.

Checks:
Show one frame at 2.0 s and one after "star"; confirm cream ink reads on navy.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| Scenes read as slideshows of text | One visual metaphor per sentence; text only as short labels and headlines |
| Objects faded in and looked digital | Draw on: strokes reveal along their length, text writes letter by letter, washes fill after the outline |
| Static frames looked dead | Keep something moving every frame: a simulation, slow rotation, a small bob, the boil |
| The boil was too fast and flickered | Change the noise seed every 3 frames (10 fps at 30 fps; every 6 frames at 60 fps), never every frame |
| Paper and backgrounds boiled along with the ink | Use a non-boiling seed (boil argument 0) for paper, grounds and anything meant to sit still |
| Out-of-order or single-frame renders broke simulations | Make simulations a pure function of t: re-run from the start with a fixed 1/120 s step whenever t goes back |
| Unseeded random layouts changed between renders | Build every random layout once at load time from a seeded PRNG |
| Reveals drifted off their words after a script edit | Look up times by word (`T(/word/, after)`) and make a missing word an error, not a silent default |
| Sub- and superscript characters drew as boxes in handwriting fonts | Write "H2O", "10^6" or spell it out |
| Captions covered drawings at the bottom | Keep the bottom 120 px clear when captions are on; content inside y 60 to 900 |
| Elements ran off frame or overlapped | Keep content inside x 80 to 1840, y 60 to 900; check a frame after each scene's key reveal on a contact sheet |
| Dark ground made the ink vanish | Flip ink to cream `#ece5d2` on navy, raise pencil alpha to 0.35 to 0.4 |
| A re-render overwrote the version the user liked | Never overwrite a finished file: add `_v2`, `_v3` to the name |
| A 4K render had different layout from the preview | Keep a 1920 x 1080 logical canvas and scale the context by 2 for 4K, never re-author numbers |

### Ship check

- [ ] Test frame at 2.0 s and a 12-frame sheet reviewed; every scene checked after its key reveals.
- [ ] Every noun the voice names appears within 0.15 s of its word (spot-check 5 against `words.json`).
- [ ] Nothing fades in that should draw on: strokes, handwriting and washes reveal in sequence.
- [ ] Two consecutive frames inside one boil step are identical except for motion; the line shape changes every 3rd frame.
- [ ] Paper texture static across the whole video (compare a blank corner in two frames 5 s apart).
- [ ] Washes darken where they overlap (multiply) and show a slightly darker rim.
- [ ] No more than 3 to 4 wash colours per scene; ink colour correct for the ground.
- [ ] All content inside x 80 to 1840, y 60 to 900; nothing overlaps by accident.
- [ ] Something moves in every 1 s window of the video.
- [ ] Crossfades 0.45 s at every scene boundary; the end fades to blank paper over 0.8 s.
- [ ] Rendering any single frame alone gives the same picture as in the full run (simulations deterministic).
- [ ] No stamp or verdict overlay, no note that the voice is synthetic.
- [ ] Final file: 1920 x 1080 (or 3840 x 2160), 30 fps, duration within 0.1 s of the voice, about -14 LUFS.
