# S12. PS1-style shorts (vertical, hard cuts, wobbling low-res 3D)

A 9:16 explainer short that looks like a first-generation 3D console game: vertices that snap to a coarse pixel grid and wobble as the camera moves, textures that swim on big polygons, per-vertex lighting, 15-bit colour with ordered dither, chunky nearest-neighbour pixels. It is lit BRIGHT and readable (a fun explainer, not console horror), cut hard on every clause, and tells ONE strange thing as ONE cause-and-effect chain in 30 to 40 s. The 3D is drawn at 540 x 960 and scaled up by whole numbers to a crisp high-resolution master. This is the vertical shorts format with measured pacing, copy and voice rules; the 16:9 "PS1-style low-poly film" chapter with pixel faces is a different format. Every character, face, prop and sign is original geometry: no platform logos, no console or game covers, no catalogue assets.
**Best route:** three.js (vertex snap, affine warp, per-vertex light and Bayer dither are a few lines of shader; Blender cannot do the first three honestly).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 9:16 only |
| Master resolution | 1080 x 1920 (x2) or 2160 x 3840 (x4) |
| Internal render | 540 x 960, vertex snap step 1.5 internal px (grid of 180 x 320 cells); a chunkier variant is 360 x 640 with snap 1 (x3 to 1080) |
| Upscale | Nearest neighbour, whole-number factor only. Draft and phone copies also scale with nearest |
| Frame rate | 30 fps, every frame rendered; motion is smooth, the wobble comes from the snap |
| Vertex snap | Clip-space XY rounded to the snap grid each frame |
| Affine warp | Screen-linear UV mix: props 0.7, floors, walls and ceilings 0.35 to 0.4; sky domes 0. Subdivide every face to max edge 0.5 m (0.35 m on hero floors) |
| Lighting model | Per-vertex (Gouraud) with half-Lambert wrap 0.35; at most 8 point + 2 directional lights per frame (the 8 nearest the camera) |
| Colour depth | 5 bits per channel (32 levels), 4 x 4 Bayer ordered dither at strength 0.5 (night 0.55) |
| Textures | Painted by code at 16 to 128 px, about 64 texels per metre (small macro props 256 to 512 texels/m), posterised to 5 bits, nearest filter, no mipmaps, binary alpha |
| Post per look | day: bloom 0.22 above 0.86 (knee 0.1), vignette 0.16, grain 0.012, contrast 1.06, saturation 1.12, highlight shoulder 0.8. interior: bloom 0.28 above 0.82, vignette 0.20, grain 0.012, saturation 1.10, exposure 1.02. night: bloom 0.45 above 0.70, vignette 0.25, grain 0.015, contrast 1.08. void: bloom 0.35 above 0.78, vignette 0.12, grain 0.01, saturation 1.15. Bloom at quarter resolution. Hard limits: bloom 0.3 or less on day/interior, vignette 0.2 or less, grain 0.015 or less |
| Light rig, bright office | ambient `#4e4a44`, hemisphere sky `#9a968e` / ground `#5a4c3c`, near-white key `#fff0d8` 0.62 from high front-left, ceiling troffer point `#fff4e4` 0.85 range 6.5 m, cool screen point `#a8c8ff` 0.7 range 1.8 m (two-temperature rule) |
| Light rig, concept void | ambient `#2a2a30`, hemisphere `#8a8a9a` / `#2a2a30`, white key 0.8 from front-top-left, cool rim `#c8d8ff` 0.35 from right |
| Key light colour | Saturation under 0.15; the colour of a set comes from ambient, fog, emissives and the grade, never from tinted keys |
| Fog | Per-vertex linear; background colour = fog colour always. Bright office `#e0d8c8` from 6 to 16 m; void black from 30 to 60 m |
| Shadows | No shadow maps. Soft blob shadow decal under every grounded object (flat core 35% or more), plus vertex-colour darkening at floor contact |
| Palette | caption yellow `#ffe52a`, big-number green `#6aff3a`, impact pink `#ff3a8a`, callout leader `#ffe14a`, outline black `#101010`; sets saturated primaries with near-white highlights, no crushed blacks |
| Fonts | Captions: bold Arial-style sans (Arimo Bold or Liberation Sans Bold, open licence). Big numbers: a 900-weight black sans (Archivo Black or similar). Diegetic screens and HUD: VT323 (16 / 20 / 24 / 32 px internal), Silkscreen (8 / 16), Press Start 2P (titles 8 / 16). All drawn at internal resolution with alpha thresholded, so glyphs are hard pixels |
| Camera | Vertical FOV 45 deg default (29 mm on a 24 mm-tall sensor), 40 deg for close-ups (33 mm), 50 deg for voids (25.7 mm). Elevation 5 deg. Eye height 1.6 m standing, 1.2 m seated. Face close-up about 0.55 m at 40 deg; full body about 3.2 m at 45 deg. Clearance 12 cm from any surface (3 cm on macro with near plane 0.01) |
| Subject fill | ECU 100%, CU 90%, MCU and MS 85%, full shot 82%, insert 80%, wide 50% of the limiting frame dimension; never under 25% |
| Shot length | 1.0 to 3.5 s, median 2.3 s, mean 2.8 s; punch words 0.4 to 1.0 s; about 13 shots (6 to 20) in a 34 s short |
| Cuts | Hard cuts landing 0.05 s before the anchor word. No fades in or out, no black dips. Match-dissolve 0.35 s only when the SAME framing changes state. White flash 0.4 strength, 2 to 3 frames, only on impacts. Same-set cuts change angle by 20 deg or more, or distance by 0.6 m or more |

