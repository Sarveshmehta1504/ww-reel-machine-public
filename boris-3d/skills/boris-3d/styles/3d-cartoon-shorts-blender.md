# S08. 3D cartoon shorts (Blender)

Big-headed cartoon people in fully dressed 3D sets, rendered in Blender EEVEE: white ball heads with drawn grey faces that change on the words, coloured bean torsos, black noodle limbs, ball hands, near-black ink outlines, soft cel light with a shape (window panes, lamp pools, blind stripes), soft contact shadows, creamy depth of field and real motion blur on camera flights. The camera rarely cuts: it flies from framing to framing inside one continuous set and creeps while it holds. Good for explainers, dark comedy, "true story" narrations and mini sitcoms. Typical length 30 to 60 s, 9:16 (1080x1920), or 16:9 (1920x1080) for the same scenes.
**Best route:** Blender MCP (jittered DOF, soft area-light shadows, vector motion blur and contact shading are what make the look, and three.js only fakes them).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 9:16 1080x1920; 16:9 1920x1080 (sensor fits height: same framing height, more width) |
| Frame rate | 30 fps, animated on ones; lip-sync mouths on twos; frame 1 = 0.0 s, frame of a word = round(t x 30) + 1 |
| Engine | EEVEE, 48 samples final, 12 for tests, GI off |
| Colour management | View transform Standard, look None, display sRGB |
| World | #2a2622 at 0.6 indoors; outdoors the sky's top colour; nights 0.6 to 0.9 |
| Skin / heads | #f4f3ef, kept near-white under every light; shade side a light grey, never beige |
| Limbs, hands | #14100c; shoe soles #1a1410; ink #140d0a (near-black, not pure black) |
| Shirt colours | one strong colour per hero, picked a step darker than wanted: e.g. #3a5a8c denim blue, #1e6a6a teal, #8c2f2a brick, #5a3f7a plum, #c08a1e mustard |
| Hair | dark bases only: #2e180b deep brown, #7a3f20 auburn, #1c1a1e black, #8a8478 grey (a warm key lifts hair about 3x) |
| Line weight | inverted-hull ink, about 7 px on screen at 1080 wide, kept constant per frame; heavier on the shadow side (lit side ~30 % of the shadow side) |
| Camera | sensor 24 mm VERTICAL (fits height). 9:16 hfov = 2 atan(6.75 / lens): 18 mm 41 deg, 24 mm 31.4 deg, 35 mm 21.8 deg |
| Lenses | wides 16 to 24 mm; MS / MCU 24 to 35 mm; CU 35 to 40 mm; long-lens CU 40 to 45 mm; top-down inserts 13 to 35 mm |
| Depth of field | focus on the subject's head every frame; f/2.2 (min f/1.9, f/2.4 dressed sets), f/5 to 7 wides, f/8 to 11 exteriors; jittered bokeh, overblur 5 |
| Motion blur | on, shutter 0.3, 1 step; shorter (0.08) keyed only on whip moves |
| Light rig | key AREA 900 W 4 m #fff0dc; rim AREA 320 W 3 m #e8f0ff; fill 40 % below the key in the complementary colour; practicals POINT 22 to 150 W #ffa24a to #ffb466; face kick POINT 16 W shadowless (see Route B) |
| Shadows | soft (big area lights), shadow rays 2, steps 8, shadow pool 1024 MB; decorative lights shadow off |
| Contact shading | AO inside every material: distance 0.35 m, strength 0.55 (darkens to 45 % in tight corners) |
| Post (grade) | bloom 0.5, midtone lift 0.5 -> 0.575, saturation x1.2, unsharp 0.9, vignette pi/5, grain 5; targets luminance ~131, saturation ~113, contrast ~55 (0 to 255) |
| Grammar | 4.5 to 5.5 framings per 10 s; hold median ~21 f (0.7 s); flights authored 16 to 20 f with in-out ease; creep 0.19 % of the distance per frame in holds |
| Cuts / transitions | cut only on a set change or a time jump; a push that accelerates into every set change; dissolves 8 to 12 f where the story jumps |

### Cast

Every character is an original design built from primitives. Total height about 1.3 m (all sizes in metres at scale 1):

- **Head:** UV sphere radius 0.24 (0.48 wide), 48 x 24 segments, centre ~1.05 m above the floor. The head pivot sits at 0.93 of the torso height; the sphere centre sits 0.86 x radius above the pivot. Outline 7 mm.
- **Torso:** capsule radius 0.165, height 0.46, depth x0.8 (x belly 1.0 to 1.3), shaped into a bean (fuller below the middle, narrower at the shoulders, belly forward). Bottom at the hips, 0.42 m. Outline 6 mm.
- **Limbs:** legs 0.42 long, radius 0.023, hips 0.075 off centre; arms 0.47 long, radius 0.021. Each a 3-point curve that bends like a hose, never stiff cylinders.
- **Hands:** black spheres radius 0.05; for a thumbs-up add a mitten (sphere 0.055 squashed 0.8 / 1.2 / 1.25) and a thumb cylinder 0.026 x 0.085.
- **Feet:** coloured shoe sphere 0.058 squashed (0.95, 1.55, 0.62) on a dark sole (1.0, 1.6, 0.3); black feet read as extra hands.
- **Hair:** a cut-sphere shell at radius x1.06, 3 cm thick, hairline at 31 deg elevation (43 deg when brows must read), an ink line along the hairline; buns and quiffs as spheres and tapered tubes.
- **Costume:** collars, tags, ties, lanyards, aprons, badges ON the bean's visual surface (compute it; the capsule radius puts them inside). Decals 1.2 mm off, no outline.
- **Face:** drawn, not modelled: soft grey features, lidded half-oval resting eyes, rings with pupils for surprise, closed arcs for joy, big rounded mouths, brows that ride up onto the hair. Face area 84 % of the head width, centred 3 % below the equator.
- **Smoothness:** spheres 48 x 24, or a Subdivision Surface (viewport 1, render 2) on low-poly parts, placed BEFORE the outline Solidify.

