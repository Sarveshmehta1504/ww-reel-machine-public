# Shared toolkit (K1 to K8)

What every style uses. Style files point here ("see K4") instead of repeating it. `TOOLS` means the `tools` folder
of this skill; every tool prints its usage with `--help`.

## K1. The three.js page harness

One folder per video. A page draws the picture for any time `t`; the tools step through time, capture frames with a
headless browser and hand them to ffmpeg. No screen recording, no real-time playback, so a slow machine only renders
slower, never worse.

```
my-video/
  index.html      import map for three + two stacked canvases (#film and #overlay)
  shots.js        your scene: sets window.FILM and window.renderAt(t)
  script.txt      the narration, exactly as spoken
  audio/          voice.wav, music, your own sound files
  assets/         textures, models, fonts, pictures (plus credits.csv for anything not made here)
  words.json      word timings          (made by the captions tool)
  captions.json   grouped captions      (made by the captions tool)
  cues.json       sound effect cues     (you write it)
  out/            previews, sheets, mix, final.mp4
```

Commands:

```
node TOOLS/new.mjs my-video --size 1080x1920 --fps 30 --dur 40   # project + starter scene (first run: one shared install)
node TOOLS/preview.mjs my-video --t 2.0                         # one frame  -> out/preview_2.00.png
node TOOLS/preview.mjs my-video --times 0.5,3,7.2               # several single frames
node TOOLS/preview.mjs my-video --sheet 12                      # 12 time stamped frames in one picture -> out/sheet.png
node TOOLS/captions.mjs my-video --audio audio/voice.wav --script script.txt --max-words 3
node TOOLS/mix.mjs my-video --voice audio/voice.wav --music audio/music.mp3 --cues cues.json --dur 40
node TOOLS/render.mjs my-video --audio out/mix.m4a              # every frame -> out/final.mp4 (H.264, yuv420p, AAC)
node TOOLS/render.mjs my-video --from 3 --to 6 --scale 0.5      # a half-size draft of one part -> out/draft.mp4
```

The first run installs the npm packages three and puppeteer once into a shared folder (`~/.boris-3d`, or the folder
named by `BORIS_HOME`) and fetches a small headless test browser (about 200 MB). Later projects start at once and hold
only your own files. Any tool repairs a missing install by itself.

Options that exist: `--size WxH`, `--fps 30|60` (24, 25 and 50 also work), `--from s --to s`, `--scale 0.5`,
`--crf 16`, `--out file.mp4`, `--keep-frames`. Sizes people use: 1080x1920 (9:16), 1920x1080 (16:9), 1080x1080.

The contract (the tools check it and say what is missing):

- `shots.js` sets `window.FILM = { width, height, fps, duration }` and defines `window.renderAt = (t) => { ... }`
  (it may be `async`). Optional `window.FILM.ready` is a Promise the tools await before the first frame: load fonts,
  textures, models and JSON files inside it.
- Everything on screen is a pure function of `t` in seconds. No `requestAnimationFrame` loop, no `Date.now()`, no
  `performance.now()`, no `Math.random()` (use the `seeded()` helper in the starter). The same `t` must give the same
  pixels every time, because previews, drafts and the final render all call the same function at different moments.
- The page shows exactly `FILM.width` x `FILM.height` CSS pixels. Draw the picture into the canvas `#film`; text, captions
  and UI go on the 2D canvas `#overlay` on top, or in DOM elements. All of it is captured.
- The starter honours `?w=&h=&fps=` in the address, which is how `--size` and `--fps` override the project.
- three.js loads through the import map as `three` and `three/addons/...`. Local files load by relative path
  (`./assets/x.glb`). Nothing loads from the internet at render time.

Recipes that repeat across styles:

- Low-resolution looks: render the scene into a small `WebGLRenderTarget` (say 320x568), then draw that texture on a
  full-screen quad. `NearestFilter` gives hard pixels, `LinearFilter` gives the soft game-capture look. Keep
  `depthBuffer: true` on the target.
- 2D looks (paint, ink, print): skip WebGL. Get a 2D context on `#film` and draw. For layered paper, draw each layer
  to its own offscreen canvas once and composite per frame.
- Skeletal animation: load a GLB with `GLTFLoader`, clone with `SkeletonUtils.clone`, create one `AnimationMixer` per
  character and call `mixer.setTime(localT)` inside `renderAt`. Never `mixer.update(delta)` from a clock.
- Camera: one camera whose position, target, field of view and roll are functions of `(shot, t)`.
- Shot table: keep an array `[{ id, start, end, build, update }]`; `renderAt` finds the shot for `t`, calls its
  `update(t - start)` and hides the others. Build each set once inside `FILM.ready`.
