# S04. MS Paint stick figures

Scribbly paint-program explainers: big-head stick figures with flat bucket fills and black mouse-drawn outlines,
a new still picture for every clause of the narration (2 to 3 s each), the chapter title in caps at the top of every
frame, red and yellow outlined labels, date cards and crude maps. Good for history, folklore, odd-facts and science
stories told fast. Typical length 3 to 15 min, 16:9 only. No music, no sound effects: the voice carries it.
**Best route:** three.js harness with a plain 2D canvas (each picture is a still drawn once and cached; the low-res,
no-anti-aliasing look is a pixel operation that code does exactly).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 16:9 only |
| Master resolution | 1920 x 1080 |
| Internal resolution | 960 x 540, doubled with nearest-neighbour (every drawn pixel becomes a 2 x 2 block) |
| Frame rate | 30 fps; pictures are stills, nothing moves inside a shot except a beat that adds an element |
| Coordinates below | internal units (960 x 540), y measured UP from the bottom unless stated; master px = units x 2 |
| Palette (classic paint program) | black `#000000`, white `#ffffff`, gray `#808080`, dark gray `#404040`, silver `#c0c0c0`, light gray `#e0e0e0`, red `#ff0000`, maroon `#800000`, yellow `#ffff00`, light yellow `#ffff80`, gold `#ffc000`, orange `#ff8040`, dark orange `#ff6000`, brown `#804000`, light brown `#c08040`, tan `#e0b070`, dark green `#004040`, green `#008000`, lime `#00c000`, light green `#80ff80`, olive `#808000`, cyan `#80ffff`, aqua `#00ffff`, teal `#008080`, light blue `#8080ff`, blue `#0080ff`, dark blue `#004080`, navy `#000080`, purple `#800080`, magenta `#ff00ff`, pink `#ff8080`, light pink `#ffc0c0`, sky `#a0e0ff`, sea `#0060c0`, deep `#003070` |
| Skins | white `#ffffff` (narrator), light `#ffd8b0`, tan `#e0a070`, brown `#a06030`, dark `#603818`; fantasy green `#80c080`, gray `#c0c0c0`, blue `#a0c0ff` |
| Line weights | figure limbs and spine 5 units (10 px), shape outlines 3 units (6 px), face strokes 3 units, small details 2 units; round caps |
| Wobble | outlines subdivided every 14 units (lines every 12) and each point jittered by up to +-1.2 units (ovals +-0.8, long ground edges +-2) |
| Fills | flat bucket fills, no gradients, no shading, no anti-aliasing; the only texture is the airbrush (random 2 x 2 unit squares) |
| Fonts | Comic Neue (open licence) regular for everything, bold only for big cards; any similar open-licence comic hand font. Text alpha thresholded at 50 % so letters are aliased like a paint text tool |
| Camera | none: fixed full-frame picture, no pans, no zooms |
| Post | none: no grain, no vignette, no blur; the 2 x 2 pixel doubling IS the finish |
| Shot length | mean 2.9 s, median 2.3 s; 1 s punch pictures allowed; never more than 4.5 s on one picture |
| Transitions | hard cuts only, placed 0.06 s before the first word of the clause |

### Cast

Every figure is drawn by code with a bone rig; nothing is a bitmap. (If the session has an image generator connected,
you may use it for one detailed creature that the rig cannot draw; otherwise draw it from shapes like everything else.)

- Bones (internal units, size M): head radius 40 (diameter 80, about the torso length), spine 72, neck 6, upper arm
  46, forearm 44, thigh 48, shin 46, foot 11 (feet only in side poses). Shoulders 3 units below the top of the spine;
  hips at the spine root. A standing M figure is about 250 units tall (46 % of the frame).
- Sizes: XS 0.45, S 0.65, M 1.0, L 1.3. XL = reaction close-up at scale 2.5, head and shoulders only, the head centred
  at 54 % up, legs off-frame.
- Drawing: limbs are 5-unit black segments with round caps; the head is a black disc of radius R + 2.5 with a skin disc
  of radius R - 1.5 on top (this gives a 4-unit outline). No hands. Held items attach at the forearm end with a
  4-unit black dot over the grip.
- Face (front view): eyes at (+-0.36 R, 1.16 R above the head base), eye radius 0.29 R (0.34 R when shocked or scared),
  white with a 2-unit black rim, black pupil 0.45 x eye radius (0.32 when shocked), pupils shift 0.45 x eye radius for
  look left/right/up/down. Side view: one eye at (0.45 R, 1.18 R), mouth at 0.62 R forward.
