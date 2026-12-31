# By a Whisker

An original, dialogue-free 3D chase by Reel Machine, route R12. Monsoon and Mirchi run neck and neck through the market. Both brake for a ginger cat just short of the line. Kaju takes first place on foot.

## Deliverables

- By-a-Whisker-Reel.mp4 is the vertical cut at 1080 × 1920.
- By-a-Whisker-Cinema.mp4 is the 1920 × 1080 version with a wider lens, adjusted shot framing and its own title placements.
- Each cut runs for 384 frames at 24 fps with a 48 kHz stereo mix. Each has a JPG cover and a contact sheet.
- By a Whisker.blend contains the modeled scene, camera animation, character rigs, timeline markers, lights, materials and packed mix. The source archive contains the production files. The video masters are delivered separately.

## Editing

Open the Blender file in Blender 5.3.1. Use the timeline markers for cuts. Spacebar plays the scene. The Blender materials and lights give a Cycles preview. The finished movies use the same animated 3D meshes and transforms through the R12 Three.js renderer. Reflection, depth of field, glow, motion blur, color and typography belong to that finishing pipeline. The titles are in titles.py.

The supplied sources target this Mac. They use Blender, Python 3 with NumPy, SciPy, Pillow and OpenCV, Node, Google Chrome with WebGL 2, FFmpeg with libx264 and the macOS supplemental fonts DIN Condensed Bold, Impact and Arial Black. Run commands from the episode folder. Make a duplicate before rebuilding edited files.

### Render the current Blender file

```sh
(cd realtime && npm ci --no-audit --no-fund)
mkdir -p frames wide proof wideshots
blender -b 'By a Whisker.blend' --python-exit-code 1 -P realtime/export.py
(cd realtime && REFRESH=1 W=1440 node render.mjs)
(cd realtime && REFRESH=1 WIDE=1 W=2560 node render.mjs)
python3 deliver.py
python3 poster.py
```

The mesh exporter preserves the current hierarchy and samples the keyed XYZ transforms. Preserve the object order and camera markers when editing the existing rigs. New constraints, armature deformation or changes to the shot list require adapting export.py and the named actor indices in film.js. The renderer supports fast proof frames, for example `(cd realtime && W=540 node render.mjs 8 35 68 233 348)`. Existing full frames are reused unless REFRESH is set.

### Rebuild the scene from the procedural source

This replaces the Blender scene. Work in a copy. The source geometry is defined in film.py, street.py and cat.py. Blocking and lens choices live in shots.py. The four generated audio recordings contain the instrumental score, small engine and meows, tire squeal and cheers. sound.py edits and mixes them. OpenAI Sound generated the original audio.

```sh
python3 sound.py
SAVE=1 blender -b --factory-startup --python-exit-code 1 -P build.py -P realtime/export.py
blender -b 'By a Whisker.blend' --python-exit-code 1 -P pack.py
blender -b 'By a Whisker.blend' --python-exit-code 1 -P check_scene.py
```

Run the two Node renders and deliver.py above after a rebuild. In the Reel Machine repository, python3 verify.py decodes both movies and runs the vertical quality gate with the custom 16-second brief. The separate landscape check uses its own resolution.

## Visual reference

[Pulkit's Gully Gran Prix](https://www.instagram.com/p/DhfuerFRobq/) supplied the broad visual direction. I reviewed the video-only stream, 1916 × 1078 at 24 fps for 127.208 seconds. The useful patterns were the color contrast of blue streets and warm practical lights, alternating close-ups, ground-level racing cameras, the scale change to an aerial shot and the surprise payoff. This episode starts at racing speed, compresses the introductions to two glances and plays the punchline with a cat's face. All geometry, staging and the soundtrack were created for this episode. No reference media is included.
