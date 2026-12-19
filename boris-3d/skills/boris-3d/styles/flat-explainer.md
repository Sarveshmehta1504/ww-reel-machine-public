# S03. Flat explainer

Bright flat-vector science shorts: rounded shapes lit from one top-left light, one recurring main character with
follow-through, icons and diagrams that land on the spoken word, lines that draw on, particle bursts, soft dissolves
and word-highlight captions in a reserved band. Good for "why does X happen" science, health, money and psychology
explainers. Typical length 30 to 90 s in 9:16 (1080 x 1920), or 1 to 6 min in 16:9 (1920 x 1080). 8 to 14 scenes,
a new scene every 3 to 6 s, a visual event on nearly every spoken beat.
**Best route:** three.js harness with a plain 2D canvas (the look is pure flat vector; exact clipping and easing are
trivial in code and impossible to get as tight in Blender).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 9:16 (default for shorts) or 16:9; same rules, different layout constants |
| Master resolution | 1080 x 1920 or 1920 x 1080, drawn 1:1, no internal downscale |
| Frame rate | 30 fps (60 fps optional); everything animates on ones, never on twos |
| Coordinates used below | origin at frame centre, y up (convert to canvas: `cx = W/2 + x`, `cy = H/2 - y`) |
| Backgrounds (top to bottom gradient) | night `#0d0626 > #4c0a70`, sky `#2c5bff > #2aa8ff`, sunset `#ffb35c > #ff7a3d`, lemon `#fff0a8 > #ffdf7a`, indigo `#5b2bff > #3b10c9`, violet `#5a2fd6 > #3a1aa8`, ink `#0a0820 > #1a1440`, cell `#1a0b35 > #22104a`, mint `#8ff0cf > #2fd3a0`, rose `#ffb1d0 > #ff6fa8` |
| Meaning colours | yellow `#ffcd1a` (the hero substance / energy), mint `#1ee8a0` (good, working), pink `#ff4fa3` (warning), lilac `#a25cf0` (body, system), sky `#2aa8ff`, orange `#ff8a1c`, teal `#14b8b0`, magenta `#e21ee8` |
| Neutrals | ink `#1b1238` (text outline, eyes), night `#1c0f33`, plum `#2a0f52`, violet `#4a0a6e`, purple `#7b2cc7`, cream `#fff3c4`, white `#ffffff` |
| Character defaults | skin `#f6b48c`, skin shade `#e8986f`, mouth `#9b2c46`, cheeks `#ff8f9e` |
| Shading | one light, top-left. Shade colour = base x 0.8 (multiply toward black), highlight = base mixed 35 % toward white. Lit area = form intersected with the form shifted 4 to 7 px toward the top-left; everything else of the form shows the shade |
| Strokes | no outlines on shapes. Connector lines 8 to 14 px with round caps, flat (no shading below 14 px width) |
| Fonts | Inter 800 (titles, captions, tags) and Inter 600 (small labels), open licence, loaded locally; any similar geometric open-licence sans |
| Camera | orthographic, no perspective. Slow push-in of 5 % over each shot (inOutSine) toward a focus point (default 0, +150 vertical / 0, +90 landscape) plus a 3 % punch-in that eases out over 0.4 s after each cut |
| Lights | none (flat fills); the "light" is the cut shading |
| Shadows | contact shadow under every standing thing: black ellipse, opacity 0.18, height = 16 % of width |
| Depth | 5 barely visible soft discs per background (opacity 0.025 on dark grounds, 0.04 on light) plus 22 drifting dust dots (radius 2 to 5 px, opacity 0.4, 3 lilac to 1 yellow) on dark grounds |
| Post | monochrome grain, alpha 0.07, new pattern every frame (seeded); neutral black vignette, alpha 0.16 max, smoothstep from 0.55 to 1.1 of the half-diagonal. Never above 0.16: it turns warm corners brown |
| Shot length | 3 to 6 s per scene, several shots per scene allowed; never a hold > 1 s without secondary motion |
| Transitions | dissolve 0.42 s centred on the cut, with a small drift and a soft diagonal sweep from the top-left; slides (`left/right/up`) only when the idea is "next"; hard cut only when an object carries over exactly |

### Cast

One MAIN character stars in the whole video and is never redesigned. Build them from rounded primitives in a
skeleton of nested groups. Proportions at scale 1 (pixels, hips at 0,0, y up):

