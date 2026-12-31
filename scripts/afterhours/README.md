# Gali 9

Open runs/afterhours/index.html in a browser for the films and the linked results. The review ZIP is portable. The build scripts run in the original Web Wizard project on macOS with its Python dependencies, FFmpeg, Chrome, ElevenLabs profile and local Inter fonts.

From the project root, install the pinned canvas dependency with `npm ci --prefix scripts/afterhours`. Edit stories.txt using seven lines per story, each with spoken Hindi, caption and prop separated by vertical bars.

- `python3 scripts/afterhours/voice.py 12 13` uses ElevenLabs for missing takes only. This consumes credits. GALI_ACCOUNT selects the project's signed-in web profile. A change to spoken text gets a new file name.
- `python3 scripts/afterhours/audio.py 12 13` rebuilds cue times and music from those takes. Cue points follow pauses. Within each caption the highlight is an estimate.
- `python3 scripts/afterhours/build.py 12 13` renders updated edits and runs the short-form checks. To rebuild just the visuals after changing render.cjs use `node scripts/afterhours/render.cjs 12 13` before the checks. Earlier masters use 24 drawings per second. The lighter render path uses 12 drawings per second in a 24 fps file.
- `python3 scripts/afterhours/review.py` rebuilds the report, grid comparison and ZIP from the local snapshots and research database. refresh.py makes a new public grid snapshot and spot.py samples six specific public videos. Preserve prior snapshots before refreshing. The written observations describe the December 23 sample.

No posting action is part of this build.
