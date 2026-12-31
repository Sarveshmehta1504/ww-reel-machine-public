# Last Turn
### Monsoon GP  /  Mumbai

An original, fictional night sprint on a closed 1.61 km course. Number 07 has lost at the same bend twice. This time she brakes early, lets number 11 drift wide and takes the inside. Eleven claws back the lead. Watch their front splitters as the stripe arrives.

## View

**Last-Turn.mp4** has Hindi narration and English subtitles. **Last-Turn-Clean.mp4** has the same audio without subtitles. **Last-Turn-Engines.mp4** has the score, engines, tyres, lights and crowd without narration or subtitles. All three have race graphics and the closing title. The pictures run 48 seconds at 24 fps, 1080 × 1920. Each movie is separate from the source ZIP.

**Cover.jpg** uses a dedicated camera angle. **Shot-sheet.jpg** shows the 29 shots. **Compare.html** is a local viewer. Open it beside Last-Turn.mp4. The original workspace has a separate, muted reference, matched by visual purpose. Use the number buttons to select a shot, then loop the pair. Use the frame controls to judge the finish. Around 44 seconds the timeline is in slow motion. The 0.059-second margin is measured in the edit. It is not an official race result.

## Making changes

Open **Last-Turn.blend** in Blender 5.3.1. The three vehicles are separate collections. The shell and each wheel have their own baked transform tracks. Use the 29 timeline markers to find each camera angle. The reference, footage from other creators and private service credentials are excluded. The atlas and Hindi audio are packed. The material preview lets you inspect colors, geometry and movement.

The Blender file and Apple Metal renderer share geometry, camera poses and vehicle animation. The final MP4 uses a custom two-pass Metal renderer, with 1620 × 2880 source frames and a 1080 × 1920 finish. Its wet reflections, moving spectators, tyre mist, lamp effects, blur and bloom are specific to that renderer. The native EEVEE preview uses simpler materials and lighting. The models use opaque glass and the drivers stay off screen. This is stylized animation with scripted car paths. The crowds use simplified figures with small gestures. The layout is fictional.

- **run.py** holds the racing lines, staging and cameras. Scene distances are in metres. **mesh.py** builds the three cars, track, city, grandstands, signs, and animation tables. **native.py** builds the Blender edit from those tables.
- **runner.mm** and **race.metal** draw the final image on a Mac with Metal. **view.py** creates the image sequence. **poster.py** makes a distinct cover shot. **finish.py** composites the marks, racing positions, text and supplied Web Wizard logo.
- **mix.py** uses the included sound effects, musical score and timed synthetic Hindi narration to build the stereo mixes. Sound generated the original instrumental cue and five audio assets in total, including the engines, pass, tyres and crowd. The soundtrack uses edited and layered takes with additional engine harmonics, throttle cuts, beeps and impacts. The voice is ElevenLabs Sarah in Hindi. The new script, dialogue and racing graphics belong to this episode.
- **track.json** reports conservative car separation and crossing times. **scene.json** records checks of the Blender master. **checks.json** holds export checks. A position graphic appears only when it helps explain a change.

## Rebuild

Use a fresh working copy on an Apple Silicon Mac with Blender 5.3.1, FFmpeg with VideoToolbox, FFprobe, Apple clang++ and macOS supplemental fonts. Python needs NumPy, SciPy, Pillow and OpenCV. Run these commands in the extracted Last-Turn directory. Movies, reference footage and working frame caches are excluded from the source ZIP. A rebuild writes new movies and a new Blender file. Keep a copy of manual edits.

```sh
python3 scripts/scene_routes.py R15 doctor
python3 scripts/scene_routes.py R15 proof 0.6 9.34 15.1 35.46 44
python3 scripts/scene_routes.py R15 render
python3 scripts/scene_routes.py R15 check
python3 scripts/scene_routes.py R15 viewer
```

From scripts/monsoon use `python3 route.py resume` to continue a standard interrupted frame sequence. Use `python3 route.py edit` for re-rendering edited Blender camera and rigid car animation with the original models, shot lengths and route. The transfer reads the camera lens, focus and matrices. Changes to the meshes, material shaders and captions should be made in the production scripts. Use `python3 mix.py` to recreate the audio without a service key. The original Blender project, animation tracks, stages and compositing tools are supplied even if you do not rebuild the movies.