Acting: heads 15 to 20 deg yaw plus 3 to 6 deg roll; expressions land in 5 frames with overshoot, brows 2 frames ahead; a take squashes the head 10 % for 2 f, overshoots by f5, settles by f11; blinks 3 frames, every 45 to 120 frames plus one per beat; breath 0.8 % squash per 3.4 s is the only idle motion; gestures 3 to 5 frames before the stressed word, 3-frame anticipation on big ones.

Never: real people or likenesses, photo faces, a cast copied from any show, arms straight up (they read as antennae: use hands at x +-0.42, y -0.14, z 0.8 m from the hips), object scale on an outlined mesh (bake the scale into the mesh), more than 4 speaking characters in one set.

### Stages

- One continuous set per sequence: four walls, every corner closed, a ceiling only where a camera looks up, REAL holes behind doors and windows, a 360-degree sky cylinder (r ~26 m) outdoors; world colour = the sky's top colour.
- Scale: characters 1.3 m, so furniture is toy-sized: chairs with seats 0.30 to 0.36 m, tables 0.6 to 0.72 m, counters 0.84 to 0.93 m, room height 2.5 to 2.8 m, doors 0.9 x 2.0 m.
- Order: layout, light (test the widest framing), painted surfaces with wear (stains, scuffs, ghost rectangles, a worn path), props, then ONE foreground object per camera.
- Density: no flat untextured area bigger than a sheet of paper on camera; every shelf full; foreground, mid and background in every framing; 8 to 15 readable props in an MS, 25 to 40 in a wide (my working counts). Posters, calendars, wall cables, little lights, floor clutter read at phone size; switches and pens vanish below MCU.
- Layers: painted walls and floor, wall dressing, furniture, clutter, practicals, foreground. Decals 1.2 mm off surfaces, floor inserts 1 cm up.
- Colour script per set: one motivated key with a shape, a complementary fill, rims, glowing practicals. Nights blue-violet and BRIGHT, never realistic: sky #2a2c6e to #5a3f9a, moonlight #7ea6ff, warm practicals #ffb466. Interiors light.
- Shape over detail: pointed folded leaves, thin soft smoke without outline, dust lifted 15 to 35 cm; touching parts need a value step.

### Motion law

- Framings arrive 0 to 3 frames BEFORE their word and hold through it; a beat spoken during a flight is lost.
- Flights: 16 to 20 frames authored (reads as ~13), smoothstep / sine in-out so speed peaks in the middle. Keep at least 0.3 s (0.4 s for wides) of hold between the end of one flight and the start of the next.
- Creep in holds: dolly 0.19 % of the eye-to-target distance per frame, capped at 35 %; 0.04 % near a foreground head.
- Into a set change: a push of 22 to 32 % of the distance over 0.4 to 0.6 s, cubic-in (fastest ON the cut).
- A hit: one decaying jolt, amplitude 0.035 m, 8 frames. Nothing else ever wobbles.
- Lens changes in a hold or on a cut, never mid-flight.
- Walks: stride 0.34 m, bob 0.07 m, arms opposite legs, ease in over 25 %, out over 20 %, paths 0.45 m from furniture.
- Banned: idle wobble, handheld shake, orbiting for its own sake, the same framing twice in a row, a dead-frontal head, a walk into a closed door.

### Words on screen

- Font: a heavy open-licence sans (Archivo Black, Anton, or any similar open-licence font), white #ffffff, outline 6 px #1e1a14, soft drop shadow 2 px at 40 % black.
- Size 74 px at master resolution on the frame's short side (same pixels in 9:16 and 16:9). Centre-aligned at 70 % of the height in 9:16, 82 % in 16:9.
- 1 to 3 words: a group closes after a word over 3 letters or with punctuation; pops 82 % -> 104 % -> 100 % in 110 ms; on at its first word, off at the next group (max 0.6 s after its last word).
- In-world text (signs, screens, documents) carries facts; never a stamp or red verdict word slammed over the picture. Text held 1.5 s or longer after it settles; whole in frame or out of it.
- Burn captions after the render with the K4 overlay page; Blender text objects only when words must sit in 3D.

### Sound

- Voiceover leads: one warm, dry narrator, 150 to 170 words per minute (my own range). Quoted lines are lip-synced; the narrator is never on screen.
- SFX palette: soft whoosh on long flights (-18 dB), pop on a face take, thud on a jolt, tick for clocks, ding for a realisation, cloth rustle on sits, door creak. Keep SFX sparse: one per framing at most.
- Music: none unless asked; then a light bed ducked under the voice.
- Loudness about -14 LUFS for the final mix (K5).

### Route 0: the shipped engine

This style ships with its own engine: `toon-blender` (runtime in `engines/toon-blender/` of the engines folder, its own skill folder in `engine-skills/blender-toon-shorts/`). When `node TOOLS/engine.mjs where` finds the engines, use this route for whole videos: the cast, sets, faces, fonts and finishing passes described in this file are already built. Read `guides/engines.md` first, then the engine skill folder's SKILL.md.

The Blender cartoon engine is the optional Blender pack (large). It runs in Blender, not in the page host: drive it with `node TOOLS/blender-engine.mjs` or through a Blender MCP connection.

**Status: written from the engine's code, not run yet.** Blender would not start on the machine this card was written on, so `blender-engine.mjs` and the sample were checked by reading the code and with `--dry` (it prints the Blender command lines). Do one test frame before you trust it.

**What it is.** 3D cartoon shorts drawn by Blender 5.x (EEVEE): big white heads with drawn faces that change on the words, noodle limbs, ink outlines, a 148-prop library, a flying camera. Each shot is a Python file that the engine's `engine/run.py` runs inside Blender. Engine: `<pack>/engines/toon-blender/`, guide: `<pack>/skills/blender-toon-shorts/` (SKILL.md, then references/engine_api.md). Needs Blender 5.x, a Python 3 with Pillow (the faces are drawn outside Blender) and ffmpeg.