- Legs: hip joints at x = +-32, y = 6. Thigh 92 px, shin 88 px, capsule width 54 px. Shoe: rounded rect 84 x 36,
  radius 18, offset 12 px forward. Feet sit 205 px below the hips.
- Torso: capsule 188 x 214 centred at (0, 98); shoulders at y ~190; hem at y ~0.
- Arms: shoulders at (+-86, 172). Upper arm 86 px, forearm 80 px, capsule width 44. Hand: circle r 27 (or a designed
  hand: palm plus fingers on one edge, thumb in front on the other). The BACK arm is drawn behind the torso so a raised
  arm never crosses the face.
- Head group at y 214: head circle centre (0, 104), r 104; ears at (+-102, 98) r 20 in skin shade; neck at (0, 4).
  Total height about 630 px; width 300 to 500 px.
- Face group (moves with the look direction, +-10 px): eyes at (+-40, 2) r 15 with a white catchlight r 5 at (+5, +6);
  brows 28 x 9 sticks at y 35; mouth from y -16 to -52. Brows live at head-space y 128 to 138: nothing may cover them.
- Expressions: eyes `open | half | shut | happy (upward arc)`; mouths `smile (arc r 18, 7 px) | flat (26 x 8) | o (r 11) |
  grin (filled D shape) | frown`; brow -1 worried (inner ends up) to +1 determined (rotate each brow by 0.28 x brow rad).
- Example original character: "Wren", plum crop hair `#2e1f3a`, mint hoodie `#1ee8a0` (shade side x 0.8), navy trousers
  `#2b3990`, ink shoes `#1b1238`, round glasses. 3 to 4 body colours, readable on night, sky, sunset and mint.
- Background people: same rig, a different hair shape AND a different top colour from the main character
  (skins, tops and hair from a seeded pick). Build width 0.94 to 1.06, head 0.97 to 1.03, legs 0.95 to 1.05.
- Friendly by default: neutral brows, smile. Things that come FROM the character (thought dots, sweat) are drawn
  BEFORE the character so they emerge from behind it.
- Never: a sad default face, a redesign mid-video, swapping in another lead, hands that are just blobs when they
  hold something, a character without a ground line or shadow.

### Stages

- Layer order: background gradient, depth discs, dust, ground band, contact shadows, actors, labels, (overlay)
  captions, grain, vignette.
- Vertical layout: ground line at y -420 (72 % down the frame). Caption band y -520 to -700 (77 % to 86 % down):
  nothing but ground or background may sit in it while a caption is on. Content zone y -420 to +880, visual centroid
  around +120 to +200. Edge margin >= 40 px AFTER the 5 % push.
- Landscape layout: ground line y -300 (78 % down). Caption band y -380 to -490 (85 % to 95 % down). Content zone
  x -960 to 960, y -300 to 480. Compose side by side: character on one third, the idea on the other two.
- Ground: a flat band below the ground line, 560 px tall, with a 14 px lighter edge stripe (base mixed 25 % to white).
- Fill: a steady frame uses >= 15 % of the content zone. One big subject (400 to 700 px) beats three small ones.
  Icons >= 110 px, labels >= 44 px.
- Dark grounds (night, ink, cell, violet, indigo) for "inside" (body, mind, machine); sky for everyday life; sunset,
  lemon, rose for urgency or distraction. 4 to 5 colours per scene.
- Typical sets: a kitchen counter, a bedroom with a moon window, a cell field, a skyline of 5 to 7 rounded blocks.

### Motion law

- Every spoken beat gets a visual event at the word's start time (from `words.json`). Look up words by text near an
  approximate time; never hand-type seconds.
- Entrances: `pop` (default: scale from 0 with outBack overshoot s = 2.2 over 0.26 s, peak at ~0.15 s), `rise`
  (from 70 px below, outBack 1.5, opacity in over the first half), `grow` (outBack 1.4), `wipe` for labels
  (left-to-right reveal), `slide` (outBack 1.25). Exit pop = inCubic shrink over 0.09 s.
- Lines draw on over 0.22 s (outCubic), the end cap pops when it lands, and the thing it points to appears AFTER.
- Characters: anticipation, action, settle. A jump is crouch, stretch, airborne, squash, settle, with squash pivoting
  at the feet. Pose changes blend through an eased weight over 0.25 to 0.4 s, never a switch.
- Follow-through: evaluate the pose at t and at t - 0.08 s; forearm angle += 0.7 x (difference of the upper-arm
  angle). Hair tufts and buns swing by 0.3 x tanh(head-turn speed), capped near 17 degrees, plus 0.03 rad x
  sin(2.3 t). Breathing: head up 3 px and torso scale-y +1.2 % on sin(2.3 t).
