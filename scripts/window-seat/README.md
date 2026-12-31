# Window Seat

A 32-second original short about the vent hole in an aircraft window. Open **Window-Viewer.html** in a WebGL 2 browser to inspect the shots locally. The viewer can play, scrub, jump to a shot, or hide narration captions. The MP4 is rendered at 1080 × 1920 and 30 fps. The downloadable SRT is for editing. The MP4 already has burned-in captions.

## How to rebuild

Use Node.js with npm, Google Chrome with WebGL 2, Python 3, FFmpeg with libx264 and FFprobe. The scripts run in this folder.

```sh
npm ci --no-audit --no-fund
node render.mjs 0.9 3.3 5.7 8.6 15.6 21 24.2 26.2 30.4
node render.mjs
python3 deliver.py
node viewer.mjs
node test-viewer.mjs
```

The numbered command makes individual JPEG proofs. The full render writes Window-Seat.mp4. The check decodes the finished MP4, verifies format and audio, and creates an SRT, cover, storyboard and checks.json. The project quality gate runs when the Reel Machine package is present.

## Where to edit

- **film.js** stages the camera, shot timing, light rig, pressure diagram and typography. Update the shot buttons in viewer.html if the timings change.
- **port.js** models the molded cabin wall, passenger seats, shade, seals, beveled panes, bore, fingertip, scuffs, failure illustration, airflow and pressure arrows.
- **passenger.js** contains the original 3D figure, hair, headphones and animated facial rig.
- **jet.js** generates the original Sunarc livery and airliner. **sky.js** generates clouds and a reflection environment.
- **sound.py** contains the script and generates the score, effects and narration timing. Rebuilding sound requires Python with NumPy and SciPy and FFmpeg. The eight supplied voice takes include word marks. New dialogue uses edge-tts online with en-US-AndrewNeural. Run `python3 sound.py` after editing the script, then rebuild the film and viewer.

## Visual explanation

The window is a simplified example. Pane thicknesses, spacing, vent diameter and air particles are exaggerated to make the mechanism visible. The scratched surface, crack and pressure arrows illustrate different roles. The arrows show the direction of the pressure load. This is an animation, not a structural simulation.

The design follows [Airbus’s typical cabin window diagram](https://safetyfirst.airbus.com/under-the-spotlights/?airbus-iframe=true&airbus-post=2055) and the [NTSB description of the window assembly](https://www-s.ntsb.gov/investigations/AccidentReports/Reports/AAR1903.pdf#page=57). We count the passenger scratch guard as the first of three layers. Airbus also calls the middle layer the inner structural pane.

The film uses Three.js under MIT and Inter under the SIL Open Font License. The code, aircraft, passenger, script and music were created for this short. No other creator’s voice, video or music is included.
