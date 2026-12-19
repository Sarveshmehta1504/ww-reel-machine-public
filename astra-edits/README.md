# Astra Edits · Mau Baron

Open this folder in Codex and paste the following prompt. Put copies of the clips you want to edit in a new folder named `clips` here.

> Read SKILL.md. Watch the clips in ./clips and build a vertical edit that loops. Pick an opening I can recognize in half a second. Match motion between shots and save the best wide shot for the drop. Keep my source files untouched. Check a preview, fix weak cuts and export the final MP4 with sound effects.

For a new film without footage, try this.

> Read SKILL.md. A pocket watch stops time in a city. Carry the circle of the watch through a moon reflected in a puddle and a ripple from the only raindrop still moving. Build the 3D scenes, make the last frame flow back to the watch, then render and check the video.

## Run it yourself

Install Node.js 20 or later, Google Chrome with graphics acceleration and FFmpeg including ffprobe. In a terminal in this folder, run `npm ci` once. Your first install needs internet access. Both renderers then work locally without an API key.

| Goal | Command | File under output |
| --- | --- | --- |
| Test the film | `node render.mjs --preview` | preview.mp4 |
| Save a cover | `node render.mjs --still 29` | frame-29.png |
| Render Royalty | `node render.mjs` | royalty.mp4 |
| Test your clips | `node remix.mjs ./clips --preview` | remix-preview.mp4 |
| Export your edit | `node remix.mjs ./clips` | remix.mp4 |

Trim blank starts and endings from your copies. Keep titles away from the edges so they stay visible on a zoom. Number the files in cut order, as in `01.mov`, `02.mp4`, `03@65x40.mp4`. The last example sets a focus point 65% across and 40% down. Use between 1 and 32 clips. Fewer than 16 will repeat across the sequence. The clip renderer replaces their audio with the included effects.

The preview is 432 × 768. The full export is 1080 × 1920 at 60 fps. Change `edit.js` to try a different title and palette in the sample. Keep a copy before running the same command again, since it uses a consistent output name. Depending on your hardware, a full 3D render can take several minutes.

## Sound and sources

The effects are included. Supply your own cleared music with `--music ./track.mp3`. The song in the social post and the nine third-party edits beside it are separate from this kit. The sample includes fast camera moves and brief flashes.

Geometry is adapted from Oliver Laric’s Three D Scans. The two sources are [Aphrodite, The Usher Gallery](https://threedscans.com/lincoln/aphrodite/) and [Zenobia in Chains by Harriet Hosmer, Saint Louis Art Museum](https://threedscans.com/saint-louis-art-museum/zenobia-in-chains/). The skill includes editable procedural scenes, compressed 3D geometry, the motion curves and the stereo effects used for the film. Rendering can vary slightly with fonts, graphics hardware and geometry compression.

[More from Mau](https://x.com/maubaron)
