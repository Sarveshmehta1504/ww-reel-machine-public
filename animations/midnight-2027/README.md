# A Letter at Midnight

A 32-second Web Wizard greeting for New Year 2027. A letter without an address visits a bakery, a tailor and a child who tries again. The envelope turns over to reveal the recipient just before midnight.

## View and share

Open Watch.html or play Happy-New-Year-2027.mp4. The vertical MP4 includes the voice, music, effects and Roman Hindi captions. Caption.txt contains the Instagram copy. Cover-2027.jpg is the upload artwork. The SRT is for editing. Adding it as a second caption track may duplicate text.

## Production

The letter, shop, baker, tailor, sewing machine, dress, staircase, child, clock and city are original Three.js models animated in the R12 workflow. The Hindi narration uses the ElevenLabs Sarah preset. The original Sound score was retimed to reach the celebration at midnight. The full white Web Wizard logo is the owner's master. Its transparent margins are omitted in placement.

## Rebuild

Use macOS with Chrome, Node, npm, FFmpeg, FFprobe and Python with NumPy, SciPy and Pillow. The typography uses macOS Baskerville and Snell Roundhand plus the bundled DM Sans face. Audio files are included for offline mixing. After installing dependencies, no new voice generation or music service is required.

```sh
npm ci --no-fund --no-audit
python3 sound.py
node render.mjs 1 0.5 4.9 7.4 14.9 17.2 19.4 24.1 30.1
node render.mjs 1
WIDTH=1080 node render.mjs 0 30.7
cp proof/0-30.7.jpg Cover-2027.jpg
python3 logo_check.py
node test-viewer.mjs
```

The optional verify.py uses the parent Reel Machine quality checks. Run it in animations/midnight-2027 in that workspace. The included record.py only requests missing narration and requires the parent configuration. Changes to text or voice cadence require matching changes to the audio timing in sound.py and the camera cues in film.js. Edit models in sets.js. The greeting was prepared for review and upload only.