- Mouth at 0.52 R: open mouths are maroon `#800000` ovals with a black outline and a pink `#ff8080` tongue in the
  lower half; talk 0.24 x 0.2 R, yell 0.32 x 0.28 R, shock 0.24 x 0.32 R. Smile = an arc; sad/angry = an inverted arc.
- Brows (3-unit strokes, 1.45 x eye radius above the eye): angry tilt +0.5, yell +0.4, worried -0.45, sad -0.5,
  scared -0.4, think +0.15. A blue `#0080ff` sweat drop beside the head for scared and worried. X eyes = dead.
- Expressions: neutral talk smile happy shock scared worried angry sad smug confused dead sleep think yell.
- Poses (joint angle tables): front: stand, talk, shrug, present, point left/right/up, wave, cheer, scared, hips,
  think, facepalm, crossarms, pray, fight, holdup, sit, dance. Side: stand, walk, run, point, offer, carry, push, pull,
  throw, dig, kneel, crouch, lie, fall, jump, bow, sneak, ride. Side poses face right; mirror for left.
- Identity = skin tone plus one or two accessories: pith helmet (tan `#e0b070`), top hat (black with a red band),
  viking helmet (silver with white horns), crown (gold `#ffc000`), wizard hat (navy with yellow dots), hard hat
  (yellow), turban, hood (brown), moustache, full beard, glasses. Define each person ONCE (skin, hat, hair, clothes)
  and reuse the same definition all video.
- The narrator: a plain white-headed figure, no accessories, used for asides and reaction close-ups.
- Animals: drawn as filled wobbly shapes with a black 3-unit outline, a dot eye with a white highlight, stick legs
  5 units. Variants: angry brows, running legs, a tiny helmet or crown.
- Never: shading, gradients, thin elegant lines, realistic hands, a person's look changing between shots.

### Stages

- Each set paints the whole frame and returns its ground line (where feet stand). White and paper sets: ground at 60.
  Outdoor sets: a filled ground band whose wobbly top edge runs at 150 to 170 (points at x -20, 240, 480, 720, 980
  offset +4, -4, +6, -3, +3), figures stand at 90 to 110. Sea: water to 220, ground 200. Space: 270.
- Set list with fills: white (white); paper (light yellow with 14 ruled lines every 36 units in `#e0d890`); field (sky,
  lime band, olive dirt patches, 26 green grass ticks); desert (sky, gold band, 18 light-brown streaks); snow (cyan
  sky, silver mountain range with white caps, white band); forest (9 trees); village (3 huts); town (4 houses in light
  yellow, pink, tan); city (a skyline block, gray band, white road dashes); sea; beach; underwater; night (navy, 40
  yellow plus-shaped stars, a moon, dark green band); sunset glow (purple, maroon, dark orange, orange, gold stripes);
  space; storm (gray, 2 rain clouds, 60 blue rain streaks); volcanic (maroon sky, dark gray, orange lava pools); cave;
  indoor (light yellow wall, tan floor, a window); lab (white, silver bench, 5 coloured flasks); arena.
- Extra life (seeded per shot): 2 small clouds and 3 tiny birds in the sky, 3 small rocks/bushes/stumps on the ground.
- Positions: L 18 %, CL 33 %, C 50 %, CR 67 %, R 82 % across; or exact x,y in percent (y up from the bottom).
- Keep every floating thing below 85 % height: the chapter title lives above it.
- Maps: a light yellow or sea-blue frame, land as lime blobs with a wobbly 3-unit outline, rivers as 3-unit blue lines,
  a red dashed route, a red X, a yellow outlined place label. Trace land shapes by eye from a public-domain map
  (OpenStreetMap or Wikimedia Commons; record the credit) and simplify to 10 to 30 points.
- Shot types by frequency: scene with acting figures; reaction close-up (XL) after every surprising fact; text card
  (white frame, one big date/number/name); labelled scene; diagram (cross-section layers, arrows, dashed distance,
  measure bars, before/after); symbol shot (one big X, question mark, check, hourglass); spectacle (explosion, meteor,
  flames filling the frame).

### Motion law