### Cast

- Proportions (50th percentile, metres): stature 1.75 (women 1.63), eye 1.63, shoulder 1.44, elbow 1.08, hip joint 0.92, knee 0.50, seated eye 1.20, shoulder breadth 0.42, head 0.23, upper arm 0.30, forearm 0.26, hand 0.19, thigh 0.44, shin 0.42.
- One recurring everyman protagonist of your own design, in a costume that contrasts with every set wall (a jacket colour that matches the wallpaper makes him read as two different people). Extras get role costumes that read at 540 px: white coat, orange jumpsuit, hi-vis vest, pilot epaulettes.
- Build A (primitives, recommended): jointed low-poly body from tapered, 45 deg chamfered prism blocks (pelvis, belly, V-shaped chest), not plain boxes; flat textured fronts for clothing (seams, pockets, belt, laces painted in the 64 texel/m texture). Head: a shaped low-poly skull (jaw, chin, brow ridge, cheekbones) with ONE continuous wrap texture (512 x 256, face centred at u = 0.5) holding skin shading, hair region, and a dynamic layer for eyes, brows and mouth. Hair: a shell with a ragged hairline that hugs the skull, ending above the ears and above the eyebrows.
- Faces: 12 exaggerated expressions (neutral, smile, grin, shock, scared, sad, angry, pain, sleep, scream, smug, confused) plus blink and eye look. Expressions are big: the reference style lives on screaming, shocked and dead-eyed faces.
- Hands: never straight flat boards. Give every pose a relaxed finger curl (fingers about -0.55 rad, index -0.4 rad) unless the pose sets them (point, cheer).
- Build B (rigged GLB): a CC0 low-poly character (3 to 8k triangles, humanoid rig) plus a CC0 universal animation library (Quaternius publishes one). Re-material it with the PS1 shader, resample its base colour to 256 px and posterise to 5 bits; multiply light by 0.8 to 0.9 if the texture was painted bright.
- POV first-person hands appear in about 40% of reference shorts: arms 0.075 m either side of centre, raised 0.2 m, rolled inward, thumbs attached on the front of the held object.
- Never: a real person's likeness, a mascot or character that resembles a known game hero, a face texture that changes projection inside one triangle, a body with parts missing (remove the whole body or nothing).

### Stages

- Real sizes: desk and table top 0.74 to 0.76 m (depth 0.6 to 0.75), kitchen counter 0.90 x 0.60, bar 1.05, chair seat 0.45 (depth 0.42), sofa seat 0.42, bed top 0.55 to 0.6, door 2.03 x 0.91 with handle at 0.95 to 1.0, window sill 0.9 and head 2.1, ceilings 2.44 to 2.7 home / 3.0 or more commercial, 20 inch CRT 0.5 x 0.45 x 0.48, phone 0.072 x 0.15 x 0.008. Street: lane 3.5 to 3.7, sidewalk 1.5 to 2.5 with 0.15 kerb, sedan 4.6 x 1.8 x 1.45, streetlight 6 to 10 m, storey 3.0.
- Every set is dressed: wallpaper, trim and pictures on walls, furniture on every wall, props on surfaces, parked cars and poles on streets. No empty dark rooms. Open cabinet fronts and cavities get real panels and handles, never a flat near-black box (it reads as a hole).
- Coplanar things (posters, screens, labels, road lines, blob shadows) sit 12 mm off their surface with polygon offset (-2, -8); screens 3 mm in front of a bezel. Vertex snap shifts depth enough to swallow anything closer.
- Concept voids for inner or abstract beats: one object over an animated liquid-noise background (flesh red, green goo, blue water, purple, circuit, gold), fog to black.
- Fictional brands only: invent can labels, shop signs and app names. Name real things in the narration only if needed, never on a surface.
- Comparisons in 9:16 stack in depth or height, never left and right: at 45 deg vertical FOV the frame is only about 26 deg wide (under 1.2 m of width at 2 to 3 m).
- Sky domes: the far plane must exceed dome radius plus the camera's distance from the dome centre; 32 or more segments, no affine.

### Motion law

