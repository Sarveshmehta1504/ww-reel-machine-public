# S14. Editorial mind reel (monochrome kinetic print)

A 9:16 reel that looks like a printed magazine plate come alive: monochrome paper worlds and dark worlds, halftone and grain, one huge condensed hero word per phrase landing exactly on the voice over a small italic serif lead-in, a magazine HUD in the corners, and procedural hero assets (an anatomical brain, an eye, a backlit silhouette card, a spotlight cone, a tactical board) drawn entirely in code. Scenes join with zoom-throughs, dives into an object and rack-ins. Good for motivational, sports, psychology and "how great X think" lines. Typical length 10 to 30 s, 1080x1920.
**Best route:** three.js route as a plain HTML/CSS/canvas page (2D canvases + DOM type, three.js orthographic optional): the look is typography and 2D procedural art, all of it word-timed.

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 9:16, 1080x1920 master, drawn at 1:1 (no internal downscale); grain canvases 540x960 upscaled |
| Frame rate | 30 fps, full motion; the grain alone steps at 12 fps |
| Palette (monochrome only) | paper #d8d6d1 to #e2dfd9 (light #f2f0eb, #e6e2db), hero ink #1b1b1b, lead-in ink #3a3a3a, HUD ink #2a2a2a, dark world #131313 (deep #0a0a0a, #121212), chalk #ebe9e3, chalk2 #b9b6b0, mid greys #8f8c86 / #aeaaa3 / #c6c3bd. Warm tint: multiply blue by 0.95 to 0.975 so greys do not look digital |
| Fonts (open licence, any similar) | hero: Archivo Black (OFL), uppercase, tracking -0.035 em, line height 0.86. Lead-in: Linux Libertine italic (OFL). Labels and HUD: DejaVu Sans Mono (free licence) uppercase, tracking 0.14 em |
| Type sizes at 1080x1920 | hero 200 to 262 px (long words 118 to 210 px); lead-in 60 to 74 px; HUD issue mark 34 px Archivo; HUD labels 19 px mono; callout labels 19 px mono with a 30 px serif line |
| Camera | 2D: each world is a 1080x1920 layer scaled and translated as a whole (scale 0.45 to 2.85 in moves, x42 in a dive). If three.js: `OrthographicCamera(-540, 540, 960, -960)`, zoom = world scale |
| Lighting | baked into the procedural assets: Lambert + Blinn spec (power 38) from finite-difference normals, AO = blurred height minus height |
| Texture stack, bottom to top | procedural paper or dark canvas > scene content > halftone overlay (multiply, opacity 0.3, 7 px cell, dot solid to 1.1 px, gone at 1.8 px) > vignette (ellipse 78% x 62% centred at 50%/45%: clear to 32%, 0.32 black at 68%, 0.8 at 100%) > light leak (soft-light, 1500x1300 radial rgba(255,248,235,0.75) fading at 65%, drifting x -250 to +350 px across the reel, opacity 0.9 to 0.5) > dust (34 specks, 2 to 16 px, dark 0.55 alpha on paper, light 0.55 on dark, drifting up 40 to 260 px per scene) > HUD > film grain (4 noise frames cycled at 12 fps, overlay, about 0.12) |
| Asset halftone | inside hero assets only: darken where a 45 deg dot grid hits and luminance is below about 0.45 |
| Shot length | scenes (worlds) 2 to 7 s; 2 to 4 worlds in a 14 s reel; a phrase every 1 to 2 s |
| Transitions | zoom-through 0.3 s, object dive 0.36 s, rack-in; a pull-back reveal 1.35 s; no plain cuts between worlds |

### Cast