- One clause = one picture. Split the narration at commas and at every new noun, number, place, person or claim.
  Target 2 to 3 s per picture, 1 s punch pictures are fine, never more than ~4.5 s.
- A picture appears 0.06 s before the first word of its clause and stays until the next one: hard cut, no fades.
- Inside a picture, the only change allowed is a beat: an element appears (instantly, no pop) when its word is spoken.
  Use beats for the second half of a comparison, an X after "no crater", an arrow after "so".
- No line boil: the reference style is still pictures, so each picture is drawn once from its seed and held. The same
  seed per shot keeps re-renders identical.
- No camera moves, no easing, no tweening. Energy comes from cutting fast and from faces.
- One idea per picture: a clause with two nouns becomes two pictures or one picture plus a beat.
- Banned: stamps or boxed verdict words slammed on ("DENIED", "CASE CLOSED"), any note that the voice is synthetic,
  smooth vector motion, music.

### Words on screen

- Chapter header: the chapter title in CAPS, Comic Neue regular 24 units (48 px), black, centred, 20 units (40 px)
  from the top; white outline on dark sets (night, space, underwater, cave). It is on every frame of the chapter.
- Labels: 40 units (80 px) by default, 32 to 56 for variety. Red `#ff0000` for facts, numbers and warnings; yellow
  `#ffff00` for names, places and dates; blue or green only for science terms. Black outline width = max(1.5,
  size / 14) units on coloured text; black text has no outline.
- Cards: white frame, one label at 54 units (108 px), centred at 50 % across and 55 % up, red or yellow.
- Speech and thought bubbles: white wobbly ovals with a 3-unit outline, text 24 units black, no outline.
- Photo frames: silver border, caption 26 units red below.
- No running captions: the labels and the header are the text. (If the platform needs subtitles, add them as a
  separate subtitle track, not burned in.)

### Sound

- Voice only: one narrator, fast, about 210 words per minute, about 10 words per picture. Cut pauses between
  sentences to 0.22 s. If the voice must fit a target length, speed it up with a pitch-preserving tempo of at most
  1.15.
- No music, no room tone, no sound effects. Loudness: the cleaned voice normalised (source target -16 LUFS; the
  shipped mix tool lands near -14 LUFS, which is fine).

### Route 0: the shipped engine

This style ships with its own engine: `stickman` (runtime in `engines/stickman/` of the engines folder, its own skill folder in `engine-skills/stickman-explainer/`). When `node TOOLS/engine.mjs where` finds the engines, use this route for whole videos: the cast, sets, faces, fonts and finishing passes described in this file are already built. Read `guides/engines.md` first, then the engine skill folder's SKILL.md.

```
node TOOLS/engine.mjs new stickman my-video          # project from the engine's sample
node TOOLS/engine.mjs timeline my-video          # after captions.mjs: word cues for the engine
node TOOLS/engine.mjs frame my-video --t 1.5     # one still
node TOOLS/engine.mjs check my-video             # every frame drawn once, errors listed
node TOOLS/engine.mjs render my-video --audio out/mix.m4a
```

**Engine id:** `stickman` (paint-program stick figure explainer, 16:9 only: drawn at 960 x 540, doubled to 1920 x 1080
with hard pixels). Sample: `samples/stickman`. Runs on the host page: `engine.mjs frame / sheet / check / render`.

**project.json settings that matter**
- `format`: `landscape` (there is no vertical layout).
- `brand.color` (`#rrggbb`): becomes the `accent` colour of labels, number cards and text without `c=` (red when unset).
- `detail` (false), `web` (`{ "on": false }`): `web.on` only switches on the app's photo search; leave it off.
- `images`: `{ key: file }` under `assets/` for `photo <pos> img=<key>` (a framed picture with a caption).

**Read first (paths in the pack)**
1. `engine-skills/stickman-explainer/references/script.md` (the shot language: `>` lines, `set`, `cast`, positions, beats)
2. `engine-skills/stickman-explainer/references/catalog.md` (every pose, face, hat, held item, prop and backdrop name)
3. `engine-skills/stickman-explainer/references/style.md` (one clause = one picture, 2 to 3 s each; label colours)

**Scene shape:** a scene file calls `script(\`...\`)` from `'../engine.js'` once. Every `>` line holds its narration word
for word; the engine finds those words in `audio/timeline.json` and starts the picture 0.06 s before them (no times
in the scene). `@word` in front of a line makes it appear when that word is spoken.