- The characters move, the camera mostly does not: locked-off or slow drift (ease with 18% soft ends), push-in for revelation, pull-out for scale, orbit 20 deg to examine an object, dolly along for a journey. Turn rate at most 45 deg/s. Deterministic handheld (smooth noise) 2 to 4 mm on macro, 6 to 10 mm in rooms, about 2 cm on walks.
- Something moves in every beat: a pose change, a prop action, or a push. Held poses breathe (chest and shoulder sway plus slow head drift).
- Reactions: hold, a 0.1 s anticipation counter-move of 12%, a 0.26 s move into the new pose with about 8% overshoot, settle. Start the reaction 0.04 to 0.12 s into the beat; the OPENING beat starts already settled so frame 1 is a clean pose.
- Walks: phase about 5.8 rad/s for 1.2 m/s, stride 0.47 to 0.6 rad, hip drop so the planted foot stays on the floor; with a clip, move the root at the clip's measured ground speed (1.1 to 1.5 m/s for a 1.75 m person). Walking in place reads floaty.
- Arm poses: mirror limb DIRECTIONS (negate x), never mirror Euler rotations (one arm comes out folded). To bring a forearm across the chest, twist the shoulder negative on the left, positive on the right. Check contact poses (folded arms, hand on face) from two angles at full size.
- Literal gags over metaphors: "a ticket" shows a ticket, "nobody in the driver's seat" shows a see-through cabin with an empty seat. Test: would this frame look different if the claim were false?
- A glitch or vanish exit removes the WHOLE body at once (visibility stutter, lateral jitter, heavy snap, bold full-width glitch bars), then match-cuts to the arrival from the same side.
- Banned: fades, black dips between cuts, cameras inside geometry, a non-subject prop owning more than 30% of the frame from under 2 m (unless a declared dirty foreground).

### Words on screen

- Captions: bold sans (Arimo Bold class), cap size about 4.2% of frame width (23 px at 540 internal = 45 px at 1080), fill `#ffe52a`, black outline 2 px internal plus a 2 to 3 px drop shadow, all lowercase, punctuation removed except ? and !, centred, centre line at 66.5% of frame height. 1 to 4 words, at most 20 characters, new group after a 0.25 s pause or a full stop. No box, no per-word highlight, one phrase at a time. Show 0.03 s before the first word, hold until the next group or 0.35 s after the last word.
- Captions are drawn at INTERNAL resolution and alpha-thresholded, then upscaled with the picture: hard pixel edges, no anti-aliasing.
- If a frame is bright behind the caption and the outline disappears, add a solid black subtitle box for that beat (era-correct) rather than enlarging the text.
- Keep the subject's centre inside x 6 to 90%, y 10 to 80%; above 62% of height while a caption shows; nothing important in the bottom 20% (platform buttons).
- Big numbers ("214 DAYS"): 900-weight black sans, 64 px internal (128 px at 1080), green `#6aff3a` (or pink `#ff3a8a` for a shock), outline `#101010` at size / 9, a 35% white gloss bar across the top third, pop-in with overshoot peaking at 1.38x. Fit the text so its width at 1.38x stays inside 96% of the distance to the nearer frame edge.
- 3D callouts: anchored to a real 3D point with a stepped 1 px leader in `#ffe14a`, a 3 x 3 px dot at the anchor, label 16 px internal with a 1 px black outline. Never fixed screen positions over moving 3D.
- Counters for list stories ("3/7") sit under the caption. Counters never run ahead of the voice.
- Diegetic text (screens, signs, notes) beats overlay text; any readable text prop is at least 3% of frame height and never under the caption.
- At most 3 numbers per short, each shown at the moment it is said.

### Sound

- Copy (the measured standard): 90 to 135 words (median 115), 29 to 49 s (median 34), 3.2 to 3.6 words/s delivered (median 3.44, about 205 wpm), first word at under 0.1 s.
- Arc: 0 to 10% hook (the weirdest concrete image, consequence inside the first sentence, name withheld); 10 to 30% setup as physical actions; 25 to 35% the turn ("You see," or "But"); 35 to 85% escalation chained with "and", "so", "but", each sentence a new picture; 85 to 100% payoff: irony, a one-line moral about the viewer, or a mid-sentence cut-off that loops. No outro, no summary, no call to action.
- Openers that work: "A man...", "If you...", "They would...", "He / She...", "When a [creature]...", "As [someone] was...". Banned: "Did you know", "In this video", "Today", "For decades", "Ever wondered".
- Craft: physical verbs (yank, snap, bolt, grind), exact odd numbers with an everyday scale ("as heavy as a pineapple"), one deadpan joke in the last 40%, commas only where a breath is natural (TTS turns every comma into dead air). A separate fact-check pass marks every claim kept, softened or removed.
- Voice: any TTS (a free local one such as Piper or a local neural voice works), fast and slightly breathless at 1.1 to 1.25x speed. Optional gap-closing: treat 10 ms windows under -55 dBFS RMS and -43 dBFS peak as silence, leave gaps under 160 ms, shrink longer gaps toward 100 ms (cap 180 ms) with 10 ms equal-power crossfades; never touch voiced audio. Typical result: 38 to 40 s raw becomes 35 to 36 s.
- Voice level -16 LUFS, -1.5 dBTP, 0.03 s lead-in, 0.6 s tail. Default is voice only. If music or effects are wanted: a quiet bed ducked under the voice, sparse effects (whoosh, blip, thud, click, riser), final -14 LUFS.
- Transcription mishears numbers and names: captions must show the SCRIPT words with the transcriber's timing; fix out-of-order times by hand.

### Route 0: the shipped engine

This style ships as a standalone pack with its own renderer: `packs/ps1-shorts/` in the engines folder (`node TOOLS/engine.mjs where` prints that folder). Read the pack's own SKILL.md and follow its setup; it brings its template project, scene API and render scripts. Use the pack for whole videos when it is there. The voice, captions and mix steps (K3 to K6) work the same with our tools. Without the pack, build the style from scratch with Route A below.

### Route A: three.js

