---
name: r12-3d-animation
description: Create original animated videos, reels, shorts and 3D explainers with route R12 (three_d_cutaway), the user's default Window Seat animation style. Use for new animation requests across repositories unless the user specifies another style. Excludes ordinary UI motion and unrelated video edits.
---

# R12 3D Animation

Use the full 3D approach from Window Seat. See [shot samples](assets/Window-Seat.jpg). R12 is the user's standing preference for animated videos. Honor a different brief. The illustrated soldiers of Churchill ARK are the separate R11 style.

## Start a new film

Use the active workspace for the new episode. Run the following from the repository root with the skill's actual directory in place of <skill-dir> and a fresh topic slug. When editing an existing episode, work in its folder instead.

```sh
python3 "<skill-dir>/scripts/start.py" how-a-lock-works
cd animations/how-a-lock-works
npm ci --no-audit --no-fund
```

The bundled source is an editable example of the aircraft episode. Create new subject-specific models, staging, dialogue, captions, score and effects for the requested topic. Keep unrelated assets out of the result. The original machine catalog command `python3 scripts/scene_routes.py R12 render` rebuilds the saved aircraft film only.

## Direct the animation

For realistic vehicle chases in ww-reel-machine, read `animations/saltwind/README.md` and inspect the R12-desert example in `scripts/SCENE_ROUTES.md`. Reuse the motion and material techniques with fresh subject-specific models. Drive steering, contact, tracks and particle births from a shared path. Check the same frame with and without dust before export.

- Open on the question in motion. Move from a close detail to human scale, expose the mechanism, then return to a clear visual payoff. Adapt the sequence to the actual story.
- Build lit 3D meshes and animated rigs in Three.js. Use parallax, material highlights, contact shadows, smooth motivated camera paths, eye lines, blinks and weight shifts. Use Blender or Sculta when the shapes warrant them.
- Use cutaways, separated layers, slow motion or animated flow to clarify the cause. Verify factual claims. Distinguish illustrative simplifications from simulations. Keep the action and narration synchronized.
- Default to vertical 1080 × 1920 at 30 fps. Give short captions strong contrast and keep them clear of faces and moving parts. Use original narration, music and effects. Reuse techniques and never another creator's footage, script, voice or music.

## Build and check

Edit film.js and its scene modules. Rewrite the timed lines and audio cues in sound.py. The example uses 32 seconds. When changing length, align sound.py, render.mjs, deliver.py, viewer.html and test-viewer.mjs, including frame count, shot jumps, cover time, SRT times and duration checks. Update viewer headings and shot names for the new episode.

Use Node, npm, Chrome with WebGL 2, FFmpeg with libx264 and FFprobe. The sound generator uses Python with NumPy and SciPy. New Edge TTS narration uses edge-tts with network access. The example takes are cached for offline testing.

```sh
python3 sound.py
node render.mjs 0.5 3.5 8.4 15.6 25.5
node render.mjs
python3 deliver.py
node viewer.mjs
node test-viewer.mjs
```

Choose proof times for the new story and inspect frames before the full render. Check the final storyboard, audio, captions and checks.json. Deliver the MP4 with editable source and the offline viewer when useful. Report what was actually tested and any missing dependency. Posting is a separate action.
