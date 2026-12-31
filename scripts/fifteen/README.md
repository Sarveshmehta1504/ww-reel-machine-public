# Fifteen short films

Open index.html at the top of the delivery folder. Each entry has a playable MP4, the sampled reference link and a strip of seven frames taken from the encoded film. The project is local. Nothing is published.

## Production choices

Seven films use Three.js with perspective cameras, geometry, lights and articulated casts. Eight are drawn at playback time with Canvas paths. The studio films share rendering and joint code. Body proportions, materials, locations, gesture timing and shot lists are directed per story. The sitcom and café references feature real performers. Their adaptations use stylized 3D characters. The bus and mountain references were landscape in the archive and were restaged for portrait here.

The Hindi voice is the original Ayush M ElevenLabs take from the previous batch. The input folders contain those exact recordings and edit descriptions. No new text-to-speech service or alternate voice is used. The new mixes use tempo changes, inserted pauses and synthesized music. Reactions and mouth openings follow the volume envelope or dialogue beats. They are approximate, without phoneme alignment. These are short adaptations. Their plots and spoken hooks are retained. They do not duplicate the reference soundtracks, faces or exact runtimes.

## Rebuild on macOS

Use Python 3 with NumPy and Pillow, Node.js 20 or newer, Chrome, FFmpeg with h264_videotoolbox, and FFprobe. From the directory containing this file run the following.

```sh
npm ci
python3 prepare.py
PROOF=1 node render.mjs 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15
node render.mjs 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15
```

The output folder is relative to these scripts. Pass a shorter number list to render individual films. The script uses a 720 × 1280 drawing surface at 24 fps and exports a 1080 × 1920 H.264 master with AAC audio. The optional check.py integrates with the original Web Wizard repository when installed under scripts/fifteen. The package includes the measured QC results from that repository. No credentials are required for these renders.

- prepare.py controls speech timing, pauses and music.
- film.js controls typography, texture and shot timing.
- studio.js contains the seven 3D scenes.
- cel.js contains the eight drawn stories.
- render.mjs runs the local renderer and encoder.