1. `node TOOLS/new.mjs my-ps1 --size 1080x1920 --fps 30 --dur 36` (use `--size 2160x3840` for a 4K master; the internal render stays 540 x 960). Fonts and any GLB go in `my-ps1/assets/`.
2. Script (rules in Sound), voice, then `node TOOLS/captions.mjs my-ps1 --audio audio/voice.wav --script script.txt --max-words 4`. Check that every script word came back; fix numbers in `words.json`.
3. Beat list: one beat per clause, start = anchor word onset minus 0.05 s, the first beat at 0. Store anchors as phrases and look them up in `words.json`, so a new voice re-times the whole edit. All in-shot timings are relative to the beat start or a word, never absolute seconds.
4. Renderer: `antialias: false`, `setPixelRatio(1)`. Render the scene into a `WebGLRenderTarget(540, 960)` with depth, `NearestFilter`, then a fullscreen pass to the 1080 x 1920 `film` canvas (Snippet 2). Use the same nearest scale for the overlay.
5. Materials: one custom `ShaderMaterial` (Snippet 1) for everything lit; share the light and fog uniform objects between all materials (a `material.clone()` deep-copies uniforms and silently freezes lights and fog on the clone). Skinned meshes need the skinning chunks in the vertex shader; instanced meshes need the instance matrix, or they vanish.
6. Geometry: subdivide every plane and box so no edge exceeds 0.5 m; build floors from subdivided grids, never one big quad. Custom geometry must have normals and UVs (else it renders black). Origins at the bottom-centre contact point, fronts toward +Z.
7. Textures: `CanvasTexture` painted by code (tiles, wood, wallpaper, labels, faces), 16 to 128 px, posterised to 32 levels, `NearestFilter`, `generateMipmaps = false`.
8. Lights: pick the 8 point lights nearest the camera each frame and write them into the shared uniforms; two-temperature rule per set.
9. Characters: primitives with pose functions of time, or a GLB. For GLB clips do NOT rely on `AnimationMixer` playback state: sample each track's interpolant at the clip time and write the bones every frame (Snippet 3), restoring the bind pose first, so any frame renders identically in any order and additive head turns never pile up.
10. Overlay: a 540 x 960 2D canvas with `imageSmoothingEnabled = false`; draw captions, big numbers and callouts, threshold alpha at 0.5, then draw it over the upscaled frame with nearest scaling.
11. Check: `node TOOLS/preview.mjs my-ps1 --t 0.15` (the thumbnail frame must be a settled pose), `--t 2.0`, then `--sheet 12` and a second sheet at beat starts. Render: `node TOOLS/mix.mjs my-ps1 --voice audio/voice.wav --cues cues.json`, then `node TOOLS/render.mjs my-ps1 --audio out/mix.m4a`. Phone copy: scale to 720 x 1280 with nearest and keep it under 30 MB (K6).

Snippet 1, a PS1 surface (my own; per-vertex light, snap, affine, per-vertex fog):

```js
const U = { uRes: { value: new THREE.Vector2(540, 960) }, uSnap: { value: 1.5 },
  uKeyDir: { value: new THREE.Vector3(-0.8, -0.55, -0.15).normalize() }, uKey: { value: new THREE.Color(0xfff0d8).multiplyScalar(0.62) },
  uSky: { value: new THREE.Color(0x9a968e) }, uGround: { value: new THREE.Color(0x5a4c3c) }, uAmb: { value: new THREE.Color(0x4e4a44) },
  uFogCol: { value: new THREE.Color(0xe0d8c8) }, uFogNear: { value: 6 }, uFogFar: { value: 16 } };
const ps1 = (map, affine = 0.7) => new THREE.ShaderMaterial({ uniforms: { ...U, map: { value: map }, uAff: { value: affine } },
  vertexShader: `uniform vec2 uRes; uniform float uSnap; uniform vec3 uKeyDir, uKey, uSky, uGround, uAmb; uniform float uFogNear, uFogFar;
    varying vec3 vLight; varying vec3 vUvw; varying vec2 vUv; varying float vFog;
    void main(){ vec3 n = normalize(mat3(modelMatrix) * normal); vec4 vp = modelViewMatrix * vec4(position, 1.);
      vec4 cp = projectionMatrix * vp; vec2 g = uRes * .5 / uSnap; cp.xy = floor(cp.xy / cp.w * g + .5) / g * cp.w;
      float d = max((dot(n, -uKeyDir) + .35) / 1.35, 0.);
      vLight = uAmb + mix(uGround, uSky, n.y * .5 + .5) + uKey * d;
      vUv = uv; vUvw = vec3(uv * cp.w, cp.w); vFog = smoothstep(uFogNear, uFogFar, -vp.z); gl_Position = cp; }`,
  fragmentShader: `uniform sampler2D map; uniform float uAff; uniform vec3 uFogCol; varying vec3 vLight; varying vec3 vUvw; varying vec2 vUv; varying float vFog;
    void main(){ vec2 uv = mix(vUv, vUvw.xy / vUvw.z, uAff); vec4 c = texture2D(map, uv); if (c.a < .5) discard;
      gl_FragColor = vec4(mix(c.rgb * vLight, uFogCol, vFog), 1.); }` });
// vUv is perspective-correct. Interpolating (uv * w, w) and dividing in the fragment cancels the correction,
// giving the screen-linear (affine) UV of the old hardware; uAff mixes the two (props 0.7, floors 0.35).
```