**App-only steps in the skill docs, and what to use instead**
- `make_sprites` (people and animals drawn by an image service into `assets/sprites`): not available. Use the seed
  narrator that ships in `engines/stickman/sprites` (`cast narr`, 17 poses/faces: pointR, pointL, pointUp, talk,
  shrug, crossarms, crouch, stand, lie, and XL close-ups smug / confused / think / worried). Every other person, every
  animal and any pose the seed set lacks is drawn by the built-in procedural rig (clean, but not hand-drawn).
- `web_image` (photos from a picture library): put a public-domain picture in `assets/`, list it in `images`, credit it
  in the description. Or `photo <pos> set=sea prop=volcano` for a framed mini backdrop drawn in code.
- `check_preview` / `render_frames`: `engine.mjs check` and `engine.mjs frame --times a,b,c --scale 0.5` / `sheet`.
  Unknown names in a script are printed as engine messages with file:line.
- Voice timing: `captions.mjs` on the voice, then `engine.mjs timeline <dir>` writes `audio/timeline.json`.
- Sound: the style is voice only (no music, no effects). `mix.mjs --voice audio/voice.wav --lufs -16 --mux out/final.mp4`.

**What a user without any image service can and cannot do**
- Can: the full paint look (25 backdrops, 128 props, cards, labels, arrows, diagrams), the seed narrator in his
  17 sprite poses, every other figure from the procedural rig, real photos they supply themselves.
- Cannot: new hand-drawn sprites for their own cast (no make_sprites); those people stay procedural.

- Sound events: `node TOOLS/engine.mjs events <dir>` writes what the scenes scheduled to `out/events.json` and a draft
  `cues.engine.json` already mapped to the built-in sounds of `mix.mjs`; review it, then use it as `cues.json`.

**Limits hit**
- The engine loads sprites from `<project>/assets/sprites/`; the tool serves the seed sprites that ship with the engine
  from there automatically, and your own files in `<project>/assets/sprites/` win over them.
- `measure` is a vertical bar with no text; for a distance use `arrow ... len=` plus a `text` label.

### Route A: three.js

Draw each picture on a 960 x 540 offscreen 2D canvas, snap it to the palette, and blit it doubled onto `#film`.

1. `node TOOLS/new.mjs my-video --size 1920x1080 --fps 30 --dur 180`.
2. Put the voice in `my-video/audio/voice.wav` and the script in `script.txt`, then
   `node TOOLS/captions.mjs my-video --audio audio/voice.wav --script script.txt --max-words 3` (you use
   `words.json` only, for shot and beat timing).
3. Write the shot list as data in `shots.js`: `{ say: 'In 1932, the farmers', set: 'desert', title: 'THE BIRD WAR',
   items: [...], beats: [{ word: 'farmers', items: [...] }] }`. Find each shot's start by matching the first words of
   `say` in `words.json` in order; `t0 = firstWord.s - 0.06`. Leave no clause out and keep the order.
4. Load Comic Neue regular and bold from `assets/` in `FILM.ready`.
5. Drawing kit (snippet 1): `wob(points)`, `shape(points, fill)` = flood fill then a 3-unit black outline,
   `limb(a, b)` = 5-unit black segment, `oval`, `box`, `spray` (airbrush). Use a seeded PRNG reset per shot (seed =
   shot index x 7 + 1) so a picture is identical every time it is drawn.
6. Rig (snippet 2): nested transforms per bone, angles from pose tables, head and face drawn last except for poses
   that touch the face.
7. Text: draw at 2 x on a small canvas, threshold alpha at 128 (snippet 3 does this for the whole picture anyway).
8. Kill anti-aliasing: after a picture is drawn, map every pixel to the nearest palette colour used in that picture
   (snippet 3). Canvas strokes are always anti-aliased; this pass makes them hard-edged like a paint program.
9. Cache: one ImageBitmap per (shot, beat count). `renderAt(t)` picks the active shot and beat and draws the cached
   picture with `imageSmoothingEnabled = false` at 2 x. Frames are cheap after the first.
10. Check: `node TOOLS/preview.mjs my-video --sheet 12`, then `--t` on any picture in doubt.
11. Mix voice only: `node TOOLS/mix.mjs my-video --voice audio/voice.wav` (no music, no cues), then
    `node TOOLS/render.mjs my-video --audio out/mix.m4a`.