- Fonts: put open-licence font files in `assets/fonts/`, declare them with `@font-face` in `index.html` and
  `await document.fonts.load('800 64px "Name"')` in `FILM.ready`. Unloaded fonts fall back silently and ruin a render.
- Video or GIF textures are not deterministic. Convert them to a numbered image sequence with ffmpeg and pick the
  frame from `t`.

When a frame comes out wrong:

| Symptom | Cause and fix |
|---|---|
| Black or empty frame | `renderAt` did not draw (exception: read the "page errors" lines), or the WebGL canvas was created without `preserveDrawingBuffer: true` |
| First frames differ from later runs | Something loads late. Put every load in `FILM.ready` |
| Flicker between identical frames | Unseeded random numbers or a time-based value outside `t` |
| Text in a fallback font | The font was not awaited in `FILM.ready` |
| "three is not installed" | Run `node TOOLS/new.mjs <folder>` again (it repairs the shared install), or `npm install three puppeteer` in the project |
| Browser did not start | `npx puppeteer browsers install chrome-headless-shell` inside `~/.boris-3d`, or set `BORIS_CHROME` to a Chrome for Testing or headless shell binary |
| Render is slow | Heavy post passes at full size. Draft with `--scale 0.5 --from --to`; render the final once |

The tools never open a visible window and always mute the browser. On a busy machine set
`BORIS_RENDER_LOCK=/tmp/boris-render.lock` so only one preview or render runs at a time.

## K2. Blender MCP working rules

"Blender MCP connected" means the session has a tool that runs Python inside the user's open Blender (commonly named
`execute_blender_code`) and usually a viewport screenshot tool and a scene info tool. Check the tool list silently.
If Blender is installed but not connected, the same Python can run headless: write it to `build.py` and run
`blender -b --python build.py` from the shell.

Conduct:

1. Ask the scene first: version (`bpy.app.version_string`), current file, objects. Never assume an empty scene; ask
   before clearing a file that has user work in it.
2. Small blocks, one job each (scene setup, one set, one character, lights, camera, animation). After each block
   read the result and look at a screenshot. A 300-line script that fails at line 280 wastes the whole call.
3. Name every object, material, light and collection. Put each shot in its own collection so it can be hidden.
4. Save early: `bpy.ops.wm.save_as_mainfile(filepath=...)` into the project folder, then save after each good block.
5. Put every move on the timeline (keyframes or drivers), so the user can scrub it.
6. A long render must not run inside one MCP call: the call times out and Blender freezes for the user. Render one
   test frame through MCP; for the full range save the file and start `blender -b file.blend -a` from the shell in
   the background (K7), or render in chunks of 20 to 40 frames per call.

Baseline setup that has been stable across Blender 4.x and 5.x (property names move between versions: when a line
raises `AttributeError`, print `dir()` of that object and use the name your version has):

```python
import bpy
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, 100
s.render.fps = 30
s.frame_start, s.frame_end = 1, 30 * 6                      # 6 seconds
try: s.render.engine = 'BLENDER_EEVEE_NEXT'                 # the name in Blender 4.2 to 4.x
except TypeError: s.render.engine = 'BLENDER_EEVEE'         # the name in 5.x and before 4.2 (or 'CYCLES' when the style says so)
s.view_settings.view_transform = 'Standard'                 # flat, graphic styles; 'AgX' or 'Filmic' for lit, filmic ones
s.render.image_settings.file_format = 'PNG'
s.render.filepath = '//out/frames/f_'                       # relative to the saved .blend
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
s.collection.objects.link(cam); s.camera = cam
cam.data.lens, cam.data.sensor_width = 50, 36
```

- Seconds to frames: `frame = 1 + round(t * fps)`. Keep one helper and use it everywhere.
- Colour: 'Standard' keeps hex colours exact (flat, toon, pixel, paper looks). 'AgX' or 'Filmic' compress highlights
  for lit, cinematic looks and will shift flat colours: decide per style and never mix inside one video.
- Test frame: set `s.frame_current`, `bpy.ops.render.render(write_still=True)` with `s.render.filepath` pointing at
  a PNG, then open that PNG and look at it. A viewport screenshot shows layout, not the final look.
- Budget: time one frame at final settings, multiply by the frame count, and tell the user before starting. Lower
  samples before lowering resolution. EEVEE for speed, Cycles only where the style needs real light transport.
- After Blender: encode the PNG sequence (K7), then captions (K4) and sound (K5, K6) exactly as for the page route.

## K3. Voice and word timing

The voice comes first, because every cut and every caption is timed to spoken words.