Snippet 2, the final pass at master size (grade, shoulder, vignette, grain, 4 x 4 Bayer dither to 5 bits, nearest upscale):

```js
fragmentShader: `uniform sampler2D tLow; uniform float bloomAmt, vig, grain, dith, sat, con, shoulder, frame; uniform sampler2D tBloom;
  varying vec2 vUv;
  float bayer(vec2 p){ vec2 q = mod(floor(p), 4.); float i = q.x + q.y * 4.; return mod(i * 7. + floor(i / 4.) * 3., 16.) / 16.; }
  void main(){ vec2 px = floor(vUv * vec2(540., 960.));                        // nearest: one internal pixel per block
    vec2 uv = (px + .5) / vec2(540., 960.);
    vec3 c = texture2D(tLow, uv).rgb + texture2D(tBloom, uv).rgb * bloomAmt;
    c = mix(c, min(c, shoulder + (1. - shoulder) * (1. - exp(-(c - shoulder) / (1. - shoulder)))), step(shoulder, c));
    float l = dot(c, vec3(.299, .587, .114)); c = mix(vec3(l), c, sat); c = (c - .5) * con + .5;
    vec2 d = uv - .5; c *= 1. - vig * smoothstep(.2, .8, length(d * vec2(.5625, 1.)) * 1.6);
    c += (fract(sin(dot(px + frame, vec2(12.9898, 78.233))) * 43758.5453) - .5) * grain;
    c = floor(c * 31. + .5 + (bayer(px) - .5) * dith) / 31.;
    gl_FragColor = vec4(clamp(c, 0., 1.), 1.); }`
```

Snippet 3, a GLB clip as a pure function of time (no mixer state):

```js
function makeSampler(clip, root) {
  const parts = clip.tracks.map(tr => { const [node, prop] = tr.name.split('.');
    return { obj: root.getObjectByName(node), prop, interp: tr.createInterpolant() }; });
  return (time) => { const tt = Math.min(time % clip.duration, clip.duration - 1e-4);
    for (const p of parts) { if (!p.obj) continue; const v = p.interp.evaluate(tt);
      if (p.prop === 'quaternion') p.obj.quaternion.fromArray(v);
      else if (p.prop === 'position') p.obj.position.fromArray(v);
      else if (p.prop === 'scale') p.obj.scale.fromArray(v); } };
}
// per frame: skeleton.pose(); walk(t - beat.t0); then add head turns; root.position.z = z0 + speed * (t - beat.t0)
```
(GLTFLoader strips `.` `:` `[` `]` `/` from node names, so `thigh.L` arrives as `thighL`; log the bone map of every new rig once and check both sides were found.)

### Route B: Blender MCP

Blender is a poor fit for this style. Vertex snap in screen space, affine texture warp and per-vertex Gouraud lighting are rendering-pipeline effects that EEVEE and Cycles do not expose; Geometry Nodes can only fake the snap in world or camera space, and the affine swim cannot be reproduced. What Blender does well here is the low-res render, nearest textures, the 5-bit colour, the bright two-temperature light and real character animation. Use it when the user wants Blender or already has the sets there, and accept a "clean low-poly with 15-bit colour" result, or render in Blender and push the cast and sets to three.js as GLB.

1. Save the file first (`ps1_short.blend`). Scene 30 fps, resolution 540 x 960 at 100%, frame range from the voice length.
2. Engine: EEVEE (fast; no need for path tracing at 540 px). Colour management **Standard**, look None (AgX / Filmic would compress the saturated primaries and grey the highlights the style keeps near-white). Film filter size at its minimum (check the name and range in your version); no motion blur; shadows off on lights (blob decals do the grounding).
3. Camera: sensor fit Vertical, sensor height 24 mm; lens 29 mm (45 deg), 33 mm (40 deg close-ups), 25.7 mm (50 deg voids); clip start 0.05 m (0.01 for macro).
4. Materials: Principled BSDF roughness 1, specular 0; every Image Texture node interpolation **Closest**; textures 16 to 128 px painted by code (Python PIL or a canvas exported to PNG) at about 64 texels per metre.
5. Light (bright office): world `#4e4a44` strength 1; Sun `#fff0d8` strength 2.5, angle 20 deg (soft); Area `#fff4e4` 1 x 0.3 m at 2.35 m height, 80 W (the troffer); Point `#a8c8ff` 15 W, radius 0.05 m at the screen. Mist pass for fog: start 6 m, depth 10 m, mixed toward `#e0d8c8` in the compositor.
6. Fake snap (optional): a Geometry Nodes modifier with Set Position = Snap(position, 0.01 to 0.02 m) on moving characters only. It jitters in world space, not on the pixel grid; keep it subtle or skip it.
7. Characters: import a CC0 GLB character and a CC0 animation library; actions as NLA strips; walk root speed = the clip's measured speed. Expressions: an image-texture face strip with a keyed UV offset (constant interpolation).
8. Compositor: Glare node (type Bloom where available, else Fog Glow), threshold 0.86, mix low (about 0.2); Posterize node with 32 steps for 15-bit colour; Ellipse Mask + Mix for vignette 0.16.
9. Render PNG frames, then upscale with nearest and, if you skipped the Posterize node, add the 5-bit ordered dither in ffmpeg. For example `scale=1080:1920:flags=neighbor`; for Bayer quantisation try `scale=540:960:sws_dither=bayer,format=rgb555le,format=rgb24` before the upscale, and compare one frame against the three.js look, because dither support varies by ffmpeg build. Then `node TOOLS/mix.mjs ... --mux <video.mp4>`. Captions: burn them with the overlay page at internal size and nearest upscale (K4).

