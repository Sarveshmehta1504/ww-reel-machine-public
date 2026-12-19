---
name: dark-history-reel
description: Make the viral animated dark-history reel (the @bestanimationsw format, 23.7M views in 28 days, ~1M a video) for about $0.70 a video. Claude picks a strange TRUE history event and checks it against real sources, writes it in the format's exact shape (a spoken one-line hook "In 1518, a woman started dancing... and couldn't stop.", a gold PLACE + YEAR title card, then the story told in short captions over eerie music, a chilling last line and an end title), makes 18-20 matching 2D cartoon stills (gpt-image-2, $0.03 each), and animates them in code: slow camera moves, drifting fog, light rays, fireflies, bubbles, spray, tears rolling down faces, blinks, camera shake, white flashes, white captions with gold keywords, the title and end cards, film grain, and the music and sound effects. 1080x1920 MP4 + cover. Use when asked for "a dark history video", "animated history reel", "a bestanimationsw video", "history animation like the dancing plague one", "strange true history story", or "/dark-history-reel".
---

# Dark history reel (the @bestanimationsw format)

The format: a strange true event from history, told in about 65 seconds of 2D cartoon animation.
- **0-5 s, the hook, spoken**: one sentence over a close-up of a face, captions word by word.
  "In 1518, a woman started dancing... and couldn't stop." / "In 1956, Japan's cats began dancing to their deaths."
  / "In 1528, sweating could mean you were hours away from death." / "In 1732, Europe believed vampires were real."
- **5-8 s, the title card**: the PLACE in small spaced capitals, then the YEAR big in gold serif
  ("MINAMATA, JAPAN / 1956"), or the title between two gold rules ("THE LAUGHING DEATH").
- **the story, NOT spoken**: the narrator stops after the hook. The rest is ~22 short captions over the music, one
  every 2-3 s, white bold text with 1-2 keywords in gold (or red), on a soft dark band at 70% height. A new shot every
  1-2 captions. Close-ups of faces with tears, wide painted places, one diagram or "plate", a document, a crowd.
