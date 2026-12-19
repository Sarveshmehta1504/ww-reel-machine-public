# S09. Stick stories ("What if you..." silhouette stories)

Second-person "What if you..." stories: one extreme, numbered condition (a memory of every face, ninety extra minutes a day, nine lives) dropped into an ordinary life and told to "you" by a calm narrator, with side characters speaking their own lines. Every clause gets its own literal picture: black silhouette stick people with cream face shapes, coloured clothes and a crisp rim light, acting in flat-vector sets layered at real depths, plus hand close-ups, phone screens, maps, counters and statement pills, all inside a 2.0:1 letterbox with film grain. Good for explainers that need a story spine and for long-form (8 to 12 min) or shorts (45 to 90 s). Main aspect 16:9 letterboxed; 9:16 works with no bars. Two looks: **Story** (depth of field, grain, warm glows) and **Clean** (half the blur, no grain).

**Best route:** three.js (the style is a 2.5D cut-out theatre of flat cards under a long lens; three.js gives exact flat colours, real parallax and per-frame control of every face swap for free).

### Fingerprint

| Property | Value |
|---|---|
| Aspect | 16:9 frame with a 2.0:1 picture (black bars 60 px top and bottom at 1080); "scope" stretches 2.33:1 (bars 128 px, eased in over 4 frames, out over 5); 9:16 = no bars, faces and text kept in the centre 60 % column |
| Master resolution | 1920x1080 (picture 1920x960) or 1080x1920 |
| Frame rate | Animated on 1s at a 24 fps clock (all frame counts in this chapter are 24 fps frames, F = 1/24 s); delivered at 30 fps by sampling the 24 fps pose clock |
| Body | Flat black #0b080e, no outline; far-side limbs #2f2333 |
| Face features | Cream #fdefdb, no outline; tears #add9fb; tired under-eye arcs #68657f |
| Signature tops | Hero hoodie #2c64c9 (never changes); second hero #dd4336; teal accent #26c8be; scrubs #4fa6a0; shirt #e6e5ee; uniform #2f4f86 |
| Extras | Faceless silhouettes: day #2a263c, warm #332430, grey memory #6d6a74, night #1d1a2a |
| Rim light colours (one per place + mood) | warm #f8ba74, sunset #f5a85f, amber #e1995b, peach #e09a85, evening #de977c, salmon #dfa093, night #8dc6f2, cool #97cbf8, white #dfe6f5, grey #c9c6cf, pink #f0a0b8, green #9fe0b0 |
| UI palette | cream #fbefdd, cream2 #f4e2c3, amber #fad586, gold #d7a14d, gold line #d2a052, red #d83c34, mint #b4e3c4, steel #bfc7e1, ink #2f366b, paper #f7f2e7, label outline #4a2f2f, chosen fill #f7ac4f with text #391707 |
| Pill themes (border / text / fill) | fact #d2a052 / #f4e2c3 / rgba(28,21,21,.9); danger #c64746 / #f0ceca; success #66d48c / #d0f0dc; gadget #798ed5 / #d8dae9; predict #915877 / #dfd5df; neutral #eadfcd; navy fill rgba(51,57,81,.94) |
| Line weights | Bodies and props: no black outlines; clothes get a darker outline 0.022 head diameters (about 2 px in a medium shot); edges of props are darker tints of their own colour |
| Fonts | Open Sans ExtraBold (800) caps for every label, pill, counter and title; JetBrains Mono for terminals and CCTV; Kalam for handwriting (all open licence; any similar open-licence font) |
| Camera | Perspective "long lens" looking down -z at layered cards; vertical FOV over the picture by framing: ecu 52 deg, cu 46, mcu 38, ms 31, mls 26, ls 24, ws 22 (full-frame equivalents 25, 28, 35, 43, 52, 56, 62 mm); camera at the subject's head height, distance = picture height / 2 / tan(FOV/2); roll always 0 |
| Light | No 3D lighting: colour is painted. Each place has one key direction (default up-right, vector [0.35, 0.94]) that sets the rim offset and the clothes shade side; practicals (lamps, monitors, windows) are additive radial glows |
| Shadows | None indoors; soft dark ellipses under feet outdoors |
| Fog / depth | Depth of field instead of fog: background blur sigma at 1080 about 1 px in wides, 3 to 5 px in mediums, about 11 px behind close-ups; foreground cards 7 to 10 px |
| Post (Story / Clean) | bloom 0.18 at threshold 0.90 / 0.10 at 0.92; DOF amount 1.0 / 0.5; vignette 0.36 / 0.18 (multiply by 1 - v * (d/960)^1.6, d = px from centre at 1920 wide: 0.64 at the side edges, about 0.55 in the corners); grain 0.035 / 0 (mono, per pixel, new every frame, sd about 2.5/255); sharpen 0.05; chroma fringe 0 |
| Banned post | Lens flares, chromatic aberration, RGB glitch, VHS lines, motion blur, camera shake, Dutch angles |
| Shot length | About 25 pictures a minute (23 to 28); median 1.7 to 2.1 s, mean 2.2 to 2.6 s; 10 % under 1 s; nothing over about 5 s unless the camera travels or a graphic keeps building |
| Cuts | 93 % hard cuts; dissolve 12 frames for time or place jumps (3 to 6 a video); quick 4 frames for rapid inserts; flash for an impact or realisation; whiteout for a reset; black 16 frames for an act break and into the end card. No whips, no zoom transitions |

### Cast

**Figure build (unit D = head diameter; adult D = 0.318 m, adult height 5.35 D = 1.70 m).**

| Part | Adult (D) | Kid (D x 0.96) | Small, about 5 yrs (D x 0.94) |
|---|---|---|---|
| Head | perfect circle, 1.0 | 1.0 | 1.0 |
| Neck | 0.22 | 0.18 | 0.14 |
| Torso length | 1.72 | 1.23 | 1.12 |
| Torso width front / side | 0.52 / 0.30 | 0.44 / 0.27 | 0.40 / 0.26 |
| Thigh / shin / ankle | 0.85 / 1.46 / 0.10 | 0.67 / 1.00 / 0.08 | 0.50 / 0.72 / 0.06 |
| Upper arm / forearm | 0.92 / 0.87 | 0.70 / 0.66 | 0.56 / 0.52 |
| Limb thickness | 0.25 | 0.16 | 0.13 |
| Foot length / height | 0.58 / 0.20 | 0.42 / 0.16 | 0.36 / 0.14 |
| Sleeve width | 0.29 | 0.21 | 0.18 |