```python
import bpy
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 540, 960, 100
s.render.fps = 30
s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
for img_node in [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type == 'TEX_IMAGE']:
    img_node.interpolation = 'Closest'
cam = bpy.data.objects.get('CAM_ps1') or bpy.data.objects.new('CAM_ps1', bpy.data.cameras.new('CAM_ps1'))
if cam.name not in s.collection.objects: s.collection.objects.link(cam)
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24; cam.data.lens = 29; cam.data.clip_start = 0.05
s.camera = cam
bpy.ops.wm.save_mainfile()
```

### Which route when

three.js, clearly: the signature (snap wobble, affine swim, Gouraud light, Bayer 5-bit) is about 40 lines of shader, every frame is a pure function of t, and a 36 s short renders quickly at 540 x 960. Pick Blender only to model or pose a hero asset or a dense set by eye, then export GLB into the three.js project; a Blender-only render loses the wobble and the swim, which are what make it read as a first-generation console.

### Shot cards

#### P49 Whole PS1-style vertical short
- Makes: a complete 34 s 9:16 PS1-style explainer, one hard cut per clause
- Route: three.js
- Settings: 1080x1920 (or 2160x3840), 30 fps, about 34 s, internal 540x960, snap 1.5, 5-bit Bayer dither, nearest upscale

~~~text
Make a 34 second vertical short (1080x1920, 30 fps) in a PS1-style look about [TOPIC: why pilots and co-pilots are served different meals].
Look: first-generation console 3D, but lit bright and readable. Draw the 3D at 540x960 and scale up with nearest neighbour only. Vertices snap to a 1.5 px grid (visible wobble), textures swim slightly (affine 0.7 on props, 0.35 on floors and walls, faces subdivided to 0.5 m), per-vertex lighting, 15-bit colour with 4x4 Bayer dither at 0.5, code-painted textures at 64 texels per metre with nearest filtering. Bloom at most 0.3, vignette at most 0.2, grain at most 0.015. Each set has one warm and one cool motivated light; keys near-white; fog colour equals the background. Blob shadows under everything grounded. All brands, signs and characters invented.
Scene / Shots: first write a 115 word script at 3.4 words per second: the hook is a concrete picture with its consequence in the first sentence, "You see," at about 30 percent, escalation chained with and, so, but, one deadpan joke near the end, no outro. Fact-check every claim in a separate pass. One beat per clause, hard cuts 0.05 s before each anchor word, shots 1 to 3.5 s (median 2.3 s). Recurring invented hero: 1.75 m, mustard bomber jacket #c89a2a, grey trousers, short black hair, big expressive face. Sets at real sizes: an aircraft galley, a cockpit, a void with a liquid-noise background for the body-science beat.
Motion: characters act (anticipation, snap, 8 percent overshoot, settle); camera mostly locked or slow drift, 45 degree FOV, eye height 1.6 m.
Words on screen: bold sans captions, yellow #ffe52a, lowercase, 1 to 4 words, about 45 px at 1080 wide, black outline, centred at 66.5 percent height, drawn at internal resolution as hard pixels. At most 3 big green #6aff3a numbers.
Sound: voice only, fast TTS, first word under 0.1 s.
Checks: show me frames at 0.15 s and 2.0 s and a 12-frame sheet before rendering.
~~~

#### P50 POV hands hook shot
- Makes: a 2.5 s first-person opening shot with hands holding an object toward the lens
- Route: three.js
- Settings: 1080x1920, 30 fps, 2.5 s, internal 540x960, snap 1.5, LOOK interior

~~~text
Make a 2.5 second vertical opening shot (1080x1920, 30 fps), PS1-style, for the first line [LINE: "If you open a hotel minibar at 3 a.m., a sensor bills you before you touch anything"].
Look: first-generation console 3D lit bright. Render at 540x960, nearest upscale x2. Vertex snap 1.5 px (wobble), affine warp 0.7 on props and 0.35 on walls, per-vertex lighting, 5-bit colour with 4x4 Bayer dither at 0.5, bloom 0.28 above 0.82, vignette 0.2, grain 0.012. Code-painted textures, 64 texels per metre, nearest filtering.
Scene: a hotel room at night, readable: warm bedside lamp #ffd9a0 on one side, cool blue light #a8c8ff from the open minibar on the other. Minibar 0.5 m tall under a desk at 0.75 m, its shelves stocked with invented cans ("FIZZO" lime, "NORTHPEAK" water). A small red sensor LED glows on the door.
Shots: first-person POV at seated eye height 1.2 m, 45 degree vertical FOV, looking down 20 degrees. Two low-poly forearms enter from the bottom, 0.075 m either side of centre, raised 0.2 m, rolled inward; the right hand pulls the door open, the left hovers near a can. The frame is busy and lit from the very first frame, the pose already settled at 0.0 s.
Motion: the door swings 70 degrees between 0.2 and 0.9 s (eased); at 1.4 s the LED flashes and the hand jerks back (0.1 s anticipation, 0.26 s move, small overshoot). Handheld noise 6 mm.
Words on screen: big number "$12.50" in a 900-weight black sans, green #6aff3a, black outline, pops in at 1.4 s with overshoot, fitted so it never touches the frame edge at its peak, placed in the upper third. Captions lowercase yellow #ffe52a bold sans, about 45 px at 1080, at 66.5 percent height.
Sound: voice only.
Checks: show me the frame at 0.1 s (it is the thumbnail) and at 1.6 s.
~~~

