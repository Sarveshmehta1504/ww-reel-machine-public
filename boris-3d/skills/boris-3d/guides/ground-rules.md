# Ground rules and lessons paid for

These hold for every style and every route. Each rule is here because the opposite was tried and looked wrong. The
per-style lists ("Known traps" in each style file) go deeper; this file is what repeats across all of them.

## Ground rules

**Words first**

- The voice is locked before any picture is built. Every cut, caption and landing is timed from word starts.
- A picture change arrives 2 to 3 frames before the word it illustrates, never after it.
- One clause, one picture. If a sentence has no picture, cut the sentence.
- The first frame is a finished, lit, moving picture of the strongest moment. Nothing happens after the last word.

**Picture**

- One idea per shot. Reveal elements one after another, never all at once.
- Three depths in every 3D frame: something near, the subject, something behind. No empty floor, sky or ceiling
  filling a third of the frame.
- The subject is never hidden: not behind a prop, not under a hat brim, not behind another character, not inside the
  caption band, not cut by the frame edge.
- A vertical frame is narrow. Two people side by side barely fit; three do not. Stack things in depth or height.
- Real scale for people, seats and tables (person 1.6 to 1.9 m, seat 0.45 m, table 0.75 m) unless the style says
  otherwise. Wrong scale is the fastest way to look amateur.
- Dark styles stay readable: a subject lost in black is not moody, it is missing. Relight, never brighten in post.
- Colours come from the style's palette. Never invent an extra accent colour halfway through a film.

**Motion**

- Something moves in every frame: the camera, a character, an element. A frozen frame reads as a glitch.
- The camera always moves, slowly: a push, a drift or a small orbit. A push needs about 2.5 s to read.
- People act on the words: a gesture or a face change roughly every 1.2 s, landed just before the stressed word.
  An idle bob added "for life" is worse than a held pose.
- Ease everything. Linear moves look like a robot; overshoot (back ease) is for pops only.
- Loops close with sine and cosine, never with a modulo on a position.
- Feet do not slide, hands hold the thing they carry, bodies do not pass through chairs, tables or each other.

**Text on screen**

- One text animation at a time. The next starts after the last has settled.
- Text stays inside the frame for the whole camera move: check its first, middle and last frame.
- Every word on screen is spelled right, readable on a phone (26 px minimum on a 1080 frame) and held at least
  1.5 s after it settles.
- Numbers on screen equal the number being spoken, on the word it is spoken.
- Handwriting looks handwritten, pixel text uses a pixel font, counters use a monospace font so digits do not jitter.

**Sound**

- Every effect belongs to a visible event on that frame. No effect on a plain cut.
- The voice is never processed beyond level. Music and effects make room for it, not the other way round.
- No music unless asked or the style file says so.

**Originality and sources**

- Every logo, masthead, sign, product, name and character is an original invention. From a reference, take the
  style and leave the specifics. No real brands, no real private people, no likeness of a real person.
- Real public events, places and public figures may be shown when the film is about them; use public-domain or
  openly licensed pictures and record author, licence and source in `assets/credits.csv`.
- "PS1-style" and "Roblox-style" are descriptions of a look. Every character, face and asset is original geometry
  and original drawings; no platform logos, no catalogue items. This skill is not affiliated with any platform.
- Third-party models, sounds and fonts: CC0, public domain or permissive licences only, credited in the report.

**Working method**

- One test frame before any full render, on every route. Look at the picture yourself before the user sees it.
- Everything is deterministic: seeded random numbers, no clocks. The same time gives the same frame.
- Re-render only what changed. Draft at half size, final once.
- Time one frame before a long render and say how long the whole thing will take.
- Keep the machine usable: one render at a time, never a visible browser window, sound muted.
- Files go in the project folder; the report says exactly where the result is.
- Say what is true: what was checked, what fell short, what was estimated.

## Lessons paid for

Mistakes that were really made while building these styles, with the cure. Read this list before the first build
and again when a frame looks wrong.