- Teen: the adult build at D x 0.9 (torso 1.67, neck 0.26). Elder: the adult body plus props (hat, glasses, moustache, coat).
- Derived heights (adult): hip pivot at 2.41 D (0.45 of the height), neck base 4.13 D, head centre 4.85 D. Seated: thighs level, shins vertical, feet flat; the seat height for that is about 0.456 m.
- Limbs are straight two-segment capsules hinged at elbow and knee; arms and forearms always at one clean angle; hands in wides and mediums are a black nub 1.08 x limb thickness, drawn over what they grip. Hand inserts (close-ups of hands) use a separate five-finger glove shape (#120d12 fill, #2e2432 inner lines, rim #e1b78d) framed so the hand fills 55 to 60 % of the picture.
- **Close-ups draw the head 1.3x** and sink it into the collar. Framings are measured on the drawn head (see Motion law).
- **Rim light**: a one-colour copy of the whole silhouette (body, clothes, hair, held prop) drawn directly behind the figure, shifted 0.06 D toward the key light, crisp, no blur. The place sets the colour; never change it without a visible light that motivates it.
- **Clothes**: flat fill + a shade tone (fill darkened about 25 %) on the side away from the light + the 0.022 D darker outline; long garments get 2 to 3 fold stripes. Identity rule: one saturated signature colour on the top plus at most 1 to 2 accessories (round glasses, a hair clip, a scarf, a cap). Same look in every shot.
- **Face** (front view, D units from head centre, +y up): eyes at x +-0.16, y -0.05; brows 0.18 above the eyes; mouth at y -0.30. In 3/4 view the features slide across the disc as decals on a sphere (x = 0.5 sin(yaw + phi)), the far eye narrows. Parts swap independently:
  - eyes: half-lid (the default, a cream half-disc 0.10 wide), dot (0.07 disc), big, ring (cream ring 0.12 outer), happy arcs (^ ^), closed, squeeze (> <), bars (| |)
  - brows: flat, raised, sad (inner ends up 15 deg), angry (inner ends down 20 deg), worried
  - mouths: line (0.14 wide, 0.025 thick), short, smile, big smile, smirk, grin, o (0.06), O (0.10 x 0.16 tall), frown, wavy, grimace
  - extras: tear drops and streams, two under-eye arcs (tired), sweat drop, glint, hearts
- Core expressions: neutral (half-lid + flat line, the default), bored, smile, happy (^ ^ + smile), laugh (^ ^ + O), smug, surprised (dot + small o), shock (ring eyes + tall O), scared (ring + worried brows + wavy), worried, nervous (+ sweat), sad (sad brows + frown), cry (grimace + tear stream), angry, determined, thinking (eyes up-side, one brow raised), tired (raised brows + under-eye arcs: only for real exhaustion, about 5 times in 30 minutes).
- Mouths move only on in-story dialogue lines; the narrated "you" keeps a closed mouth and acts with the face.
- How many: 4 to 7 named characters for an 8-minute story (each with one trait and one prop), 2 to 4 for a short; background people are faceless silhouettes, up to about 20 animated, dense frozen rows behind.
- Never: photos of real people, real faces, outlines on the black body, a second signature colour, a tired face as anyone's default, a lip-synced narrator.

### Stages

Every set is a stack of flat cards standing at depths (metres, +z toward camera, people at z = 0):

| Layer | z (m) | What |
|---|---|---|
| Sky card (exteriors) | -30 to -40 | gradient sky, moon, stars |
| Far layer | -12 to -25 | hills, tree line, skyline dots, tower with a lit window grid |
| View through windows | -5 to -8 | street, skyline, garden, painted and dimmer |
| Back wall | -3.5 | wall colour, wainscot band, ceiling band (14 to 25 % of the picture) |
| Wall-hung items | -3.45 | frames, clock, shelves, calendar |
| Furniture against the wall | -3.0 to -2.5 | counter, wardrobe, bed head, fridge |
| Mid floor | -1.5 to -0.5 | table, sofa, desk |
| People | 0 | the cast (feet on y = 0) |
| Foreground occluder (optional) | +1 to +3 | table edge, chair back, blurred shoulder of another person (over-the-shoulder head 0.4 to 0.6 of the picture height) |

- Parallax in a truck: the back wall moves 1.0x, mid props 1.2x, front props 1.35 to 1.4x the camera move. With a perspective camera at the framing distances above this happens by itself; do not fake it with per-layer offsets.
- **Two set families.** Room (about 70 % of story shots): a frontal box room seen from neck height, back wall filling the frame, floor line at about 70 % of the picture, a plank floor fanning to a vanishing point above the frame, thin side walls, 10 to 25 small props, muted palette (mean saturation 24 to 29 %), strong vignette, motivated light. Stage (the storybook variant): flat side-on rooms, no ceiling or side walls, one dominant hue per set (orange nap room, blue study), a wainscot band, a flat floor band with an elliptical sheen under the action, near-black silhouette furniture, spotlight cones, floating dust motes, saturation about 44 %.
- Moods of the same set (multiply wall and prop colours): day 1.0 (warm walls, cool sky in the window); dusk 0.7 (practicals on, violet to peach window); night 0.35 (grey-violet blue, all colour from practicals: lit doorway, monitor, lamp, moon); candle 0.2 (one warm pool); memory = grey-blue flashback; alarm = red wash. Every custom card takes the mood multiplier too, except lit things (signs, lit windows, screens) which stay full bright.
- Every outdoor place needs a horizon at the framing you use: a sky card plus a far layer. A medium in front of a wall with no sky reads as a flat green or grey slab.
- A story uses 3 to 4 recurring "home" places for about half its time, plus 20 to 35 one-shot places for 1 to 3 s montage beats. The same place looks identical in every shot (build it once as a function).
- Scale: a door opening 1.85 m, a dining chair seat 0.45 m, a desk top 0.75 m, a mug 0.10 m tall, a room back wall 7 to 9 m wide in a full wide.
- Close-ups show the same room behind, blurred, often with a sharp foreground strip at the bottom. A plain soft-gradient backdrop is allowed only for deliberate close-ups.

**HUD, maps and graphics rules**

- Corner HUD, one element per corner: top-left = chapter or time label OR the "+" icon; top-right = checklist OR countdown (timer or ring) OR the "-" icon; bottom-right = the running counter OR a clock; bottom-left = the "later" caption OR a stat box. Pills go top-centre or bottom-centre, never over a face; everything stays inside the picture (never on the bars).
- One look per running device: the counter that runs the whole video (lives, seconds left, money) is ONE kind with one position, decided before any shot is built. Full-frame graphics hide it.
- Sizes (design px of 1920x1080): pill height 100 with cap height 47 (small pill 60 / 28); rows stack at 1.35 x pill height; corner label caps 43 px; "later" caption 28 px, tracking 0.25, colour #d2c7bc, 110 px from the side edge; stat box value 53 px; running counter 26 px caps, 89 px in from the side and 57 px in from the bar, cream #f9eadd with a soft dark halo; big centred count 109 px; countdown ring stroke 0.13 x radius, arc #5aa9ff, red #ff5a4e from 5 down, number 0.5 x radius; typed text 40 px at 24 characters a second.
- Entrances: pop (opacity 0.35 to 1, scale 1.08 to 1 over 3 frames); labels and titles fade in 4 frames; list items 5 frames; lines and routes draw on in 8 to 12 frames; counts ease to their value (money 20 frames ease-out, counters 37 frames). An element tied to a word starts 0 to 3 frames before it; exits are hard cuts; text holds at least 1.5 s after it settles.
- Counts start on their trigger, so start them their length BEFORE the spoken number ends if they must land on it.
- Maps (full-frame graphics, held 4 to 10 s across 1 to 3 sentences): world map from a public-domain Natural Earth outline, one-colour line art on a near-black navy (#0f1220 board, gold #d7a14d lines, or steel #bfc7e1, or a dot grid); pins pop on their words; leader lines draw to a place in 12 frames; routes draw in 9 frames with a slight bend; push into a region x2.6 in 8 frames. City grid: red lines on black, 72 px cells, dots at crossings, small square icons, a route drawn dashed. Floor plan: amber line art on black, exits marked with a red X, a path drawn on. Diagram: blueprint line drawings drawing on in about 13 frames on navy. Terminal: navy board, JetBrains Mono caps 88 px, one character a frame, block cursor blinking 9 frames off / 14 on. Over a long graphic the camera tours: 0.5 to 2.5 s pans or zooms with 0.5 to 1.5 s holds.
- Statement pills: dark capsule, thin coloured border, cream caps; gold = fact, red = danger, green = success, blue = gadget, violet = prediction, amber fill = the chosen option. Prediction tags pin to the thing ("UMBRELLA 97%").
- No rubber stamps, verdict plaques or boxed red words slammed onto the picture; show the fact as an object, a pill, a counter or a marker ring. Every name, brand, sign and logo is invented.

### Motion law

- Pose to pose on 1s: 75 to 87 % of frames are near-still. Moves are short (arm gestures 2 to 6 frames, a stand-up 11, a hug wrap 4 to 5, a body turn 1), quad or cubic in-out, no overshoot, no smears, almost no anticipation; only hair follows through.
- Gestures (in / hold / out, frames): point 5 / 28 / 5 (accelerating in, hard stop); cheer 6 / 28 / 5; hands on head 2 / 18 / 7 (a snap); arms crossed 8 in; wave 5 / 24 / 5 with the forearm swinging every 2 to 3 frames; clap one every 3 frames; laugh snaps 30 to 40 deg forward in 2 to 3 frames then a 6-frame bob; drink 13 up / 16 to 20 hold / 4 to 10 down with eyes closed; fist pump 3 down / 3 up.
- Land every gesture 2 to 5 frames BEFORE its stressed word; swap the face ON the word (or 1 to 2 frames before). Never start a release in the last 6 frames of a shot: end it 7+ frames before the cut or hold it through.
- Face swaps inside a shot crossfade only the changing parts over 3 frames (brows, arcs and tears never pop); at a cut they are instant; a slow mood shift blends over 3 to 8 frames. Blinks every 3.5 to 4 s (+-1 s), 3 frames closed, never on a stressed word. Reactions come 12 to 24 frames after the other person's line. Dialogue lip-sync: an O ring that peaks once per syllable (5 to 8 frames), opens 1 to 2 frames before the word.
- Body turns are one-frame swaps between front, 3/4, profile, 3/4 back, back. Never tween a turn. Surprise is a face swap, never a jolt.
- Idles, never in sync: still (frozen plus blinks, the most common and every listener), sway (60 to 80 frame period, 1 to 2 % of height), breathe (36 to 40 frames, about 10 % of a head, for emotional close-ups). While one person gestures, everyone else freezes.
- Walks (frames per step): brisk 5 (arms +35 / -23 deg), medium 7.5, normal 8.7 (stride 0.27 of the height, arms +-12 deg), slow and sad 10, kid 5.8, kid run 4.2, jog 4.5, run 3.5 (lean 15 to 20 deg, elbows 90 deg). Feet planted with 0 px slide; body lowest at contact; start eases in over 5 to 6 frames, stop over 4 to 7 with a small dip. Two walkers never share a step period (x0.92 / x1.08).
- People start seated or lying when the shot is about sitting or lying; only show the sit when the clause's action IS the sit (a 6-frame drop and bounce). Contact is exact (0 gap); a gesture toward a person stops 0.3 heads short; a hand-off jumps hands in 2 frames.
- Camera (24 fps frames): close-ups and inserts never move. Wides and mediums get the nudge: wait 4 frames after the cut, zoom 1.00 to 1.03 over 40 frames quad in-out, full stop at least 8 frames before the cut. Others: nudge-out 1.00 to 0.975 over 12 to 20 frames; big push +15 to 20 % over about 3 s sine (emotional holds); threat +35 to 50 % over 2 to 4 s; step push +4.5 % in 34 frames at each new dialogue line; truck or pan 26 to 46 frames quad in-out, locked on a walker; punch +32 % over 18 frames on a word (about 2 a video); crash x1.5 in 10 frames from the cut (1 to 2 a video); pull reveal x0.37 over 11 frames quad-out; push into a window or screen x4 over 85 frames then cut to inside.
- Framings by drawn head size: ecu head 0.80 to 0.85 of the picture height; cu head 0.37 (top of head at 26 %, centred at x 0.42 to 0.58, eyes just above the middle, chest cut by the bottom bar); ms head 0.21 (top at 31 %); ws head 0.10 (top at 43 %). Close-ups are centred, not on thirds. Two-shot: heads at x 0.41 and 0.60, same size, facing each other. Staggered two-shot: far head at x 0.28, near head at 0.79 and 1.3 to 1.5x bigger. In a room wide, standing feet sit at about 82 % of the frame height, the floor line at about 73 %.
- Banned: rack focus (rare at most), camera shake, roll, whips, zoom transitions, everyone moving at once, a camera creep on a close-up.

### Words on screen

- Burned captions are OFF by default in this style (the pictures carry the words: pills, labels, counters). If the user wants them: Open Sans 800, 46 px at 1920x1080 (64 px on 9:16, my own scaling), cream #fbefdd fill, outline #1a1210 at 0.16 x size, centred at 86 % of the frame height (inside the bottom bar edge it sits just above the picture's bottom), 4 words per caption, no highlight word. On 9:16 move them to 72 % so they clear the lower UI.
- Every spoken number appears on screen in its shot, in digits, landing on its word ("seventy" -> 70).
- Title: "WHAT IF YOU ..." in two lines of Open Sans 800 caps, cream with an amber second line or a soft glow, centred over a striking frozen wide, a boom under it; lands by 12 to 30 s.
- Time and place labels in a corner (never full screen): "TUESDAY - 8:14 A.M." (write a plain hyphen or a middle dot).
- End card (8 to 11 s): the cast in a ring of light on a night background, the question in cream + amber caps.
- Graphics text: caps, wide tracking on small labels, spelled right, invented names only.

### Sound

- Narrator: calm, low, close, deadpan on jokes, slower and quieter on emotional beats; fast inside a sentence (185 to 200 wpm) with about 0.75 s between sentences and real silences, so the whole video runs at about 100 wpm. Voice only 30 to 40 % of the runtime. Character voices are level-matched to the narrator.
- Effects on VISIBLE events only, 15 to 25 a minute (35+ in action runs), at least 0.4 s apart: a high tick (2.3 to 3.3 kHz, 30 to 60 ms) on every pill, tag, label, counter step and HUD pop (use the tools' `blip` or `tick`); `whoosh` on scene-changing cuts that fall in a pause; `click`, `pop`, `thud` on hand actions in inserts; footsteps on walks; a deep boom with a 1.2 to 1.8 s `riser` before it on reveals, the title and act changes (10 to 20 a video); `ding` for notifications. Other sounds (doors, rain, crowd, heart monitor) from CC0 files in the project's assets.
- Music: soft, melodic, mid-tempo, no strong beat, mellow (little above 6 kHz), near-mono; one cue per story section (playful, warm, tense, mystery); the bare music sits about 19 dB under the voice, music plus effects about 15 dB under it, never closer than 14 dB. Almost no ducking (under 1 dB). Drop to silence 1 to 3 times (5 to 20 s) at the darkest or most shocking moment; swell into montages, the reunion and the sequel hook. A room tone runs under everything about 30 dB below the voice; pauses are never dead silent.
- Loudness: the reference mixes measured -15 LUFS integrated, true peak -1.5 to -1.8 dBTP; the shared mix (K5) lands about -14 LUFS, which is fine.

**The script ("What if you..." structure).** Premise: "What if you..." + ONE extreme, quantified condition applied to an ordinary life. Spine: the power isolates you, a loved one is hurt by something the power could not foresee, you use the power for someone else, the missing spark returns; then a twist or sequel hook and one question to the viewer.

| # | Beat | 8:00 version | Words | 90 s version (my scaling) |
|---|---|---|---|---|
| 1 | Hook: 6 to 8 concrete fragments of the condition in daily life, deadpan punchline | 0:00-0:20 | 40 | 0:00-0:08 |
| 2 | Fact frame + premise: a real number, then the extreme number; title | 0:20-0:35 | 25 | 0:08-0:14 |
| 3 | Rules + world; 2 tiny dialogue exchanges; the HUD counter appears | 0:35-1:15 | 85 | 0:14-0:24 |
| 4 | "Plus," montage of fun consequences, + icon, prediction tags | 1:15-2:20 | 140 | 0:24-0:36 |
| 5 | "Minus," / "The catch?": one real science fact, an analogy, - icon | 2:20-3:20 | 120 | 0:36-0:46 |
| 6 | Heart: the loved one's small sacrifices | 3:20-3:55 | 60 | 0:46-0:52 |
| 7 | Inciting hit on the loved one, mostly dialogue; music drops | 3:55-4:35 | 80 | 0:52-1:00 |
| 8 | Low point + moral choice (two option pills) | 4:35-5:05 | 50 | 1:00-1:05 |
| 9 | Action: the power used outward; maps, timer, scope bars | 5:05-6:15 | 110 | 1:05-1:17 |
| 10 | Payoff + twist; news chyron, counter montage | 6:15-6:55 | 60 | 1:17-1:23 |
| 11 | Resolution: warm wide, a callback paid | 6:55-7:30 | 70 | 1:23-1:27 |
| 12 | Sequel hook + the question + comment ask over the end card | 7:30-8:00 | 40 | 1:27-1:30 |

- Words: 850 (+-50) for 8:00 (about 600 narrator + 250 dialogue) plus about 115 s of written silences; a 90 s short is about 150 to 170 words. Mean sentence 5.3 words, 30 % are 1 to 3 words, hard cap 17. 10 to 15 questions, most answered at once ("Your test scores? Always 100."). 2 to 4 concrete, oddly specific numbers a minute.
- Second person, present tense ("You close your fist. Everything stops."). The hero has a short name only other characters say. Side characters: 1 to 2 syllable invented names, each with one trait and one prop.
- File format: one sentence per line; `[Name] line` = a character speaks (tag never spoken); `(beat 2s)` = a real silence of that length (31 to 33 short beats of 2 to 4 s per 8 minutes, 2 to 3 long ones of 8 to 14 s at climaxes, a 3 s tail on the end card). Numbers are written as words for the voice and shown as digits on screen.
- Devices: one running counter; prediction tags with percentages; corner time and place labels; Plus / Minus / The catch? / The price? sections; plant and payoff callbacks (at least 3, the strongest in the last 20 %); one news chyron; phone UI for every message; one real fact per section; one side character with a catchphrase; the end question (12 to 21 words, starting 8 to 11 s before the end).
- Storyboard before code: one row per shot with the spoken words, type, literal picture, place + framing, who does what on which word, faces, graphic and its word, camera, transition, sound. Picture mix per 100 shots: 32 inserts (hands, props, screens), 23 face close-ups, 15 one-person acting, 8 two-person, 8 wides, 8 full-frame graphics, 3 title cards, 2 split screens. Word-free shots are 22 to 45 % of all shots. Hook: 7 to 11 shots in the first 15 s.
- Never: self-harm, real people, real brands or channels, any notice that the voice is synthetic.

### Route 0: the shipped engine

This style ships with its own engine: `stickstory` (runtime in `engines/stickstory/` of the engines folder, its own skill folder in `engine-skills/stickstory-videos/`). When `node TOOLS/engine.mjs where` finds the engines, use this route for whole videos: the cast, sets, faces, fonts and finishing passes described in this file are already built. Read `guides/engines.md` first, then the engine skill folder's SKILL.md.

```
node TOOLS/engine.mjs new stickstory my-video          # project from the engine's sample
node TOOLS/engine.mjs timeline my-video          # after captions.mjs: word cues for the engine
node TOOLS/engine.mjs frame my-video --t 1.5     # one still
node TOOLS/engine.mjs check my-video             # every frame drawn once, errors listed
node TOOLS/engine.mjs render my-video --audio out/mix.m4a
```

**Engine id:** `stickstory` (runs on the host page: `engine.mjs frame / sheet / check / render` all work). Sample:
`samples/stickstory` (a kitchen wide with a time label and a pill, a walk in, a close-up with a face change).

**project.json settings that matter**
- `format`: `landscape` (default, 1920 x 1080, letterboxed to 2.0:1) or `vertical` (1080 x 1920, no letterbox).
  Only the exact word `vertical` gives 9:16: `portrait` comes out landscape.
- `look`: `story` (default: soft depth of field, warm practical glows, film grain, vignette) or `clean` (flatter, no grain).
- Optional: `letterbox: false` (never, in this style), `captions` (off by default; on, size, y, words), `post` (bloom,
  threshold, dof, vignette, grain, sharpen), `camera.drift`, `transitions.duration`, `quality`, `brand.color`,
  `hud.items` (the persistent counter), `characters.main` / `characters.custom` (own looks).
- The engine animates on 1s at 24 fps (`const F = 1 / 24` in scenes) and exports at 30 fps.

**Read first (paths in the pack)**
1. `engine-skills/stickstory-videos/references/engine_api.md` (shot, S.place, S.char + the Actor timeline, camera framings,
   overlays: S.label, S.pill, S.counter, S.tag; S.info, S.fx, hand inserts; section 17 lists the examples that ran)
2. `engine-skills/stickstory-videos/references/catalog.md` (44 places with their spots and cams, cast, poses, faces, props)
3. `engine-skills/stickstory-videos/PITFALLS.md`, then `references/storyboard.md`, `references/motion.md`, `references/style.md`

**Scene shape:** `shot({ say: 'first words', build(S) {...; return st} })`; the cut lands 2 frames before the words.
Places hand out named spots (`'door'`, `'chair1'`) and cameras (`P.cam.wide`, `P.cam.full`).

**App-only steps in the skill docs, and what to use instead**
- `check_preview`, `render_frames`, motion frames: `engine.mjs frame <dir> --t <s> --scale 0.5` and `sheet`;
  frames 1/24 s apart for a strip. `list_shots`: `engine.mjs info <dir>`.
- The "narration tool" (every word with its time): read `audio/timeline.json` (from `captions.mjs` + `engine.mjs timeline`).
- `check_layout`: `node TOOLS/engine.mjs check <dir> --layout` runs the engine's own layout pass and prints its findings
  (cut-off text, overlaps, hidden faces and so on). Still look at a still of every shot.
- Sound events: `node TOOLS/engine.mjs events <dir>` writes what the scenes scheduled to `out/events.json` and a draft
  `cues.engine.json` already mapped to the built-in sounds of `mix.mjs`; review it, then use it as `cues.json`.
- Sound (`S.sfx`, `audio/beds.json`, `scripts/sound_design.py`): the app runs that pass. Use `window.suite.events()` for
  the scheduled sfx, write a `cues.json` for `mix.mjs` (built-in pop click tick blip ding thud whoosh riser; map door to
  thud, swish to whoosh) and add a quiet `--music` bed if wanted.
- Crew parts and Ultraedit: not needed for one person; one scene file per chapter.

**Limits hit**
- `a.walk('entry')` in the kitchen walked the hero out of the frame; walking to another person (`you.walk(pip, t)`)
  stops 2.4 heads short and stays in the wide.
- `S.stamp` and stamp options exist in the engine but are banned by the style.
- `--verbose` lists `fonts/orbitron.woff2` and `fonts/share-tech-mono.woff2` as missing: the host only probes them. Harmless.

### Route A: three.js

1. `node TOOLS/new.mjs what-if-faces --size 1920x1080 --fps 30 --dur 90` (9:16: `--size 1080x1920`). Write the script, record or generate the voice into `audio/voice.wav`, then `node TOOLS/captions.mjs what-if-faces --audio audio/voice.wav --script script.txt --max-words 4` to get `words.json` (word times drive every cut and gesture; you need it even with captions off).
2. Write the storyboard as a JS array in `shots.js`: `{ from: 'first words', t0, t1, place, framing, build }`. Resolve each `from` to a time with `words.json` (search after the previous shot's words so repeated phrases do not land early). Cut 2 to 6 frames (24 fps) before the first word.
3. Renderer: `WebGLRenderer({ canvas: film, antialias: true })`, `setPixelRatio(1)`, size = FILM size, `outputColorSpace = SRGBColorSpace`, `toneMapping = NoToneMapping` (flat hex colours must come out exact). Render the scene into a `WebGLRenderTarget` with `samples: 4`, then one full-screen post pass (bloom, vignette, grain), then a 2D overlay canvas on top for letterbox, HUD and text.
4. Materials: `MeshBasicMaterial` everywhere (no lights in the scene), `depthWrite: true` for opaque cards; each figure's parts get z steps of 0.0005 m inside the figure (back hair, far arm, legs, torso, garment, neck, head, face, front hair, hat, near arm) so they never z-fight. Practical glows: a `CanvasTexture` radial gradient on a plane with `AdditiveBlending`.
5. Time: `const tq = Math.floor(t * 24 + 1e-6) / 24;` drives every pose, face, gesture and count (on 1s at 24). Camera nudges may use continuous `t`. All randomness from a seeded PRNG keyed by shot and frame.
6. Camera: `PerspectiveCamera`, FOV from the framing table, but widen it to cover the full 1080 frame including bars: `fovFull = 2 * atan(tan(fov/2) * 1080/960)`. Place it at the subject's head height (y), at z = subject z + picture height / 2 / tan(fov/2); look straight down -z. Nudge = dolly toward the subject by 3 % of that distance.
7. Sets: build each place as a function returning a `Group` of cards at the z table depths. Paint wall, floor, window views and big props into `CanvasTexture`s at build time; the DOF is baked per shot: when a shot starts, repaint each layer texture with `ctx.filter = 'blur(Npx)'` where N comes from the framing and the layer's distance (snippet 3). Exteriors always include a sky card at z -35 and a far layer.
8. Cast: build the figure from the table (snippet 1): flattened `CapsuleGeometry` limbs, `CircleGeometry` head, rounded-rect torso, clothes as shapes with an outline copy 0.022 D larger behind. Build the rim twin from the same function in the rim colour, offset 0.06 D toward the light and 0.002 m behind; pose both with the same pose call every frame.
9. Faces: draw the face parts on a 256x256 `CanvasTexture` per character per frame where the face changes (cache by expression + blink + mouth-open); the face plane sits 0.001 m in front of the head disc; scale 1.3x in close-ups.
10. Post pass (snippet 2) order: bloom (threshold 0.90, add 0.18 of a 1/4-size blurred bright pass) -> vignette multiply -> grain -> composite overlay canvas. Clean look: bloom 0.10 at 0.92, DOF halved, vignette 0.18, grain 0.
11. Overlay canvas (2D, same size, absolutely positioned over `#film`): letterbox bars (60 px, or 128 px in scope stretches, eased 4 in / 5 out), pills, tags, labels, counters, ring, maps and the optional captions, all drawn from `t`. Load fonts with `FontFace` into `window.FILM.ready`.
12. Check: `node TOOLS/preview.mjs what-if-faces --t 2.0` on the first shot, then `--sheet 12`. Fix, then mix (`node TOOLS/mix.mjs what-if-faces --voice audio/voice.wav --music audio/music.mp3 --cues cues.json`, with `blip`, `whoosh`, `pop`, `click`, `thud`, `riser`, `ding` cues on visible events) and `node TOOLS/render.mjs what-if-faces --audio out/mix.m4a`. Draft first with `--scale 0.5`.

Snippet 1, a stick figure with its rim twin (my own code):

```js
import * as THREE from 'three';
const D = 1.70 / 5.35, u = k => k * D;                     // head diameter in metres
const flat = c => new THREE.MeshBasicMaterial({ color: c });
function limb(len, w, mat, z) {                           // capsule hanging down from its pivot
  const g = new THREE.CapsuleGeometry(w / 2, Math.max(0.001, len - w), 4, 12);
  g.translate(0, -len / 2 + w / 2, 0);
  const m = new THREE.Mesh(g, mat); m.scale.z = 0.01; m.position.z = z; return m;
}
export function stick(color) {                             // color: '#0b080e' or a rim colour
  const m = flat(color), far = color === '#0b080e' ? flat('#2f2333') : m;
  const root = new THREE.Group(), hip = new THREE.Group(); hip.position.y = u(2.41); root.add(hip);
  const J = { hip };
  for (const [s, mat, z] of [[1, far, 0.003], [-1, m, 0.007]]) {   // far leg, near leg
    const th = new THREE.Group(); th.position.x = s * u(0.13); hip.add(th); th.add(limb(u(0.85), u(0.25), mat, z));
    const sh = new THREE.Group(); sh.position.y = -u(0.85); th.add(sh); sh.add(limb(u(1.56), u(0.25), mat, z));
    J[s > 0 ? 'thighF' : 'thighN'] = th; J[s > 0 ? 'shinF' : 'shinN'] = sh;
  }
  const torso = new THREE.Mesh(new THREE.PlaneGeometry(u(0.52), u(1.80)), m);
  torso.position.set(0, u(0.86), 0.010); hip.add(torso);
  const head = new THREE.Mesh(new THREE.CircleGeometry(D / 2, 48), m);
  head.position.set(0, u(1.72 + 0.22 + 0.5), 0.016); hip.add(head); J.head = head;
  // arms: shoulder pivots at y = u(1.62), x = +-u(0.26); upper u(0.92), fore u(0.87), same limb() calls
  return { root, J };
}
// rim twin: const rim = stick('#f8ba74'); rim.root.position.set(dx * u(0.06), dy * u(0.06), -0.002)
// relative to the black figure, with [dx, dy] = the place's light direction; pose(fig.J, p) and pose(rim.J, p) every frame.
```

Snippet 2, the final pass (vignette formula and grain from the Fingerprint):

```js
const post = new THREE.ShaderMaterial({
  uniforms: { tScene: { value: null }, tBloom: { value: null }, bloom: { value: 0.18 },
              vig: { value: 0.36 }, grain: { value: 0.035 }, frame: { value: 0 }, aspect: { value: 16 / 9 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }',
  fragmentShader: `uniform sampler2D tScene, tBloom; uniform float bloom, vig, grain, frame, aspect; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + frame * 13.7) * 43758.5453); }
    void main(){
      vec3 c = texture2D(tScene, vUv).rgb + texture2D(tBloom, vUv).rgb * bloom;
      vec2 d = (vUv - .5) * vec2(1920., 1920. / aspect);
      c *= max(0., 1. - vig * pow(length(d) / 960., 1.6));
      float l = dot(c, vec3(.299, .587, .114));
      c += (h(gl_FragCoord.xy) - .5) * grain * (1. - l * .5);
      gl_FragColor = vec4(c, 1.); }` });
// frame = Math.floor(t * 30): new grain every delivered frame, same grain for the same t.
```

Snippet 3, per-shot depth blur baked into layer textures:

```js
// sigma at 1080 px: background 1 (ws), 3-5 (ms), 11 (cu); foreground cards 7-10. Clean look: half.
function sigmaFor(framing, layerZ, look) {
  const base = { ecu: 14, cu: 11, mcu: 7, ms: 4, mls: 2, ls: 1.5, ws: 1 }[framing] ?? 1;
  const k = layerZ > 0.5 ? Math.min(10, base * 0.9 + 3) : base * Math.min(1, Math.abs(layerZ) / 3.5);
  return k * (look === 'clean' ? 0.5 : 1) * (FILM.height / 1080);
}
function paintLayer(layer, sigma) {               // layer = { canvas, tex, draw(ctx) }
  const ctx = layer.canvas.getContext('2d');
  ctx.clearRect(0, 0, layer.canvas.width, layer.canvas.height);
  ctx.filter = sigma > 0.3 ? `blur(${sigma.toFixed(1)}px)` : 'none';
  layer.draw(ctx); ctx.filter = 'none'; layer.tex.needsUpdate = true;
}
// call paintLayer for each layer only when the shot index changes (cache the last index), never per frame.
```

### Route B: Blender MCP

Blender can do this look, but it fights it: every card, face swap and pill must be scripted, flat colours need the Standard transform, and the HUD layer is easier outside Blender. Shortest workable recipe:

1. Scene: `scene.render.engine = 'BLENDER_EEVEE_NEXT'` (named `BLENDER_EEVEE` in some versions: check the name in your version), resolution 1920x1080 (or 1080x1920), fps 24 for animation, `film_transparent = False`. Colour management: view transform **Standard**, look None, exposure 0, gamma 1 (AgX or Filmic would shift the exact hex colours). World colour #000000, strength 0.
2. Units: 1 Blender unit = 1 m; people at y = 0 plane in Blender's terms means: put every card on the XZ plane facing -Y, depth along Y (Blender's camera looks down its -Z; rotate it 90 deg on X so it looks along +Y). Back wall at Y = +3.5, foreground at Y = -1 to -3.
3. Materials: one Emission shader per colour (strength 1.0) through a Mix with Transparent BSDF for alpha images, or simply Emission into the output; no lamps needed. Image layers (set paintings) as planes: `Import Images as Planes` add-on or a plane with an Image Texture node, Interpolation Closest for small art, Linear otherwise.
4. Figures: build from bevelled boxes scaled flat (Y thickness 0.003) or 2D curves with fill mode Both: head = Bezier circle radius 0.159, limbs = rounded rectangles 0.0795 wide (0.25 D) at the lengths in the Cast table, parented to empties at hip, knee, shoulder, elbow. Rim twin: duplicate the hierarchy with a rim-colour emission material, offset 0.019 m (0.06 D) toward the light and 0.002 m behind. Faces: an image texture per expression on a plane in front of the head, swapped with keyframed node mute or by keying the Image Texture's image via drivers; simpler: one plane per expression, keyframe `hide_render` with CONSTANT interpolation.
5. Animate on 1s: set every keyframe's interpolation to CONSTANT for face swaps and turns, BEZIER with auto-clamped handles for 2 to 6 frame moves; no overshoot.
6. Camera: `cam.data.sensor_fit = 'VERTICAL'`, `sensor_height = 24`, and lens by framing for a full 1080 frame: ws 55 mm, ls 50, mls 46, ms 38, mcu 31, cu 25, ecu 22 (the picture-only values in the Fingerprint divided by 1.125). Clip start 0.05, end 300. Depth of field on, focus object = the subject's head empty; starting f-stops: ws 16, ms 5.6, cu 1.4 (scale-dependent; tune on a test frame until the back wall blur matches sigma about 11 px in a close-up).
7. Bloom: EEVEE Legacy has a Bloom checkbox (threshold 0.9, intensity 0.05); EEVEE Next removed it, use the compositor Glare node (type Bloom or Fog Glow, threshold 0.9, mix -0.8). Vignette: compositor Ellipse Mask (width 1.1, height 1.1) -> Blur 200 px -> Mix Multiply factor 0.36 over the image. Letterbox: a Box Mask 1920x960 centred, Mix to black.
8. Grain: easier at encode time (K6) with ffmpeg `noise=alls=4:allf=t` (about sd 2.5/255) on the Story look; none on Clean.
9. Render a PNG sequence at 24 fps, convert to 30 fps at encode (K6), build the HUD, pills and maps as an overlay page (K4 overlay method) and composite, then `node TOOLS/mix.mjs <project> --voice audio/voice.wav --music audio/music.mp3 --cues cues.json --mux out/blender.mp4`.