Snippet 1, the mouse-drawn wobble and the fill-plus-outline:

```js
let seed = 1; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function wob(pts, amt = 1.2, step = 14, closed = true) {
  const out = [], n = closed ? pts.length : pts.length - 1;
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length], k = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / step));
    for (let j = 0; j < k; j++) out.push([a[0] + (b[0] - a[0]) * j / k + (rnd() - .5) * 2 * amt,
                                          a[1] + (b[1] - a[1]) * j / k + (rnd() - .5) * 2 * amt]);
  }
  if (!closed) out.push(pts[pts.length - 1]); return out;
}
function shape(g, pts, fill, line = 3, amt = 1.2) {     // g: 960x540 context with y flipped (setTransform(1,0,0,-1,0,540))
  const q = amt ? wob(pts, amt) : pts;
  g.beginPath(); q.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath();
  g.fillStyle = fill; g.fill();                          // the bucket fill
  if (line) { g.lineWidth = line; g.lineJoin = g.lineCap = 'round'; g.strokeStyle = '#000'; g.stroke(); }
  return q;
}
```

Snippet 2, a big-head figure from a pose table (angles in degrees, front view):

```js
const DIM = { R: 40, spine: 72, upper: 46, fore: 44, thigh: 48, shin: 46 };
function figure(g, x, y, s, pose, skin = '#ffffff', face = drawFace) {
  const D = Math.PI / 180, seg = (l) => { g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -l); g.stroke(); g.translate(0, -l); };
  g.save(); g.translate(x, y); g.scale(s, s); g.lineWidth = 5; g.lineCap = 'round'; g.strokeStyle = '#000';
  for (const k of ['L', 'R']) { g.save(); g.rotate(pose['thigh' + k] * D); seg(DIM.thigh); g.rotate(pose['shin' + k] * D); seg(DIM.shin); g.restore(); }
  g.beginPath(); g.moveTo(0, 0); g.lineTo(0, DIM.spine + 6); g.stroke();
  for (const k of ['L', 'R']) { g.save(); g.translate(0, DIM.spine - 3); g.rotate(pose['upper' + k] * D); seg(DIM.upper);
    g.rotate(pose['fore' + k] * D); seg(DIM.fore); g.restore(); }
  g.save(); g.translate(0, DIM.spine + 6);
  g.fillStyle = '#000'; g.beginPath(); g.arc(0, DIM.R, DIM.R + 2.5, 0, 7); g.fill();
  g.fillStyle = skin;  g.beginPath(); g.arc(0, DIM.R, DIM.R - 1.5, 0, 7); g.fill();
  face(g, DIM.R); g.restore(); g.restore();
}
// y-up context: 0 deg = limb hangs straight down, positive = counter-clockwise
// stand: { thighL: -12, shinL: 0, thighR: 12, shinR: 0, upperL: -25, foreL: -10, upperR: 25, foreR: 10 }
// cheer: upperL: -150, foreL: -10, upperR: 150, foreR: 10
```
(Wobble the head outline with `wob(circle points, 0.8)` instead of `arc` for the hand-made look.)

Snippet 3, palette snap (removes anti-aliasing) and the doubled blit:

```js
function snap(cv, pal) {                                 // pal: array of [r,g,b] used in this picture
  const g = cv.getContext('2d'), im = g.getImageData(0, 0, cv.width, cv.height), d = im.data;
  for (let i = 0; i < d.length; i += 4) {
    let best = 0, bd = 1e9;
    for (let j = 0; j < pal.length; j++) { const p = pal[j], e = (d[i] - p[0]) ** 2 + (d[i + 1] - p[1]) ** 2 + (d[i + 2] - p[2]) ** 2; if (e < bd) { bd = e; best = j; } }
    d[i] = pal[best][0]; d[i + 1] = pal[best][1]; d[i + 2] = pal[best][2]; d[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
}
// in renderAt: film.imageSmoothingEnabled = false; film.drawImage(cachedPicture, 0, 0, 1920, 1080);
```

### Route B: Blender MCP

Honest verdict: Blender is a poor fit. The style has no depth, no light and no motion, and Grease Pencil smooths
lines unless you fight it. It works if the user insists, because each picture is a single still:

1. Scene "PaintPictures": resolution 960 x 540, 100 %, render engine EEVEE, film filter size 0.0 px (closest to no
   anti-aliasing; check the name in your version), transparent off. Colour management **Standard**, look None:
   paint-program colours must come out exactly as their hex values.