- **the turn**: the cause ("A misfolded protein, a prion") and what it did, with a big number ("More than 2,000
  people were officially certified").
- **the end**: a chilling last line ("They were never dancing. They were being poisoned." / "What if it came back?")
  and the title card again. No call to action.
- **look**: flat 2D vector cartoon, soft gradient shading (a Moho / Character Animator cut-out look), big glossy eyes,
  painted backgrounds with mist and light rays, moody color, vignette and grain.
- **sound**: one "original music" track at a steady level the whole video, the voice only on the hook.

The account this copies posted 24 of these in 28 days for 23.7M views (~988.8K a video). Top: 4.1M (Kuru, "the
laughing death"), 3.9M (the 1518 dancing plague), 2.3M (the English sweat), 1.1M (Minamata), 822K (the 1732 vampire
panic). `research/` in the work folder has the frame sheets and transcripts.

You give this skill: **a strange true event** (or ask it to pick one from `prompts/ideas.md`).
You get back `video.mp4` (1080x1920, 30 fps), `cover.jpg`, `cost.json`, and if you want it, a side by side with an
original.

## What it costs
Measured Dec 11 2026, the worked example `examples/lake-nyos` (68.1 s, 18 shots, 24 captions):

| step | how | price |
|---|---|---|
| cast sheet (the look every shot copies) | gpt-image-2 on VidLab, 2k, 9:16 | $0.03 |
| 18 stills (+ redos) | gpt-image-2, 2k | $0.03 each |
| 3 blink twins (the same face, eyes closed) | gpt-image-2 edit | $0.03 each |
| the hook voice, one sentence | ElevenLabs, your key (~55 characters) or the free Mac voice | ~$0 |
| camera, fog, tears, blinks, captions, cards, music, sound effects, cover, side by side | code on your computer | $0 |
| **one video** | 22 images if every still lands first time | **$0.66** |

The example spent $0.75 (25 images: the cast sheet once more in a flatter style, 2 stills redone).

Print the quote before spending and say it to the user:
```
python3 S/scripts/shots.py quote runs/x/plan.json
```
(`S` = this skill's folder.) No video model is used, so nothing goes over $1 unless you redo many stills.

## What you need
- ffmpeg, Python 3 with Pillow and numpy (`pip install pillow numpy`)
- A VidLab API key (vidlab.ai) in `VIDLAB_API_KEY`, or the path of a file holding it in `VIDLAB_KEY_FILE`
- For the hook voice: `ELEVENLABS_API_KEY` (elevenlabs.io), or `"voice": {"provider": "say"}` in the plan for the free
  Mac voice
Never write a key into the run folder or print it.

## The steps
One folder per video: `runs/<name>/`. Copy `S/plan.example.json` to `runs/<name>/plan.json`. Every paid call adds a line
to `runs/<name>/ledger.jsonl`.

### 1. Pick the event and check it (Claude, $0)
Read `prompts/story.md`. The event must be TRUE, strange, and have a face (people who suffered it), a place and a
year. Search the web, read at least 2 real sources (Wikipedia + a museum, government, encyclopedia or journal page) and
put them in the plan's `sources`. Every number on screen must be in a source. If a source is unsure, say less
("about", "some", "many"). Not one of the account's own events (Kuru, the dancing plague, the English sweat, Minamata,
the vampire panic, Ramanenjana, the "Demons" one). `prompts/ideas.md` has 30 ready ones.

### 2. Write it (Claude, $0)
- `hook`: one spoken sentence, 8-12 words, starting "In <year>," and ending on the strange thing. `hook_keys` = the
  1-2 words in gold (the year, the number).
- `card`: `place` ("LAKE NYOS, CAMEROON") and `year`.
- `captions` on each shot: 20-24 captions in all. Each is ONE short sentence (4-12 words, grade 3 words), `*word*`
  marks the gold keyword (one or two a caption). The story runs: the normal world -> the first strange sign -> it spreads
  -> what people saw -> the cause or the official answer -> the big number -> the last chilling line.
- `end`: `title` (2-4 words, like "THE SILENT LAKE") and `sub` ("LAKE NYOS · 1986").
A caption stays on screen 0.7 s + 0.25 s a word. 23 captions + the hook + both cards = about 65 s.

### 3. Shot list (Claude, $0)
Fill `style`, `cast` (each recurring person: age, skin, hair, clothes; and the `SETTING`), `cast_sheet`, `people`, then
18-20 `shots`. Each shot: `image` (what we see, where everyone is, the light), `cast` (who is in it), `move` (push,
pull, pan_up, pan_down, pan_left, pan_right, drift), `fx`, and its `captions`. Shot 1 is always a close-up of a face
(`"captions": "HOOK"`, `"tears"`, `"blink": true`). Shot 2 has `"card": true`. Mix: 4-5 face close-ups, wide places,
one cutaway or diagram for the cause, one analogy shot, one aftermath shot, the last shot quiet and uneasy.
`"world": false` = a shot with none of the cast (a diagram, scientists, another place).
- `fx`: fog, fog_low (mist on the ground), fog_heavy (the big moment), mist (all over), rays (sun or moon rays), dust,
  fireflies, bubbles / bubbles_small (in water or a bottle), spray (water in the air), flicker (lamp light), birds.
- `"cut": "flash"` = a hard cut with a white flash and a boom (use once, on the disaster). `"shake": true` shakes the
  start, `"shake_at": n` shakes at caption n with a rumble. `"marker": "dark"` starts the drums (the disaster),
  `"marker": "calm"` drops back to sad piano (the aftermath). `"stamp": "1965"` = a small gold year at the top.

### 4. Cast sheet, then one ref per character
```
python3 S/scripts/shots.py cast runs/x/plan.json        # $0.03 -> refs/cast.png
```
Look at it. If it looks painterly instead of flat vector, push the `style` words ("flat vector, no brush strokes") and
run it again. Then cut one ref per person and the setting (free):
```
python3 S/scripts/shots.py crop runs/x/plan.json --box GIRL=25,290,335,1340 --box MOTHER=370,130,740,1340 \
  --box FATHER=765,10,1135,1340 --box SETTING=25,1385,1127,2012
```
Never use the whole sheet as a reference: every shot copies its layout.

### 5. Stills and blinks
```
python3 S/scripts/shots.py images runs/x/plan.json --parallel 18     # $0.03 each, ~2 min for 18
python3 S/scripts/sheet.py runs/x/shots/s*.png --height 480 --cols 9 --out runs/x/stills_sheet.jpg
python3 S/scripts/shots.py blink runs/x/plan.json                    # $0.03 per "blink": true shot
```
Look at the sheet. Redo (`--only s17,s18`) a shot with the wrong people (we had an Asian-looking town for an African
lake: name the country and say "no pagodas"), a person twice, letters anywhere, or a shot that doesn't show its line.
"content_policy" fails are not charged: reword and run again. Check that each blink twin matches its still (same
framing, only the eyes closed).

### 6. Tears (Claude looks, $0)
Open each close-up still with `"tears"` and give the spot just under each eye as 0-1 of the still
(`"tears": [[0.33, 0.405], [0.685, 0.405]]`). Drops roll from there down the cheek, two at a time, all shot long.
`tear_len` (default 0.075) and `tear_dx` tune the path.

### 7. The hook voice
```
python3 S/scripts/voice.py runs/x/plan.json      # voice.mp3 + words.json (every word's start and end)
```
Default: ElevenLabs "Brian" (deep, calm). `"voice": {"provider": "say"}` = free Mac voice.

### 8. Check frames, then the video
```
python3 S/scripts/build.py runs/x/plan.json --frames 1,2.5,6.5,16,30,45,60    # PNGs in runs/x/check/, ~3 s
python3 S/scripts/build.py runs/x/plan.json                                   # video.mp4 + cover.jpg, ~2 min on an M-series Mac
python3 S/scripts/sheet.py runs/x/video.mp4 --fps 0.5 --height 420 --cols 12 --out runs/x/video_sheet.jpg
```
Look at the frames: captions never over a face (move the camera `focus` or pick another move), tears start under the
eye (not on it), the card reads, the end card reads.

### 9. Receipt and side by side
```
python3 S/scripts/shots.py receipt runs/x/plan.json
python3 S/scripts/side_by_side.py original.mp4 runs/x/video.mp4 --out runs/x/side_by_side.mp4 \
  --left "Viral original" --left-note "4.1M views" --right "Made with Claude" --right-note '$0.75'          # add --blur x0,y0,x1,y1 if the original has a watermark
```
No gap, one black header. `--blur` softens a watermark on the original (its own 1080x1920 pixels). Use real numbers,
rounded down, and the real spend from the receipt.

## Rules
- True events only, with sources. No made-up quotes, names or numbers. No gore: show the fear and the grief, not wounds.
- Real people of the place and time: say the country, skin, clothes and buildings in the cast and in shots of crowds.
- No text in any still. Every word on screen is drawn by `build.py`.
- One accent color a video (`accent`): gold `#F2B33D` by default, red `#F0563A` for blood/vampire/fire stories.

## Files
| file | what it does |
|---|---|
| `scripts/shots.py` | quote, cast sheet, ref crops, stills in parallel, blink twins, the receipt |
| `scripts/vl.py` | VidLab: balance, free quotes, images (new or with refs), the ledger |
| `scripts/voice.py` | the spoken hook + every word's timing (ElevenLabs or the free Mac voice) |
| `scripts/build.py` | the edit: timing, camera, fog/rays/particles/tears/blinks, captions, cards, grain, render |
| `scripts/sound.py` | the minor-key piano + strings score, drums for the disaster, booms, rumble, wind, water |
| `scripts/sheet.py` | images or video frames in one sheet, to check by eye |
| `scripts/side_by_side.py` | the original and yours, no gap, black header |
| `prompts/story.md` | the format's shape, taken from the top 5 videos, and the writing rules |
| `prompts/ideas.md` | 30 strange true events ready to make |
| `plan.example.json` | the plan format (the Lake Nyos example) |
| `examples/lake-nyos/` | the worked example: plan, sources, voice, stills (jpg), prompts; renders for $0 with `build.py` |

Fonts: Inter and Cinzel (SIL Open Font License), in `assets/fonts`.