No characters with faces. The "cast" is one procedural hero asset per world, all seeded (mulberry32 PRNG, integer hash value noise, fbm), no external images:
- Brain, side view: union of ellipses (cerebrum, temporal lobe, occipital) + cerebellum ellipse + brainstem capsule, edge wobble from fbm. Folds: domain-warped fbm turned into ridge bands `1 - |2 fract(7n) - 1|` plus a finer second band. Lateral, central and parieto-occipital fissures as distance-to-segment grooves. Height = dome x 55 + folds x 16. Shade from height normals. Draw at 1.5x (1350x1050) so zoom-ins stay sharp.
- Eye: sclera radial gradient + fbm mottling + recursive branching veins; iris on its own canvas (220 px inside a 520 px eyeball): 60 sine fibres at integer frequencies (seamless around), wavy collarette ring, noise-threshold crypts, furrows, dark limbal ring, one caustic; pupil a separate 80 px disc that dilates; a fixed cornea gloss canvas (a window reflection: rounded rect + cross bars, a second glint, edge darkening). Move the iris under the fixed gloss to fake rotation.
- Backlit figure card: octagon-clipped card 500x680 px with a floodlight bank (additive radial dots), light shafts, crowd bokeh, a generic silhouette (head, neck, body paths) with rim light, torn tape strips at +-32 deg. Always generic, never a real person.
- Volumetric cone: per-pixel trapezoid with soft edges, falloff along its 1300 px length, fbm smoke, brighter core, `screen` blend; motes ride inside it.
- Tactical board: lines, boxes, arcs and a centre circle in chalk on #131313; the halfway line runs far past the frame so rotation never shows an end; player dots pop, pass lines draw on, target rings ping.
New topics get new assets by the same recipe: signed-distance silhouette > procedural detail > normal-mapped lighting > halftone in the shadows. A chef reel could use a knife, a hand silhouette, a flame cone; a chess reel a king piece and a board.

### Stages