| What went wrong | Do this instead |
|---|---|
| The scene looked like a 3D demo: abstract cubes on a grid standing in for an idea | Build a concrete little scene (a room, a machine, a person doing the thing) |
| The camera sat inside or just behind a prop and a flat block filled the frame | Test the camera position against the props on the first and last frame of each shot |
| The thing being talked about was hidden by a building, a chair back or another character | Raise or offset the camera; check a frame for every shot, not only the hero |
| A face slid into the caption band as the push-in moved the head down | Check each shot's LAST frame; reframe the shot, never move the captions |
| A close-up showed the back of the head | Put the camera on the side the character faces |
| Two people in a 9:16 frame were cut at both edges | Stand them within 1.2 m, staggered in depth, three-quarters to the lens |
| Legs went through chair seats, sitters sank into cushions or floated | Find the seat top, put the hips on it, check one still before copying the seating code |
| Chairs faced away from their table | A chair has the same yaw as its sitter and faces the table |
| A carried object floated beside the hand when the pose changed | Parent the prop to the hand or forearm end, not to a world position |
| Feet slid during walks | Move the body at the walk clip's own ground speed; planted foot slide under 3.5 cm |
| A dark look came out as plain underexposure | A key light that follows the subject, a rim, one practical; never fix it with brightness in post |
| White table tops, paper and walls blew out under bloom | Keep non-light surfaces under 0.8 brightness; tint paper cream; glow only on lamps and screens |
| Heavy grain, vignette, bloom and colour fringe made a clean look hazy | Finishing passes at the style's small numbers; if in doubt, less |
| Flat colours came out shifted (yellow turned orange) | Colour management mismatch: keep one colour space and exact hex colours for flat looks |
| A low-resolution render target without a depth buffer drew far walls over people | Always give the small target a depth buffer |
| Floors flickered where planes lay 1 to 3 mm apart | One floor per space; lift decals at least 1 cm; sensible near and far planes |
| Text and flash layers showed at t = 0 because their start values applied early | Every property is computed from t; look at frame 0 on the sheet |
| Random layouts changed between two renders of the same project | Seeded PRNG for everything random, built once at load time |
| A simulation broke when frames were rendered out of order | Make it a pure function of t: re-run from the start with a fixed step when t goes back |
| Fonts differed or failed on another machine | Bundle open-licence fonts in the project and await them before the first frame |
| A cue landed on the wrong occurrence of a repeated word | Search for a shot's words only after the previous shot's words |
| A count-up finished 0.6 s after the spoken number | Start counters their own length early so they land on the word |
| A counter showed 29,584 while the voice said "thirty thousand" | The number on screen is the number spoken |
| Captions collided with content in most scenes | Reserve the caption band from the first layout; nothing important under it |
| Two text animations ran at once and nobody knew where to look | One at a time |
| The previous picture stayed on screen through a skipped clause | Every clause gets a picture; no picture longer than the style's maximum |
| Everyone in a group shot moved at once | One person acts at a time; listeners hold still and blink |
| A new expression jumped on in one frame and read as a glitch | Change faces through a 2 to 3 frame in-between, on the word |
| A white flash on every lightning bolt strobed for two seconds | One flash, about 0.1 s, peaking at 70 % white |
| A script voiced much shorter than planned | Count words against the pace, and write the silent beats into the script |
| Shots ran 4 to 7 s with fades in a style that lives on hard cuts | Obey the style's shot length and transition table |
| The same transition three times in a row felt mechanical | Rotate through the style's transition set |
| A sound effect on every cut tired the ear in ten seconds | Effects on visible events only |
| Stand-in shapes and big words replaced pictures that could not be made | Never fake a picture with a box. Use a public-domain picture, draw it in code, or tell the user |
| Text inside downloaded or generated pictures was wrong and could not be fixed | Pictures carry no text; all type is drawn by the page |
| An encoded file dropped its audio track silently | Give ffmpeg an explicit duration (`-t`), not `-shortest`; verify the streams of the final file |
| A render ran for hours unannounced | Time one frame first, multiply, say it, then start |
| A fix was reported without looking at a new frame | Every fix is checked with a fresh frame before it is called fixed |