- Blink: every 3.4 s (seeded offset per character), open, half, shut, half, open, 0.033 s each. Mouth swap: old mouth
  shrinks out over 0.06 s, new one grows in with overshoot over 0.1 s. Eyes changing open to happy pass through shut
  for 3 frames.
- Particles are actors: 6 to 10 big particles (r 18 to 30) on purposeful paths; a burst = 14 dotted rays plus 4 dots
  from radius 150 to 330 px over 1 s. Never 30 tiny random ones.
- Colour changes spread from their cause (a second-colour copy grows from the contact point); never a global swap.
- Carriers across cuts: dots converge where the next object appears, or a diagram stays put across two shots.
- Loops use sin/cos only; a modulo on a position is a bug. Holds > 1 s get a float (+-6 px, 0.5 Hz), a pulse or a blink.
- Text holds >= 1.5 s after it settles. A camera push lasts >= 2.5 s.
- Banned: snaps (`t > X ? A : B` on a pose, face, colour or position), stamps or verdict plates slammed on
  ("DENIED", "CASE CLOSED"), any note that the voice is synthetic, motion that contradicts the narration.

### Words on screen

- Captions: Inter 800, 56 px, white `#ffffff` with a 7 px `#1b1238` outline; the spoken word turns yellow `#ffd23d`
  (fade 0.08 s in and out, lifts 4 px, scales to 1.06). 1 to 3 words per card; break at a pause > 0.22 s, after
  punctuation, or when the card would pass 24 characters (vertical) / 34 (landscape).
- Card motion: appears 0.03 s before its first word, scales 0.9 to 1.0 (outBack 2) and rises 14 px over 0.15 s;
  shrinks to fit if wider than W - 180 px (vertical) or W - 320 px (landscape).
- Position: centred in the band, 82 % down (vertical, y 1570 from top) or 90 % down (landscape, y 975 from top).
- Titles: Inter 800, 90 to 120 px, centred, every line the same size, max width 920 px (vertical) / 1500 px
  (landscape), placed at y +640 (vertical) or +400 (landscape), never in a corner. Hide captions during a title
  card whose words are the narration.
- Tags: pill labels 44 to 56 px text, padding 28 x 14 px, a 10 px darker "thickness" slab under the pill; always
  enter with a wipe.
- Every number and fact on screen matches the narration word for word.

### Sound

- Voice: one warm, curious narrator, about 150 to 170 words per minute (our choice; the source does not fix it).
- SFX on events (keep it sparse: on a 12-item grid keep the first and last pop only): pop or grow entrance = `pop`;
  wipe and line landing = `click`; slide = `whoosh` at -8 dB; dissolve = soft `whoosh` at -8 dB placed 0.2 s before
  the cut; burst = `riser` at -6 dB; clock and counting = `tick`; a coin or reward = `ding`.
- Music: one plucked "curious" bed around 100 bpm under the whole video, sitting about 30 to 33 dB below full scale,
  ducked under the voice. Darker "tense" bed only for risk sections. Optional room tone 48 dB down.
- Loudness: the source normalises to -16 LUFS; the shipped mix tool lands near -14 LUFS, which is fine for shorts.

### Route 0: the shipped engine

This style ships with its own engine: `flat` (runtime in `engines/flat/` of the engines folder, its own skill folder in `engine-skills/flat-explainer-video/`). When `node TOOLS/engine.mjs where` finds the engines, use this route for whole videos: the cast, sets, faces, fonts and finishing passes described in this file are already built. Read `guides/engines.md` first, then the engine skill folder's SKILL.md.

```
node TOOLS/engine.mjs new flat my-video          # project from the engine's sample
node TOOLS/engine.mjs timeline my-video          # after captions.mjs: word cues for the engine
node TOOLS/engine.mjs frame my-video --t 1.5     # one still
node TOOLS/engine.mjs check my-video             # every frame drawn once, errors listed
node TOOLS/engine.mjs render my-video --audio out/mix.m4a
```



### Route A: three.js

The look is flat 2D, so Route A draws on a 2D canvas (`#film`) inside the K1 harness. No WebGL needed.