2. Camera "Cam": Orthographic, ortho scale 9.6 (1 unit = 100 internal px), at (4.8, -10, 2.7) looking along +Y, so the
   frame spans x 0 to 9.6, z 0 to 5.4. World colour white, strength 1 (only for the background colour).
3. One Grease Pencil object per picture ("Pic_012"). Materials: one per palette colour, stroke and/or fill, solid,
   no texture. Stroke thickness: limbs 10 px at 960 wide, outlines 6 px (in Blender 4.3+ Grease Pencil v3 radius is in
   scene units: 0.025 units = 5 internal px wide; check the property name in your version).
4. Build strokes from Python with the same wobble as snippet 1 (subdivide every 0.14 units, jitter +-0.012); fill
   shapes with a fill material, outline strokes in black on top. Figures use the bone lengths from Cast x 0.01.
5. Text: Text objects with Comic Neue, Emission colour, a black copy enlarged with offset 0.02 behind for the outline.
6. Render each picture to `frames/pic_012.png` (one still per shot and per beat), then build the timeline with an
   ffmpeg concat list (`file pic_012.png` + `duration 2.34`), scale x 2 with `-vf scale=1920:1080:flags=neighbor`,
   and `node TOOLS/mix.mjs my-video --voice audio/voice.wav --mux out/blender.mp4`.

```python
import bpy, random
def wob(pts, amt=0.012, step=0.14, seed=7):
    random.seed(seed); out = []
    for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
        k = max(1, round(((x1 - x0) ** 2 + (z1 - z0) ** 2) ** 0.5 / step))
        for j in range(k):
            out.append((x0 + (x1 - x0) * j / k + random.uniform(-amt, amt), z0 + (z1 - z0) * j / k + random.uniform(-amt, amt)))
    return out
scene = bpy.context.scene
scene.render.resolution_x, scene.render.resolution_y = 960, 540
scene.view_settings.view_transform = 'Standard'
```

### Which route when

Route A, nearly always: the whole look is flat pixels, pictures are cached stills, and the palette snap gives the
real no-anti-aliasing edge. Route B only for a user who wants to hand-draw extra figures with a tablet in Grease
Pencil and export them as stills; even then, assemble the timeline and the voice with the tools.

### Shot cards

#### P13 Whole paint-program history video
- Makes: a complete 3 minute MS Paint stick-figure history explainer
- Route: three.js
- Settings: 1920x1080, 30 fps, 180 s, internal 960x540 doubled nearest-neighbour, no anti-aliasing, hard cuts, voice only

~~~text
Make a 3 minute landscape video (1920 x 1080, 30 fps) in a scribbly MS Paint stick-figure style about [TOPIC: the town that tried to move a whole church on log rollers].
Write a 600 to 640 word script in 3 chapters, fast and punchy, then record or synthesise one narrator at about 210 words per minute with pauses cut to 0.22 s.

Look:
Draw every picture at 960 x 540 and double it with nearest-neighbour to 1920 x 1080, no anti-aliasing, no gradients, no shading, no grain. Classic paint palette only: black #000000, white #ffffff, red #ff0000, yellow #ffff00, lime #00c000, sky #a0e0ff, gold #ffc000, brown #804000, tan #e0b070, gray #808080, navy #000080. Flat bucket fills with black wobbly outlines (3 px at 960 wide, points jittered up to 1.2 px every 14 px).

Cast:
Every figure is drawn in code: big round heads (radius 40 px at 960 wide, about the torso length), 5 px black stick limbs, no hands, eyes with pupils, brows and open mouths with a tongue. Define each person once by skin tone plus one or two accessories (an original mayor with a top hat and a moustache, a carpenter with a hard hat) and reuse them unchanged. A plain white-headed narrator for reactions.

Shots:
One clause = one new still picture, 2 to 3 s each, never longer than 4.5 s, cut 0.06 s before the clause's first word. Mix scenes with acting figures, XL reaction close-ups after every surprising fact, white date cards, a crude map with a red dashed route, a cross-section diagram, one symbol shot (a big question mark).

Words on screen:
The chapter title in caps at the top centre of every frame, 48 px black (white outline on dark sets). Labels in Comic Neue with a black outline: red for facts and numbers, yellow for names, places and dates. Nothing floats above 85 % height. No running captions.