```python
import bpy
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.render.fps = 1920, 1080, 24
s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
def flat_mat(name, hexcol):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    r, g, b = (int(hexcol[i:i+2], 16) / 255 for i in (1, 3, 5))
    e.inputs['Color'].default_value = (r ** 2.2, g ** 2.2, b ** 2.2, 1)   # sRGB hex to linear (approx.)
    nt.links.new(e.outputs['Emission'], o.inputs['Surface']); return m
BODY, RIM = flat_mat('body', '#0b080e'), flat_mat('rim_warm', '#f8ba74')
cam = bpy.data.objects['Camera']; cam.name = 'CAM_main'
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24; cam.data.lens = 38   # ms
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6
```

### Which route when

three.js is the better route for this style: flat exact colours with no lighting, hundreds of short shots driven from word times, per-frame face part swaps, the HUD and maps drawn in the same page, and one command to render. Pick Blender only if you already have the sets as Blender scenes or want true 3D props (a vehicle, a building) inside the cut-out world; even then keep the HUD, pills and maps in the overlay page.

### Shot cards

#### P37 What-if face memory film
- Makes: a complete 90 s letterboxed "What if you..." story with stick silhouettes, a running counter, a map and an end card
- Route: three.js
- Settings: 1920x1080, 30 fps (poses on a 24 fps clock), 90 s, picture 2.0:1, Story look, grain 0.035, vignette 0.36

