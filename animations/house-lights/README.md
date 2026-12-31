# House Lights

A three-part Web Wizard campaign about software built for the way an equipment rental company actually runs. Tara, the concert, and the software screens are fictional. The scenes show a proposed workflow, with no link to a real inventory database. The stylized 3D characters use procedural gestures and mouth movement alongside a first-person voiceover.

## Watch

Open Watch.html in the workspace to play the entire 109.6-second film or choose a standalone episode. The screening room uses local files. The continuous edition skips the first two calls to action, ending with one invitation to DM “BUILD”.

| Instagram upload | Length | The software decision |
|---|---:|---|
| Part-1.mp4 • Double Booked | 38 s | Check two bookings against a single pool of twelve lights. Hold a request that exceeds availability. |
| Part-2.mp4 • The Missing Light | 39 s | Require an individual return scan. Look up the last scan to narrow a backstage search. |
| Part-3.mp4 • Gate Three | 40 s | Release fixtures after one show and assign them to another location on the same site. |

Match each movie with the numbered Cover, Part subtitle file and caption in Posts.txt. The videos have burned-in Roman Hinglish captions. The SRTs are optional editing assets. The posting keyword BUILD is a creative choice. The campaign has no automatic DM reply and has not been posted.

## Production

The set, cameras, art direction, 3D props, characters, timing, UI inserts and screenplay are original. The production uses the R12 Window Seat toolchain with Three.js and Chrome on Metal. Distant concert movement, lighting, volumetric-looking beams, barcode marks and map distances are illustrative. The owner’s full white logo appears in the episode header, product introductions, closing cards, viewer and covers. logo.png is an exact local copy of clients/web-wizard/brand/tm_logo.png. The script is performed in Hindi by the ElevenLabs Sarah preset using Eleven v3. Three original Sound scores were mixed with local foley. The finale uses a retimed music accent to land the Gate 3 reveal. No earlier ad picture or narration is used.

## Edit and rebuild

Use macOS with Node and npm, Chrome with WebGL 2, Python 3 with NumPy, SciPy and Pillow, plus FFmpeg and FFprobe. The continuous export uses macOS VideoToolbox. On other platforms change that encoder to libx264. The source archive includes all three recorded scripts, two ending lines, timing metadata, original instrumental WAVs, fonts and licenses. It excludes the completed movies. Extract it in animations/house-lights inside Reel Machine to use the project checks. The picture and sound build also runs in its own directory.

Run commands from this folder. The cached recordings need no key.

```sh
npm ci --no-audit --no-fund
python3 sound.py
node render.mjs 1
node render.mjs 2
node render.mjs 3
node cover.mjs
python3 master.py
node test-viewer.mjs
python3 verify.py
```

Use `node render.mjs 2 3.7 19 28.4` to check selected frames under proof. For a new edit, adjust the Hindi script and Roman Hinglish lines in story.py, voice and caption offsets in sound.py, camera cuts in film.js, locations and character animation in locations.js, equipment in world.js and overlays in screen.js. The optional record.py and tags.py use the parent Reel Machine configuration and requests. They only generate missing takes. Back up and move the matching audio/voiceN files before replacing a performance. Retiming a line can require new shot and chapter boundaries. Update master.py and test-viewer.mjs if durations change.

The Reel Machine quality reports are Checks-1.json through Checks-3.json. Frame sampling uses a grayscale cache created by a full 30 fps decode. Checks-Film.json records the chapter lengths and continuous film decode. Automated safe-area scoring is unavailable, so the numbered shot sheets were reviewed visually. Opening the player on a phone may depend on local file access. The MP4s play independently.