1. `node TOOLS/new.mjs my-video --size 1080x1920 --fps 30 --dur 40` (use `--size 1920x1080` for landscape).
2. Voice to `my-video/audio/voice.wav`, script to `script.txt`, then
   `node TOOLS/captions.mjs my-video --audio audio/voice.wav --script script.txt --max-words 3`.
   Load `words.json` and `captions.json` in `FILM.ready` together with `document.fonts.load('800 56px Inter')`
   and `600 44px Inter` from `assets/`.
3. In `shots.js` keep a list of shots `{ t0, t1, build(), draw(ctx, t) }`. Build seeded data once (positions,
   dust, looks); `renderAt(t)` finds the active shot(s), draws each into an offscreen canvas, and composites. During
   the 0.42 s dissolve draw the outgoing shot, then the incoming one with alpha `outCubic(k)` and a 20 px drift.
4. Camera: per shot `z = (1 + 0.05 * inOutSine(k)) * (1 + 0.03 * (1 - outCubic(seg(t, t0, t0 + 0.4))))`; apply as
   `ctx.translate(fx, fy); ctx.scale(z, z); ctx.translate(-fx, -fy)` around the focus point. Captions, grain and
   vignette are drawn AFTER, outside the camera.
5. Every solid element = a union of convex pieces (capsules, circles, polygons) drawn with the cut-shading helper
   below. Strokes under 14 px stay flat. Features (eyes, screens, doors) are clipped inside their parent's form.
6. Character = nested `save/translate/rotate` per bone (hips, thigh, shin, foot; shoulder, upper arm, forearm,
   hand; head; face). Poses are joint angle tables; blend with an eased weight; never spread a partial pose (always
   start from the full rest pose so no key is undefined).
7. Prove every new element alone at ~600 px on its real background with `node TOOLS/preview.mjs my-video --t <s>`
   (a temporary test shot) before any scene uses it.
8. Captions: draw the card for the current `captions.json` entry with the rules in Words on screen (snippet 3).
9. Finish: 4 grain tiles built once from a seeded PRNG (1-bit black/white noise, alpha 0.07), pick tile
   `floor(t * 60) % 4` and a seeded offset each frame; vignette as a radial gradient, black at alpha 0 at 55 % of the
   half-diagonal to 0.16 at 110 %.
10. Write `cues.json` from the same event list the shots use (`{ t, sfx, gain }`), then
    `node TOOLS/mix.mjs my-video --voice audio/voice.wav --music audio/music.mp3 --cues cues.json` (music: a CC0 or
    self-made plucked loop) and `node TOOLS/render.mjs my-video --audio out/mix.m4a`.

Snippet 1, shading cut from the outline (light top-left; canvas y is down, so "toward top-left" is -s, -s):

```js
function shaded(ctx, pieces, base, s = 6) {           // pieces: array of convex point lists [[x,y],...]
  const path = new Path2D();
  for (const p of pieces) { path.moveTo(...p[0]); p.slice(1).forEach(q => path.lineTo(...q)); path.closePath(); }
  ctx.save(); ctx.clip(path);                          // nothing below can leave the form
  ctx.fillStyle = mul(base, 0.8); ctx.fill(path);       // whole form in shade
  ctx.translate(-s, -s); ctx.fillStyle = base; ctx.fill(path);   // lit part = form AND shifted form
  ctx.restore();
}
const mul = (hex, k) => '#' + [1, 3, 5].map(i => Math.round(parseInt(hex.slice(i, i + 2), 16) * k)
  .toString(16).padStart(2, '0')).join('');
```

Snippet 2, timing on words and the pop:

```js
const seg = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const outBack = (k, s = 1.9) => 1 + (s + 1) * (k - 1) ** 3 + s * (k - 1) ** 2;
const cue = (word, near) => WORDS.filter(w => w.w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, '') === word)
  .sort((a, b) => Math.abs(a.s - near) - Math.abs(b.s - near))[0]?.s ?? near;
const pop = (t, t0, d = 0.26) => t < t0 ? 0 : outBack(seg(t, t0, t0 + d), 2.2);   // scale factor
// use: const k = pop(t, cue('dopamine', 4.2)); if (k > 0) { ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ... }
```

Snippet 3, caption card with the spoken word highlighted:

```js
function caption(ctx, t, y) {
  const c = CAPS.find(c => t >= c.start - 0.03 && t < c.end + 0.5); if (!c) return;
  ctx.font = '800 56px Inter'; ctx.lineJoin = 'round'; ctx.textBaseline = 'middle';
  const sp = 15, ws = c.words.map(w => ctx.measureText(w.w).width), tot = ws.reduce((a, b) => a + b) + sp * (ws.length - 1);
  const k = seg(t, c.start - 0.03, c.start + 0.15), fit = Math.min(1, (FILM.width - 180) / tot);
  ctx.save(); ctx.translate(FILM.width / 2, y + 14 * (1 - (1 - (1 - k) ** 3)));
  ctx.scale((0.9 + 0.1 * outBack(k, 2)) * fit, (0.9 + 0.1 * outBack(k, 2)) * fit);
  let x = -tot / 2;
  c.words.forEach((w, i) => {
    const next = c.words[i + 1]?.s ?? c.end + 0.5;
    const a = seg(t, w.s - 0.02, w.s + 0.06) * (1 - seg(t, next - 0.02, next + 0.06));
    ctx.lineWidth = 14; ctx.strokeStyle = '#1b1238'; ctx.strokeText(w.w, x, -4 * a);
    ctx.fillStyle = a > 0.5 ? '#ffd23d' : '#ffffff'; ctx.fillText(w.w, x, -4 * a);
    x += ws[i] + sp;
  });
  ctx.restore();
}
```
(`textAlign = 'left'`; a 7 px outline needs `lineWidth = 14` because half the stroke sits under the fill. For a smoother
highlight, draw the white word, then the yellow word on top with `globalAlpha = a`.)

### Route B: Blender MCP

Blender can do this look, but every pop, wipe and cut-shading band is more work than in code. Shortest workable recipe:

1. New scene "FlatShort". Resolution 1080 x 1920 (or 1920 x 1080), 100 %, 30 fps. Render engine EEVEE (no lighting is
   needed; Workbench also works for previews). Colour management view transform **Standard** (AgX or Filmic would
   wash the hex palette out), look None, exposure 0, gamma 1.
2. Camera "Cam": type Orthographic, ortho scale 19.2 for landscape (1 unit = 100 px) or 19.2 with sensor fit
   Vertical for 9:16; at (0, -10, 0) looking down +Y, or top-down at z 10. Keyframe the 5 % push as ortho scale x
   0.952 over each shot with Sine easing.
3. World colour black, strength 0. Backgrounds = a plane with a two-stop vertical gradient (Texture Coordinate >
   Separate XYZ > Color Ramp > Emission strength 1).
4. Every shape is a curve or mesh with an Emission shader (strength 1, colour from the palette). Cut shading: duplicate
   the form ("Pill_Shade", colour x 0.8, behind), and on the lit copy use a Boolean INTERSECT with a copy shifted
   -0.06 x / +0.06 z (6 px toward top-left). Keep 1 unit = 100 px so labels >= 0.44 units tall.
5. Text: Text objects with Inter 800 loaded from a local file, extrude 0, Emission white; outlines = a second text
   object with offset 0.07 in ink `#1b1238` behind it.
6. Character: an armature (hips, spine, head, arm and leg chains) with capsule meshes parented with bone parenting;
   pose with keyframes, F-curve interpolation Back (overshoot) for pops, Bezier ease for poses. Follow-through: add a
   Damped Track or just offset the forearm keys 2 to 3 frames later than the upper arm.
7. Pops: scale keyframes 0 > 1.12 > 1.0 at frames 0, 5, 8 from the word's frame (`round(word.s * 30)`).
8. Grain and vignette in the compositor: Ellipse Mask (width 1.1, height 0.62 for 9:16) > Blur 200 > Mix Multiply at
   factor 0.16 for the vignette; a Noise texture (scale 600) at factor 0.07 for grain (check node names in your
   version; the compositor node set changed in Blender 5).
9. Render PNG frames to `my-video/frames/`, encode to an mp4 with ffmpeg, then
   `node TOOLS/mix.mjs my-video --voice audio/voice.wav --music audio/music.mp3 --cues cues.json --mux out/blender.mp4`.
   Burn captions afterwards with the overlay page (see K4); do not build 200 caption text objects.

```python
import bpy
def flat_mat(name, hexcol):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    rgb = [int(hexcol[i:i+2], 16) / 255 for i in (1, 3, 5)]
    e.inputs['Color'].default_value = (*[c ** 2.2 for c in rgb], 1)   # sRGB hex -> linear
    e.inputs['Strength'].default_value = 1.0
    nt.links.new(e.outputs[0], o.inputs[0]); return m
bpy.context.scene.view_settings.view_transform = 'Standard'
yellow = flat_mat('Hero_Yellow', '#ffcd1a'); yellow_shade = flat_mat('Hero_Yellow_Shade', '#cca414')
```