**Headless (recommended).** Start from the sample with `node engine.mjs new toon-blender my-short`, then:
- `node blender-engine.mjs where` shows the Blender, the Pillow Python and the pack it found.
- `node blender-engine.mjs frame my-short --t 1.5` gives one still (half size, 16 samples) in `my-short/out/frame_1.50.png`.
- `node blender-engine.mjs check my-short` builds every shot and prints the contact report (limbs through furniture, nobody on their seat).
- `node blender-engine.mjs render my-short [--from 0 --to 2] [--scale 1 --samples 48] [--audio voice.m4a]` writes `out/final.mp4`.
- `--blender <path>` or `BORIS_BLENDER` picks Blender, `--python <path>` or `CZ_PY` picks the Pillow Python, and `--verbose` prints the whole log. Logs go to `out/.blender/`.
- Underneath, every run is `CZ_PY=<python> <blender> -b --factory-startup --python-exit-code 1 -P <engine>/engine/run.py -- <project>/s01.py --frames 1-30 --scale 0.5 --samples 16 --out <dir>`. That is one Blender per shot, in background mode, with no window.

**Through a Blender MCP connection** (a tool that runs Python in your open Blender). Save your work first, because block 2 empties the open file. Send small blocks. If your tool forgets variables between calls, send blocks 1 to 3 as one call.
1. Setup: `import sys, os, importlib, bpy`; set `ENG='<pack>/engines/toon-blender/engine'` and `PROJ='<project>'`; `os.environ['CZ_PY']='<python with Pillow>'`; `sys.path[:0]=[ENG, PROJ]`; `import cz, char, cam`; reload all three in that order (this clears the old cast list); `sys.modules.pop('cast', None); sys.modules.pop('common', None)`.
2. Clear the scene WITHOUT `cz.reset()`, because it calls `read_factory_settings`, which would also unload the MCP add-on. Use: `for b in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.node_groups): [b.remove(x) for x in list(b)]`.
3. Build (what run.py does): make a `ctx` object with `cz, char, cam`, `args={}`, `lab=cz.LAB`; `ctx.dir = cz.use_scene(PROJ + '/s01.py')`; `ctx.words = cz.words`; load s01.py with `importlib.util.spec_from_file_location` and run `f0, f1 = mod.build(ctx)`. This bakes the faces (they need CZ_PY) and the camera.
4. One frame: `sc = bpy.context.scene`; `sc.eevee.taa_render_samples = 16`; `sc.render.resolution_percentage = 50`; `sc.frame_set(46)`; `sc.render.filepath = PROJ + '/out/mcp_0046.png'`; `bpy.ops.render.render(write_still=True)`.
5. Optional contact report: `import clipcheck; clipcheck.clip_check(char.ALL, f0, f1, step=4)`.
Rendering a frame range in the UI blocks Blender. Render ranges headless with the runner.

**Project files.** `project.json` (`"engine": "toon-blender"`, `"end"`, `"settings": {"format": "portrait"|"landscape"}`), `audio/timeline.json` (phrases with `words: [{w, s, e}]`, read by `cz.words()`), and the shot files at the project root, named letters + digits (`s01.py`). Each shot file has the literal line `F0, F1 = 1, 109` (global frames, 30 fps, frame 1 = 0 s) and `build(ctx)`. Helper modules sit next to them (`cast.py`, `common.py`). `assemble.json` gives the shot order and the dissolves. Optional: a `props/<kind>.py` folder overrides a library prop. The engine writes `faces/` and `.suite/btex/`.

**Settings that matter.** `--samples` = EEVEE TAA samples (engine default 48, 16 for stills, the guide tests at 12). `--scale` = share of 1080x1920 (1920x1080 when the format is landscape). The render engine is always EEVEE, set by `cz.setup()`. Env switches: `CZ_CLIPCHECK=0` skips the contact check, `CZ_AO=0`, `CZ_JITTER=0`, `CZ_SHUTTER`.

**Render times, as the skill's own docs give them** (measured on the original machine, not by us): "Test render: ~1-3 s a frame at 0.4x / 12 samples plus the build (4-8 s)". "Final: ~2.2 s a frame per Blender with 4 in parallel (day sets), ~6.3 s for dense night sets; a 60 s film 35-70 min". "48 -> 24 samples saves only 16-28 %". The guide also says "8-10 Blenders filled a 16 GB card and every frame took 90 s instead of 2", so run at most 4 at a time. The runner runs one at a time.