1. Script: write `script.txt` exactly as it will be spoken. Numbers the way they are said ("nineteen sixty one",
   "five point five"), no stage directions, one sentence per line if a TTS will read it. Pace: shorts 180 to 210
   words a minute, explainers 150 to 170, essays 140 to 160 (the style file gives its own figure).
2. Voice, in this order of preference: the user's own recording; a local text-to-speech the machine already has (a
   local neural TTS, or the system voice: macOS `say -o voice.aiff "..."`, Windows SAPI); an online voice only if the
   user has one and asks for it. Speak one sentence per call and join the pieces with 0.2 to 0.3 s of silence, an
   8 ms fade on every piece, longer gaps (0.4 to 0.6 s) at paragraph breaks. Save `audio/voice.wav` (mono, 48 kHz).
3. Tighten only if it drags: a pause is audio under about -50 dB for 0.12 s or more; shorten each pause to 0.11 to
   0.20 s, never cut inside a word (find word tails at -60 dB, not at the speech threshold), 20 ms crossfade at every
   join. Skip this when the pacing is deliberate.
4. Word timing: `node TOOLS/captions.mjs my-video --audio audio/voice.wav --script script.txt`. It runs a local
   Whisper-style transcriber (whisper.cpp, whisper-ctranslate2, mlx_whisper or openai-whisper, whichever is
   installed), then lays the script's own spelling over the recognised times, so captions never show a mis-heard
   word. It prints the share of script words it matched: under 80 % means the wrong script or the wrong audio.
   (Proven before release with whisper-ctranslate2; the other three are wired the same way but were not run. If one
   fails on your machine, `--engine <name>` picks another, and `--words file.json` accepts timings made any other way.)
5. No transcriber installed: add `--estimate`. Timing is then spread over the spoken stretches of the audio by word
   length. Fine for a draft; say in the report that timing is estimated and re-time before publishing.
6. Open `words.json` and sanity check three places (start, middle, end) against the audio length. A word needs about
   0.12 s per syllable; a word of 0.02 s is a timing error.

Timing rules for the picture:

- A picture change lands on the stressed word it illustrates, entering 0.08 s (2 to 3 frames) before the word starts.
- One clause, one picture. Cut on the last word of the clause.
- Lists reveal item by item on their own words. Counters run for the length of their phrase.
- Never time from sentence blocks alone: always from word starts.

## K4. Captions

`captions.json` holds groups of words with times. Drawing them is the style's job (font, colour, position are in the
style file); the rules below are shared.

- Shorts (9:16) burn captions in. Long 16:9 explainers usually ship without burned captions plus the `captions.srt`
  file; burn only when asked.
- 1 to 3 words per caption for fast shorts, 2 to 5 for calmer ones (`--max-words`, `--max-chars`). One line. Shrink to
  fit 90 % of the width instead of wrapping.
- A caption appears with (or 2 to 3 frames before) its first word and holds until the next caption; it clears after a
  pause longer than about 0.7 s. No fades between captions; hard swaps read best.
- Highlight the word being spoken (colour or scale) only if the style does it; never animate every word differently.
- Safe band: captions sit between 62 % and 78 % of the height in 9:16 (platform buttons cover the bottom 18 %), and
  around 82 % to 88 % in 16:9. Nothing important is drawn under the caption band; reframe the shot, never move the
  captions.
- Minimum text height 26 px on a 1080-wide frame. Outline or plate behind the text on busy pictures.
- Punctuation alone is never a caption. Numbers are shown as digits ("11:58 PM") even though the voice file spells
  them out.
- Captions for a Blender render: either text objects keyed per caption, or simpler: render the film without captions,
  then make a caption-only page with the K1 harness on a pure green background and key it over the video with ffmpeg
  (`colorkey=0x00FF00:0.3:0.1` then `overlay`). Use solid shapes only on a keyed overlay.

## K5. Sound design

Sound is planned from the shot list, not sprinkled afterwards. Write `cues.json`:

```json
[ { "t": 1.20, "sfx": "whoosh", "gain": -12 },
  { "t": 1.20, "sfx": "pop",    "gain": -9 },
  { "t": 4.85, "sfx": "assets/sfx/door.wav", "gain": -8 } ]
```

Built-in sounds (synthesized by the mix tool, nothing to download): `pop`, `click`, `tick`, `blip`, `ding`, `thud`,
`whoosh`, `riser`. `t` is the moment of the picture event: a whoosh peaks at `t`, a riser ends at `t`, every other
sound starts at `t`. Any other name is a path to an audio file inside the project (CC0 packs are the best source;
record author, licence and source of every file in `assets/credits.csv`).