### Which route when

Pick Route A for almost every flat short: exact clipping for the cut shading, word-timed pops in one line each, and
the preview sheet makes snap checks cheap. Pick Route B only if the user already has a rigged Blender character or
wants the shapes to turn in 3D for a moment (a cell that rotates, a phone that flips); even then, do captions and the
mix with the tools.

### Shot cards

#### P09 Whole flat science short
- Makes: a complete 40 s vertical flat-vector explainer with a recurring character
- Route: three.js
- Settings: 1080x1920, 30 fps, 40 s, no internal downscale, cut shading top-left, grain 0.07, vignette 0.16, dissolve 0.42 s

~~~text
Make a 40 second vertical (1080 x 1920, 30 fps) flat-vector science explainer about [TOPIC: why your ears pop on a plane].
Write a 95 to 110 word script, voice it, and time every word.

Look:
Flat rounded shapes, no outlines, one light from the top-left: every solid shape has its shade (base colour x 0.8) cut from its own outline and a lit part shifted 6 px toward the top-left. Backgrounds are vertical gradients: sky #2c5bff to #2aa8ff for everyday scenes, night #0d0626 to #4c0a70 for "inside the body". One colour per idea for the whole video: yellow #ffcd1a = air pressure, mint #1ee8a0 = balanced, pink #ff4fa3 = discomfort. Fine monochrome grain at 0.07 and a vignette no stronger than 0.16.

Cast:
One original main character, "Wren": plum crop hair #2e1f3a, mint hoodie #1ee8a0, navy trousers #2b3990, round glasses, head circle r 104 px on a 630 px tall body, eyes r 15 with white catchlights. Wren stars in every scene and never changes design. Friendly neutral face by default.

Scenes:
8 to 10 scenes, a new one every 3 to 6 s, each one idea. Include: Wren in a plane seat, a cutaway ear (inner ear as a lilac chamber, the tube as a pipe), yellow air dots pushing on the eardrum, a swallow that opens the tube, a mint burst when pressure balances.

Motion:
Every spoken beat gets a visual event on its word. Objects pop in with an overshoot over 0.26 s, labels wipe in, lines draw on in 0.22 s. Wren blinks every 3.4 s, breathes, forearms trail. Poses and faces blend over 0.25 to 0.4 s, never snap. Dissolve every cut over 0.42 s, slow 5 % push-in per shot.

Words on screen:
Inter 800 captions, 56 px, white with a 7 px #1b1238 outline, 1 to 3 words per card, the spoken word in #ffd23d, centred 82 % down the frame. Nothing else enters that band. Labels at least 44 px, one centred title of 100 px.

Sound:
Pop on entrances, click on landing lines, soft whoosh on dissolves, a light plucked music bed about 30 dB under the voice.

Checks:
Show me one test frame at 2.0 s and a 12-frame sheet before the final render.
~~~

#### P10 Character jump with follow-through
- Makes: a 6 s shot of the main character jumping for joy with anticipation, squash and settle
- Route: three.js
- Settings: 1080x1920, 30 fps, 6 s, sky background, ground at 72 % down, captions on

~~~text
Make a 6 second vertical shot (1080 x 1920, 30 fps) of the main character celebrating on the word [WORD: "finally"].

Look:
Flat vector, no outlines, light from the top-left with shading cut from each shape's outline (shade = colour x 0.8, lit part offset 6 px up-left). Background gradient #2c5bff to #2aa8ff, ground band #1f6fd8 below a line 72 % down the frame with a 14 px lighter edge stripe. Soft contact shadow under the feet: black ellipse at 0.18 opacity, 300 px wide, 48 px tall, shrinking to 70 % while airborne.

Cast:
One original character, "Wren": plum crop hair #2e1f3a, mint hoodie #1ee8a0, navy trousers #2b3990, ink shoes #1b1238, skin #f6b48c with shade #e8986f. Head r 104 px, thigh 92 px, shin 88 px, upper arm 86 px, forearm 80 px. Stand Wren in the centre, scale 1.1.