Sound:
Voice only. No music, no sound effects.

Checks:
Show me one test frame at 2.0 s and a 12-frame sheet before the final render.
~~~

#### P14 Reaction close-up punchline
- Makes: a 3 s two-picture beat: a fact picture, then a huge shocked face
- Route: three.js
- Settings: 1920x1080, 30 fps, 3 s, internal 960x540, palette snap, hard cut

~~~text
Make a 3 second landscape beat (1920 x 1080, 30 fps) in the MS Paint stick-figure style for the line [LINE: "The bridge was finished in 1871. It had no river."].

Look:
Draw at 960 x 540, double with nearest-neighbour, no anti-aliasing: snap every pixel to the paint palette after drawing. Flat fills, black wobbly outlines 3 px, limbs 5 px (all at 960 wide). No shading, no gradients, no camera move.

Picture 1 (first clause, about 1.8 s):
Set: sky #a0e0ff with a lime #00c000 ground band whose wobbly top edge sits at 155 px from the bottom. A long brown #804000 wooden bridge with tan #e0b070 planks spans the middle over plain dry ground. A small original engineer figure with a yellow hard hat stands proudly on it, hands-on-hips pose, smug face. A yellow #ffff00 label "1871" with a black outline, 40 px at 960 wide, at 50 % across and 78 % up.

Picture 2 (second clause, hard cut 0.06 s before "It"):
An XL reaction close-up of the plain white-headed narrator: head radius 100 px at 960 wide, centred, head at 54 % up, shoulders and the top of the stick body visible, legs off-frame. Shock face: big eyes (radius 0.34 of the head) with small pupils, brows raised, open maroon #800000 mouth with a pink #ff8080 tongue, a blue #0080ff sweat drop beside the head. White background.

On both pictures:
The chapter title "THE DRY BRIDGE" in caps, 24 px at 960 wide, black, top centre, 20 px from the top. Nothing above 85 % height except the title.

Sound:
Voice only.

Checks:
Show one frame from each picture; confirm no grey anti-aliased edge pixels remain.
~~~

#### P15 Red route on a map
- Makes: a 6 s map sequence with a date card, a route and a labelled destination
- Route: three.js
- Settings: 1920x1080, 30 fps, 6 s, 3 pictures plus one beat, internal 960x540, hard cuts

~~~text
Make a 6 second landscape sequence (1920 x 1080, 30 fps) in the MS Paint stick-figure style for: [NARRATION: "In 1789, a crew of nine set off from the south coast, sailed for forty days, and landed on an island nobody had mapped."].

Look:
Everything drawn at 960 x 540 and doubled with nearest-neighbour; no anti-aliasing, flat fills, black wobbly outlines 3 px. Paint palette: sea #0060c0, light yellow #ffff80, lime #00c000, red #ff0000, yellow #ffff00, white, black.

Picture 1 ("In 1789,"): a date card: white background, "1789" centred at 50 % across and 55 % up, Comic Neue bold 54 px at 960 wide, yellow with a black outline.

Picture 2 ("a crew of nine set off from the south coast,"): sea set: sky top, sea #0060c0 up to 220 px with cyan wave ticks, a small brown boat with a white sail carrying nine tiny stick figures (size XS, scale 0.45), one wearing an original captain's hat.

Picture 3 ("sailed for forty days, and landed on an island nobody had mapped."): a crude map: light yellow #ffff80 frame with a wobbly black border, sea-blue water, two lime land blobs with wobbly black outlines (one big coast at the bottom left, one small island at the top right). A red dashed route of 5 px dashes curves from the coast to the island. Beat on "landed": a red X appears on the island. Beat on "nobody": a yellow outlined label "???" appears beside it, 40 px.

On all pictures:
Chapter title "THE LOST ISLAND" in caps, top centre, 24 px at 960 wide, white outline on the sea picture. Nothing floats above 85 % height. Cut 0.06 s before each clause's first word.

Sound:
Voice only, no music, no effects.

Checks:
Show one frame from each picture and one after each beat.
~~~

#### P16 Cross-section diagram picture
- Makes: a 5 s diagram picture explaining layers underground, with beats
- Route: either (better: three.js)
- Settings: 1920x1080, 30 fps, 5 s, one picture plus 2 beats, internal 960x540, palette snap

