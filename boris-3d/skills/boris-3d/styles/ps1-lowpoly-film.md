# S11. PS1-style low-poly film

A narrated short film in the look of a first-generation 3D console: faceted low-poly people with 64x64 pixel-art faces that act, dressed procedural sets, per-vertex lighting from motivated lamps, wobbling vertices, warping textures, a 960x540 picture upscaled with hard pixels, 15-bit colour with ordered dither, and chunky 5x7 pixel-font captions. Good for storytelling explainers ("the hidden methods X uses on you"), remakes of talking-head shorts, and comedy beats. Typical length 40 to 90 s, 16:9 (the same recipe works at 1080x1920). "PS1-style" is a plain description of the look only: every character, face, prop, texture and font glyph here is original code-built geometry, with no platform logos, no console UI, and no catalogue or ripped assets.

**Best route:** three.js (vertex snapping, affine texture warp and per-vertex lighting are a 40-line custom shader in three.js and are not available in Blender's render engines).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 16:9 (1920x1080); 9:16 works with the same numbers swapped |
| Master resolution | 1920x1080, 30 fps |
| Internal render | 960x540, upscaled x2 with nearest filtering. Not 320x240: too blocky for faces and captions |
| Vertex snapping | Projected x,y snapped every frame with a snap value of 480x270 on the -1..1 screen range, i.e. steps of 1/480 and 1/270, so vertices land on whole pixels of the 960x540 render: the wobble |
| Affine textures | Per material 0 to 1 (0 = correct perspective, 1 = full warp). Use 0.3 to 0.6 on floors, walls, big textured planes; 0 on faces and signs |
| Colour depth | Final colour quantised to 5 bits per channel (32 levels, round(c x 31) / 31) after adding a 4x4 Bayer offset of (bayer - 0.5) / 40 |
| Lighting | Per-vertex (Gouraud) on faceted geometry: hemisphere ambient (sky + ground colours) + up to 2 directional + up to 6 point lights with quadratic falloff reaching 0 at range |
| Default light values | Ambient #303030, directional 1 dir (-0.4, -1, -0.3) colour #808080, directional 2 dir (0.5, -0.3, 0.8) colour #202020 |
| Example rigs | Warm office: ambient #1c1616, sky #201818, ground #0a0606, dir #3a3028, lamp point #ffc080 range 3.6 m, fog #060404. Daylight hall: ambient #404048, sky #606068, ground #201010, dir #9090a0, point #d0d0e0 range 4, fog #202024 near 6 far 14. Warm wide: ambient #6a5048, sky #8a7068, dir #9a8070, point #805030 range 14, fog #100808 near 30 far 60 |
| Close-up light | Ambient fill about #3a3034 plus one soft key; point light colours at most #c0c0c0 per channel |
| Fake AO | Non-floor surfaces below 0.75 m darken with height; floors (normal y above 0.85) exempt |
| Fog | Linear, default near 15 m, far 45 m, colour per set (often near-black #060404 indoors). Skies and signs ignore fog |
| Textures | Canvas-drawn, 16 to 128 px, nearest filtering; mipmaps on floors and walls to stop shimmer; alpha-test cutout at 0.5 |
| Geometry | A few hundred triangles per prop; spheres 6 to 10 segments; limbs 5-sided cylinders; floors and walls subdivided into about 0.5 m quads so point lights show |
| Camera | FOV 32 to 48 deg (default 45 to 50); close-ups 32 to 40, wides 44 to 48. About 40 deg vertical = 33 mm full-frame equivalent |
| Handheld | Always on: yaw and pitch sines of 0.004 + 0.002 rad at 1.1 to 2.9 Hz |
| Post | Only quantise + dither, fade-in 0.25 s at film start, fade-out 0.8 s at the end, optional white flash. No CRT, scanlines, bloom or chroma |
| Shot length | 1.5 to 4 s; a new shot on every clause; about 37 shots in 89 s |
| Cuts | Hard cuts about 2 frames (0.05 s) before the sentence; whip pans 0.16 s either side of energetic cuts; motion blur only where motion is the point |
| Captions | 5x7 pixel font, 8 px per font pixel (40x56 px caps), 2 to 3 words, current word yellow #ffe23a |
| Encode | High bitrate, about 40 Mbps (CRF 14 for x264): dither and jitter turn to blocks at low bitrates |

### Cast

- Realistic proportions, not chibi. Standing hip height 0.94 m, head centre 1.62 m, total about 1.75 m. Seated: hips at 0.52 m on a chair with seat top 0.55 m.
- Parts (all faceted): head = 8x6 segment sphere scaled to about 0.19 w x 0.24 h x 0.21 d; face = the front of the head mapped with a 64x64 canvas texture; neck cylinder; torso = a stretched sphere "yoke" (0.34 x 0.1 x 0.2 scale) over a tapered box; upper arm and forearm = 5-sided cylinders about 0.085 to 0.075 radius, 0.30 to 0.34 m long; hands = a palm box plus 5 finger boxes (or a mitten box for wides); thigh and shin 0.42 m each; shoe boxes. Joints as empty groups: hips, spine, neck, head, shoulder, elbow, hand, hip, knee.
- Clothes in geometry and texture: lapels, shirt V (#f0f0f0), tie, cuffs, buttons as tiny boxes; fabric noise, denim twill or plaid drawn on 32 to 64 px canvases. A fur collar = a ring of small icosahedrons.
- Hair: a cap flush with the skull plus a back mass (sphere scaled to about 1.05 x 0.8 x 0.85 of the head); bangs lie at about 0.7 rad over the forehead, slightly behind the face plane. Styles: short, slick, bald, bun, updo; beard as a lower half-sphere.
- Faces: 64x64 canvas, skin base with a 6 px darker border; eyes, brows, mouth drawn as pixel shapes. Eye sets: normal, wide, narrow, half, sad, closed, happy (arcs), heart, star, spiral, x, dollar. Mouths: flat, smile, frown, grin, teeth, smirk, wavy, o, open. Brow tilt -1.2 (angry) to +1.2 (worried). Extras: blush, tears, sweat drop. About 20 named expressions: neutral, happy, smile, grin, smug, evil, worried, sad, devastated, cry, shock, dizzy, confused, drunk, love, starry, dollar, bliss, determined, angry, warm.
- Blink every 2 to 5 s (seeded per character), eye darts, mouth flaps while talking. Redraw the face canvas only when the expression key changes.
- Idle under every pose: breathing (spine pitch about 0.02 rad at 0.3 Hz) and a weight shift. Extras in the background loop tiny actions (look around, reach).
- Blob shadow (soft radial texture, alpha 0.4 to 0.6) under every character and piece of furniture.
- Cast size: 2 to 4 named characters plus seeded extras; keep the same cast all film. Characters face +Z by default.
- Optional: a CC0 low-poly character pack in GLB (driven by `AnimationMixer.setTime(t)`) works if you put a 64x64 pixel face plane on it and run it through the same shader.
- Never: the back of the hero's head on a key line, a hand covering the face in a close-up, a prop floating without a hand, a likeness of a real person, any platform mascot or logo.

### Stages

- One or two master sets reused from many angles (the viewer learns the space), plus 2 to 3 small sets for inserts (an office corner, a table top, a bedroom).
- A master interior: about 20 x 14 m floor in 0.5 m quads with a patterned carpet canvas (64 px, repeated), wall trim boxes, wood panelling canvas, framed art (seeded canvases), plants, a bar with bottle canvas, pendant lamps over each table, sconces on walls, ceiling panels.
- Every lamp is a real point light (use the 5 to 6 nearest the action, range 2.4 to 6 m) plus an additive halo billboard on the bulb and a light pool decal on the table and floor. Light matters more than polygon count.
- Dressing density: something every 1 to 2 m; seated extras at 60 to 80% of seats, 4 walkers on loops in the background.
- Signs and screens: pixel-font text drawn on small canvases (unlit, fog off). Live displays (a counter, a scoreboard) redraw only when their value changes.
- Windows: daylight canvas (bright sky) when open, dark panels when "covered"; a story beat can switch them.
- Mood: a cool-to-warm lerp of ambient and lamp colours (0 to 1) is a strong storytelling tool.

### Motion law

- The narration is the edit: a shot starts 0.05 s before its first word; a visual "hit" lands on the key noun or verb (a card appears, chips vanish, the face changes).
- Shot mix: establishing wide, medium, close-up, insert (hands, objects), top-down, POV, reaction. Never three mediums in a row.
- Camera never fully static: keyframed position/target/FOV with a smoother ease (smootherstep), 2 keys per shot is enough, plus handheld. Push in on key lines (FOV down 4 to 6 deg over the shot, or dolly 0.3 to 0.5 m).
- Snap zoom for "uh-oh": FOV 60 to 40 over 0.3 s.
- Whip pans: yaw rotation ramping quadratically up to 0.9 rad x strength over the last 0.16 s of the outgoing shot and the first 0.16 s of the incoming one, with motion blur on.
- Motion blur: 3 to 4 subframes over a 0.04 to 0.06 s shutter, only for spinning wheels, flying objects, the whip, a dizzy orbit. Everything else crisp.
- Pops: things appear with a springy ease-out-back (overshoot 2.2) over 0.35 s.
- Faces change on the word, every shot. Walks: root moves from time, legs swing 0.55 rad, knees up to 0.8 rad; blend amplitude to 0 to stop.
- Metaphor props: floating "?" sprites, hearts, sparkles, notes rising and fading (life 1 to 2 s), a rain cloud, a draining meter, a sign flipping between two words, a counter ticking up.
- Banned: accumulated state (`+=` across frames), unseeded randomness, CRT/scanline/bloom filters, camera shake beyond the handheld amount.

### Words on screen

- Font: a 5x7 pixel bitmap you draw yourself (A to Z, 0 to 9, . , ! ? ' - $ % : /), 1 font-pixel gap between letters (6 px advance per glyph cell). Upper case only.
- Size: 8 screen px per font pixel at 1080p: caps 56 px high, 40 px wide, 48 px advance. Drawn on the 1080p overlay, not inside the 960x540 render, so edges stay crisp.
- Outline: thick black, 5 px around every lit font pixel; drop shadow offset (3, 7) px in black.
- Colours: word being spoken #ffe23a, words already said #ffffff, upcoming words in the chunk #b8b8b8.
- Position: bottom by default, baseline 150 px above the bottom edge (about 86% of height); "middle" or "top" if asked or if a face would be covered.
- Chunks: at most 3 words or 15 characters; break at punctuation, at pauses over 0.35 s, and after 2 words if they already reach 11 characters. Chunk shows from 0.02 s before its first word to 0.02 s before the next chunk (if the gap is under 0.7 s) or 0.3 s after its last word (0.6 s for the final chunk).
- In-world text (signs, counters, "-$100" pops) uses the same pixel font on canvases inside the 3D scene, pixel scale 2 to 4 on a 64 to 256 px canvas.
- Clean plate: captions off is one switch.

### Sound

- Voice: a lively storyteller, 165 to 185 wpm, slightly wry. If the user gives an existing video, its audio is the voice.
- SFX (my suggestions, the source film only muxed its original audio): pop on floaters and cards (-8 dB), whoosh on every whip pan (-6 dB), thud on a slump or a door (-8 dB), ding on a counter landing (-10 dB), blip on each face change in a close-up (-14 dB), riser into the payoff line, tick for counters at most 8 per second.
- Music: a light lounge or chiptune-flavoured loop, ducked under the voice; no lyrics.
- Loudness about -14 LUFS, voice 12 dB or more above music while speaking (see K5).

### Route 0: the shipped engine

This style ships as a standalone pack with its own renderer: `packs/ps1-lowpoly-video/` in the engines folder (`node TOOLS/engine.mjs where` prints that folder). Read the pack's own SKILL.md and follow its setup; it brings its template project, scene API and render scripts. Use the pack for whole videos when it is there. The voice, captions and mix steps (K3 to K6) work the same with our tools. Without the pack, build the style from scratch with Route A below.

### Route A: three.js

1. Project: `node TOOLS/new.mjs my-film --size 1920x1080 --fps 30 --dur 50`. Voice in `my-film/audio/voice.wav`.
2. Words: `node TOOLS/captions.mjs my-film --audio audio/voice.wav --script script.txt --max-words 3`. Print the words as `word@seconds` per sentence and write the shot list from it (start, shot type, set, cast, action, expression on which word, camera keys, props, in-world text) before writing code.
3. Renderer: `antialias: false`, `ColorManagement.enabled = false`, output colour space linear (every hex is a literal display value). A 960x540 `WebGLRenderTarget` with NearestFilter; a HalfFloat 960x540 accumulation target for motion blur.
4. One ShaderMaterial for all 3D (snippet 1): per-vertex hemisphere + 2 dir + 6 point lights, screen-space vertex snap (snap value 480x270), affine UV option, fog, unlit flag, emissive add, alpha-test 0.5, additive option for halos. Lights live in shared uniform objects; `setLights()` is called by every shot every frame (lights are global; a shot that forgets inherits the last shot's lights).
5. Geometry helpers that return flat-normal (non-indexed) geometry: box, cylinder (5 to 8 sides), sphere (6 to 10 x 4 to 6), cone, plane(w, h, segX, segY). `canvasTex(w, h, drawFn, { mip })` with NearestFilter.
6. Cast builder: `makePerson(opts)` returning `{ root, hips, spine, neck, head, arms:[{sh, el, hand}], legs:[{hip, knee}], setFace(name, lt) }`. A pose is a plain object of joint angles applied absolutely (shoulder pitch negative raises the arm forward, about -1.5 horizontal, -2.8 overhead; knee positive bends). Layer `idle(lt)` under every pose.
7. Billboards (halos, floaters, signs facing camera): orient them in the render step after the camera's final position for the frame, never by copying the camera quaternion inside the shot update (they come out mirrored).
8. Shots: `[{ start, whipIn, whipOut, build() -> { scene, camera, update(lt) -> { blur, shutter, fade, flash } } }]` sorted by start; each lasts until the next. `renderAt(t)` builds a new shot once, disposes the old scene, calls update, applies whip yaw, renders N subframes at lt - shutter x k / N into the accumulation target (weight 1/N) if blur > 1, then the post pass.
9. Post pass (snippet 2) on a full-screen quad drawing the 960x540 result into the 1920x1080 `film` canvas: sample at pixel centres (hard x2 pixels), add Bayer / 40, quantise to 31 steps, flash, fade.
10. Captions: a 1920x1080 2D overlay canvas over `film`; read `captions.json` in `FILM.ready`; draw the chunk active at t with snippet 3. Colour each word by `t` vs its s/e.
11. Check: `node TOOLS/preview.mjs my-film --t 2.0`, then `--sheet 12` after every batch of shots, and once with enough frames to see every 3 s. Then cues.json (whoosh at whip cuts, pop at floaters, ding on counters), `node TOOLS/mix.mjs my-film --voice audio/voice.wav --music audio/lounge.mp3 --cues cues.json`, `node TOOLS/render.mjs my-film --audio out/mix.m4a`. Check bitrate with ffprobe; under about 20 Mbps, re-encode the video with libx264 CRF 14 and copy the audio.

Snippet 1, the core of the vertex shader (illustrative, lights trimmed to one point):

```js
const ps1Vert = /* glsl */`
uniform vec3 uAmb, uSky, uGround, uDirDir, uDirCol, uPtPos, uPtCol;
uniform float uPtRange, uFogNear, uFogFar; uniform vec2 uSnap;
varying vec3 vLight; varying vec2 vUv; varying vec3 vUvw; varying float vFog;
void main(){
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vec3 n = normalize(mat3(modelMatrix) * normal);
  vec3 L = uAmb + mix(uGround, uSky, n.y * 0.5 + 0.5);
  L += uDirCol * max(dot(n, -normalize(uDirDir)), 0.0);
  vec3 d = uPtPos - wp.xyz; float k = clamp(1.0 - length(d) / uPtRange, 0.0, 1.0);
  L += uPtCol * k * k * max(dot(n, normalize(d)), 0.0);   // quadratic falloff to 0 at range
  vLight = L;                                             // per-vertex: Gouraud
  vec4 mv = viewMatrix * wp; vec4 cp = projectionMatrix * mv;
  if (cp.w > 0.0) { vec2 s = cp.xy / cp.w; s = floor(s * uSnap + 0.5) / uSnap; cp.xy = s * cp.w; }
  vUv = uv; vUvw = vec3(uv * cp.w, cp.w);                 // fragment: uv = mix(vUv, vUvw.xy / vUvw.z, uAffine)
  vFog = clamp((-mv.z - uFogNear) / max(uFogFar - uFogNear, 0.01), 0.0, 1.0);
  gl_Position = cp;
}`;
// uSnap = vec2(480.0, 270.0): steps of one 960x540 pixel; skies and stars use a material with the snap off
```

(Why the affine technique works: the GPU interpolates `uv * w` and `w` perspective-correctly, so their ratio `vUvw.xy / vUvw.z` is the UV interpolated linearly in screen space, the warped look; `vUv` is the correct one. `uAffine` 0 to 1 blends between them.)

Snippet 2, post fragment (illustrative):

```js
const ps1Post = /* glsl */`
uniform sampler2D tSrc; uniform vec2 uRes; uniform float uFade, uFlash; varying vec2 vUv;
float b2(vec2 p){ p = mod(floor(p), 2.0); return p.x * 2.0 + p.y * 3.0 - 4.0 * p.x * p.y; }
float bayer4(vec2 p){ return (4.0 * b2(p) + b2(floor(p * 0.5))) / 16.0; }
void main(){
  vec2 px = floor(vUv * uRes);                       // uRes = 960x540: hard x2 pixels
  vec3 c = texture2D(tSrc, (px + 0.5) / uRes).rgb;
  c += (bayer4(px) - 0.5) / 40.0;
  c = floor(clamp(c, 0.0, 1.0) * 31.0 + 0.5) / 31.0; // 15-bit colour
  c = mix(c, vec3(1.0), uFlash) * (1.0 - uFade);
  gl_FragColor = vec4(c, 1.0);
}`;
```

Snippet 3, pixel caption drawing (illustrative):

```js
// GLYPH['A'] = ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'] ... write all 5x7 rows yourself
function drawWord(ctx, str, x, y, S, col) {            // S = 8 px per font pixel
  const cells = [];
  [...str].forEach((ch, i) => (GLYPH[ch] || GLYPH['?']).forEach((row, r) =>
    [...row].forEach((v, c) => { if (v === '#') cells.push([x + (i * 6 + c) * S, y + r * S]); })));
  ctx.fillStyle = '#000';
  for (const [cx, cy] of cells) ctx.fillRect(cx + 3, cy + 7, S, S);        // drop shadow
  for (const [cx, cy] of cells) ctx.fillRect(cx - 5, cy - 5, S + 10, S + 10); // 5 px outline
  ctx.fillStyle = col; for (const [cx, cy] of cells) ctx.fillRect(cx, cy, S, S);
  return str.length * 6 * S;                                                  // advance
}
```

### Route B: Blender MCP

Honest verdict first: Blender cannot do the two signature artefacts. Screen-space vertex snapping and affine texture warp do not exist in EEVEE or Cycles, and lighting is per-pixel, not per-vertex. You get a clean low-poly film with pixel faces and pixel colour depth, which reads as "retro low-poly" but steadier than the real thing. Use it when the user wants an editable .blend or already has rigged low-poly characters there.

1. Engine EEVEE (`'BLENDER_EEVEE_NEXT'` in 4.2 to 4.x, `'BLENDER_EEVEE'` before and in 5.x; check the name in your version). Resolution 960x540, 100%, fps 30. `scene.render.filter_size = 0.0`. Shadows on, soft shadows off, no bloom, no AO, no screen-space reflections.
2. Colour management: view transform "Standard", look None. AgX/Filmic would flatten the saturated lamp colours.
3. Camera: lens 33 mm with `sensor_fit = 'VERTICAL'`, `sensor_height = 24` (40 deg vertical); close-ups 40 to 45 mm (32 to 35 deg), wides 28 mm (about 46 deg). Two keyframes per shot with Bezier ease; add a Noise modifier on rotation X and Z F-curves (strength 0.25 deg, scale 40 frames) for handheld.
4. Lights (watts are my starting values, tune on a test frame): pendant lamps as Point lights 40 to 80 W, colour #ffc080, radius 0.05 m, custom distance (cutoff) 3 to 4 m; one Sun at strength 0.4, colour #9090a0 from above; World colour #303030 strength 1.0 as the ambient floor. Close-ups: Area light 30 W, size 0.5 m, plus world #3a3034.
5. Geometry: build from primitives with low segment counts (UV sphere 8 x 6, cylinders 5 to 8 vertices), shade flat (`bpy.ops.object.shade_flat()` or polygon `use_smooth = False`). Characters: the same proportions as in Cast, parented to an armature (bones: hips, spine, neck, head, upper_arm, forearm, hand, thigh, shin per side); rigid parenting per part is enough.
6. Jitter substitute: a Geometry Nodes modifier placed after the Armature modifier: Set Position with Position > Vector Math (Snap, increment 0.015 m). Moving and deforming parts now step in 1.5 cm jumps; static scenery stays still.
7. Textures: canvas-style images made in Python (`bpy.data.images.new('carpet', 64, 64)` then write `image.pixels`), Image Texture interpolation "Closest", into Diffuse BSDF (Principled is fine with roughness 1, specular 0).
8. Faces: a separate face mesh (the front quads of the head) with an Image Texture set to source "Image Sequence"; render each expression as one 64x64 frame of that sequence from Python; key `image_user.frame_offset` (check the property is animatable in your version; if not, swap materials per shot) to change expression on the word.
9. Fog: World Volume Scatter off; use the Mist pass (start 15, depth 30) mixed toward the fog colour in the compositor.
10. Colour depth: compositor Separate Color > Math Multiply 31 > Math Round > Math Divide 31 per channel > Combine Color. Dither via ffmpeg afterwards is easier: render PNGs, then `ffmpeg -framerate 30 -i f%04d.png -vf "scale=1920:1080:flags=neighbor" -c:v libx264 -crf 14 -pix_fmt yuv420p body.mp4`.
11. Motion blur only on blur shots: `scene.render.use_motion_blur = True`, shutter 0.5 for those frame ranges (keyframe it).
12. Captions: burn with the overlay page from K4 using the pixel-font settings above, then `node TOOLS/mix.mjs my-film --voice audio/voice.wav --cues cues.json --mux body.mp4`.

Flat-shaded low-poly limb with a closest-filtered texture (illustrative):

```python
import bpy
def limb(name, r1, r2, length, mat):
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=r1, radius2=r2, depth=length)
    ob = bpy.context.active_object; ob.name = name
    for p in ob.data.polygons: p.use_smooth = False
    ob.data.materials.append(mat); return ob
def pixel_mat(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img; tex.interpolation = 'Closest'
    nt.links.new(tex.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    return m
sleeve = pixel_mat('sleeve_tweed', bpy.data.images.new('tweed', 32, 32))
limb('Hero_UpperArm_R', 0.085, 0.075, 0.32, sleeve)
```

### Which route when

three.js is clearly better: the wobble, affine warp, Gouraud lighting and 15-bit dither are the look, and they cost one custom shader; frames are pure functions of t and render in parallel. Choose Blender only for an editable .blend, existing rigged characters, or a deliberately steadier "clean retro" variant, and tell the user the vertex wobble will be an approximation.

### Shot cards

#### P45 Airport gate walk film
- Makes: a complete 50 s PS1-style low-poly film with voiceover, a small cast, pixel captions and sound
- Route: three.js
- Settings: 1920x1080, 30 fps, 50 s, internal 960x540 upscaled x2, vertex snap to whole internal pixels, 15-bit colour + Bayer, pixel captions on

~~~text
Make a 50 second PS1-style low-poly film about [TOPIC: why airports make you walk so far to reach your gate].

Look: render at 960x540 and upscale x2 with hard nearest pixels to 1920x1080, 30 fps. Faceted low-poly geometry, per-vertex lighting, vertex positions snapped to whole pixels of the 960x540 render every frame (visible wobble), affine texture warp 0.4 on floors and walls, final colour quantised to 32 levels per channel with a 4x4 Bayer dither. No CRT, scanline or bloom filters. Textures are tiny code-drawn canvases (16 to 128 px, nearest filtering). Everything original: no logos, no real airline names.

Cast: a tired traveller (navy hoodie #2a3a6a, rolling suitcase), a smug terminal planner in a grey suit with a red tie, two or three seeded background passengers. Realistic proportions: hips 0.94 m, head centre 1.62 m. Faces are 64x64 pixel-art textures that change expression on the words (confused, shock, smug, devastated, relieved). Idle breathing on everyone.

Set: one long terminal (subdivided 0.5 m floor quads, patterned carpet, glass wall canvas with a sky, moving walkway, duty-free shop "SKYMART" with glowing pixel sign, gate sign "GATE 88"). Cool light #9090a0 with warm shop lamps #ffc080 as point lights of 3 to 4 m range, fog #101018 from 15 to 45 m.

Shots: 15 to 20 shots of 1.5 to 4 s cut on clauses: wide establishing, top-down of the terminal as a maze, a POV of a sign arrow, an insert of a hand on the suitcase handle, the planner's close-up rubbing his hands, a counter of steps ticking up, a slumped traveller at the gate, a final over-the-shoulder shot.

Motion: slow push-ins on key lines, subtle handheld always, whip pans with motion blur on two energetic cuts, a snap zoom FOV 60 to 40 in 0.3 s on the reveal. Floating "$" and "?" sprites as metaphors.

Words on screen: 5x7 pixel font captions, 56 px caps, 2 to 3 words, thick black outline, current word yellow #ffe23a, others white, 150 px from the bottom.

Sound: lively narrator about 175 wpm, airport room tone, whoosh on whips, ding on the step counter, light music ducked under the voice.

Checks: show me one test frame at 2.0 s and a 12-frame contact sheet before the full render.
~~~

#### P46 Diner reaction close-up
- Makes: a 3.5 s close-up where one character's pixel face reacts on two words
- Route: three.js
- Settings: 1920x1080, 30 fps, 3.5 s, internal 960x540 x2, FOV 34 to 32, warm close-up light, captions on

~~~text
Make a 3.5 second PS1-style low-poly close-up for the line [LINE: "Then the bill arrived. Forty-two dollars for toast."].

Look: render at 960x540, upscale x2 with hard pixels to 1920x1080, 30 fps. Per-vertex lit faceted geometry, vertices snapped to whole pixels of the 960x540 render, colours quantised to 32 levels per channel with 4x4 Bayer dither. Original character, no real person.

Character: a woman in her 30s, short bob of dark hair #2a1a14 (flush cap, bangs lying 0.7 rad over the forehead, behind the face plane), mustard cardigan #c89a3a with a 32 px knit texture, pearl-less collar. Head an 8x6 segment sphere, face a 64x64 pixel texture: starts "happy" (arched eyes, smile), switches to "shock" (wide eyes, o mouth, brows up 0.8) exactly on "bill", then to "devastated" (closed sad eyes, wavy mouth, a pixel sweat drop) on "toast". She blinks once in the first second.

Set: a diner booth corner: red vinyl seat #8a2a2a, chrome edge, a 0.5 m-quad table with a checker canvas, a toast plate and a slip of paper reading "$42.00" in pixel font, a hanging lamp behind her as a point light #ffc080, range 3 m, with a soft halo. Ambient fill #3a3034, fog #100808 from 6 to 14 m.

Camera: FOV 34 to 32 deg push-in, camera at 1.35 m height, 0.9 m from her face, slightly to her left; gentle handheld (0.004 rad). Her hands stay below the chin, never covering the face.

Words on screen: 5x7 pixel font captions, 56 px caps, thick 5 px black outline, current word #ffe23a, said words white, upcoming #b8b8b8, max 3 words, 150 px from the bottom.

Sound: diner room tone, a blip on each expression change, a low thud on "toast".

Checks: show me test frames at 0.4 s, 1.6 s and 3.2 s before rendering; the face must be front-lit and fully visible in all three.
~~~

#### P47 Hotel corridor whip chase
- Makes: a 4 s energetic chase shot with whip pans in and out and motion blur
- Route: three.js
- Settings: 1920x1080, 30 fps, 4 s, internal 960x540 x2, whip 0.16 s each side, blur 4 subframes 0.05 s, fog near 4 far 18 m

~~~text
Make a 4 second PS1-style low-poly chase shot for the line [LINE: "So he ran. Down the corridor, past room after room, looking for any way out."].

Look: 960x540 rendered, upscaled x2 with nearest pixels to 1920x1080, 30 fps. Faceted low-poly, per-vertex lighting, vertex snapping to whole pixels of the 960x540 render, affine texture warp 0.5 on the carpet and wallpaper, 15-bit colour with 4x4 Bayer dither. All original: the hotel is the invented "Hotel Marrowgate".

Set: a long hotel corridor 2.2 m wide, 30 m long, floor in 0.5 m quads with a maroon-and-gold carpet canvas (64 px, repeated), wallpaper canvas with a stripe, wall sconces every 3 m as point lights #ffb070 range 2.5 m with halos (use the 6 nearest the runner), doors with pixel-font numbers 401 to 420, a glowing green exit sign at the far end. Fog #0a0606 from 4 to 18 m so the end dissolves.

Cast: a man in a rumpled white shirt and loose tie, realistic proportions, face texture "shock" then "determined" on "way". Running pose: legs swing 0.55 rad, knees up to 0.8, arms pumping, root moving 4 m/s toward the camera.

Camera: starts low (0.9 m) and backs away ahead of him, FOV 46, handheld amount doubled. Whip pan in: yaw ramp from 0.9 rad to 0 over the first 0.16 s; whip pan out over the last 0.16 s. Motion blur 4 subframes over 0.05 s during the whips and while he passes the camera; the rest crisp.

Words on screen: pixel captions, 56 px caps, 5 px black outline, current word yellow #ffe23a, max 3 words, bottom at 150 px.

Sound: footsteps on carpet (soft thuds every 0.3 s), whoosh on both whips, a riser under the last second.

Checks: show me frames at 0.1 s, 2.0 s and 3.9 s; the runner's face must be visible at 2.0 s and no sconce may block it.
~~~

#### P48 Token kiosk POV insert
- Makes: a 3 s first-person insert where a hand trades coins for a token and a counter pops
- Route: either (better: three.js)
- Settings: 1920x1080, 30 fps, 3 s, internal 960x540 x2, FOV 50 POV, unlit screen, floaters, captions on

~~~text
Make a 3 second PS1-style low-poly POV insert for the line [LINE: "Real money goes in. Shiny tokens come out. And just like that, it stops feeling like money."].

Look: render at 960x540, upscale x2 with hard pixels to 1920x1080, 30 fps. Per-vertex lit faceted meshes, vertex snapping to whole render pixels, 32-level colour with Bayer dither, tiny nearest-filtered canvas textures. Everything invented: the arcade is "Pixie Pier Arcade", tokens show a star, no real currency art.

Scene: first-person view at 1.5 m height, FOV 50, looking down 25 deg at a token kiosk: a slanted metal panel (#80848f to #c3d2dd), a coin slot, a tray, and a small screen (unlit, pixel font) that reads "CREDITS 0" then counts to "CREDITS 20" in steps. Background: blurred-by-fog arcade cabinets with glowing marquees in #ff3ea5 and #19d3e8, fog #120a18 from 3 to 10 m. One warm point light #c0a080 above the kiosk, range 2.5 m.

Action: from the bottom of the frame a hand and sleeve enter (palm box plus five finger boxes, sleeve a 5-sided cylinder in denim canvas) holding a stack of 4 coins. 0.0 to 1.0 s: hand moves to the slot; coins drop with a springy pop. 1.0 to 2.0 s: 20 gold tokens (#d9a62a, star canvas) spill into the tray with seeded bounces, all computed from time. 2.0 to 3.0 s: the counter lands on 20 on the word "tokens"; small "+" sparkles float up and fade over 1.2 s. Slow push-in of 0.2 m, gentle handheld.

Words on screen: 5x7 pixel captions, 56 px caps, 5 px black outline, current word #ffe23a, said words white, 3 words max, 150 px from the bottom; keep them clear of the screen on the kiosk.

Sound: coin clinks as ticks, a cascade of pops for the tokens, a ding on the counter.

Checks: show me frames at 0.5 s, 1.5 s and 2.6 s; the hand must hold the coins until the slot, nothing floats.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| A huge flat-coloured block filled part of the frame | The camera was inside or just behind a prop (cabinet, pillar, chair back, a head): move the camera or test the camera-to-subject line against prop bounds; remove the prop for that shot |
| The hero's key line was seen from behind | Characters face +Z: put the camera on the side they face (for a seated hero facing -Z, the camera goes at lower Z) and hide whatever stands there |
| Floating signs and tags came out mirrored | They copied the camera rotation before the camera moved that frame: orient billboards in the render step after the final camera update |
| Seated extras faced away from their table | Chair yaw and body yaw differed by pi: set rotation.y = atan2(dx, dz) toward the table |
| People floated or sank into the floor | Standing root y = 0; seated root y about 0.02 at the chair with hips at 0.52 m on a 0.55 m seat |
| The scene was nearly black | Only far lamps were lit, or the shot forgot to set lights: add a point light near the subject, raise ambient, set lights every frame in every shot |
| Faces washed out or got a harsh dark jaw | Point light too strong or too close, ambient too low: close-ups get ambient about #3a3034 plus one soft key, point colours at most #c0 per channel |
| Daylight still showed after "they covered the windows" | Window covers defaulted to open: default to covered and open them only in the shots before that beat |
| A hand covered the face in a close-up (drinking, smoking) | Reduce the arm angle, or bring a separate hand-and-sleeve prop in from below the frame |
| A glass or lighter floated without a hand | Props placed by maths drift: put them at the hand's world position every frame, or use a hand prop |
| Sign text was cut off at the frame edge | Wrong screen side for this camera: work out which world axis is screen-left, move the sign or pull the camera back |
| Tables overlapped in a "rearrange" shot | Hand-picked targets collide: generate the layout (e.g. a maze by depth-first search) and animate from a neat grid to it |
| Hair read as spikes, a bell or bars across the face | Pieces stuck out of the skull or hung in front of the face: keep them flush with the cap, front strands behind the face plane, bangs at about 0.7 rad |
| Frames flickered between shots rendered by different workers | State accumulated across frames (`+=`, unseeded random): compute everything from local time, seeded PRNG only |
| Big floors stayed flat-lit, lamps did nothing | Per-vertex lighting needs vertices: subdivide floors and walls into about 0.5 m quads |
| Textures shimmered on floors in wides | Add mipmaps to floor and wall canvases (keep nearest magnification) |
| Low-res render looked blocky, faces unreadable | 320x240 was too coarse: render 960x540 and upscale x2 |
| The upload looked smeared and blocky | Dither and vertex jitter need bitrate: encode about 40 Mbps (CRF 14) |
| The film felt like a prototype | Faces did not act and poses were stiff: change expression on the word every shot, idle motion under every pose, motivated lamp light with halos and pools, blob shadows, dressed sets |

### Ship check

- [ ] Test frame at 2.0 s: one render pixel = exactly 2x2 screen pixels; colour values fall on 32 levels per channel (sample 10 pixels).
- [ ] Vertex wobble visible on moving objects across 3 consecutive frames; skies and signs steady.
- [ ] No CRT, scanline, bloom or chroma effects anywhere.
- [ ] Every shot calls its own lights; no near-black frame unless the script says dark (mean luma above about 0.12).
- [ ] Hero faces visible and front-lit on their key lines; never the back of the head on a key word.
- [ ] No camera inside geometry, no pillar or chair back covering the subject (contact sheet every 3 s).
- [ ] Expression changes land within 2 frames of their words (check 5 words).
- [ ] Every shot 1.5 to 4 s, cut 0.05 s before the sentence; no run of 3 same-size shots.
- [ ] No mirrored signs, no clipped sign text, no floating props, no feet through floors.
- [ ] Captions: max 3 words / 15 characters, 56 px caps, 5 px black outline, current word #ffe23a, not over a face.
- [ ] Two renders of the same frame are pixel-identical (determinism).
- [ ] Fade in 0.25 s at the start, fade out 0.8 s at the end.
- [ ] Mix about -14 LUFS, voice clearly over music; SFX on whips, pops, counters.
- [ ] Final mp4 bitrate about 40 Mbps (ffprobe); no blocking in dithered gradients on a frame grab.
- [ ] All characters, signs, names and textures original; no platform logos or catalogue assets.
