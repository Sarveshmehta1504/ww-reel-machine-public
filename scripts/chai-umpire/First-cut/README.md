# Third Umpire

One ball left and six to win. A tea seller is about to make a very unofficial call.

This is the first episode of **R13 / blender_cinema**, an independent scene route for short narrative films. The meshes, materials, camera movement, rack focus, character rigs, ball spin and impact are native Blender animation. Blender 5.3.1 EEVEE produces each frame. There is no 3D browser renderer. The cover, final grade, opening score, end title and English subtitles are separate postproduction elements.

## Watch

Third-Umpire.mp4 has Hindi sports commentary with English subtitles. Third-Umpire-International.mp4 keeps the same score, field effects and graphics without commentary or subtitle text. Both are 12.5 seconds at 24 frames per second, 1080 × 1920 with 48 kHz AAC stereo. Cover.jpg is the spoiler-free Reel cover. Watch.html plays the two files locally when they sit beside it and Cover.jpg. It does not render the animation.

## Edit

Open Third-Umpire.blend in Blender. The Hindi mix and the font used in the scene are packed. Select the active camera with Numpad 0. Timeline markers identify the cuts. The main controls include Six? for the leather ball, Cover drive for the bat, Eye line for the seller's head, Channi for the sieve and Appeal for the raised hand. Titles and captions are made by grade.py.

The scene includes stylized character forms, a timed pose-driven catch and a deliberately slowed ball flight. The cricket gag is fictional. These are hand-directed animation timings, not a game or a trajectory simulation.

## Reproduce

Run the commands below from the extracted project root or from Reel Machine. Use Blender 5.3.1 on PATH, Python 3 with NumPy, SciPy, Pillow and OpenCV, and FFmpeg and FFprobe. The graphics use the supplemental macOS fonts Arial Bold, Arial Black, Impact and DIN Condensed Bold. Blender, system software and fonts for the postproduction toolchain are local dependencies. No account or API key is needed to render from the saved sources.

```sh
python3 scripts/scene_routes.py R13 doctor
python3 scripts/scene_routes.py R13 proof 0.54 5.65 8.36 11.5
python3 scripts/scene_routes.py R13 render
python3 scripts/scene_routes.py R13 check
python3 scripts/scene_routes.py R13 viewer
```

The render command reads the current Blender file. It writes a new JPEG sequence and replaces the two movies. Work on a duplicate if you want to preserve a prior version. The street pass uses 84% render resolution and six samples with motion blur. For close-ups the route removes off-camera geometry, preserves the ground and uses 90% resolution and eight samples. The finishing pass conforms both sequences to 1080 × 1920, applies a warm highlight treatment and cooler shadows, adds graphics and encodes H.264. The project gate in the full Reel Machine repository uses the episode duration. Standalone checks cover stream formats, duration, decoding, frame variation and audio levels.

To reconstruct the geometry from scratch, copy the folder and run `python3 route.py rebuild` from scripts/chai-umpire. This replaces the blend, including any manual edits. Source files are divided into studio, bazaar, enrich, lens, shop, umpire and finish. Use audio.py to remix from the supplied WAV and MP3 takes. Original voice takes are already provided.

## Sound and visual direction

OpenAI Sound generated the original instrumental, crowd, bat and metallic effects. The five original Hindi calls use the Reel Machine Edge speech workflow with Swara and Madhur. The stall, character, props and street were created for the episode.

The creative reference was [Gully Gran Prix](https://www.instagram.com/p/DhfuerFRobq/). The original short was studied for blue hour color, practical bulbs, action close-ups, a fast change of scale and a comic reveal. This new episode uses a cricket match, a tea stall and an improvised catch. No media from the reference is in this package.