Motion:
0 to 1.5 s: idle, breathing (head 3 px up and down at 2.3 rad/s), one blink (open, half, shut, half, open, 0.033 s each).
On the word: crouch 0.18 s (knees bend, body drops 30 px, squash to 1.08 x 0.92 pivoting at the feet), stretch to 0.92 x 1.1 on take-off, rise 160 px with ease-out, arms swing up into a cheer, then fall, squash on landing for 0.08 s, settle with one small overshoot.
Forearms trail the upper arms (follow-through); the hair tuft swings by up to 17 degrees and settles. Face goes from smile to happy eyes and a big grin through 3 frames of shut eyes. A burst of 14 dotted yellow #ffcd1a rays and 4 dots expands from 150 to 330 px around the head at the top of the jump.

Words on screen:
Captions in the band 77 % to 86 % down: Inter 800 56 px, white with 7 px #1b1238 outline, spoken word #ffd23d. Nothing else in that band.

Sound:
Pop at take-off, a riser on the burst, a soft thud on landing.

Checks:
Show four consecutive frames around the landing (0.033 s apart) to prove nothing snaps, then one frame at 2.0 s.
~~~

#### P11 Hub of icons landing
- Makes: an 8 s hub-and-spoke diagram where icons land on the words that name them
- Route: three.js
- Settings: 1920x1080, 30 fps, 8 s, night background, lines draw on 0.22 s, 5 icon badges

~~~text
Make an 8 second landscape shot (1920 x 1080, 30 fps) where a central idea connects to five causes as the narrator names them: [NARRATION: "Sleep depends on light, food, screens, stress and exercise."].

Look:
Flat vector on a night gradient #0d0626 to #4c0a70 with 5 barely visible soft discs and 22 slow dust dots (radius 2 to 5 px, opacity 0.4). Light from the top-left: every badge is a circle with its shade (colour x 0.8) and a lit part shifted 6 px up-left, cut from the outline. Grain 0.07, vignette 0.16.

Scene:
Centre: a large moon badge, ring radius 170 px, ring 18 px wide in lilac #a25cf0, filled with plum #2a0f52, a cream #fff3c4 crescent moon icon inside, at the left-centre third of the frame (x 760, y 540). Five smaller badges (radius 95 px) on an arc to the right and around: sun (yellow #ffcd1a), plate (orange #ff8a1c), phone (sky #2aa8ff), storm cloud (pink #ff4fa3), dumbbell (mint #1ee8a0). Icons at least 110 px. Each badge gets a 48 px Inter 800 tag under it.

Motion:
The moon badge pops in at the start (overshoot, 0.26 s). For each cause, on its word: a 10 px connector line draws from the moon to the badge position in 0.22 s, its round cap pops on landing, then the badge pops in, then the tag wipes in left to right. Once all five are in, each badge floats +-6 px on a slow sine, offset per badge. On "exercise", the moon ring pulses to 1.08 and back.

Words on screen:
Tags in white on the badge colour, 48 px. Captions at the bottom band (85 % to 95 % down): Inter 800 56 px, white with a 7 px #1b1238 outline, 1 to 3 words, the spoken word in #ffd23d. Keep every badge and tag above that band and 40 px from the edges.

Sound:
A click as each line lands, a pop per badge but silence the middle three, a calm plucked bed under the voice.

Checks:
Show one frame right after the last tag lands and one at 2.0 s before rendering.
~~~

#### P12 Inside the cell cutaway
- Makes: a 10 s inside-the-body shot where a colour change spreads from its cause
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 10 s, cell background, colour spread from contact point, 8 particle actors

~~~text
Make a 10 second vertical shot (1080 x 1920, 30 fps) inside the body showing [IDEA: insulin unlocking a cell so sugar can enter].

Look:
Flat vector, dark cell background gradient #1a0b35 to #22104a with drifting dust. No outlines. Light from the top-left; shading cut from each shape's outline (shade = colour x 0.8, lit part offset 6 px up-left). Meaning colours for the whole shot: yellow #ffcd1a = sugar, mint #1ee8a0 = the key messenger, lilac #a25cf0 = the cell. Never fade a warm colour over the dark ground; glows are opaque lighter tints of the background.

Scene:
A large lilac cell, 620 px wide, its wall a 26 px thick capsule ring, centred at 45 % down the frame. On its wall, a closed door shape in pink #ff4fa3. Eight yellow sugar balls (radius 26 px, each with a bottom-right crescent shade and a small white highlight dot) wait outside, above the cell. One mint key shape (120 px) floats in from the left.

