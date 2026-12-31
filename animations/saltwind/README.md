# Saltwind

An original 10-second off-road chase built for the reel machine's R12 WebGL workflow. A fictional Kesar 41 truck travels about 180 metres through a procedural desert. The camera tracks the rear quarter, cuts to a low front angle at 3.6 seconds, then rises from the wake at 6.4 seconds. The film uses engine sound and sand impacts, without speech or titles.

Open saltwind-viewer.html in Chrome for a self-contained live 3D playback. Pause, scrub, then use the Dust button to compare the same framing with clear air. Use the MP4 to judge motion at a consistent 30 fps.

## What the reference showed

The public [techplus.ai post](https://www.instagram.com/p/DhiOmJTSbOR/) contrasted a basic blue block vehicle against a backlit finished shot. In the opening, reflected light moved across bodywork and roof cargo, a low camera looked forward over the rear quarter, the horizon lost contrast with distance, and wheel spray broke up into a wider dust wake. The caption describes Jaisalmer and mentions twelve changes. Public playback repeated the opening. The following twelve steps are our own implementation for the reel machine. The creator's complete list and underlying software settings were unavailable.

## Twelve steps to reuse

1. **Set the scale.** Use metres and seconds. In truck.js the axle centres sit 3.02 m apart and the rolling radius is about 0.49 m. Keep camera height relative to the axle when changing vehicles.
2. **Shape the silhouette.** Model the arch openings, tapered cab, bumpers, underbody and gaps before adding decals. Check a low front view for unsupported parts.
3. **Give close shots real detail.** Use stepped hubs, tread, fasteners, mirror stalks, cross braces, straps and a real spare wheel. Merge rigid parts by material and keep wheels separate.
4. **Vary the surfaces.** Distinguish rubber, metal, paint and glass with roughness and environment reflection. Apply dirt in panel coordinates so it travels with the vehicle.
5. **Build terrain at several scales.** In desert.js large asymmetric ridges frame the path. Smaller bumps move the wheels. Wind ripples and fine grain break up nearby sand. Fade the shortest ripples with pixel size.
6. **Use one trajectory.** Share line, turn and distance across animation and effects. Match the shader trail curve to the path when editing. Wheel spin integrates distance along bends, with a correction for the inside wheel.
7. **Ground the tires.** Sample all four contact positions separately and derive body heave, roll and pitch. Inspect the tires with dust disabled. These are animated suspension cues, not a rigid-body simulation.
8. **Show where the truck went.** Darken twin tracks, perturb normals at the edges and add tread variation only behind the leading axle. This is a shading effect. For deep excavated ruts, displace a denser mesh.
9. **Separate grains from haze.** In wake.js fast solid particles follow short arcs. Textured camera-facing puffs grow from earlier wheel positions and fade. Tune the two separately. Keep the lights and tracks legible.
10. **Light the atmosphere.** Use a low warm key, sky reflections, soft shadow maps, contact darkening and distance fog. Align the sun disc with the light direction. Check both sides of the car.
11. **Track from a moving camera.** Offset the camera along the path's tangent and normal. Keep the truck relatively sharp while reconstructing background movement from depth. Reset motion estimates at cuts.
12. **Review the motion and sound together.** Keep near-wheel grit prominent on close passes and reduce it as the camera rises. Check both sides of each edit at output resolution. Confirm the wake stays behind on bends.

## Rebuild

Use Node, npm, Chrome with WebGL 2, FFmpeg with libx264, FFprobe and Python 3 with NumPy, SciPy and OpenCV. From the extracted episode directory run the following commands.

```sh
npm ci --no-audit --no-fund
python3 sound.py
node render.mjs 0 1.5 3.4 3.7 5 6.4 8 9.9
node render.mjs
python3 deliver.py
node viewer.mjs
node test-viewer.mjs
```

Within the original repository, use the R12-desert commands in scripts/SCENE_ROUTES.md. Make a new episode folder for a different subject. The render command rebuilds this film, replacing its local outputs. It does not publish.

The included WAV source was generated for this scene with Sound. sound.py adds seeded wind and granular impacts. All meshes, lettering, sky, ground and dust are generated in code. Three.js is used under its included MIT license. No Instagram frames or audio are included.