~~~text
Make a 90 second "What if you..." stick story about [PREMISE: you remember every face you have ever seen, 41,000 of them].
Look: 1920x1080 with black letterbox bars of 60 px (picture 2.0:1). Black silhouette stick people (#0b080e, round head, capsule limbs 0.25 head-diameters thick, adults 5.35 heads tall), cream face shapes (#fdefdb), one signature colour each (hero in a #2c64c9 hoodie, sister Nell in a #dd4336 jacket with a #26c8be hair clip). Every person has a crisp rim light copy offset 0.06 head-diameters toward the light, colour from the place (warm #f8ba74 indoors, #8dc6f2 at night). Flat-vector rooms at real depths: back wall at z -3.5 m, furniture, people at z 0, blurred foreground strips at z +1 to +3. Story look: bloom 0.18, vignette 0.36, mono grain 0.035, background blur about 11 px behind close-ups, 1 px in wides. No outlines on bodies, no flares, no shake.
Scene / Shots: follow the 12-beat "What if" sheet squeezed into 90 s: hook fragments by 8 s, the title "WHAT IF YOU REMEMBERED / EVERY FACE?" by 14 s, a running counter bottom-right "FACES: 41,000" that ticks on its words, a "Plus," montage, a "The catch?" section with a - icon, the sister's problem, a full-frame world map (gold #d7a14d lines on #0f1220) with a route drawing on in 9 frames, the payoff, an 8 s end card asking the viewer a question. About 25 pictures a minute, median shot 1.9 s, one picture per clause, every spoken number shown in digits.
Motion: pose to pose, gestures 2 to 6 frames then dead holds, landing 3 frames before the stressed word; faces swap on the word; turns in one frame; close-ups never move; wides get a 3 % nudge over 40 frames.
Words on screen: Open Sans ExtraBold caps pills (100 px tall, gold border #d2a052), corner time labels, no burned captions.
Sound: calm low narrator, 15 to 25 effects a minute on visible events (blips on pills, whooshes on place cuts, a riser into a boom on the title), soft music about 19 dB under the voice, one silence at the low point.
Checks: show me one test frame at 2.0 s and a 12-frame sheet before the full render.
~~~

#### P38 Breakfast inserts with counter
- Makes: a 6 s run of three hand inserts and one reaction close-up, with a counter landing on a spoken number
- Route: three.js
- Settings: 1920x1080, 30 fps, 6 s, picture 2.0:1, Story look, kitchen in day mood, counter bottom-right

~~~text
Make a 6 second stick-story sequence in a kitchen for the line [LINE: "Your toast lands butter side up. Every time. Ninety-one days in a row."].
Look: 1920x1080, black letterbox bars 60 px. Flat-vector kitchen in day mood: green cabinets #6f8f7a, cream wall #e9dcc4, a window with a cool sky, a pendant lamp glow (additive, warm #f8ba74). Hand inserts use a black five-finger glove hand (#120d12 with #2e2432 inner lines and a #e1b78d rim) in a #2c64c9 hoodie sleeve, filling 55 to 60 % of the picture, the room behind blurred about 11 px. Grain 0.035, vignette 0.36.
Scene / Shots: (1) 0.0-1.6 s top-down insert on a wooden table: a slice of toast drops into frame and lands butter up, a tiny bounce of 3 frames. (2) 1.6-3.0 s insert: the glove hand picks the toast up, reach 5 frames ease-out, contact on the word "Every". (3) 3.0-4.6 s insert: a wall calendar page with 91 small squares, a red marker ring #c02a2a drawing on around the last one in 10 frames. (4) 4.6-6.0 s centred close-up of the hero (head 0.37 of the picture height, drawn 1.3x), face swapping from neutral to a deadpan half-lid stare on "row".
Motion: hard cuts 2 frames before each phrase, inserts and close-ups completely still camera, the toast drop on constant acceleration.
Words on screen: a counter bottom-right "BUTTER UP: 91" in cream #f9eadd caps 26 px with a soft dark halo, counting from 0 so it LANDS on the word "Ninety-one" (start it 20 frames earlier, ease-out); a small gold-bordered pill "100%" pops (3 frames, scale 1.08 to 1) on "Every time".
Sound: a soft thud on the landing, a tick on the counter's last step, a blip on the pill, room tone under it.
Checks: show me frames at 0.8 s, 3.9 s and 5.5 s before rendering.
~~~

#### P39 Route across the map
- Makes: an 8 s full-frame world-map graphic with pins, a drawn route, a distance pill and a cut to the hero's face
- Route: three.js
- Settings: 1920x1080, 30 fps, 8 s, picture 2.0:1, Clean look on the map, Story look on the close-up

~~~text
Make an 8 second stick-story map sequence for the line [LINE: "Your aunt Tova is stuck in a port town eleven hundred kilometres away, and the last ferry leaves in forty minutes."].
Look: 1920x1080 with 60 px letterbox bars. Full-frame map board: a public-domain world coastline outline drawn as thin gold lines (#d7a14d, 2 px) on a near-black navy board (#0f1220), a faint dot grid, a soft vignette 0.18, no grain on the board. Text in Open Sans ExtraBold caps, cream #fbefdd.
Scene / Shots: (1) 0.0-5.8 s the map. On "aunt Tova" a pin pops at the hero's home city (3-frame pop); on "port town" a second pin pops and a label "HARWICK BAY" draws its leader line in 12 frames; the route draws between them in 9 frames with a gentle bend; the camera tours: hold 0.8 s wide, then push x2.6 into the route over 8 frames and hold. On "eleven hundred" a pill "1,100 KM" pops (gold border #d2a052, 100 px tall); on "forty minutes" a countdown ring top-right appears (#5aa9ff arc, stroke 0.13 of its radius, number "40" in the middle). (2) 5.8-8.0 s centred close-up of the hero (black silhouette, cream face, #2c64c9 hoodie, warm rim #f8ba74), a dusk kitchen blurred behind, face changes from neutral to worried on "leaves".
Motion: map elements land 0 to 3 frames before their words; ring pulses once on appearing; hard cut to the face; the close-up camera does not move.
Words on screen: only the pill, the label and the ring; nothing over the face; all names invented.
Sound: a blip on each pin and the pill, a soft whoosh under the push-in, a low tick from the ring, music at about -34 dB.
Checks: show me frames at 1.0 s, 4.5 s and 7.0 s before rendering.
~~~

#### P40 Night street walk vertical
- Makes: a 7 s vertical walk with a trucking camera, layered parallax and a corner label
- Route: three.js
- Settings: 1080x1920, 30 fps, 7 s, no letterbox, Clean look (DOF 0.5, no grain, vignette 0.18)

~~~text
Make a 7 second vertical stick-story shot for the line [LINE: "At 2:13 a.m. you walk home past the bakery that never closes."].
Look: 1080x1920, no letterbox bars, Clean look: vignette 0.18, no grain, bloom 0.10, half-strength depth blur. Night mood: everything multiplied to about 0.35 brightness except lit things. Layers at real depths: navy sky card #141a33 at z -35 with a moon and a few stars, a far skyline of dark blocks with lit window dots at z -20, a row of shop facades at z -3.5 (one lit bakery window "OVEN & ROSE" glowing warm #fad586, a dark book shop, a dark laundry), a street lamp with a soft cone at z -1, the hero walking at z 0, a blurred bollard and hedge passing at z +2.
Cast: the hero as a black stick silhouette (#0b080e) in a #2c64c9 hoodie with hands in the pocket, cream face, night rim light #8dc6f2 offset 0.06 head-diameters up-right.
Scene / Shots: one shot. A side-on walk left to right, normal style: 8.7 frames a step, stride 0.27 of the height, arms still in the pocket, feet planted with zero slide, body lowest at contact. The camera trucks locked on the hero at a medium-long framing (body about 55 % of the frame height, centred in the middle column), so the back wall slides at 1.0x, the lamp at 1.2x and the foreground at 1.4x.
Motion: the face is neutral, then on "never closes" the head turns to the window in one frame and the face swaps to a small smile.
Words on screen: a top-left time label "2:13 A.M." in cream Open Sans ExtraBold caps 43 px, fading in over 4 frames on "2:13"; keep it inside the safe top 15 %.
Sound: soft footsteps every second step, a distant hum from the bakery, room tone, no music.
Checks: show me frames at 2.0 s and 5.5 s, plus four consecutive frames around a footstep to check the feet do not slide.
~~~

### Known traps

| What went wrong | Do this instead |
|---|---|
| An 880-word script voiced to 5:17, not 8:00 | Real stories leave 25 to 40 word-free beats; write `(beat Ns)` silences into the script (850 words + about 115 s of beats for 8 min) and fill each with action or reaction shots |
| With beats added it ran 8:40 | Natural sentence pauses add up; make the written beats about 1 s shorter than your first guess and re-time from `words.json` |
| A shot whose phrase repeats earlier landed on the wrong occurrence | Search for each shot's words only after the previous shot's words, or give that shot an explicit time |
| A count-up "landed" 0.6 s after its spoken number | Counts start on their trigger; start them their length earlier (20 frames for money, 37 for counters) so they finish on the word |
| A tired face (under-eye arcs) on 14 people, then it vanished in one frame and read as a glitch | Neutral or bored as the default face; tired only for real exhaustion; crossfade changing face parts over 3 frames inside a shot |
| A sip never showed: the mug stayed at the chest | Later-starting arm actions win; start every action at or after the shot's first frame, never before the cut |
| A sit-down animated on screen looked wrong | Cut in on people already seated or lying; show the sit only when the clause's action is the sit (a 6-frame drop) |
| Turns animated as a slow spin | Swap views in one frame (or 2 frames through 3/4) |
| Everyone moved at once in a group shot | Act one person at a time; listeners frozen with blinks; different idle periods |
| Poses looked different in stills than in playback | Every pose must be a pure function of t; keep no state between frames |
| The narrator's lines moved the hero's mouth | Lip-sync only `[Name]` dialogue lines |
| A seated person hovered with sloping thighs | Seat height about 0.456 m for an adult; thighs level, shins vertical, feet flat; look at every seated still |
| A carried adult shot up above the carrier's head, legs over his face | Adults go over the shoulder (drawn behind the carrier), children at the chest; never move a carried person's root by hand |
| Hug close-ups were one black blob with four eyes | Keep the two heads side by side, overlapping by at most a rim (12 % of a head) at the shot's own head size |
| A raised sleeve hid the speaker's face in a 3/4 close-up | Give raised-arm gestures (cheer, fist, hands on head) to front views or frame them medium |
| Two glove hand cards stacked for a handshake: thumbs stood up in a V, or "10 fingers" | Build each two-hand close-up as one drawing (fingers curled over the other hand, thumbs along the top), never two hand cards on one spot |
| A bus "off the bridge" read as a wheelie on the road | Stage any edge (bridge, cliff, ledge) with the edge and the drop IN the picture, from the end of the bridge or from below |
| 16 shots of an ending in front of one facade, three identical inserts in a row | Neighbouring shots must differ in place, framing or subject; change angle (high, low, reverse) on long stretches |
| A pill pinned to a person covered the face in a close-up; a corner label and an icon overlapped | Close-ups take pills top or bottom centre; one HUD element per corner |
| The running countdown changed its look between parts | Decide one counter kind and position before building; draw it from one shared function |
| A custom set stayed day-bright at "midnight" | Multiply every custom card by the place's mood factor; only lit things stay bright |
| A town field medium was a flat green wall | Every exterior needs a sky card and a far layer visible at the framing used |
| Music beds at -32 dB tripped the voice-to-bed check | Bare music about 19 dB under the voice (about -34 dB bed level); if it still crowds, thin the effects to about 25 a minute |

### Ship check

- [ ] Picture is 2.0:1 inside 1920x1080 (bars exactly 60 px, 128 px only in scope stretches); 9:16 has no bars
- [ ] About 25 pictures a minute (count cuts: 23 to 28 per 60 s); no shot over 5 s without a camera move or a building graphic
- [ ] Test frame at 2.0 s: body pixels read #0b080e (+-3), face features #fdefdb, the hero's top #2c64c9
- [ ] Every person has a rim copy in the place's colour, offset toward the same side in every shot of that place
- [ ] Close-up heads measure 0.35 to 0.43 of the picture height and sit centred (x 0.42 to 0.58)
- [ ] Every spoken number is on screen in digits in its shot, landed by the end of the word
- [ ] One HUD element per corner; nothing over a face; nothing on the letterbox bars; text held at least 1.5 s
- [ ] Consecutive frames 1/24 s apart around each walk show 0 px foot slide; turns are one-frame swaps
- [ ] Gestures land 2 to 5 frames before their stressed words; faces swap on the word; no release in the last 6 frames of a shot
- [ ] Close-ups and inserts have a static camera; wide nudges stop at least 8 frames before the cut
- [ ] Story look: grain visible and different on consecutive frames, vignette corners about 45 % darker; Clean: no grain
- [ ] Every exterior shows a sky and a far layer; night shots are night-coloured
- [ ] No stamps, no real brands or people, no synthetic-voice notice, all names invented
- [ ] Neighbouring shots differ in place, framing or subject
- [ ] Effects 15 to 25 per minute, each on a visible event; music 14 dB or more under the voice; 1 planned silence at the low point
- [ ] Final file: 30 fps, duration within 0.1 s of the voice plus tail, about -14 LUFS, true peak below -1 dBTP
