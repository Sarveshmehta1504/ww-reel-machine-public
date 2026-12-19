---
name: astra-edits
description: Create a fast vertical video edit from local clips, build a new looping 3D sequence, or remix the included Royalty film. Use for matched zooms, beat timing, camera rolls, sound design and a local MP4 export.
---

# Astra edits

Start in the extracted folder. If this is an installed skill, copy the project into a writable project folder first so each edit has its own settings. Work on copies of any source footage. Name the project and establish the strongest opening image, the visual connection between shots and the final reveal.

## Choose the workflow

- **Local footage.** Review the supplied clips and select the parts that tell the story. Work with local copies of 1 to 32 video files in one directory. Number them in cut order. Use `node remix.mjs ./clips --preview`. A filename such as `04@65x40.mp4` puts the focus at 65% across and 40% down. Check the crop, especially if the original is horizontal. The script uses the middle of a clip by default, repeats short lists and spaces repeated selections through longer clips. Trim a source first when a precise moment matters. See `src/cuts.js` for the shot map and `src/footage.js` for the shader.
- **Original 3D sequence.** Write a short shot map showing the frame, subject, direction of travel, match point and sound cue. Build or replace the actual scenes in `src/` to suit the idea. The example maps are below. For a different story, create the requested objects and motion, and remove scenes and lettering that belong to Royalty. Render with `node render.mjs --preview`.
- **Restyle the sample.** Change `edit.js` for the opening name, edition, dial title and red accent hue. Leave these unchanged if the user wants the included film. `node render.mjs --still 956` makes a quick full-size PNG from any frame numbered 0–1185.

Use Node 20 or newer, Chrome with WebGL 2, FFmpeg including ffprobe and the libx264 encoder. Run `npm ci` once in the kit directory to install the packages pinned in the lockfile. Chrome, Node and FFmpeg are separate programs. Generated geometry expands locally from `packed/`. The sample renderer uses no model API. The included audio is an original stereo effects track.

## Build a cut that reads

Choose one motif that can survive a change in scale. The sample carries a circle from a glowing eye to an eclipse and a dial. On the first frame, make it clear where the viewer should look. At a match cut, compare the outgoing and incoming subject centers in screen space. A shift of more than about 3% of frame width is easy to spot on a face or jewel. Keep one frame of reference steady when rotating the camera. Release some of the initial zoom, then give the new subject time to read. Leave the most contrast and the widest view for the reveal.

For an action hit, try a 3–5 frame acceleration, 2–4 frames with the subject nearly still, then a slower release. Put blur on travel and keep eyes and lettering sharp on held frames. In `src/motion.js` each key is `[frame, zoom, x percent, y percent, roll degrees]`. The lens interpolates the log of the zoom between keys. Each row starts a new shot. In `src/main.js`, `cues` maps the same master frames to the simulation clock. Retiming the lens alone leaves the action behind.

## Film map

| Frame at 60 fps | Visual decision | Files under src |
| --- | --- | --- |
| 0–119 | Fitted silk, carved eyes and a tracked dive into the pupil | sculpture.js, finish.js, brocade.js, halo.js |
| 120–310 | Iris opens into an eclipse and the camera arcs around the ridge | cosmos.js |
| 311–457 | Match the rotation of the accretion disk to the clockwork | cosmos.js |
| 458–606 | Rotate the falling figure from ash to red | nave.js |
| 607–750 | Lock the crown, aim through the jewel, cut to the eye at frame 681 | crown.js, main.js |
| 751–902 | Keep the rose window centered, close the doors, leave a short silence | nave.js |
| 903–1050 | Pull out to show both wing tips, hold, then hit twice | wings.js |
| 1051–1185 | Fracture the marble, match a red disk, return to the opening pose | sculpture.js, wings.js, main.js |

## Audio and delivery

The base sequence has 1,186 frames at 60 fps, about 19.77 seconds. Its 32 beats are near 97.13 BPM. The crown begins at 10.117 seconds and the wing reveal at 15.050 seconds. Land a transient on each important move. Use the quieter gap before the reveal to make it feel bigger. When different footage calls for different timing, update the shot boundaries, lens keys, playback curve and effects together. Source clip audio is muted in the montage. If the user supplies music, align its beat first. Both commands accept `--music ./track.mp3`. For natural sound or dialogue, mix it explicitly in place of the default effects as appropriate.

Review a preview at phone size, first muted and then with sound. Check the small details, text, focal point through the fastest move, black frames and the last-to-first seam. Change any weak shot. For the final run, remove `--preview`. Confirm the duration and the video and audio streams with ffprobe, then provide the local MP4 and explain any source or rights limits that matter. Preserve a previous export before a new run with the same filename.