- Two kinds of world: paper (light, ink content) and dark (#131313, chalk content). The HUD flips from dark ink to chalk when the film goes dark.
- Paper canvas: base grey + large cloudy fbm (scale 0.005) + fine hash grain + mid fbm (scale 0.08), optional fibres; dark canvas the same at low amplitude.
- Layout of a paper world: hero asset centred around y 800 to 1300 px; lead-in line near y 300 to 380 px with the hero word right under it at y 372 to 440 px, or the pair low at y 1290 to 1512 px when the asset sits high. Card worlds: card at x 290, y 620, 500x680.
- HUD (the magazine plate): top-left issue mark "No. 08" (Archivo 34 px) + series line 19 px at 64 px from the left, 72 px from the top; top-right running timecode + series tag at 64 px right, 78 px top; bottom-left figure label per world ("Fig. 01, The Cook") cross-faded, 64 px left, 76 px bottom; bottom-right format tag; thin corner crop marks.
- One hero asset per world. A few callouts at most (dot, leader line, mono label with a serif note).

### Motion law

- Every move lands on a word. No idle wobble.
- Masked word reveal: each word sits in an overflow-hidden box; the word slides from 115% below to 0 in 0.4 s, expo-out, starting on the word's start time from words.json.
- Hero word: the same reveal plus a vertical squash scaleY 1.3 to 1; long hero words reveal per letter, 0.045 s apart.
- The lead-in always lands before its hero word.
- Exit of a phrase: opacity to 0, y -40 px, blur 8 px, 0.22 s power2-in, a few frames before the next phrase starts.
- Speed words ("quickly", "fast"): smear, three ghost copies at -60 / -130 / -210 px collapsing to 0 with falling opacity in 0.28 s.
- Vision or focus words: spread-in, each letter starts at x = (k - mid) x 70 px with blur 10 px and settles to 0. Never animate letter-spacing itself.
- Split reveal: a card splits into two halves driven by one progress value that also moves the connector line endpoints, so lines stay glued.
- Callouts: dot pops (back-out, overshoot 3), leader line draws on, label slides in; 0.1 s stagger.
- Saccades: 4 iris jumps of 0.07 s each with a slight horizontal squash.
- Seams: zoom-through (outgoing world scale 1 to 2.6 + blur 22 px, power3-in, 0.3 s; incoming scale 0.45 to 1 + blur 22 to 0, expo-out); object dive (centre the pupil, scale the world x42 around it, expo-in, 0.36 s, cut to black, fade the black off the next world); rack-in (next world's hero blurred 10 px to sharp while the world zooms 1.6 to 2.85).
- Pull-back reveal: world scale 2.85 to 1, power3-in-out, 1.35 s, on the word that widens the idea, then populate (markers pop staggered, lines draw on, rings ping).

### Words on screen

- The typography IS the caption track: show every spoken word, but only one hero word per phrase. No separate subtitle bar.
- Hero: Archivo Black caps, 200 to 262 px (shorter for long words so they fit 1080 px minus 64 px margins), ink #1b1b1b on paper, chalk #ebe9e3 on dark.
- Lead-in: Libertine italic 60 to 74 px, #3a3a3a on paper, #b9b6b0 on dark, centred, directly above the hero word.
- Positions: upper pair lead-in top 300 to 380 px, hero top 372 to 440 px; lower pair lead-in 1440 px, hero 1512 px. Never over the HUD (keep 140 px clear at top and bottom).
- Timing: from `words.json` (made by the shipped captions tool); reveal at word start; phrase exit 0.1 to 0.15 s before the next phrase's first word; a hero word holds at least 0.8 s before its exit, the last one of the reel at least 1.5 s.
- Mono labels 19 px, tracking 0.14 em, uppercase, for HUD and figure callouts.

### Sound

- Voice: one confident, measured voice, about 140 to 150 words per minute (the source example runs about 34 words in 14 s). Use the user's voiceover or K3.
- SFX: sparse and soft, on seams and pops only: `whoosh` on zoom-throughs and dives, `blip` or `click` on callout dots, `tick` on saccades, `thud` (low, quiet) when the hero word of a scene lands, `riser` into the pull-back reveal. 6 to 12 cues in a 14 s reel; none louder than -12 dB under the voice.
- Music: optional low pulse or cinematic pad, ducked under the voice; many reels of this kind run voice only. See K5.

### Route 0: the shipped engine

This style ships as a standalone pack with its own renderer: `packs/editorial-mind-reel/` in the engines folder (`node TOOLS/engine.mjs where` prints that folder). Read the pack's own SKILL.md and follow its setup; it brings its template project, scene API and render scripts. Use the pack for whole videos when it is there. The voice, captions and mix steps (K3 to K6) work the same with our tools. Without the pack, build the style from scratch with Route A below.

### Route A: three.js

Here the "three.js route" is a plain HTML/CSS/canvas page inside the shipped harness; three.js is optional (use an orthographic scene with CanvasTextures only if you want GPU blur and scaling).
1. `node TOOLS/new.mjs mind-reel --size 1080x1920 --fps 30 --dur 14`. Voice to `audio/voice.wav`; `node TOOLS/captions.mjs mind-reel --audio audio/voice.wav --script script.txt --max-words 3` gives `words.json` (you use word times, not the caption groups).
2. Plan the beats in `storyboard.md`: phrases, the hero word of each, 2 to 4 worlds, the seam between each pair, the move that lands on each word.
3. `index.html`: the `film` canvas (1080x1920) draws the world background and the procedural assets; above it absolutely positioned DOM layers: `#world` (asset canvases, transformable), `#type` (masked word boxes), `#fx` (halftone div with a CSS radial-gradient dot pattern 7 px, multiply 0.3; vignette div; leak div soft-light; dust), `#hud`, `#grain` (4 canvases 540x960 shown one at a time, overlay). The tools capture DOM layers too.
4. Fonts: Archivo Black, Linux Libertine italic, DejaVu Sans Mono from `assets/fonts/` via `@font-face`; `FILM.ready` = `Promise.all([document.fonts.load(...), fetch('words.json')...])` plus building every procedural canvas once (seeded).
5. `renderAt(t)`: a list of tweens `{ el, prop, from, to, at, dur, ease }` evaluated from `t` alone (snippet 1). Set every element's transform, opacity, filter and visibility each frame; hide each text block until its reveal time.
6. Grain: pick canvas index `Math.floor(t * 12) % 4`. Leak: x = -250 + 600 x t / duration. Dust: positions from the seeded list plus a linear drift in t.
7. Timecode in the HUD: text from `t` (for example `00:0${Math.floor(t)}:${frame}`), not a clock.
8. Seams: scale and blur the `#world` layer with CSS `transform` and `filter: blur()`; for the dive, set `transform-origin` to the pupil centre.
9. Check: `node TOOLS/preview.mjs mind-reel --t 0.7`, then `--sheet 12`; look for text visible before its time, text over the HUD, layers stuck at frame 0, dead frames in seams. Then `cues.json`, mix, `node TOOLS/render.mjs mind-reel --audio out/mix.m4a`.

Snippet 1, a tiny deterministic timeline (replaces any animation library):
```js
const C = x => Math.min(1, Math.max(0, x));
const E = { lin: x => x, expoOut: x => x >= 1 ? 1 : 1 - 2 ** (-10 * x), expoIn: x => x <= 0 ? 0 : 2 ** (10 * x - 10),
  p2in: x => x * x, p3in: x => x ** 3, p3io: x => x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2,
  backOut: x => { const s = 3, c = s + 1; return 1 + c * (x - 1) ** 3 + s * (x - 1) ** 2; } };
const TW = [];                                     // { el, at, dur, ease, from: {..}, to: {..} }
const tw = (el, at, dur, ease, from, to) => TW.push({ el, at, dur, ease, from, to });
function valuesAt(el, t) {                         // later tweens win once they have started
  const v = {};
  for (const w of TW) if (w.el === el && (t >= w.at || !(Object.keys(w.from)[0] in v))) {
    const k = E[w.ease](C((t - w.at) / w.dur));
    for (const p in w.from) v[p] = w.from[p] + (w.to[p] - w.from[p]) * k;
  }
  return v;   // apply: el.style.transform = `translate(${v.x||0}px,${v.y||0}px) scale(${v.s??1},${v.sy??1})`; filter blur(v.b)
}
```

Snippet 2, a masked word reveal and phrase exit built from `words.json`:
```js
function phrase(boxes, words, heroIndex, exitAt) {    // boxes: inner <i> of each .m mask, in order
  boxes.forEach((el, k) => {
    tw(el, words[k].s, 0.4, 'expoOut', { y: 115 }, { y: 0 });           // y in % of the box height
    if (k === heroIndex) tw(el, words[k].s, 0.4, 'expoOut', { sy: 1.3 }, { sy: 1 });
    tw(el, exitAt, 0.22, 'p2in', { o: 1, dy: 0, b: 0 }, { o: 0, dy: -40, b: 8 });
  });
}
// in renderAt: visibility = t >= firstWordStart - 0.02 ? 'visible' : 'hidden' for the whole block
```

Snippet 3, the asset halftone (inside a procedural canvas, after shading):
```js
function shadowDots(img, cell = 7, thr = 0.45) {      // img: ImageData of a shaded asset
  const { width: w, data: p } = img, c = Math.SQRT1_2;
  for (let i = 0; i < p.length; i += 4) {
    const x = (i / 4) % w, y = (i / 4 / w) | 0, u = (x * c - y * c) / cell, v = (x * c + y * c) / cell;
    const d = Math.hypot(u - Math.round(u), v - Math.round(v));          // distance to the nearest dot centre
    const l = (0.299 * p[i] + 0.587 * p[i + 1] + 0.114 * p[i + 2]) / 255;
    if (l < thr && d < 0.5 * Math.sqrt((thr - l) / thr) + 0.1) { p[i] *= 0.55; p[i + 1] *= 0.55; p[i + 2] *= 0.52; }
  }
  return img;
}
```

### Route B: Blender MCP

Blender is a poor fit: the style is flat print typography timed to the voice, plus procedural 2D art; Blender adds render time and makes the word reveals, masks and blur seams awkward. Shortest workable recipe if the user insists:
1. EEVEE, 1080x1920, 30 fps, colour management Standard, look None (monochrome greys must stay as set; AgX lifts them).
2. Orthographic camera, ortho scale 19.2 (1 unit = 100 px at 1920 high), looking down -Z at planes on XY.
3. World backgrounds and hero assets: generate them as PNGs in Python (numpy noise, the same recipes as in Cast) and put them on emission planes (strength 1).
4. Words: Text objects (Archivo Black, Libertine italic), emission #1b1b1b; mask reveal = keyframe the text's Y from 1.15 x size below its line up to the line, with a mask plane in the background colour (z just above the text) covering everything below the line, so the word rises out from behind it. Or pre-render each word as a PNG and animate it the same way.
5. Easing: set keyframe interpolation to Expo with easing Ease Out for reveals, Cubic Ease In for exits; 0.4 s = 12 frames, 0.22 s = 7 frames.
6. Seams: scale the world collection's parent empty (1 to 2.6 in 9 frames, Cubic Ease In) and use compositor Blur keyed with a Value node driven by a keyframed custom property.
7. Compositor: Mix Multiply 0.3 with a 7 px dot pattern image; Ellipse Mask (width 0.78, height 0.62) blurred into a vignette; Mix Overlay 0.12 with grain images swapped every 2.5 frames (12 fps).
8. Render a PNG sequence, then the shipped mix tool with `--mux`; the HUD can be part of the planes.

```python
import bpy
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.render.fps = 1080, 1920, 30
s.view_settings.view_transform, s.view_settings.look = 'Standard', 'None'
cam = bpy.data.objects.new('CAM_ortho', bpy.data.cameras.new('CAM_ortho'))
cam.data.type, cam.data.ortho_scale = 'ORTHO', 19.2
cam.location = (0, 0, 10); s.collection.objects.link(cam); s.camera = cam
txt = bpy.data.curves.new('HERO_mind', 'FONT'); txt.body = 'MEMORY'; txt.size = 2.4; txt.align_x = 'CENTER'
ob = bpy.data.objects.new('HERO_mind', txt); ob.location = (0, 4.9, 0.01); s.collection.objects.link(ob)
f0 = round(2.10 * 30)                                    # word start from words.json
ob.keyframe_insert('location', frame=f0 + 12)            # landed 0.4 s later
ob.location.y = 4.9 - 2.4 * 1.15; ob.keyframe_insert('location', frame=f0)   # hidden under the mask plane
```

### Which route when

The HTML/canvas page is clearly better: every reveal is one line of timeline code tied to `words.json`, blur and blend modes are free in CSS, and a test frame renders in a second. Use Blender only if a hero asset must be a real 3D object (a turning sculpture, a lit chess piece); even then, render that asset in Blender as a PNG sequence and composite it into the HTML page.

### Shot cards

#### P57 Whole mind reel
- Makes: a complete 20 s monochrome kinetic-print reel with 3 worlds and seams
- Route: three.js (HTML/canvas page)
- Settings: 1080x1920, 30 fps, 20 s, paper #e2dfd9 / dark #131313, halftone 7 px 0.3, grain 12 fps

~~~text
Make a 20 second vertical editorial mind reel, 1080x1920, 30 fps, on the voiceover line [LINE: A great chef doesn't just cook with her hands. She cooks with her memory. She tastes in advance, sees the whole service, and controls the rhythm of the entire kitchen].
Look: monochrome print only. Paper world #e2dfd9 with ink #1b1b1b and #3a3a3a; dark world #131313 with chalk #ebe9e3 and #b9b6b0; blue channel x0.97 for warmth. Halftone dot overlay (7 px cell, multiply, 0.3), vignette darkening to 0.8 at the corners, a soft drifting light leak, dust specks, film grain changing at 12 fps. Magazine HUD: top-left issue mark "No. 12" plus a series line, top-right running timecode, bottom-left figure label per world ("Fig. 01, The Cook"), corner crop marks, mono 19 px, 64 px margins.
Scene / Shots: world 1 (paper): a procedural hand-silhouette card, octagon-clipped with torn tape, backlit, generic figure. World 2 (paper): a procedural brain in side view with halftone in its shadows and two callouts (dot, leader line, mono label). World 3 (dark): a top-down kitchen pass drawn in chalk lines with a spotlight cone and stations as dots.
Motion: every phrase has one hero word (HANDS, MEMORY, ADVANCE, SERVICE, RHYTHM, KITCHEN) in a heavy condensed sans 200 to 262 px, over a Libertine-style italic lead-in 60 to 74 px that lands first. Words slide up out of masks in 0.4 s (expo-out) on their exact start times, hero words squash from 130% height. Phrases exit in 0.22 s (fade, up 40 px, blur 8 px). Seams: zoom-through 0.3 s into world 2, a rack-in into world 3, and a 1.35 s pull-back on "entire kitchen" that then pops the stations in.
Words on screen: every spoken word visible, one hero per phrase, nothing over the HUD.
Sound: the voice, soft whooshes on seams, small blips on callouts.
Checks: show me frames at 0.7 s and a 12-frame sheet before rendering; no text before its time.
~~~

#### P58 Hero word squash-in
- Makes: a 4 s paper-world beat, lead-in then a huge hero word landing on the voice
- Route: three.js (HTML/canvas page)
- Settings: 1080x1920, 30 fps, 4 s, paper world, hero 250 px, reveal 0.4 s expo-out

~~~text
Make a 4 second vertical kinetic-print beat, 1080x1920, 30 fps, for the phrase [PHRASE: she never forgets a flavour] with the hero word [HERO: FLAVOUR].
Look: monochrome paper world #e2dfd9 with cloudy paper texture, ink #1b1b1b for the hero, #3a3a3a for the lead-in. Halftone overlay 7 px cell, multiply 0.3. Vignette clear to 32% of the radius, 0.32 black at 68%, 0.8 at the corners. Grain cycling 4 frames at 12 fps, overlay 0.12. HUD with "No. 04" top-left (34 px heavy sans) and a mono 19 px timecode top-right, 64 px margins.
Scene / Shots: centre of frame: a procedural spoon silhouette card (500 x 680 px, octagon clip, backlit rim light, two torn tape strips at plus and minus 32 degrees), drop shadow 10 px right, 28 px down, 26 px blur. Lead-in "she never forgets a" in italic serif 70 px centred at y 380 px; hero word in heavy condensed caps, tracking -0.035 em, 250 px, top at 440 px.
Motion: each lead-in word slides up from 115% below its mask in 0.4 s expo-out at its spoken start time. The hero reveals per letter, 0.045 s apart, each letter squashing from scaleY 1.3 to 1. The card's world scale creeps from 1.00 to 1.04 across the beat. 0.15 s before the beat ends, the whole phrase exits: fade, up 40 px, blur 8 px in 0.22 s.
Words on screen: all words fully inside 64 px side margins; nothing visible before its word starts.
Sound: the voice and one low soft thud as the hero word lands.
Checks: show me frames at the hero word start plus 0.1 s and plus 0.5 s before rendering.
~~~

#### P59 Eye dive seam
- Makes: a 5 s beat, a procedural eye with saccades, then a dive through the pupil into a dark world
- Route: three.js (HTML/canvas page)
- Settings: 1080x1920, 30 fps, 5 s, eye 520 px, saccades 0.07 s, dive x42 in 0.36 s

~~~text
Make a 5 second vertical kinetic-print beat, 1080x1920, 30 fps, for the phrase [PHRASE: she reads the room in a glance] with hero words [HERO: READS] and [HERO: GLANCE].
Look: monochrome. Paper world #e2dfd9, ink #1b1b1b and #3a3a3a; dark world #131313 with chalk #ebe9e3. Halftone overlay 7 px, multiply 0.3, vignette, grain at 12 fps, HUD with a figure label "Fig. 02, The Glance" bottom-left.
Scene / Shots: a procedural eye 520 px wide centred at y 1000 px: sclera with a radial gradient, mottling and fine branching veins; an iris canvas 220 px with 60 radial fibres, a wavy collarette ring, crypts and a dark limbal ring; an 80 px pupil; a fixed glossy window reflection on top. A thin horizontal line crosses the frame at the eye's centre. Lead-in and hero words sit at y 300 to 372 px.
Motion: on [WORD: reads] the hero word spreads in, each letter starting at (k - mid) x 70 px with 10 px blur and settling. Then four saccades: the iris jumps left, right, up, centre in 0.07 s each with a slight horizontal squash, the gloss stays fixed. On [WORD: glance] the hero smears in: three ghost copies at -60, -130, -210 px collapsing in 0.28 s. Then the dive: centre the pupil and scale the eye world x42 around it in 0.36 s (expo-in), cut to black, and fade the black off a dark chalk-line world that opens at scale 1.6 and settles to 1.
Words on screen: one hero word at a time; old phrase exits (fade, up 40 px, blur 8 px, 0.22 s) before the dive.
Sound: tiny ticks on saccades, a whoosh into the dive.
Checks: show me a frame mid-dive and the first dark-world frame before rendering.
~~~

#### P60 Pull-back board reveal
- Makes: a 6 s dark-world ending, a spotlight cone then a pull-back that reveals the whole board
- Route: three.js (HTML/canvas page)
- Settings: 1080x1920, 30 fps, 6 s, dark #131313, pull-back 2.85 to 1 in 1.35 s, cone screen blend

~~~text
Make a 6 second vertical kinetic-print ending, 1080x1920, 30 fps, for the phrase [PHRASE: she controls not only her station but the entire floor] with hero words [HERO: CONTROLS], [HERO: STATION], [HERO: FLOOR].
Look: dark world #131313 with chalk lines #ebe9e3 and #b9b6b0, light dust motes, grain at 12 fps overlay 0.12, vignette to 0.8 at the corners. HUD switches to chalk colour: "No. 12" top-left, timecode top-right, "Fig. 03, The Floor" bottom-left, 64 px margins.
Scene / Shots: a top-down floor plan drawn in chalk: long counters, a centre circle, station boxes, one line extended far past the frame edges so it never shows an end. A volumetric light cone (400 px wide, 1300 px long, soft edges, smoky noise, brighter core, screen blend) falls from the top onto one station; a 290 px disc with a small procedural brain icon sits in its pool. The world starts at scale 2.85, framed on that station.
Motion: "controls" lands low (lead-in at y 1440, hero 210 px at y 1512), expo-out 0.4 s. "station" lands high (hero 200 px at y 192). On [WORD: entire] the world pulls back from 2.85 to 1 in 1.35 s (power3 in-out) and the cone rotates out. Then populate: 8 station dots pop with 0.1 s stagger (overshoot), 4 pass lines draw on in 0.4 s each, one target ring pings. "FLOOR" lands at 262 px at y 216 and holds 1.5 s to the end.
Words on screen: chalk on dark, every spoken word shown, nothing over the HUD.
Sound: a soft riser into the pull-back, blips for the dots, the voice ending clean.
Checks: show me frames at the start of the pull-back and the final frame before rendering.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| A tween's start values applied at frame 0, so text and flash layers showed at t = 0 | Compute every property from `t` with "later tweens win only after they start"; check frame 0 on the sheet |
| Masked words peeked out of their masks before their time | Hide each text block (`visibility: hidden`) until its first word's start time |
| Animating letter-spacing for a spread-in stuttered | Move each letter with a transform (x and blur); never animate letter-spacing |
| Connector lines drifted off a splitting card | Drive both halves and the line endpoints from one progress value |
| Animating the visibility or opacity of a whole scene container or the root broke timing | Animate inner layers; switch worlds by their own transforms and a black overlay |
| Two composition pages in the project made the audio play twice | One page, one audio element; keep backups outside the project folder |
| System fonts changed or failed on another machine | Bundle open-licence fonts (Archivo Black, Linux Libertine, DejaVu Sans Mono) in `assets/fonts/` |
| Grain made files huge (about 40 MB for 14 s) | Lower grain opacity or encode at a slightly higher CRF; grain only at 12 fps |
| `Math.random` gave different assets each render | Seeded PRNG (mulberry32) and seeded hash noise for every asset and dust position |
| Halftone over the whole frame flattened the type | Overlay halftone at 0.3 multiply; strong asset halftone only inside hero assets' shadows (luminance below 0.45) |
| Dead frames between worlds | Every seam overlaps: incoming world starts scaling before the outgoing one is gone; zoom-through 0.3 s, dive 0.36 s then black fade |
| Text overlapped the HUD | Keep type 140 px clear of top and bottom; HUD at 64 px margins |
| Idle motion made the reel look busy | Nothing moves unless a word triggers it; the only free motion is leak, dust and grain |
| A recreated reference used a real person's likeness | Use the generic backlit silhouette; never copy footage or a real face |
| A long hero word overflowed 1080 px | Size the hero to fit: measure text width, scale down from 262 px until it fits within 952 px |

### Ship check

- [ ] `out/preview_0.70.png`: paper texture, halftone dots, vignette and HUD visible; first lead-in readable.
- [ ] `--sheet 12`: no text visible before its word, no word over the HUD, no frame where a world is half-faded with nothing else.
- [ ] Every hero word lands within 1 frame of its start time in `words.json` (spot-check 5).
- [ ] Exactly one hero word per phrase; every spoken word appears on screen.
- [ ] Hero sizes 200 to 262 px (smaller only to fit), lead-ins 60 to 74 px, labels 19 px.
- [ ] Palette is monochrome: sample 5 pixels away from grain; R, G, B within 8 of each other (B slightly lower).
- [ ] Seams use zoom-through, dive or rack-in; no plain cut between worlds.
- [ ] Grain steps at 12 fps (identical noise on frames in the same 1/12 s).
- [ ] Rendering twice gives identical frames (no unseeded randomness, no clock).
- [ ] Hero assets are procedural and generic; no real person's likeness, no footage.
- [ ] Last hero word holds at least 1.5 s.
- [ ] Voice clear, SFX at least 12 dB under the voice, mix about -14 LUFS.
- [ ] `out/final.mp4` is 1080x1920, 30 fps, same length as the voice.