Rules:

- Every effect belongs to something visible on that frame: an object lands (thud, click), text pops (pop), a wipe or
  whip pan (whoosh), a number counts (ticks), a reveal (riser into ding). Never an effect on a plain cut or on a caption.
- Density: 3 to 5 effects in the first 5 to 8 seconds, then about one every 3 to 5 seconds (12 to 20 a minute). Busy is
  more than 8 in 5 seconds. Never the same sound twice within 1.5 s (tick series excepted).
- Levels relative to the voice: impacts about 10 dB under, pops and whooshes about 15 under, soft ticks about 20
  under. If an effect is noticed more than the picture event, it is too loud.
- Music: none unless the user asks or the style file says so. One bed per video or per act, no vocals, low and
  steady; it must never fight the voice. Silence at the darkest or most important moment is a tool.
- You cannot hear the mix. Check it by numbers (K6) and by a spectrum picture when in doubt:
  `ffmpeg -i out/mix.m4a -lavfi showspectrumpic=s=1600x600 out/spectrum.png` (thin horizontal lines above 1 kHz are a
  whine; repeating bright columns that are not on cuts are hissy swells).

## K6. Mix

```
node TOOLS/mix.mjs my-video --voice audio/voice.wav --music audio/music.mp3 --cues cues.json --dur 40
node TOOLS/mix.mjs my-video --voice audio/voice.wav --cues cues.json --mux out/video.mp4     # also writes out/final.mp4
```

What it does: the voice is left untouched; the music is levelled, lowered (`--music-gain`, default -14 dB), ducked
under the voice (`--duck`, default ratio 4, 80 ms attack, 900 ms release) and faded in and out; effects are placed on
their cues; the sum is measured and brought to the target loudness in two passes with a true-peak limit.

| Target | `--lufs` | `--tp` | Use for |
|---|---|---|---|
| Shorts | -14 (default) | -1.5 | 9:16 shorts and anything for phones |
| Long-form | -16 | -1.5 | 16:9 explainers and films |

Checks: the tool prints integrated loudness and true peak; both must be within 0.5 of the target. Voice over bed by
at least 12 dB while speaking (16 dB for calm explainers): if the bed is too present lower `--music-gain` by 2 to
4 dB, never touch the voice. `--dur` should equal the film length so sound and picture end together.

## K7. Encode and deliver

- Page route: `node TOOLS/render.mjs my-video --audio out/mix.m4a` writes `out/final.mp4` (H.264 High, yuv420p,
  CRF 16, AAC 192 kb/s 48 kHz, fast start). That file plays everywhere and uploads to every platform.
- Blender route: render PNG frames, then

```
ffmpeg -framerate 30 -i out/frames/f_%04d.png -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -movflags +faststart out/video.mp4
node TOOLS/mix.mjs my-video --voice audio/voice.wav --cues cues.json --dur 40 --mux out/video.mp4
```

- Background Blender render that survives a closed session (macOS and Linux; on Windows use `start /b`):
  `nohup blender -b scene.blend -a > out/render.log 2>&1 &` . On macOS prefix with `caffeinate -i` so the computer
  stays awake. Check the first three frames before leaving it alone.
- Odd sizes break H.264: keep width and height even. 60 fps doubles render time and file size; use it only for fast
  camera moves or when asked.
- Verify the file, do not assume: `ffmpeg -i out/final.mp4` must show the expected duration, resolution, frame rate,
  one video and one audio stream.
- Deliver: `out/final.mp4`, `captions.srt`, `assets/credits.csv` if anything third-party was used, and the project
  folder path so the user can re-render.

## K8. Self-review

Claude checks its own pictures before the user sees anything.

1. One frame first (`preview.mjs --t`, or one Blender still) at the hero moment. Open the PNG and compare it against
   the style file's Fingerprint table, point by point: palette, line weight, framing, text size, caption band.
2. A sheet (`preview.mjs --sheet 12` or 24) for the whole film: every shot visible, nothing repeated by accident, no
   blank or half-built frame, captions inside the band on every tile.
3. The first frame and the last frame on their own: frame 0 must already be a finished picture (it is the thumbnail
   and the hook), and the last frame must not be a black or empty tail.
4. Motion: three consecutive frames around each fast move (`--times 2.00,2.03,2.07`). Look for popping, sliding feet,
   objects passing through each other.
5. Read every word on screen in the frames. Spelling mistakes hide in pictures.
6. Fix in this order: wrong content, layout and framing, timing to the words, look, polish. Two rounds of fixes that
   do not converge mean the shot is too complex: simplify it.
7. After the render, run the style's Ship check on the real file, not on previews.