**Limits.**
- Untested here (see the top).
- The code uses Blender 5.x names (`BLENDER_EEVEE` and the 5.x shadow and raytracing options); older versions are likely to fail in `cz.setup`.
- Without a Pillow Python the log says `CZ FACES MISSING` and the heads have no faces.
- Dissolves need the Pillow Python too (the engine's `tools/assemble.py`); without it they become cuts.
- No grade, captions or sound in the runner: use `captions.mjs` and `mix.mjs`. The guide's `tools/post.py` is the original finish.
- The guide was written for the desktop app. Where it says render_frames, the preview or export, use `frame` and `render` here.

### Route A: three.js

Chapter S07 ("3D cartoon shorts (three.js)") builds the same cast, sets, grammar and faces with the shipped tools; follow it when Blender is not connected. It cannot match: jittered DOF with clean bokeh on foreground edges (bokeh passes ring), soft shadows from 4 m area lights (three.js area lights cast none), true vector motion blur, in-material contact AO. It is faster: frames preview in milliseconds instead of 2 to 6 s, nothing to install beyond Node, and a 40 s draft renders in minutes on any laptop.

### Route B: Blender MCP

K2 rules apply (small blocks, named objects, save early). Everything that moves is computed per frame in Python and baked to keyframes (no drivers, no simulations), so any frame renders the same in any process.

1. **Scene.** Standard, not AgX / Filmic: the cel materials end in Emission and the hex values must land as picked (AgX desaturates and compresses them). Even so, colours render 15 to 25 % lighter than the hex: pick every base a step darker.
   ```python
   import bpy
   sc = bpy.context.scene
   sc.render.engine = 'BLENDER_EEVEE'          # 4.2 to 4.4 call it 'BLENDER_EEVEE_NEXT': check the name in your version
   sc.render.resolution_x, sc.render.resolution_y = 1080, 1920   # 1920, 1080 for 16:9
   sc.render.resolution_percentage = 100; sc.render.fps = 30
   sc.frame_start, sc.frame_end = 1, 1350      # 45 s
   sc.display_settings.display_device = 'sRGB'
   sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
   ee = sc.eevee
   ee.taa_render_samples = 48; ee.use_shadows = True
   ee.shadow_ray_count = 2; ee.shadow_step_count = 8
   ee.shadow_pool_size = '1024'                # 512 overflows in dressed sets
   ee.use_raytracing = False
   ee.use_bokeh_jittered = True; ee.bokeh_overblur = 5.0
   w = bpy.data.worlds.new('w_world'); sc.world = w; w.use_nodes = True
   bg = w.node_tree.nodes['Background']
   bg.inputs[0].default_value = (0.023, 0.019, 0.016, 1); bg.inputs[1].default_value = 0.6   # #2a2622 in linear
   sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
   ```

2. **The cel material.** Diffuse lighting converted to a colour, lifted with a gamma of 0.62 (soft cel, keeps the light's colour), multiplied by the base, darkened by AO, emitted. Helper used by every later step:
   ```python
   def srgb(h):
       c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
       return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)
   def toon(name, hexcol, lift=0.62, ao=0.55):
       m = bpy.data.materials.get(name)
       if m: return m
       m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
       d = N.new('ShaderNodeBsdfDiffuse'); s = N.new('ShaderNodeShaderToRGB'); L.new(d.outputs[0], s.inputs[0])
       g = N.new('ShaderNodeGamma'); g.inputs[1].default_value = lift; L.new(s.outputs[0], g.inputs[0])
       mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
       L.new(g.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = srgb(hexcol)
       a = N.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = 0.35; a.samples = 8
       r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = 1 - ao; L.new(a.outputs['AO'], r.inputs[0])
       k = N.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; L.new(mul.outputs[2], k.inputs[0]); L.new(r.outputs[0], k.inputs['Scale'])
       e = N.new('ShaderNodeEmission'); L.new(k.outputs[0], e.inputs[0])
       o = N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0], o.inputs[0])
       return m
   ```
   Lift: 0.62 clothes and walls, 0.75 posters, 0.8 limbs and shoes, 0.45 flat paper. The lift compresses light power: change bases and the key, not fills. Glows are plain Emission: neon 1.3, screens 1.15 (1.6 clips), glow pools 1.0.

3. **Ink outlines.** Inverted hull: a Solidify modifier, offset +1, flipped normals, no rim, material offset pointing at an ink material (Emission #140d0a strength 1, backface culling ON for camera AND shadow, so the hull never shadows its own object). Design widths: 6 mm characters' bodies, 7 mm heads, 4 to 5 mm small props, 9 to 10 mm on parts bigger than 2 m. Then keep the line a constant ~7 px on screen by keying each hull's thickness per frame from its distance to the camera:
   ```python
   def glow(name, hexcol, strength=1.0):
       m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
       N['Principled BSDF'] and N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission')
       e.inputs[0].default_value = srgb(hexcol); e.inputs[1].default_value = strength
       m.node_tree.links.new(e.outputs[0], N['Material Output'].inputs[0]); return m
   def outline(o, t=0.006):
       ink = bpy.data.materials.get('m_ink') or glow('m_ink', '#140d0a')
       ink.use_backface_culling = True
       if hasattr(ink, 'use_backface_culling_shadow'): ink.use_backface_culling_shadow = True
       o.data.materials.append(ink)
       s = o.modifiers.new('ol', 'SOLIDIFY'); s.thickness = t; s.offset = 1
       s.use_flip_normals = True; s.use_rim = False; s.use_even_offset = False
       s.material_offset = len(o.data.materials) - 1; o['ol'] = t
   def bake_ink(cam, objs, f0, f1, px=7.0, H=1920):
       sh = cam.data.sensor_height
       for f in range(f0, f1 + 1):
           bpy.context.scene.frame_set(f)
           mpp = sh / (cam.data.lens * H)                      # metres per pixel per metre of distance
           for o in objs:
               d = (o.matrix_world.translation - cam.matrix_world.translation).length
               o.modifiers['ol'].thickness = px * min(1.6, max(0.5, o['ol'] / 0.006)) * d * mpp
               o.modifiers['ol'].keyframe_insert('thickness', frame=f)
   ```
   Run `bake_ink` after the camera bake. No outline on glass, glows, decals, thin strips. Apply scale into the mesh, never object scale; booleans and thickness modifiers go BEFORE the outline.

4. **Build a character** (one block per character, all parts parented to empties so the whole rig moves by keyframes on empties):
   ```python
   from mathutils import Matrix
   def char(n, shirt, shoe='#4a2c1c', s=1.0):
       root = bpy.data.objects.new(n, None); bpy.context.collection.objects.link(root)
       tor = bpy.data.objects.new(n + '_torsopv', None); bpy.context.collection.objects.link(tor); tor.parent = root
       tor.location = (0, 0, 0.42 * s)                                 # hips
       bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.165 * s)
       body = bpy.context.object; body.name = n + '_body'
       body.data.transform(Matrix.Diagonal((1, 0.8, 0.46 / 0.33, 1)) @ Matrix.Translation((0, 0, 0.165 * s)))
       body.parent = tor; body.data.materials.append(toon(n + '_shirt', shirt)); outline(body, 0.006)
       hp = bpy.data.objects.new(n + '_headpv', None); bpy.context.collection.objects.link(hp)
       hp.parent = tor; hp.location = (0, 0, 0.46 * 0.93 * s)
       bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.24 * s, location=(0, 0, 0.24 * 0.86 * s))
       head = bpy.context.object; head.name = n + '_head'; head.parent = hp; outline(head, 0.007)
       for o in (body, head): o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
       return root, tor, hp, head
   ```
   Bean: push the lower half out ~9 % and the front ~10 % in a vertex loop. Limbs: three empties per limb and a 3-point Bezier (bevel 0.021 arms, 0.023 legs) whose points copy the empties each baked frame. Render a cast lineup before any scene.

5. **Faces: an image sequence projected on the head.** Draw one face PNG per frame OUTSIDE Blender (its Python has no Pillow): a Pillow script draws soft grey features on a transparent 1024 x 1024 canvas (2x supersampled) from a per-frame list. Each expression is a set of numbers (brow height / tilt, eye openness, lower lid, eye mode oval / arc / ring+pupil / X, gaze, mouth width / open / smile / teeth / skew), so blends, overshoot and in-betweens are lerps. Lip-sync: visemes (rest, MBP, AI, E, O, U, FV, L, S) on twos, leading the sound by 2.5 frames. The head material shows frame N's PNG from the front in object space:
   ```python
   def face_mat(n, first_png, f_end, R=0.24, fs=0.84, fv=-0.03):
       m = toon(n + '_face', '#f4f3ef', lift=0.55).copy(); m.name = n + '_facem'
       N, L = m.node_tree.nodes, m.node_tree.links
       tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
       mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0])
       mp.inputs['Rotation'].default_value = (1.5708, 0, 0)                 # object X,Z -> image U,V
       mp.inputs['Scale'].default_value = (1 / (2 * R * fs),) * 3
       mp.inputs['Location'].default_value = (0.5, 0.5 + fv, 0)            # check the order of Location vs Scale on a test frame
       tx = N.new('ShaderNodeTexImage'); tx.extension = 'CLIP'; L.new(mp.outputs[0], tx.inputs[0])
       im = bpy.data.images.load(first_png); im.source = 'SEQUENCE'; tx.image = im
       iu = tx.image_user; iu.frame_start = 1; iu.frame_offset = 0; iu.frame_duration = f_end; iu.use_auto_refresh = True
       fr = N.new('ShaderNodeMath'); fr.operation = 'LESS_THAN'; L.new(sp.outputs['Y'], fr.inputs[0])   # front half only
       a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; L.new(tx.outputs['Alpha'], a.inputs[0]); L.new(fr.outputs[0], a.inputs[1])
       em = next(x for x in N if x.type == 'EMISSION'); src = em.inputs[0].links[0].from_socket
       mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(a.outputs[0], mx.inputs[0])
       L.new(src, mx.inputs[6]); L.new(tx.outputs['Color'], mx.inputs[7]); L.new(mx.outputs[2], em.inputs[0])
       return m
   ```
   Number the PNGs on GLOBAL frames (`face_0001.png`...) so any range renders right in any process; pad 24 frames past each shot (dissolves). Keep heads white: drain 65 % of the light colour, compress it (x0.74 + 0.30), multiply by a rim falloff 1 - 0.2 x facing^2.2, let features take only 45 % of the light. Cheaper: one atlas plus a keyed integer object property (CONSTANT) picking the cell. Fallback: a curved face card (sphere cap r 0.243) per expression with visibility keyed; it floats on turns past 30 deg.

6. **Light rig, day interior** (watts are EEVEE watts):
   ```python
   import math
   from mathutils import Vector
   def lamp(n, kind, loc, col, w, size=1.0, shadow=True, aim=None):
       ld = bpy.data.lights.new(n, kind); ld.energy = w; ld.color = srgb(col)[:3]; ld.use_shadow = shadow
       if kind == 'AREA': ld.size = size
       elif kind == 'SUN': ld.angle = math.radians(size)
       else: ld.shadow_soft_size = size
       o = bpy.data.objects.new(n, ld); bpy.context.collection.objects.link(o); o.location = loc
       if aim: o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
       return o
   lamp('l_key',  'AREA',  (-2.0, -3.5, 3.6), '#fff0dc', 900, 4.0, aim=(0, 0.6, 1.0))   # big soft key, high front-left
   lamp('l_fill', 'AREA',  ( 3.0, -2.5, 2.2), '#c8d8ff', 360, 3.0, aim=(0, 0.6, 1.0))   # 40 % of the key, cool
   lamp('l_rim',  'AREA',  ( 2.4,  2.0, 3.0), '#e8f0ff', 320, 3.0, aim=(0, 0.6, 1.0))   # behind, separates heads
   lamp('l_sun',  'SUN',   (0, 0, 10), '#ffe2b0', 3.5, 2.0, aim=(-1.5, 2.0, 0))          # through a real window hole
   lamp('l_desk', 'POINT', (0.9, 0.8, 0.95), '#ffb466', 60, 0.15, shadow=False)          # practical
   ```
   Sun elevation: ~35 deg for panes on the floor, ~24 deg to stripe a desk, ~14 deg past desk rows. Blind stripes: thin slat boxes (invisible to camera) outside the window with a strong spot behind. Practicals: lantern / candle POINT 60 to 80 W #ffa24a at the flame; porch POINT ~140 W #ffb466; floor lamp 150 W; desk lamp 22 to 60 W; screen AREA 0.5 m #6ab8ff. Decorative lights shadow off. Night close-up face kick: shadowless POINT 16 W #b0b8ff parented to the head pivot at (-0.35, -0.55, 0.05).

   **Night interior:** world #1c1f4a at 0.6 to 0.9; moon = SUN 2.2 to 4.2 #7ea6ff through the window, or an AREA 110 W 1.8 m #7ea6ff just outside it; blue-violet fills 1600 to 5200 W total (big, low on the ceiling, far from the floor); warm practicals carry the key on faces (lamp SPOT 900 W #ffb466, cone 57 deg, blend 0.35, aimed at the sitter). Tint the room's wall pictures blue too, or warm bases under blue light go muddy purple-brown. Nights must measure bright: interior luminance ~92 of 255 or higher, saturation 148 to 181 after the grade.

7. **Camera, DOF, motion blur.**
   ```python
   cd = bpy.data.cameras.new('c_cam'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24
   cd.lens = 28; cd.clip_start = 0.02; cd.clip_end = 3000           # far skies and moons
   cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.4
   cam = bpy.data.objects.new('c_cam', cd); bpy.context.collection.objects.link(cam); sc.camera = cam
   cd.dof.focus_object = bpy.data.objects['hero_head']
   sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.3
   sc.eevee.motion_blur_steps = 1
   ```
   Frame width in head widths (0.48 m) per size, with lens: ECU 0.78 (40 to 45 mm), CU 1.75 (35 to 40), MCU 2.5 (30 to 35), MS 3.7 (24 to 30), MWS 5.2 (20 to 24), WS 9 (16 to 20), XWS 14 (13 to 16); distance = width / 2 / tan(hfov / 2). f/2.2 close (f/2.4 dense sets), f/4 MS, f/5 to 7 wides, f/8 to 11 exteriors. Focus: the head the shot is about, a prop's centre for inserts. Pitch 3 to 8 deg down, +14 for sitters in big furniture. Bake per frame: smoothstep eye and target through each flight, log-lerp the lens, creep in holds, key location / rotation / lens / f-stop, then unwrap Z rotation across +-180 deg. Whip moves: key shutter 0.08 on those frames only.

8. **Sitting and contact.** The seat must exist first. Use seats 0.30 to 0.36 m high (0.42 m legs on a 0.45 m seat look standing). Place the root ~5 cm behind the seat centre, facing out; refresh the depsgraph; cast a ray straight down from hip height to find the seat top; put the hips ON it; lay the thighs flat to a knee 6 cm past the seat's front edge; bend down like an L; feet on the floor in front of the knees (seats over 0.75 m: feet dangle at seat top - 0.42).
   ```python
   def seat_top(x, y, ignore_prefix):
       bpy.context.view_layer.update()                    # stale matrices sank sitters 40 cm
       dg = bpy.context.evaluated_depsgraph_get(); o = Vector((x, y, 1.2)); dn = Vector((0, 0, -1))
       for _ in range(24):                                 # step through the character's own parts
           hit, loc, nrm, i, ob, M = bpy.context.scene.ray_cast(dg, o, dn)
           if not hit: return None, None
           if not ob.name.startswith(ignore_prefix) and ob.name != 'set_floor': return loc.z, ob.name
           o = loc + dn * 0.002
       return None, None
   z, name = seat_top(0.42, 0.45, 'hero_')
   print('SEAT', name, round(z, 3) if z else 'NONE: sitting on air')
   ```
   Then every 4th frame sample 12 points along each limb and ray-test against nearby solids: any point over 8 mm inside a mesh, or seated hips over 5 cm above / 3.5 cm into the seat, is a failure; print "CONTACT clean" or the list. Desks need open knee space; floor sitting needs a cushion box 0.46 x 0.46 x 0.11; a skirt cone is hidden and replaced by a lap drape; lap props at seat top + 0.05 to 0.11 m; hands on tables at top + 0.05 m. Sitter bounces are relative (+0.012 m). A driver rides with a position key, never parented to the car.

9. **Grade.** Raw EEVEE frames measure low in saturation and sharpness; the grade is part of the look: bloom 0.5 (values above 72 % blurred 26 px, screen-blended), curve 0/0 0.5/0.575 1/1, saturation 1.2, unsharp 0.9, vignette pi/5, grain 5 (ffmpeg, or compositor Glare threshold 0.72). Probe 2 to 4 variants on every 20th frame and LOOK: red rooms and violet nights want saturation 1.0 and curve 0/0 0.15/0.27 0.5/0.68 0.85/0.91 1/1. Grade per film.

10. **Render budget.** Time the SECOND frame (the first includes the shader compile). On a 16 GB desktop GPU: tests at 30 to 40 % size, 12 samples, 1 to 3 s a frame plus 4 to 8 s build; finals at 48 samples ~2.2 s (day set) to ~6.3 s (dense night) per frame per process; a 60 s film is 35 to 70 min with 4 processes. 48 to 24 samples saves only 16 to 28 % and looks identical (PSNR 44 to 48 dB): drop samples only when a frame passes ~10 s, after cutting decorative shadows and off-camera props. At most 4 Blender processes in total, counting the MCP one (8 to 10 on one card took frames from 2 s to 90 s).

11. **Long renders in the background (never through the MCP call).** `bpy.ops.render.render(animation=True)` inside the MCP session freezes the open Blender and the MCP call times out. Instead: bake everything, save the .blend from MCP, then start a SEPARATE headless Blender from the shell as a background job and poll its output folder:
   ```bash
   blender -b film.blend -o //frames/#### -F PNG -s 1 -e 1350 -a > render.log 2>&1
   # split ranges for 2 to 3 processes: -s 1 -e 450, -s 451 -e 900, -s 901 -e 1350
   ```
   Run it with the shell tool's background option, count PNGs to track progress, read the log for `Traceback` and `Shadow buffer full` (Blender exits 0 on script errors). After an interrupt, delete the last (partial) PNG and resume with `-s <next>`. Test frames: headless with `-f 300`, or inside MCP only when tiny (30 % size, 12 samples, under ~10 s). No tests while a final runs.

12. **Sound, captions, delivery.** Time the words first (`node TOOLS/captions.mjs my-video --audio audio/voice.wav --script script.txt --max-words 3`): they drive the shot plan (L4). After the render, encode the PNGs to mp4 (K6), then `node TOOLS/mix.mjs my-video --voice audio/voice.wav --cues cues.json --mux out/blender.mp4` writes `out/final.mp4`. Captions via the K4 overlay page.

### Which route when

Blender MCP wins for this style: soft area shadows, jittered DOF, vector motion blur and AO contact shading are the look, and they cost nothing extra in EEVEE. Use three.js (S07) when Blender is not installed, on a machine without a usable GPU, for a fast storyboard animatic before the Blender build, or when the user wants a 20 s draft in minutes rather than a finished short in two to three hours.

### Shot cards

#### P33 Whole cartoon short
- Makes: a complete 40 to 45 s vertical 3D cartoon short with narration, lip-synced quotes and captions
- Route: Blender MCP (three.js fallback: S07)
- Settings: 1080x1920, 30 fps, ~42 s, EEVEE 48 samples, Standard view, DOF on, motion blur 0.3

~~~text
Make a 42-second vertical 3D cartoon short in Blender about [TOPIC: why a small-town lighthouse keeper kept a second, secret lamp]. Write a narration of about 110 words with two short quoted lines, voice it, time every word.
Look: original big-headed toon characters from primitives: white ball heads 0.48 m wide (#f4f3ef) with drawn soft grey faces that change on the words, coloured bean torsos, black noodle limbs #14100c, ball hands, coloured shoes on dark soles, near-black ink outlines about 7 px. EEVEE, Standard colour management, soft cel shading (diffuse lifted with gamma 0.62, AO 0.35 m), soft area shadows, depth of field on the speaking head (f/2.2 to 2.4 close, f/5 to 7 wide), motion blur shutter 0.3. Grade: bloom 0.5, saturation 1.2, light grain.
Scene / Shots: two sets: a cluttered lamp room by day (warm sun panes on the floor, key 900 W #fff0dc) and the same room at night (bright blue-violet, moon #7ea6ff, one warm lantern #ffa24a). Shelves full, painted walls with wear, one foreground object per shot. Three characters, one strong shirt colour each (#1e6a6a, #8c2f2a, #c08a1e). About 20 framings: wides 18 to 24 mm, MCUs 30 to 35 mm, one top-down insert.
Motion: the camera flies between framings in 16 to 20 frames with an in-out ease, lands 0 to 3 frames before its word, creeps 0.19 % per frame in holds, pushes into the set change, 10-frame dissolve on the time jump. Faces change on the stressed word, gestures 3 to 5 frames earlier, heads turned 15 to 20 degrees.
Words on screen: 1 to 3 word captions, heavy white sans 74 px, dark outline, 70 % down the frame, small pop.
Sound: warm narrator about 160 words per minute, sparse soft SFX (whoosh on long flights, pop on face takes), no music, about -14 LUFS.
Checks: show me the cast lineup, then test frames at 2.0 s and in the night set before the full render; confirm no limb inside any object and no floating sitter.
~~~

#### P34 Two on a bench
- Makes: a 7 s seated two-character dialogue beat with lip-sync and one reaction take
- Route: Blender MCP
- Settings: 1080x1920, 30 fps, 7 s, 48 samples, 24 mm then 35 mm, f/4 then f/2.4, shutter 0.3

~~~text
Make a 7-second vertical 3D cartoon shot in Blender: two original toon characters sit side by side on a low wooden bus-stop bench at dusk; one says a line that surprises the other.
Look: white ball heads 0.48 m wide (#f4f3ef) with drawn grey faces, bean torsos (left: plum #5a3f7a cardigan, grey bun; right: mustard #c08a1e raincoat, dark brown hair #2e180b), black noodle limbs, ball hands, coloured shoes, ink outlines about 7 px. EEVEE, Standard view, soft cel light, AO contact shading. Dusk: low warm sun #ffc890 from screen left at 14 degrees, cool fill #8aa0e0 at 40 % of it, a rim from behind, the shelter's tube light 60 W #e6f4ff overhead. Background: a timetable board, a bin, a lamp post, soft out-of-focus shopfronts with invented signs.
Scene / Shots: bench seat 0.34 m high, 0.4 m deep (these characters have 0.42 m legs). Each root 5 cm behind its seat spot, hips exactly on the seat top, thighs flat, knees 6 cm past the front edge, shins down, feet flat on the pavement. Framing 1 (0.0 s): two-shot MS at 24 mm, f/4, 15 degrees right of centre, both faces visible. Framing 2 (4.2 s): MCU on the listener, 35 mm, f/2.4, 18-frame flight.
Motion: she turns her head 20 degrees to him and says [LINE: "I sold the house. Yesterday."], lip-synced on twos with a small nod on the stressed word. On "Yesterday" he blinks, then does a surprised take (head squash 10 % for 2 frames, stretch, settle by frame 11), ring eyes. Hands rest on laps, never inside the thighs. Camera creeps 0.19 % per frame in holds.
Words on screen: the quoted line in 1 to 3 word captions, white heavy sans 74 px, dark outline, 70 % height.
Sound: her voice warm and dry, distant bus hiss, a soft pop on the take.
Checks: render 1.0 s and 4.8 s first; run a contact check for legs inside the bench and hips floating over 5 cm; show me before the full shot.
~~~

#### P35 Night laundromat interior
- Makes: a 9 s lit night interior with a slow truck, practical lights and a lonely character
- Route: Blender MCP
- Settings: 1080x1920, 30 fps, 9 s, 48 samples, 20 mm then 40 mm, f/5 then f/2.4, world #1c1f4a 0.8

~~~text
Make a 9-second vertical 3D cartoon shot in Blender: a 24-hour laundromat at 2 a.m., one original toon character waits alone on a plastic chair while a single dryer spins.
Look: white ball head 0.48 m wide (#f4f3ef) with a drawn grey face, teal #1e6a6a hoodie, black noodle limbs, ball hands, grey slippers on dark soles, near-black ink outlines about 7 px. EEVEE, Standard colour management, soft cel shading, AO, soft shadows, motion blur 0.3. The night is blue-violet and BRIGHT, not realistic: world #1c1f4a at 0.8, blue ceiling fills totalling about 3000 W (#6a78e0). Practicals carry the key: tube panels (two of three on, AREA 1.6 m #e6f4ff, 400 W each), the dryer window glowing #ffb466 with an 80 W point inside, a vending machine glowing #5ee0ff, a neon OPEN sign at emission 1.3. A big street window with a real hole: wet street, one passing car light.
Scene / Shots: a 6 x 4 x 2.7 m room, all four walls: 8 washers, 4 dryers, a folding table with a basket and a lost sock, a notice board with invented flyers, a coin changer, a mop bucket as foreground object. Plastic chairs with 0.34 m seats, hips on the seat top. Framing 1 (0.0 s): wide at 20 mm, f/5, eye 1.4 m high, trucking 1.2 m right over 4 s. Framing 2 (5.0 s): long-lens CU at 40 mm, f/2.4, the dryer window a soft orange disc behind the head.
Motion: the drum turns once per 1.5 s; the character's eyes follow it, one slow blink at 3.0 s, a sleepy face at 6.5 s; breathing only, no idle wobble.
Words on screen: none, or [CAPTION: "Two a.m. Again."] in heavy white sans 74 px with dark outline at 70 % height.
Sound: dryer hum, a coin drop at 2.2 s, distant rain, no music.
Checks: render 1.0 s and 6.0 s at 40 % size first; the wide must read bright at phone size; no shadow warnings in the log.
~~~

#### P36 Doorway entrance reveal
- Makes: a 6 s entrance: a character walks in through a real door, the camera flies from a wide to an MCU on the word
- Route: Blender MCP
- Settings: 1080x1920 or 1920x1080, 30 fps, 6 s, 48 samples, 18 mm then 32 mm, f/5 then f/2.2

~~~text
Make a 6-second 3D cartoon shot in Blender, [FORMAT: vertical 1080x1920], of an original toon baker bursting into a small bakery kitchen with big news, landing on the word [WORD: "gone"] at 4.0 s.
Look: white ball head 0.48 m wide (#f4f3ef) with a drawn soft grey face, brick red #8c2f2a apron over a cream shirt, a chef cap (cylinder plus puffed sphere), black noodle limbs, ball hands, dark shoes, near-black ink outlines about 7 px. EEVEE, Standard view, soft cel shading (gamma 0.62), AO 0.35 m. Morning: sun 3.5 #ffe2b0 through a real window hole at 35 degrees making pane shapes on the floury floor; fill 360 W #c8d8ff; rim 320 W #e8f0ff; oven glow 80 W #ffa24a. Dense dressing: loaf racks, flour sacks, a scale, hanging pans, a chalkboard with invented prices, a calendar, a blurred foreground rolling pin.
Scene / Shots: a real 0.9 x 2.0 m door opening; the leaf swings open over 8 frames as he enters, starting 0.12 m behind it on frame 1. Framing 1 (0.0 s): wide 18 mm, f/5, eye 1.3 m high, door on the left third. He walks 1.6 m to the counter in 1.3 s (stride 0.34 m, bob 0.07 m, arms opposite legs, 0.45 m from furniture). Framing 2 lands at 3.95 s: MCU 32 mm, f/2.2, focus on his head, 18-frame in-out flight; the lens changes in the hold, not mid-flight.
Motion: hands up and wide (0.42 m out, 0.14 m forward, 0.8 m above the hips) with a 3-frame anticipation 4 frames before the word; a shocked take ON the word, brows over the hairline; creep 0.19 % per frame.
Words on screen: 1 to 3 word captions, heavy white sans 74 px, dark outline, 70 % height (82 % if wide).
Sound: door bang, quick footsteps, a soft whoosh under the flight, his shout lip-synced.
Checks: show 0.3 s, 2.0 s and 4.1 s first; the camera never ends inside the door leaf, arms never pass through the counter.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| Legs through chair seats in most seated shots; bodies "sunk" by hand offsets | Ray-find the seat top, hips ON it, knees 6 cm past the edge; contact check every render |
| Seated characters as tall as standing ones | Seats 0.30 to 0.36 m for 0.42 m legs (0.45 m lifts hips to standing height) |
| Sitter sank 40 cm into a cushion | `view_layer.update()` before rays or bounds in the script that built the seat |
| Faces read stamped and dead | 15 to 20 deg head yaw plus 3 to 6 deg roll in every shot |
| Faces grey under night light | 16 W shadowless cool point riding the head pivot, window side |
| Hair rendered salmon under a warm key | Darker bases: #2e180b, not #5c2c0f; #7a3f20, not #c4642a |
| Ink 0.4 to 6 mm thick on one squashed sphere | No object scale on outlined meshes: apply scale into the mesh |
| Outlines vanished on big objects, spiked on thin ones | 9 to 10 mm on parts over 2 m, ~2 % of width on props, none on thin strips, glass, glows |
| Light-power tweaks changed nothing | The cel lift compresses light: change bases and the key; fills down ~40 % so shapes survive |
| Shadows silently missing at full size | Shadow pool 1024 MB, decorative lights shadow off, search logs for "Shadow buffer full" |
| GI switched on for richer light did nothing | Materials end in Emission: GI off, AO inside the material |
| Nights unreadable on a phone | Blue-violet and bright: moon 2.2 to 4.2, fills 1600 to 5200 W, world 0.6 to 0.9 |
| Camera ended inside a door leaf, cabinet or head | Check camera spots against furniture and cast, not only walls; bend flights through a waypoint |
| A 358-degree spin smear mid-pan | Unwrap rotation keys across +-180 deg |
| Fast flights smeared to pure blur at shutter 0.5 | Shutter 0.3; 0.08 keyed only on whip frames |
| "The camera passes through him" | No long-to-wide lens blend during a blurred flight: change lens in a hold |
| Lines spoken during flights were lost | Land 0 to 3 frames before the word; 0.3 s hold minimum between flights |
| f/1.4 close-ups turned dense sets to mush | Never under f/1.9; f/2.4 in dressed sets |
| Framing maths from a 36 mm habit missed | Sensor is 24 mm VERTICAL; render, measure the head, correct aims 0.1 to 0.16 m |
| 8 to 10 Blenders on one 16 GB card: 90 s a frame | At most 4 Blender processes, including the MCP one |

### Ship check

- [ ] Cast lineup render looked at: every head near-white, brows above the hairline, glasses as open rings, no costume part inside a body.
- [ ] Each set's widest framing: no hole, no bare world colour, key light with a shape, no flat untextured area bigger than a sheet of paper.
- [ ] Contact check prints clean on every shot: no limb point more than 8 mm inside a solid, no sitter more than 5 cm above or 3.5 cm into a seat.
- [ ] Every framing arrives 0 to 3 frames before its word; no spoken beat during a flight; hold of at least 0.3 s between flights.
- [ ] Framings per 10 s between 4.5 and 5.5 (count / seconds x 10); median flight 16 to 20 authored frames.
- [ ] Every face the shot is about is readable, lit, turned 15 to 20 deg, and changes on its word.
- [ ] Quoted lines lip-synced from first word start to last word end; the mouth never shut mid-line.
- [ ] 4 to 6 consecutive frames checked at every walk, sit, gesture and flight: no smear, no spin, nothing through the lens.
- [ ] Log of every final render contains no "Traceback" and no "Shadow buffer full".
- [ ] Graded frames sampled every 20 frames: luminance ~111 to 151, saturation ~90 to 136, contrast ~44 to 66 (0 to 255), nights bright, colours not washed.
- [ ] Every shot boundary of the assembled film stepped frame by frame: dissolves 8 to 12 frames, no magenta or frozen pad frames.
- [ ] Captions: 1 to 3 words, 74 px, at 70 % (9:16) or 82 % (16:9) height, every caption on screen while its words are spoken.
- [ ] Mix about -14 LUFS, voice clear over SFX; final file 1080x1920 (or 1920x1080), 30 fps, length = last word + ~1.2 s.
- [ ] All names, signs and characters original; no logos, real people, stamp overlays or AI-voice notice; watched once at full speed.
