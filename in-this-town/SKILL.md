---
name: in-this-town
description: Render a vertical “In this town” 3D cartoon with block characters, animal reveals, coins, one-word captions and narration. Use for a game-style story short, a variant of the animal-throw reel, or a new episode built from this town. Runs locally with Three.js, Chrome and FFmpeg.
---

# In this town

Deliver a playable MP4 and the editable story JSON. All models, poses, lighting, camera moves, particles, captions and music are built in code. No account or generated footage is required.

## Render

Run from the folder containing this file. Use Node 20+, Chrome or Chromium with WebGL2 and FFmpeg with libx264. Set CHROME_PATH if Chrome is in a custom location. Local speech uses macOS say or espeak-ng on PATH elsewhere. An audio file or a silent render skips that dependency.

Install the pinned JS packages once with `npm ci --ignore-scripts --no-audit --no-fund`. The install needs npm packages, rendering works offline. Use a fresh output path because the renderer replaces the file there.

```sh
node scripts/make.mjs --out "$HOME/Movies/town.mp4"
```

The default episode is the 45-second animal story. For an original short, copy examples/payday.json to a working directory. For a longer episode start from examples/animals.json and drop its words array when changing the dialogue. Keep the bundled examples intact.

```sh
node scripts/make.mjs --plan examples/payday.json --sheet --out shots.jpg
node scripts/make.mjs --plan examples/payday.json --still 5.9 --width 540 --out cover.jpg
node scripts/make.mjs --plan examples/payday.json --out payday.mp4
```

For a quick motion check use `--width 540 --fps 15 --limit 6 --silent`. Defaults are 1080 by 1920 at 30 fps. Use widths divisible by 18. Check the sheet for framing, inspect fast reveals in motion, then verify duration, sound and captions in the full export.

## Make a different episode

Open on one impossible town rule. Show the consequence before explaining it. Build from one small example to a larger one and end on a visual punchline. Match each spoken noun to its reveal. For an app story use its actual mechanic as the rule. Avoid adding a product claim the user hasn't supplied.

- Set duration in seconds. The shots array starts at zero, in strictly increasing seconds. Each shot lasts until the next at value. The last runs to duration.
- Set lines to pairs of start seconds and spoken text. Aim for 2–3 words per second. Local speech fits the line to the gap before the next one. It estimates word timing from the synthesized line. Write numbers as spoken when needed. Use `--voice Samantha` on Mac or another installed voice. Set music to false to mute the backing melody.
- To supply a finished soundtrack use `--audio /path/to/audio.wav` or an MP4 with audio. Only its first audio track is used. This replaces speech, effects and music. For precise captions provide words as ordered triples of start seconds, end seconds and display text. Without words the renderer divides each line evenly in this mode. Set captions to false to turn off subtitles.
- Match name, shirt, years, reps, count and captionColor to the dialogue. Use hex colors. Keep names short. The flock looks best with 10–50 penguins.

| Scene | Action and options |
| --- | --- |
| street, aerial, training | Tracking shot or flyover of the neighborhood |
| hero, best, shrug | Name reveal, camera address or surprised close-up of the lead |
| pitch | Thrower id from 0 to 5 and food from apple, banana, carrot, steak, burger |
| flight | Match food to the last pitch. Add kind “river” for the low flight |
| pet | Choose pet from frog, fox, lion, penguin, gorilla. Set coins to true for a burst |
| garage, lineup, walk, door | Gorilla in the garage, distance ladder, approaching lion and doorstep reaction |
| timer, coins, reward | Penguin countdown, group payout and lion reward |
| pool, flock, rest | Lounger, penguin crowd and years reveal |
| gym | Set id for pull-ups. Use 5 for Grandma and allow three seconds for her reps counter. Optional sunset |
| clouds | Burger above the clouds with day counter |

The cast IDs are 0 for the lead, 1 for the blond thrower, 2 for the yellow shirt, 3 for the teacher, 4 for the green shirt and 5 for Grandma. The default story demonstrates every shot type.

For a premise requiring new objects or actions, work in a copy of scripts/town.js. Add new geometry to snack or pet and stage the reveal in choreograph. Characters face +Z. Use local shot time s for seconds or p for progress from 0 to 1. Animate from those values so a single-frame preview matches the movie. Use the existing group, shape and view helpers. Keep the text and action away from the bottom quarter reserved for captions.
