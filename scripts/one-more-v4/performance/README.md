# One More  /  एक और

A 50-second family film in Hindi. Eight-year-old Mira wants a photograph with her father after winning a race. He asks who could possibly take it. She solves the problem twice, nineteen years apart.

## Watch

**One-More-V4.mp4** has Hindi narration and English subtitles. **One-More-V4-Clean.mp4** has the same soundtrack without subtitles. **One-More-V4-No-VO.mp4** has the original instrumental score and effects without speech. Year labels, camera graphics and the small closing title are part of the picture in all versions. The movies are separate from the source archive.

**Cover.jpg** is the cover and **Post.txt** is a proposed Instagram caption. The Hindi and English SRT files pair with the clean version. **Faces.jpg** pairs six moments from the first cut with the revised performances. **Shot-sheet.jpg** shows the 29 cuts. In the original workspace, open **Compare.html** in Chrome and choose a shot number to inspect the visual reference beside the new film. The footage is matched by visual purpose. The two films have different stories, formats and durations. The reference stays separate and is excluded from both the film and the source archive.

## The Blender project

Open **One-More-V4.blend** with Blender 5.3.1. The sequencer contains 29 camera-based scene strips and the Hindi mix, with cuts at the timeline markers. The four 3D scenes are packed as libraries. For direct object editing, open the corresponding stage files supplied separately in the archive. After saving changes, run the assembly command in a working copy to refresh the packed project.

| Scene | Content |
| --- | --- |
| Memory.blend | The 2007 shop, young Prakash, eight-year-old Mira, school uniform, braids and trophy |
| Albums.blend | Paper prints, red pencil, drawn lines, time transition and closing tabletop |
| Wedding.blend | The courtyard, bride and photographer, fourteen guests and petals |
| Wedding-pickups.blend | The new stop gesture, camera angles and the father’s final spoken reaction |

The film uses 1,200 frames at 24 fps. The original wedding staging returns with new faces and revised close-ups. The desk shots render at delivery size. Human animation renders at 90% in EEVEE before the 1080 × 1920 finish. The lead face textures are based on four newly generated fictional portraits, fitted to 3D head geometry and animated using facial shape keys. See ATTRIBUTION.md. The native timeline previews the 3D animation. Grading, flashes, finder graphics, subtitles and the closing title are composited in Python. Use the MP4 to judge the final look. Facial and lip motion are stylized. The drawing is an animated pencil and stroke, with no visible drawing hand. The guests cover part of the walk from camera to group.

To move scenes around in the final conform, edit the shot list in edit.py. If the shot order changes, use a fresh conform directory and retime the voice, captions and effects. The arranged Blender timeline and the Python shot list are separate edits. Manual changes in the sequencer do not rewrite edit.py.

## Local reproduction

Use a Mac with Blender 5.3.1, FFmpeg and FFprobe on PATH. Python requires NumPy, SciPy, Pillow and OpenCV. The finish uses the macOS supplemental Baskerville, DIN Condensed Bold, Arial and Arial Bold fonts. The source includes all sound takes. It needs no API keys. Run individual commands in the extracted One-More-V4 directory or the original repository.

```sh
python3 scripts/scene_routes.py R13-one-more-v4 doctor
python3 scripts/scene_routes.py R13-one-more-v4 proof 2.9 8.3 21.7 39.9 48.6
python3 scripts/scene_routes.py R13-one-more-v4 render
python3 scripts/scene_routes.py R13-one-more-v4 check
python3 scripts/scene_routes.py R13-one-more-v4 viewer
```

Render regenerates all stage frames and replaces local exports. A fresh render can differ slightly from production in the wedding lighting. In scripts/one-more-v4/performance, run `python3 route.py resume` after an interruption or `python3 route.py finish` to finish existing frames. Use `python3 route.py assemble` to replace the master Blender edit from the stage files and edit.py. The album uses packed photos. To replace them from fresh renders, first render the wedding and memory stages, then run `blender -b --factory-startup --python-exit-code 1 -P desk.py` in the episode directory and reassemble.

The score is original to this cut and was generated with Sound. The Hindi narration uses the same synthetic ElevenLabs Sarah voice as V3. The narration is Mira recounting her father’s words. mix.py uses the saved, timed speech recordings, camera and crowd recordings, a new score, and procedural pencil strokes, chimes and focus beeps. Run `python3 mix.py` from this directory to remix. **Mira.wav** is the timed voice, **Score-FX.wav** the music and effects, and **Hindi.wav** the mix with music lowered under speech.

## Facial and crowd motion checks

In the performance folder, run `blender -b One-More-V4.blend --python-exit-code 1 -P check_motion.py` to measure the animation on the six lead face meshes in the packed scenes. The script then opens Wedding.blend to measure the timing of the seven clapping guests among the fourteen in the courtyard. **motion-check.json** records the range of each facial control and the frames where the guests’ palms meet during the reaction shot. Frame numbers in this report refer to the wedding stage.

## Release

The opening question and silent portrait payoff are designed to make sense on a phone. A practical test after an approved release would be to compare completion and shares with V3, especially around the first flashback and final portrait. No reach is guaranteed. Nothing was published.