Motion:
On "insulin": the key slides in from off-frame left with an overshoot and docks on the door. On "unlocking": the door colour changes to mint, but as a spread: a mint copy grows from the docking point outward over 0.4 s; no global swap. The door swings open (rotate 70 degrees about its hinge, ease out 0.35 s). On "sugar": the eight balls travel one by one (0.08 s apart) along curved paths through the door into the cell, each easing out over 0.6 s, and settle into a slow orbit inside (sine motion, no jumps). The cell pulses once to 1.04.

Words on screen:
One 52 px Inter 800 tag "insulin" wiping in beside the key. Captions in the band 77 % to 86 % down: 56 px, white with a 7 px #1b1238 outline, spoken word #ffd23d. Nothing in that band.

Sound:
Whoosh as the key slides, a click as it docks, soft ticks for the first and last sugar ball only.

Checks:
Show 4 consecutive frames across the colour spread to prove it grows from the dock and does not swap, then one frame at 2.0 s.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| The previous scene just vanished at a cut | Every cut is a 0.42 s dissolve unless an object carries over exactly |
| A face jumped straight to the next expression | Blink and mouth changes go through in-betweens (half, shut; old mouth out 0.06 s, new in 0.1 s); head turns ease over 0.25 to 0.4 s |
| Particles appeared out of thin air on top of the head | Things that come FROM an object are drawn before it and start hidden behind it; decide layer order per scene |
| A container leaked where there was no hole | Show a hole below the fluid line, drops fall under gravity, land and leave a puddle |
| A "ZzZ" loop jumped back to its first frame | Loops use sin/cos or fade at the wrap; never a modulo on a position |
| Hands read as blobs when holding things | Design the hand: palm, fingers on one edge, thumb in front on the other |
| Objects "just changed colour" | Grow a second-colour copy from the cause (binding site, contact point) |
| A jump looked like frames switching | Continuous weights: crouch, stretch, airborne, squash, settle; squash pivots at the feet |
| Pill shading spilled outside the pill | Shading is always the form clipped to itself (snippet 1); never a loose strip laid on top |
| Captions collided with content in 10 of 14 scenes | Reserve the band (77 % to 86 % down vertical, 85 % to 95 % landscape); nothing but ground in it |
| Labels at 26 to 34 px were unreadable on a phone | Labels >= 44 px, icons >= 110 px, titles 90 to 120 px |
| Everything crowded in the top half | Use the whole content column; visual centroid around +150 px above centre |
| The character looked sad by default | Neutral brows, smile as the default face |
| 1 to 3 s holds with nothing moving | Secondary motion on every hold: blink, breathe, float, pulse |
| A burst flew AWAY from the brain on "the brain uses it" | Motion must say what the narration says: dots flow INTO the brain |
| 30 identical particles raining read as noise | 6 to 10 big actors on deliberate paths |
| A highlight ring stayed on the old item after focus moved | When focus moves, move or remove every indicator tied to it |
| Translucent yellow halos over purple went brown; a 0.32 vignette browned orange corners | Opaque lighter tints for glows; vignette <= 0.16 |
| A clock with both hands on 12 read as one hand | Clocks show 10:10 |
| A partial pose blend returned undefined keys and the head vanished | Always blend from the full rest pose; check frames around every pose change |

### Ship check

- [ ] Test frame at 2.0 s and a 12-frame sheet reviewed before the full render.
- [ ] Every element proven alone at ~600 px: no shade, highlight or detail outside its form.
- [ ] Shading everywhere: shade bottom-right, lit top-left, offset 4 to 7 px, same on neighbours.
- [ ] No pixel of content inside the caption band while a caption is on (check 3 frames per scene).
- [ ] Nothing within 40 px of the frame edge after the 5 % push.
- [ ] Labels >= 44 px, icons >= 110 px, titles 90 to 120 px, centred.
- [ ] Each steady frame fills >= 15 % of the content zone, unless emptiness is the idea.
- [ ] 4 consecutive frames (0.033 s apart) around every pose, face, colour change and cut: no snaps.
- [ ] Every scene change is a dissolve or a deliberate carry-over; no hold > 1 s without motion.
- [ ] The main character looks identical in every scene and has a contact shadow on every ground.
- [ ] Every on-screen fact and number matches the narration exactly.
- [ ] Each visual event starts within 0.1 s of its word (spot-check 5 events against `words.json`).
- [ ] Vignette <= 0.16, grain about 0.07, no brown mud from warm-over-cool transparency.
- [ ] No stamp or verdict overlay, no note that the voice is synthetic.
- [ ] Final file: correct size and fps (ffprobe), duration within 0.1 s of the voice, loudness -16 to -14 LUFS.
