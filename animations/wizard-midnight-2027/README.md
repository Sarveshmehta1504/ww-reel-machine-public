# Go live 2027 - Web Wizard New Year Story Reel

Open `viewer.html` in a browser with `wizard-midnight-2027.mp4` and `cover.jpg` in the same folder. Use `wizard-midnight-2027.mp4` as the Instagram Reel with `cover.jpg` as its cover image. `post.jpg` is a separate 4:5 feed image.

Rebuild from this folder on macOS with Node.js, Chrome, Python, NumPy, SciPy, Requests, and FFmpeg installed (ElevenLabs API key in root `.env` for voice regeneration). The logo in `maps/logo.png` is the approved dark-surface PNG copied from `clients/web-wizard/brand/tm_logo.png`.

```sh
npm ci --no-audit --no-fund
python3 dialogue/voices.py
python3 sound.py
node render.mjs 1.2 7.5 13.5 15.8 24.4
node render.mjs
python3 deliver.py
```

`deliver.py` validates the 26.00-second master against the standard `reelmachine.quality.run_gate` checks (1080x1920, 30 fps, 25-45s duration window, loudness, zero silence gaps, zero blank/frozen frames, text hygiene, hook, and end card).