#### P51 Concept void number reveal
- Makes: a 3 s abstract beat, one object over an animated liquid background with a 3D callout
- Route: three.js
- Settings: 1080x1920, 30 fps, 3 s, internal 540x960, snap 1.5, LOOK void

~~~text
Make a 3 second vertical shot (1080x1920, 30 fps), PS1-style, for the line [LINE: "because your stomach lining replaces itself every four days"].
Look: first-generation console 3D, void look: bloom 0.35 above 0.78, vignette 0.12, grain 0.01, saturation 1.15. Render at 540x960, nearest upscale. Vertex snap 1.5 px, per-vertex lighting, 5-bit colour with 4x4 Bayer dither at 0.5, nearest-filtered textures.
Scene: no room. Background: an animated liquid-noise field in flesh reds (#7a1020 to #e0506a), slowly flowing, filling the frame; fog to black far away. In the centre floats one low-poly stomach about 0.35 m tall, 300 to 600 triangles, pink #e88a8a with a darker inner fold texture painted at 64 texels per metre, turning 15 degrees per second. Lighting: white key from the upper left at 0.8, cool rim #c8d8ff at 0.35 from the right, near-white key colours only.
Shots: camera at 50 degree vertical FOV, 1.4 m from the organ, 5 degrees above, slow push of 8 cm over the shot with soft ends. Subject centre at 40 percent of frame height, filling about 60 percent of the frame width.
Motion: at "replaces" the stomach surface flickers through four quick texture swaps (2 frames each) as if renewing.
Words on screen: a 3D callout anchored to a point on the organ's surface: 1 px stepped leader in #ffe14a, a 3x3 px dot at the anchor, label "4 DAYS" in a pixel font, white with a 1 px black outline, 16 px at internal resolution; it must follow the turning organ. Captions lowercase yellow #ffe52a bold sans, about 45 px at 1080, black outline, at 66.5 percent height, hard pixel edges.
Sound: voice only; optionally one soft blip on the callout.
Checks: show me frames at 0.2, 1.5 and 2.8 s; the callout must stay above 62 percent height and never cross the caption.
~~~

#### P52 Same-framing state change dissolve
- Makes: a 3.5 s locked-off shot where one object changes state through a 0.35 s match-dissolve
- Route: three.js
- Settings: 1080x1920, 30 fps, 3.5 s, internal 540x960, snap 1.5, LOOK interior, one dissolve

~~~text
Make a 3.5 second vertical shot (1080x1920, 30 fps), PS1-style, for the line [LINE: "and after nine days in the vending machine the sandwich looked exactly the same"].
Look: first-generation console 3D lit bright: interior look, bloom 0.28 above 0.82, vignette 0.2, grain 0.012, saturation 1.1. Render at 540x960 and upscale with nearest only. Vertex snap 1.5 px, affine warp 0.7 on props, 0.35 on the floor and walls, per-vertex lighting, 15-bit colour with 4x4 Bayer dither at 0.5. Code-painted textures, nearest filtering.
Scene: an office corridor with a glass-front vending machine, 1.8 m tall, 0.9 m wide, invented brand "SNAKZ-O-MAT" on its header, rows of invented snacks, a lit interior (cool white #e8f0ff) against a warm wall lamp #ffd9a0 (two-temperature rule). Centre row: one triangular sandwich in a clear pack. A wall calendar to the left of the machine at 1.5 m height. Blob shadow under the machine.
Shots: locked-off, 40 degree vertical FOV, camera 1.3 m from the glass at 1.35 m height, the sandwich at the upper-middle of frame; only a 4 cm slow push.
Motion: from 1.6 s a 0.35 s match-dissolve to the SAME framing nine days later: the calendar page now shows a later date, dust specks on the glass, a coin on the floor, the sandwich unchanged. An invented office worker, 1.75 m, teal cardigan #2f8f88, walks past behind the machine during the second half at 1.2 m/s, feet planted.
Words on screen: big green #6aff3a number "DAY 9" in a 900-weight black sans with black outline, popping in on "nine" in the upper third. Captions lowercase yellow #ffe52a, bold sans, about 45 px at 1080, black outline, at 66.5 percent height.
Sound: voice only.
Checks: show me frames at 1.0, 1.75 and 3.2 s and confirm both halves have identical framing.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| Floor tiles and ceiling grids bent into waves near the camera | Subdivide faces to 0.5 m max edge; affine 0.35 to 0.4 on floors and walls, 0.7 on props; never one big floor quad |
| The first versions were dark, foggy and heavily vignetted, and read as console horror instead of a fun explainer | Bright looks: bloom 0.3 or less, vignette 0.2 or less, grain 0.015 or less; keep the PS1 signature in geometry, snap and textures, not darkness |
| Shots ran 4 to 7 s with black dips and fades, and the scripts were spoken 30% too slowly | Hard cut every clause, median 2.3 s, no fades, no dips; 3.2 to 3.6 words/s, first word under 0.1 s |
| Blob shadows and wall decals vanished | Vertex snap moves depth: lift decals 12 mm and use polygon offset (-2, -8); screens 3 mm off the bezel |
| Red chairs turned brown under green fluorescent light; a bedroom rendered entirely blue | Near-white keys (saturation under 0.15); colour from ambient, fog and grade; one warm and one cool source per set |
| Table tops under a ceiling light clipped to pure white | Highlight shoulder 0.8; flag any frame with more than 25% clipped pixels; give blank white screens content |
| A corridor end showed a black rectangle | Background colour = fog colour whenever geometry ends in view |
| A sky dome showed a pale polygonal hole | Far plane greater than dome radius plus the camera's offset from the dome centre; 32+ segments, no affine on domes |
| Left and right comparisons were cropped | 9:16 at 45 deg is only about 26 deg wide: stack comparisons in depth or height, label with anchored callouts |
| The first frame after each cut showed the previous beat's screen | Order per frame: reset state, then the beat sets state, then live textures redraw from it, then render |
| The opening frame caught the hero mid-flail | Start the opening beat's pose already settled; check a still at 0.1 to 0.2 s, it is the thumbnail |
| Walkers floated 7 to 25 cm at each footfall, and a character stood 15 cm above bare ground undetected | Hip drop that keeps the planted foot down, root speed = clip speed; check feet against the floor on every sampled frame, not only at set-up |
| Additive head turns on top of an animation mixer piled up frame after frame | Restore the bind pose and sample the clip yourself every frame; verify with numbers, not a still |
| Mirrored arm Euler rotations gave one-armed poses; "folded arms" showed arms out to the sides | Mirror limb directions (negate x); left shoulder twist negative, right positive; check contact poses at full size from two angles |
| The hero's cheek showed brown stripes at 3/4 angles | Never mix two UV projections inside one triangle; use one continuous wrap texture; check heads at 0, 45, 90 and 180 deg |
| Hands read as flat planks or broken forearms | Relaxed finger curl on every pose that does not set fingers |
| Big overlay words lost their first and last letters on the pop-in | Fit the text to the animation's true peak scale (about 1.38x), not the settled 1.0 or 1.15 |
| Captions vanished over a white-lit floor | Use a solid black subtitle box on bright beats |
| The gag was not visible (an opaque car for "nobody driving") | Ask whether the frame would differ if the claim were false; show the literal thing (a see-through cabin, an empty seat) |
| Fixed times stopped landing on the words after the real voice arrived | Anchor every beat and in-shot event to a phrase from the word timings, never to hand-typed seconds |
| Rig bones were not found: a prefix rule ate "rig" from "Right", and the loader turned `thigh.L` into `thighL` | Strip prefixes only with their separator; accept a bare trailing L / R; log the bone map of every new rig |
| QA passed but an independent look found counters contradicting the voice, hidden subjects and captions over key text | After your own checks, get a fresh review of sheets made from the current master, fix, then review the re-render |

### Ship check

- [ ] Internal render 540 x 960 (or 360 x 640), upscale nearest by a whole number; a 400% crop shows square pixels and visible 5-bit dither
- [ ] Two frames 1/30 s apart during a camera move show vertices jumping on the pixel grid (wobble present)
- [ ] Mean frame brightness is readable (no beat flagged dark), under 25% clipped pixels on any frame, bloom / vignette / grain within the bright limits
- [ ] Script 90 to 135 words, delivered at 3.2 to 3.6 words/s, first word under 0.1 s, every script word timed
- [ ] Hook frame at 0.1 s is a settled, busy, lit picture with action in progress
- [ ] A cut per clause: 6 to 20 shots, median 2 to 3 s, no shot over 3.5 s without a reason, no fades or black dips, dissolves only on same framing
- [ ] Every cut lands within 2 frames of its anchor word
- [ ] Every beat literally shows the noun or verb being said, and the payoff shows the punchline itself
- [ ] Subject fills 40 to 80% (never under 25%), centre inside x 6 to 90% / y 10 to 80%, above 62% height under captions, nothing key in the bottom 20%
- [ ] Same-set cuts change angle 20 deg or distance 0.6 m; camera never within 12 cm of geometry; turn rate under 45 deg/s
- [ ] Feet on the floor on sampled frames (under 6 cm gap), no feet skating on walks, no body parts through furniture
- [ ] Captions: yellow `#ffe52a`, lowercase, 1 to 4 words, about 45 px at 1080, centre at 66.5%, hard-pixel edges, readable over every frame
- [ ] Big numbers and callouts fully inside the frame on their pop-in frames; at most 3 numbers; counters match the voice
- [ ] Every brand, sign, character and face is invented; no platform logos or game covers; asset licences (CC0 / CC-BY) recorded
- [ ] Voice -16 LUFS (or -14 LUFS final if music was added); phone copy at 720 x 1280 under 30 MB
- [ ] The same frame rendered twice, in a different order, is identical