~~~text
Make a 5 second landscape picture (1920 x 1080, 30 fps) in the MS Paint stick-figure style for: [NARRATION: "Under the farm, there were three layers: soil, clay, and a pocket of salt water."].

Look:
Drawn at 960 x 540 and doubled with nearest-neighbour, no anti-aliasing (snap every pixel to the palette), flat bucket fills, black wobbly outlines 3 px, limbs 5 px. No shading, no gradients, no camera move.

Picture:
Top 30 % of the frame: sky #a0e0ff with a lime #00c000 ground strip, a small red barn and one original farmer stick figure (tan skin #e0a070, straw hat in gold #ffc000, holding a shovel) standing on the surface at 30 % across, scared face, looking down.
Below: a cross-section box 640 px wide (at 960 wide) with three stacked bands, each with a wobbly 3 px outline: soil in brown #804000 (top), clay in light brown #c08040 (middle), and a rounded pocket in blue #0080ff inside the bottom band of dark gray #404040. A black label column to the right of the bands, Comic Neue 22 px: "SOIL", "CLAY".
Beat on "salt": the blue pocket gets airbrush speckles in white (2 x 2 px squares, about 120 of them) and a label "SALT WATER" in blue with a black outline, 32 px. Beat on "pocket": a red arrow 5 px thick points from the farmer's feet down to the pocket.

Text:
Chapter title "THE SINKING FARM" in caps, top centre, 24 px at 960 wide, black. Keep everything else below 85 % height.

Sound:
Voice only.

Checks:
Show one frame before the beats and one after both beats; check that every label is readable and nothing overlaps the title.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| A skipped clause left the previous picture on screen far too long | Every clause gets a picture, in order; no picture longer than 4.5 s |
| Floating props crashed into the chapter title | Keep floating things below 85 % height |
| A line with two nouns crammed both into one picture | Split into two pictures, or bring the second noun in as a beat on its word |
| Items placed "at the hand" drifted off when the pose changed | Attach held items to the forearm end of the rig, with a black dot over the grip |
| Figures on a horse or a boat stood on the ground under it | Give riders and passengers explicit x,y positions (not ground-planted) |
| The same person looked different in two shots | Define each person once (skin, hat, hair, clothes) and reuse that definition all video |
| Text at 1 x came out as fat 2-pixel blobs after doubling | Draw text at 2 x and threshold alpha at 50 %; regular weight with a thin outline |
| Bold text with a thick outline merged letters into one shape | Regular weight; outline width max(1.5, size / 14) units |
| Smooth canvas strokes looked like vector art, not a paint program | Palette-snap every picture so no anti-aliased in-between pixels survive |
| Labels in random colours read as noise | Red for facts, numbers, warnings; yellow for names, places, dates; blue/green only for science terms |
| Surprising facts landed flat | Follow each with an XL reaction close-up (big face, shock or smug) |
| A long explanation stayed on one picture | Show it: cross-section, arrows, dashed distance line, before and after, a big X |
| Black title disappeared on night and space sets | Give the title a white outline on dark sets (night, space, underwater, cave) |
| A picture changed slightly each time it was rendered | Reset the seeded PRNG per shot; never use unseeded random |
| Music and whooshes made it feel like a different genre | Voice only; no beds, no effects |

### Ship check

- [ ] 12-frame sheet and a test frame at 2.0 s reviewed; each picture shows what its words say.
- [ ] Every clause of the script has its own picture, in order; none longer than 4.5 s (list picture durations).
- [ ] Median picture length 2 to 3 s; mean under 3.2 s.
- [ ] Each cut lands 0.06 s before the clause's first word (spot-check 5 against `words.json`).
- [ ] Zoom a frame to 400 %: every edge is a hard 2 x 2 pixel step, no grey anti-aliased pixels, only palette colours.
- [ ] Chapter title in caps on every frame, readable on every set.
- [ ] Nothing except the title above 85 % height; nothing cut by the frame edge by accident.
- [ ] Every recurring person looks identical in every shot.
- [ ] Labels follow the colour rule and every number matches the narration.
- [ ] At least one reaction close-up per surprising fact; one idea per picture.
- [ ] No stamp or verdict overlay, no note that the voice is synthetic.
- [ ] Audio is the voice only; loudness -16 to -14 LUFS; no music, no effects.
- [ ] Final file 1920 x 1080, 30 fps, duration within 0.1 s of the voice (ffprobe).
