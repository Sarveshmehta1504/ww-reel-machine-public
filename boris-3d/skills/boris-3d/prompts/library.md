# Prompt library

Every prompt of the Boris 3D skill, numbered. Paste one after `/boris-3d`, change the parts in square brackets (each has an example value you can keep), and send. Or just name it: `/boris-3d use P23 about volcanoes`.

## Pixel art explainer

### P01 Lighthouse lens explainer

- Makes: a complete 60 s pixel art explainer video with voiceover, HUD and sound
- Route: three.js
- Settings: 1920x1080, 30 fps, 60 s, art 640x360 upscaled x3, about 100-colour 5-step palette, outline + rim + dithered fog, no burned captions

~~~text
Make a 60 second pixel art explainer video about [TOPIC: how a lighthouse lens throws a beam 40 km out to sea].

Look: real 3D dioramas rendered at 640x360 and upscaled x3 with hard nearest-neighbour pixels to 1920x1080, 30 fps. Every surface shaded in 5 flat steps from fixed ramps (for example blue #141d4a #29366f #3b5dc9 #5b8ff0 #8ec5ff, orange #5d275d #b13e53 #ef7d57 #ff9e6b #ffcd75, stone #262b40 #3a3d47 #5b5f6b #80848f #a9adb5). Final frame snapped to that palette with 4x4 Bayer dither. 1-pixel outline #1a1c2c on every silhouette, a 1-pixel lighter rim on edges facing the key light from upper-left-front. Cast shadows, dithered fog (near 30 m, far 110 m), dithered sky gradient, vignette 0.35. Camera FOV 40 degrees.

Scene / Shots: write the script first (about 150 words, calm narrator), then 9 to 12 shots of 3 to 8 s: a rocky headland at sunset (sky plum to orange) with the tower; a cutaway of the lamp room; the lens as glass rings bending rays drawn as yellow pixel lines; a ship 40 km away as a tiny light on the horizon; a diagram comparing a bare bulb vs a focused beam; a full-screen photo of a real historic lens from Wikimedia Commons with its credit; an ending wide at night (bg #1a1c2c to navy) with the beam sweeping.

Motion: each key visual lands on its spoken word, labels 0.3 s later. Slow orbits, dolly-ins of at least 2.5 s, crane up for scale. No shake, no flashes, no zoom punches.

Words on screen: headlines in Orbitron 700 at 60 to 90 px, white #f4f4f4 with a dark outline, decoding in over 0.4 s; labels in Share Tech Mono 40 px; one big stat counting up to "40 km". Margins 108 px sides, 156 px top. No subtitles burned in: deliver an .srt.

Sound: soft pad bed, then ocean bed from the headland shot, whoosh on cuts, tick on the photo, one chime on the stat. Voice 16 dB above the bed.

Checks: show me one test frame at 2.0 s and a 12-frame contact sheet before the full render; list photo credits.
~~~

### P02 Data pulses on a board

- Makes: a 10 s hardware close-up where a circuit board explains one data path
- Route: three.js
- Settings: 1920x1080, 30 fps, 10 s, art 480x270 upscaled x4, 16-colour palette, outline on, interior light

~~~text
Make a 10 second pixel art shot that explains [IDEA: why a phone's memory sits right next to its processor] using an invented circuit board.

Look: 3D rendered at 480x270, upscaled x4 with hard pixels to 1920x1080, 30 fps. Use only these 16 colours: #1a1c2c #5d275d #b13e53 #ef7d57 #ffcd75 #a7f070 #38b764 #257179 #29366f #3b5dc9 #41a6f6 #73eff7 #f4f4f4 #94b0c2 #566c86 #333c57. Shading in 3 flat steps per surface (shadow side, lit side, top), key light from upper-left-front. 1-pixel outline #1a1c2c, cast shadows dithered at the edges, background dark #1a1c2c fading to navy #29366f near the horizon.

Scene: a green board (teal #257179 / green #38b764 / lime top only on thin traces) with a square processor chip (silver pins, dark die with a cyan #73eff7 glowing core), a memory chip 3 cm away, and a second memory chip far off at the board edge. Gold-yellow traces connect them.

Shots: one continuous shot. 0 to 3 s: camera high and wide, slow orbit of 8 degrees. 3 to 6 s: dolly in 2.5 s toward the processor while cyan data pulses (2x1 pixel blocks) run along the short trace, 6 per second. 6 to 10 s: pulses to the far chip move 4 times slower and a counter shows the delay.

Words on screen: headline "SHORT WIRES, FAST ANSWERS" in Orbitron 700, 72 px, white with a dark outline, decoding in on the word "next". Tag lines in Share Tech Mono 38 px anchored to each chip ("PROCESSOR", "MEMORY"). A stat "0.4 ns" vs "1.6 ns" in orange #ef7d57. Nothing inside 108 px of the sides.

Sound: low hum bed at -31 dBFS, a soft blip each time a pulse arrives, one chime when the stat lands.

Checks: show me one test frame at 2.0 s and one at 7.0 s before rendering; confirm every pixel is from the 16 colours.
~~~

### P03 Night city streaming reveal

- Makes: an 8 s establishing shot that rises from street level to reveal a whole night city
- Route: either (better: three.js)
- Settings: 1920x1080, 30 fps, 8 s, art 640x360 upscaled x3, Hi-Bit palette, night light, dithered fog 20 to 90 m

~~~text
Make an 8 second pixel art establishing shot that explains [IDEA: why a big city never runs out of tap water at night] by revealing an invented city called Varrow Bay.

Look: 3D at 640x360, upscaled x3 to 1920x1080 with hard pixels, 30 fps, palette of about 100 colours in 5-step ramps. Night light: sky dithered from #0d0f1a at the top to #29366f at the horizon. Buildings in concrete (#3a3d47 #5b5f6b #80848f #a9adb5 #d0d3d8) and asphalt streets (#14161f to #454a57). Windows unlit-emissive: most warm #ffcd75, 1 in 6 cyan #73eff7, 30% dark. A water tower on every third roof. Neon sign in #ff3ea5 with an invented name ("KELLO NOODLES"). 1-pixel outline #1a1c2c, rim light one step lighter, dithered fog to the horizon colour from 20 m to 90 m. FOV 40 degrees.

Shot: 0 to 2 s: street level, camera 1.6 m high, a small figure walks past a fire hydrant. 2 to 7 s: smooth crane up to 60 m (smoothstep, no shake), slight 10 degree orbit, revealing 9x7 blocks with blue #3b5dc9 pipes glowing faintly under the streets toward a reservoir on a hill. 7 to 8 s: hold.

Motion: water pulses (lighter blue #8ec5ff pixels) start flowing along the pipes on the word "pressure". Cars as 3-box shapes with yellow headlights move on two avenues.

Words on screen: on the hold, headline "VARROW BAY, 2 A.M." in Orbitron 700, 66 px, top right, 108 px from the edge; nothing else.

Sound: city bed (distant traffic) at -30 dBFS, rising soft pad under the crane, whoosh into the next shot.

Checks: show me a test frame at 2.0 s and at 7.5 s; the camera must never pass through a building and the far edge must fade into fog, not end in a hard border.
~~~

### P04 Real photo poster beat

- Makes: a 6 s b-roll beat that shows a real historic object as a pixel poster beside a counting stat
- Route: three.js
- Settings: 1920x1080, 30 fps, 6 s, photo redrawn at 640x360 in palette, true-colour frame, Ken Burns zoom 1.0 to 1.12

~~~text
Make a 6 second pixel art b-roll beat for the line [LINE: "The first public telephone exchange had just 21 subscribers."].

Look: 1920x1080, 30 fps. Find one real, freely licensed photo that matches the line on Wikimedia Commons (public domain or CC BY / CC BY-SA), record author, licence and source URL. If the photo is under 900 px wide, redraw it at 640x360 in a fixed palette (navy #29366f, blue #3b5dc9, sky #41a6f6, cream #fff6dc, sand #d9a066, brown #6e4128, ink #0d0f1a, slate #566c86) with 4x4 Bayer dither and upscale x3 with hard pixels; never a blurry upscale. If it is portrait shaped, stand it as a poster on the left third over a darker, pixelated, full-frame copy of itself.

Shot: 0 to 6 s: slow Ken Burns zoom from 1.00 to 1.12 toward the switchboard, smoothstep, no shake. Fine scanlines on the background copy only.

Words on screen: on the right half, a stat "21" in Orbitron 900 at 140 px, orange #ef7d57, counting up from 0 with a cubic ease-out and landing exactly on the spoken word "21"; under it "SUBSCRIBERS" in Share Tech Mono 40 px silver #94b0c2. Lower third at the bottom: a dark #1a1c2c bar with the label in Orbitron 42 px white and the credit line "photo: [AUTHOR], [LICENCE]" in Share Tech Mono 29 px silver. Keep text 108 px from the sides; text never covers the poster.

Sound: a tick when the photo appears, a soft chime when the stat lands, otherwise only the bed under the voice.

Checks: show me a test frame at 2.0 s and at 5.5 s, and print the credit you recorded before rendering. If no free photo exists, show a plain name card instead of guessing.
~~~

## Newspaper collage

### P05 Whole front-page explainer

- Makes: a complete 60 s newspaper-collage explainer with a looping front-page finale
- Route: three.js
- Settings: 1920x1080, 30 fps, 60 s, theme press, 6 panels, halftone 0.07, grain 0.035, FOV 16 deg

~~~text
Make a 60 second newspaper-collage explainer about [TOPIC: how the postage stamp changed letter writing], 16:9, 1920x1080, 30 fps.
Look: one broadsheet front page made of 6 paper panels (4 per row, 1.1 unit gaps, each panel 16 x 9 units). Theme "press": panel paper #ede5d2, second paper #e3d6bb, kraft #c49a68, page #e7e2d6, ink #1b1815, one loud red #ad2118 for dates and marker only. Cut-out engraving pictures with a 10 px hand-cut white border #fbf9f2 and a soft shadow (opacity 0.32). Post: halftone screen 0.07 (4.6 px dots at 45 deg), paper texture 0.4, grain 0.035, vignette 0.16, slight warmth.
Pictures: public-domain engravings and old photos from Wikimedia Commons (licence Public domain or CC0 only), credits written to assets/credits.csv, cut out with a luminance key or a local background-removal tool, inked to one look. About 12 pictures, reused where it helps. No text inside any picture.
Scene / Shots: one panel per chapter, 6 chapters of 8 to 10 s. Panel 1 opens on its hero cut-out with a ransom-letter hook. Each panel: one hero cut-out 5 to 6 units tall on a third, a headline in blackletter or Playfair on the opposite top, 2 to 3 smaller cut-outs, typed labels under what they name, a date in red Anton next to what it dates.
Motion: every element lands 0 to 0.15 s before its spoken word, one at a time. Camera opens each chapter at zoom 1.2 on the hero, opens to zoom 1 as pieces land, creeps in 3.5% per shot. Whip-pans 0.85 s with motion blur between panels, moves 1.6 s inside a panel. Finale: 2.6 s pull back to the whole page with an invented masthead [MASTHEAD: The Harbour Courant] in blackletter, then a 1.6 s push back into the opening frame so the video loops.
Words on screen: all type drawn in code; nothing slams in; no chapter title cards; no stamps with verdict words.
Sound: calm narrator, paper rustles, typewriter ticks, whooshes on whips, a soft music-box bed 16 dB under the voice.
Checks: show me one test frame at 2.0 s and a 12-frame sheet before rendering; nothing cut by the frame edge, first and last frame match.
~~~

### P06 Ransom hook opening

- Makes: the first 6 s, a ransom-note hook beside a hero cut-out on kraft
- Route: three.js
- Settings: 1920x1080, 30 fps, 6 s, panel paper kraft, zoom 1.3 to 1.0, letters 0.07 s apart

~~~text
Make a 6 second opening shot in newspaper-collage style, 1920x1080, 30 fps, for a video about [TOPIC: the first public library].
Look: one torn paper panel, kraft #c49a68 with paper fibres and specks, on a cream page #e7e2d6. Ink #1b1815, red #ad2118. Halftone 0.07 at 45 deg, grain 0.035, vignette 0.16.
Scene / Shots: the hero is a public-domain engraving of [HERO: a reading room with tall shelves] from Wikimedia Commons, cut out with a white 10 px sticker border and soft shadow, 5.5 units tall on the left third (x -4.8), already on the paper at frame 0. On the right top, the ransom-note hook [HOOK: BOOKS FOR ALL] in letters cut from 10 different papers and fonts (fat serif, condensed caps, blackletter, typewriter), each letter 82 to 118% of 1.1 units, rotated up to 6 degrees, on torn chips. Under the hero a black tape label with white condensed caps naming it. Record the picture's credit in assets/credits.csv.
Motion: frame 0 is a close framing at zoom 1.3 on the hero (stay inside the panel: x within +-(8 - 8/1.3)). The hook letters drop in one by one, 0.07 s apart, 0.28 s each, starting on the first hook word of the voice. At 2.6 s the camera eases out to zoom 1.0 over 1.6 s, creeping in 3.5% across the shot. The tape label is laid down left to right on its word. Nothing wobbles after landing.
Words on screen: letters sit at y +2.6, never over the hero; 0.4 units of air to every edge.
Sound: a paper sound on every other letter, a tape pull for the label, soft room tone.
Checks: show me frames at 0.0, 1.5 and 5.0 s before rendering; every letter fully inside the frame at both framings.
~~~

### P07 Quill writes, marker circles

- Makes: a 7 s panel where a quill writes a line and a red marker circles one word
- Route: three.js
- Settings: 1920x1080, 30 fps, 7 s, panel paper parchment, script 0.9 units, circle 0.5 s

~~~text
Make a 7 second newspaper-collage panel shot, 1920x1080, 30 fps, about [IDEA: monks copied every book by hand].
Look: parchment panel #e3cfa3 with fibres, torn 9 px edges, on page #e7e2d6. Ink #1b1815, red #ad2118. Halftone 0.07, grain 0.035, paper texture 0.4, vignette 0.16, warm tint.
Scene / Shots: right third: a public-domain engraving of [HERO: a scribe at a slanted desk] from Wikimedia Commons, cut out (luminance key), 5.5 units tall, placed before the shot starts. Left top: a handwritten line [LINE: copied by hand] in an open-licence script font, 0.9 units tall. Below it, two smaller cut-outs 2.5 units tall in a row (an inkwell and a closed book), each with a typed label on a white strip under it (typewriter font, 0.3 units). A date [DATE: c. 1200] in red condensed type, level, unboxed, next to the book. Credits to assets/credits.csv.
Motion: the line writes itself left to right over 1.4 s, starting on the spoken word, and a cut-out quill rides the exact end of the ink, then lifts away 0.08 s after the last letter. 0.5 s after the quill is gone, a red marker circle draws around the word [WORD: hand] in 0.5 s, crossing nothing else. The inkwell and book are placed on their words (a short lift, the shadow settles in 0.42 s). Camera: one framing at zoom 1.12 with 3.5% creep, no moves.
Words on screen: labels directly under their objects, never touching another object, 0.4 units of air.
Sound: marker scratch during writing and the circle, paper sounds on placements, typewriter ticks on labels.
Checks: show me a frame mid-writing to confirm the nib sits on the ink, and the last frame to confirm the circle surrounds only its word.
~~~

### P08 Front-page finale loop

- Makes: the closing 5 s, pull-back to the whole front page and a seamless loop push
- Route: three.js
- Settings: 1920x1080, 30 fps, 5 s, pull 2.6 s, loop push 1.6 s, masthead blackletter

~~~text
Make the 5 second finale of a newspaper-collage video, 1920x1080, 30 fps, built on top of the existing 6-panel front page in this project (if none exists, build 6 simple finished panels with one cut-out and one headline each first).
Look: theme press, page #e7e2d6, panels on paper #ede5d2 / #e3d6bb / kraft #c49a68, ink #1b1815, red #ad2118. Halftone 0.07, grain 0.035, vignette 0.16.
Scene / Shots: at the start the camera is on the last panel. It pulls back over 2.6 s (smooth erf ramp, slow in, slow out) until the whole front page fits with about 4% margin. During the pull a masthead prints in across the top: [MASTHEAD: The Lantern Ledger] in a blackletter font, 2.2 units tall, with two ink rules under it (one thick, one thin) drawn left to right, and a small-caps kicker [KICKER: Special edition, one penny] in a serif. Every panel shows its final state. Hold the full page 1.0 s.
Motion: in the last 1.6 s the camera pushes back into the exact framing of the video's first frame (smootherstep, landing 0.12 s before the end). Any panel-1 element that arrived after frame 0 lifts away during the push (rises, fades in 0.8 s), so the last frame equals the first.
Words on screen: no "THE END", no stamps, no verdict words.
Sound: one soft swish for the pull, one for the push, music bed resolving on the hold.
Checks: compare the first and last frame after a 2 px blur, they should match at 0.98 SSIM or better; show me the frame at the hold before rendering.
~~~

## Flat explainer

### P09 Whole flat science short

- Makes: a complete 40 s vertical flat-vector explainer with a recurring character
- Route: three.js
- Settings: 1080x1920, 30 fps, 40 s, no internal downscale, cut shading top-left, grain 0.07, vignette 0.16, dissolve 0.42 s

~~~text
Make a 40 second vertical (1080 x 1920, 30 fps) flat-vector science explainer about [TOPIC: why your ears pop on a plane].
Write a 95 to 110 word script, voice it, and time every word.

Look:
Flat rounded shapes, no outlines, one light from the top-left: every solid shape has its shade (base colour x 0.8) cut from its own outline and a lit part shifted 6 px toward the top-left. Backgrounds are vertical gradients: sky #2c5bff to #2aa8ff for everyday scenes, night #0d0626 to #4c0a70 for "inside the body". One colour per idea for the whole video: yellow #ffcd1a = air pressure, mint #1ee8a0 = balanced, pink #ff4fa3 = discomfort. Fine monochrome grain at 0.07 and a vignette no stronger than 0.16.

Cast:
One original main character, "Wren": plum crop hair #2e1f3a, mint hoodie #1ee8a0, navy trousers #2b3990, round glasses, head circle r 104 px on a 630 px tall body, eyes r 15 with white catchlights. Wren stars in every scene and never changes design. Friendly neutral face by default.

Scenes:
8 to 10 scenes, a new one every 3 to 6 s, each one idea. Include: Wren in a plane seat, a cutaway ear (inner ear as a lilac chamber, the tube as a pipe), yellow air dots pushing on the eardrum, a swallow that opens the tube, a mint burst when pressure balances.

Motion:
Every spoken beat gets a visual event on its word. Objects pop in with an overshoot over 0.26 s, labels wipe in, lines draw on in 0.22 s. Wren blinks every 3.4 s, breathes, forearms trail. Poses and faces blend over 0.25 to 0.4 s, never snap. Dissolve every cut over 0.42 s, slow 5 % push-in per shot.

Words on screen:
Inter 800 captions, 56 px, white with a 7 px #1b1238 outline, 1 to 3 words per card, the spoken word in #ffd23d, centred 82 % down the frame. Nothing else enters that band. Labels at least 44 px, one centred title of 100 px.

Sound:
Pop on entrances, click on landing lines, soft whoosh on dissolves, a light plucked music bed about 30 dB under the voice.

Checks:
Show me one test frame at 2.0 s and a 12-frame sheet before the final render.
~~~

### P10 Character jump with follow-through

- Makes: a 6 s shot of the main character jumping for joy with anticipation, squash and settle
- Route: three.js
- Settings: 1080x1920, 30 fps, 6 s, sky background, ground at 72 % down, captions on

~~~text
Make a 6 second vertical shot (1080 x 1920, 30 fps) of the main character celebrating on the word [WORD: "finally"].

Look:
Flat vector, no outlines, light from the top-left with shading cut from each shape's outline (shade = colour x 0.8, lit part offset 6 px up-left). Background gradient #2c5bff to #2aa8ff, ground band #1f6fd8 below a line 72 % down the frame with a 14 px lighter edge stripe. Soft contact shadow under the feet: black ellipse at 0.18 opacity, 300 px wide, 48 px tall, shrinking to 70 % while airborne.

Cast:
One original character, "Wren": plum crop hair #2e1f3a, mint hoodie #1ee8a0, navy trousers #2b3990, ink shoes #1b1238, skin #f6b48c with shade #e8986f. Head r 104 px, thigh 92 px, shin 88 px, upper arm 86 px, forearm 80 px. Stand Wren in the centre, scale 1.1.

Motion:
0 to 1.5 s: idle, breathing (head 3 px up and down at 2.3 rad/s), one blink (open, half, shut, half, open, 0.033 s each).
On the word: crouch 0.18 s (knees bend, body drops 30 px, squash to 1.08 x 0.92 pivoting at the feet), stretch to 0.92 x 1.1 on take-off, rise 160 px with ease-out, arms swing up into a cheer, then fall, squash on landing for 0.08 s, settle with one small overshoot.
Forearms trail the upper arms (follow-through); the hair tuft swings by up to 17 degrees and settles. Face goes from smile to happy eyes and a big grin through 3 frames of shut eyes. A burst of 14 dotted yellow #ffcd1a rays and 4 dots expands from 150 to 330 px around the head at the top of the jump.

Words on screen:
Captions in the band 77 % to 86 % down: Inter 800 56 px, white with 7 px #1b1238 outline, spoken word #ffd23d. Nothing else in that band.

Sound:
Pop at take-off, a riser on the burst, a soft thud on landing.

Checks:
Show four consecutive frames around the landing (0.033 s apart) to prove nothing snaps, then one frame at 2.0 s.
~~~

### P11 Hub of icons landing

- Makes: an 8 s hub-and-spoke diagram where icons land on the words that name them
- Route: three.js
- Settings: 1920x1080, 30 fps, 8 s, night background, lines draw on 0.22 s, 5 icon badges

~~~text
Make an 8 second landscape shot (1920 x 1080, 30 fps) where a central idea connects to five causes as the narrator names them: [NARRATION: "Sleep depends on light, food, screens, stress and exercise."].

Look:
Flat vector on a night gradient #0d0626 to #4c0a70 with 5 barely visible soft discs and 22 slow dust dots (radius 2 to 5 px, opacity 0.4). Light from the top-left: every badge is a circle with its shade (colour x 0.8) and a lit part shifted 6 px up-left, cut from the outline. Grain 0.07, vignette 0.16.

Scene:
Centre: a large moon badge, ring radius 170 px, ring 18 px wide in lilac #a25cf0, filled with plum #2a0f52, a cream #fff3c4 crescent moon icon inside, at the left-centre third of the frame (x 760, y 540). Five smaller badges (radius 95 px) on an arc to the right and around: sun (yellow #ffcd1a), plate (orange #ff8a1c), phone (sky #2aa8ff), storm cloud (pink #ff4fa3), dumbbell (mint #1ee8a0). Icons at least 110 px. Each badge gets a 48 px Inter 800 tag under it.

Motion:
The moon badge pops in at the start (overshoot, 0.26 s). For each cause, on its word: a 10 px connector line draws from the moon to the badge position in 0.22 s, its round cap pops on landing, then the badge pops in, then the tag wipes in left to right. Once all five are in, each badge floats +-6 px on a slow sine, offset per badge. On "exercise", the moon ring pulses to 1.08 and back.

Words on screen:
Tags in white on the badge colour, 48 px. Captions at the bottom band (85 % to 95 % down): Inter 800 56 px, white with a 7 px #1b1238 outline, 1 to 3 words, the spoken word in #ffd23d. Keep every badge and tag above that band and 40 px from the edges.

Sound:
A click as each line lands, a pop per badge but silence the middle three, a calm plucked bed under the voice.

Checks:
Show one frame right after the last tag lands and one at 2.0 s before rendering.
~~~

### P12 Inside the cell cutaway

- Makes: a 10 s inside-the-body shot where a colour change spreads from its cause
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 10 s, cell background, colour spread from contact point, 8 particle actors

~~~text
Make a 10 second vertical shot (1080 x 1920, 30 fps) inside the body showing [IDEA: insulin unlocking a cell so sugar can enter].

Look:
Flat vector, dark cell background gradient #1a0b35 to #22104a with drifting dust. No outlines. Light from the top-left; shading cut from each shape's outline (shade = colour x 0.8, lit part offset 6 px up-left). Meaning colours for the whole shot: yellow #ffcd1a = sugar, mint #1ee8a0 = the key messenger, lilac #a25cf0 = the cell. Never fade a warm colour over the dark ground; glows are opaque lighter tints of the background.

Scene:
A large lilac cell, 620 px wide, its wall a 26 px thick capsule ring, centred at 45 % down the frame. On its wall, a closed door shape in pink #ff4fa3. Eight yellow sugar balls (radius 26 px, each with a bottom-right crescent shade and a small white highlight dot) wait outside, above the cell. One mint key shape (120 px) floats in from the left.

Motion:
On "insulin": the key slides in from off-frame left with an overshoot and docks on the door. On "unlocking": the door colour changes to mint, but as a spread: a mint copy grows from the docking point outward over 0.4 s; no global swap. The door swings open (rotate 70 degrees about its hinge, ease out 0.35 s). On "sugar": the eight balls travel one by one (0.08 s apart) along curved paths through the door into the cell, each easing out over 0.6 s, and settle into a slow orbit inside (sine motion, no jumps). The cell pulses once to 1.04.

Words on screen:
One 52 px Inter 800 tag "insulin" wiping in beside the key. Captions in the band 77 % to 86 % down: 56 px, white with a 7 px #1b1238 outline, spoken word #ffd23d. Nothing in that band.

Sound:
Whoosh as the key slides, a click as it docks, soft ticks for the first and last sugar ball only.

Checks:
Show 4 consecutive frames across the colour spread to prove it grows from the dock and does not swap, then one frame at 2.0 s.
~~~

## MS Paint stick figures

### P13 Whole paint-program history video

- Makes: a complete 3 minute MS Paint stick-figure history explainer
- Route: three.js
- Settings: 1920x1080, 30 fps, 180 s, internal 960x540 doubled nearest-neighbour, no anti-aliasing, hard cuts, voice only

~~~text
Make a 3 minute landscape video (1920 x 1080, 30 fps) in a scribbly MS Paint stick-figure style about [TOPIC: the town that tried to move a whole church on log rollers].
Write a 600 to 640 word script in 3 chapters, fast and punchy, then record or synthesise one narrator at about 210 words per minute with pauses cut to 0.22 s.

Look:
Draw every picture at 960 x 540 and double it with nearest-neighbour to 1920 x 1080, no anti-aliasing, no gradients, no shading, no grain. Classic paint palette only: black #000000, white #ffffff, red #ff0000, yellow #ffff00, lime #00c000, sky #a0e0ff, gold #ffc000, brown #804000, tan #e0b070, gray #808080, navy #000080. Flat bucket fills with black wobbly outlines (3 px at 960 wide, points jittered up to 1.2 px every 14 px).

Cast:
Every figure is drawn in code: big round heads (radius 40 px at 960 wide, about the torso length), 5 px black stick limbs, no hands, eyes with pupils, brows and open mouths with a tongue. Define each person once by skin tone plus one or two accessories (an original mayor with a top hat and a moustache, a carpenter with a hard hat) and reuse them unchanged. A plain white-headed narrator for reactions.

Shots:
One clause = one new still picture, 2 to 3 s each, never longer than 4.5 s, cut 0.06 s before the clause's first word. Mix scenes with acting figures, XL reaction close-ups after every surprising fact, white date cards, a crude map with a red dashed route, a cross-section diagram, one symbol shot (a big question mark).

Words on screen:
The chapter title in caps at the top centre of every frame, 48 px black (white outline on dark sets). Labels in Comic Neue with a black outline: red for facts and numbers, yellow for names, places and dates. Nothing floats above 85 % height. No running captions.

Sound:
Voice only. No music, no sound effects.

Checks:
Show me one test frame at 2.0 s and a 12-frame sheet before the final render.
~~~

### P14 Reaction close-up punchline

- Makes: a 3 s two-picture beat: a fact picture, then a huge shocked face
- Route: three.js
- Settings: 1920x1080, 30 fps, 3 s, internal 960x540, palette snap, hard cut

~~~text
Make a 3 second landscape beat (1920 x 1080, 30 fps) in the MS Paint stick-figure style for the line [LINE: "The bridge was finished in 1871. It had no river."].

Look:
Draw at 960 x 540, double with nearest-neighbour, no anti-aliasing: snap every pixel to the paint palette after drawing. Flat fills, black wobbly outlines 3 px, limbs 5 px (all at 960 wide). No shading, no gradients, no camera move.

Picture 1 (first clause, about 1.8 s):
Set: sky #a0e0ff with a lime #00c000 ground band whose wobbly top edge sits at 155 px from the bottom. A long brown #804000 wooden bridge with tan #e0b070 planks spans the middle over plain dry ground. A small original engineer figure with a yellow hard hat stands proudly on it, hands-on-hips pose, smug face. A yellow #ffff00 label "1871" with a black outline, 40 px at 960 wide, at 50 % across and 78 % up.

Picture 2 (second clause, hard cut 0.06 s before "It"):
An XL reaction close-up of the plain white-headed narrator: head radius 100 px at 960 wide, centred, head at 54 % up, shoulders and the top of the stick body visible, legs off-frame. Shock face: big eyes (radius 0.34 of the head) with small pupils, brows raised, open maroon #800000 mouth with a pink #ff8080 tongue, a blue #0080ff sweat drop beside the head. White background.

On both pictures:
The chapter title "THE DRY BRIDGE" in caps, 24 px at 960 wide, black, top centre, 20 px from the top. Nothing above 85 % height except the title.

Sound:
Voice only.

Checks:
Show one frame from each picture; confirm no grey anti-aliased edge pixels remain.
~~~

### P15 Red route on a map

- Makes: a 6 s map sequence with a date card, a route and a labelled destination
- Route: three.js
- Settings: 1920x1080, 30 fps, 6 s, 3 pictures plus one beat, internal 960x540, hard cuts

~~~text
Make a 6 second landscape sequence (1920 x 1080, 30 fps) in the MS Paint stick-figure style for: [NARRATION: "In 1789, a crew of nine set off from the south coast, sailed for forty days, and landed on an island nobody had mapped."].

Look:
Everything drawn at 960 x 540 and doubled with nearest-neighbour; no anti-aliasing, flat fills, black wobbly outlines 3 px. Paint palette: sea #0060c0, light yellow #ffff80, lime #00c000, red #ff0000, yellow #ffff00, white, black.

Picture 1 ("In 1789,"): a date card: white background, "1789" centred at 50 % across and 55 % up, Comic Neue bold 54 px at 960 wide, yellow with a black outline.

Picture 2 ("a crew of nine set off from the south coast,"): sea set: sky top, sea #0060c0 up to 220 px with cyan wave ticks, a small brown boat with a white sail carrying nine tiny stick figures (size XS, scale 0.45), one wearing an original captain's hat.

Picture 3 ("sailed for forty days, and landed on an island nobody had mapped."): a crude map: light yellow #ffff80 frame with a wobbly black border, sea-blue water, two lime land blobs with wobbly black outlines (one big coast at the bottom left, one small island at the top right). A red dashed route of 5 px dashes curves from the coast to the island. Beat on "landed": a red X appears on the island. Beat on "nobody": a yellow outlined label "???" appears beside it, 40 px.

On all pictures:
Chapter title "THE LOST ISLAND" in caps, top centre, 24 px at 960 wide, white outline on the sea picture. Nothing floats above 85 % height. Cut 0.06 s before each clause's first word.

Sound:
Voice only, no music, no effects.

Checks:
Show one frame from each picture and one after each beat.
~~~

### P16 Cross-section diagram picture

- Makes: a 5 s diagram picture explaining layers underground, with beats
- Route: either (better: three.js)
- Settings: 1920x1080, 30 fps, 5 s, one picture plus 2 beats, internal 960x540, palette snap

~~~text
Make a 5 second landscape picture (1920 x 1080, 30 fps) in the MS Paint stick-figure style for: [NARRATION: "Under the farm, there were three layers: soil, clay, and a pocket of salt water."].

Look:
Drawn at 960 x 540 and doubled with nearest-neighbour, no anti-aliasing (snap every pixel to the palette), flat bucket fills, black wobbly outlines 3 px, limbs 5 px. No shading, no gradients, no camera move.

Picture:
Top 30 % of the frame: sky #a0e0ff with a lime #00c000 ground strip, a small red barn and one original farmer stick figure (tan skin #e0a070, straw hat in gold #ffc000, holding a shovel) standing on the surface at 30 % across, scared face, looking down.
Below: a cross-section box 640 px wide (at 960 wide) with three stacked bands, each with a wobbly 3 px outline: soil in brown #804000 (top), clay in light brown #c08040 (middle), and a rounded pocket in blue #0080ff inside the bottom band of dark gray #404040. A black label column to the right of the bands, Comic Neue 22 px: "SOIL", "CLAY".
Beat on "salt": the blue pocket gets airbrush speckles in white (2 x 2 px squares, about 120 of them) and a label "SALT WATER" in blue with a black outline, 32 px. Beat on "pocket": a red arrow 5 px thick points from the farmer's feet down to the pocket.

Text:
Chapter title "THE SINKING FARM" in caps, top centre, 24 px at 960 wide, black. Keep everything else below 85 % height.

Sound:
Voice only.

Checks:
Show one frame before the beats and one after both beats; check that every label is readable and nothing overlaps the title.
~~~

## 3D reconstruction (bright clay tabletop and dark investigation)

### P17 Bright clay full reconstruction

- Makes: a complete narrated 3D reconstruction of a real event in the bright clay tabletop look
- Route: either (better: three.js for the timeline and maps; people scenes may come from Blender)
- Settings: 1920x1080, 30 fps, 75 s, 2x supersampled, bright clay look, Cycles-soft AO, grain 0.014, vignette 0.07

~~~text
Make a 75-second narrated 3D reconstruction of [EVENT: the night a loaded river ferry ran aground in thick fog] at [PLACE: a real river port, give its latitude and longitude].
Look: bright clay tabletop. Seamless grey room #dadad6, matte clay #f2f1ee / #dcdbd6 / #bdbcb6 (roughness 0.88), dark parts #25282c, water #a9b8c4. Warm white key #fffcf6 from upper right front, ambient occlusion 0.5 m for depth. No bloom, no colour fringe, grain 0.014, vignette 0.07. Camera FOV 32 deg (about 40 mm).
Scene / Shots: Shot 1: satellite zoom down onto a real OpenStreetMap map with free elevation relief (1.6x), buildings 2x. Shot 2: the vessel (a credited CC0 or CC-BY model in clay) on its real route, route line on the same curve. Shots 3 to 7: close reconstructions of the key moments with faceless jointed mannequins (crew = extras #b9b2a6, the pilot = main #e8742a glossy), hands on the wheel, feet planted. One public-domain photo from Wikimedia Commons in a white print frame on the empty right third. Last shot: a closing headline with sources. A shot every 4 to 8 s.
Motion: eased; pushes at least 2.5 s, orbits 4 s, under 20 deg/s; hard cuts or a 0.4 s dip through grey, never a dissolve.
Words on screen: black name tags (Inter 800 24 px) on 2 px leader lines to the subject, a bottom-left timecard with a #2f6fd6 bar, 2 to 3 word captions at 86 % height, every real asset credited.
Sound: narrator about 155 wpm, water bed at -30 dB, one thud on the grounding frame, -14 LUFS.
Checks: show me one test frame at 2.0 s and one in the busiest people shot before rendering.
~~~

### P18 Dark investigation documentary

- Makes: a complete investigation-look documentary on any topic with mannequin dioramas, archive, documents and a network grid
- Route: three.js
- Settings: 1920x1080, 30 fps, 180 s, 2x supersampled, investigation look, median shot 2.3 s

~~~text
Make a 3-minute dark investigative documentary about [TOPIC: how a small regional bakery chain, Halden and Pryce, grew into a national pricing scandal]. Names are invented unless I give real ones.
Look: near-black rooms #07080a, floor #24272b, glossy faceless mannequins, each role one colour for the whole film (main #e8742a, official #c9a43c, witness #3fa68c). One crimson accent #d30007 for threat or data; nothing else saturated. Every scene lit, never murky: key, fill 25 to 35 %, cool rim #a9c0e0, a warm practical #ffe2bd in frame, a light pool behind the subject. Grade: contrast 1.18, desaturate 55 %, highlights capped at 0.9, vignette 0.38, grain 0.03, light bloom only above 0.86, depth of field only behind the subject. FOV 30 deg.
Scene / Shots: write the script first in the short arc: cold open with "It's [Month Year], [sensory detail]." (15 %), setup (15 %), the central event (20 %), a 2 s break, the turn (20 %), the reveal as the last words of a sentence (15 %), aftermath and coda (15 %). Tag every sentence ([MANNEQUIN], [DOC], [GRID], [BOARD], [MAP], [ARCHIVE]). About 16 shots per minute. Desk documents get a yellow #e6d63a highlighter on the spoken phrase; the grid gets one node per spoken noun.
Motion: cuts land one frame before their word; bursts of 0.6 to 0.8 s cuts then 3 to 19 s holds; pushes at least 2.5 s, eased; black and chapter cards only inside narration pauses.
Words on screen: 48 px lower thirds at first appearance, place and date tags, text held 1.5 s after it settles, no coloured glow, no red stamps.
Sound: narrator about 175 wpm, dark ambient bed ducked under the voice, no effects.
Checks: show me frames at 2.0 s and at the first mannequin shot before rendering, with each frame's mean brightness (at least 45 of 255).
~~~

### P19 Mountain pass terrain flyover

- Makes: an 8 s establishing shot over real relief with a route that draws on
- Route: three.js (Blender also fine)
- Settings: 1920x1080, 30 fps, 8 s, 2x supersampled, bright clay map, vScale 1.6

~~~text
Make an 8-second establishing map shot of [PLACE: a real mountain pass, give its latitude and longitude] for a reconstruction of [EVENT: a winter mail convoy caught by an avalanche].
Look: bright clay map table. Fetch real elevation from free public terrain tiles (Terrarium encoding, zoom 13) over a 10 km square, smoothed about 30 m, relief 1.6x. Land #e2e1dc with a soft north-west hillshade (never clipping), water #b7c4cf with a #9eb0bf shore band, OpenStreetMap roads that existed at the time in #fafaf8 (7/6/4/3 px by class on a 4096 px texture), 8 % edge fade into #dadad6. Low raking sun #fff4e6 at 24 deg elevation from the north-west, ambient occlusion on; grain 0.014, vignette 0.07 only.
Scene / Shots: one shot. A red #d0342c route line follows the real road over the pass, drawn on with the camera, on the same arc-length curve as a small clay vehicle moving along it. A marker dot with a soft pulsing ring rests on the ground at the event site.
Motion: a flyover at 12 % of the map extent above ground, looking 38 deg down, eased in and out over the full 8 s, under 20 deg/s; the route line starts drawing at 1.0 s and reaches the marker at 6.5 s.
Words on screen: a map label pinned to the site with a dot ("[SITE NAME: Kessel Gap]", Inter 800 24 px on a black #16181b tag, mono 17 px subtitle with the date), appearing at 6.5 s and held 1.5 s; a credit line bottom-left in mono 14 px: map data OpenStreetMap contributors, ODbL; elevation AWS Terrain Tiles.
Sound: wind bed at -30 dB.
Checks: show me frames at 0.5, 4.0 and 7.5 s; confirm no modern roads appear and the route line sits on the ground, not floating.
~~~

### P20 Seated caller desk diorama

- Makes: a 6 s mannequin scene of a person taking a phone call at a desk, hands on real contacts
- Route: either (better: Blender MCP for the hand contacts)
- Settings: 1920x1080, 30 fps, 6 s, investigation look, glossy finish, DOF behind subject

~~~text
Make a 6-second dark diorama shot: [WHO: an invented night-shift dispatcher, Mara Quill] sits at a desk and picks up a ringing desk phone handset on the word [CUE WORD: "answered"].
Look: investigation look. Near-black void #07080a, floor #24272b, a lit set: desk 140x75x70 cm, office chair (46 cm seat), monitor, a desk lamp as the warm practical (#ffe2bd), a pool of light on the wall behind her. Faceless jointed female mannequin 1.68 m, glossy porcelain finish, body in her role colour [COLOUR: witness green #3fa68c] with darker joints. Key light 40 deg off the camera axis and 25 deg up, fill 30 % of key, cool rim #a9c0e0 at 90 % of key from behind. Grade: contrast 1.18, desaturate 55 %, cap 0.9, vignette 0.35, grain 0.03. Focus on her hand and head; blur only the wall.
Scene / Shots: she sits fitted to the chair (thighs on the seat, back just off the backrest, soles on the floor), hands resting on the keyboard 2 to 3 mm above the keys. Her right hand reaches 0.5 s before the cue, lifts the handset in a 6 cm arc to her ear; wrist within 2 cm of the grip, fingers touching, nothing through the desk; handset parented to the hand from contact.
Motion: camera starts at MS from 20 deg to her left at eye height, FOV 30, and dollies in to MCU over 3.5 s, eased, holding 1.5 s at the end.
Words on screen: a lower third at lower left at 1.0 s: her invented name 48 px in #e1e7e7 and her role in mono, held 3 s after it decodes.
Sound: none beyond the voice.
Checks: show me three stills 0.3 s apart around the pick-up and report the wrist-to-grip distance.
~~~

### P21 Tabletop photo evidence beat

- Makes: a 7 s bright clay shot of a clay scale model with a real archive photo in a print frame and a name tag
- Route: three.js
- Settings: 1920x1080, 30 fps, 7 s, bright clay look, print frame right third

~~~text
Make a 7-second bright clay shot that pairs a clay scale model with a real archive photograph, for [EVENT: the opening day of a long-demolished timber footbridge].
Look: seamless light grey room #dadad6, matte clay #f2f1ee with darker clay #bdbcb6 for the deck and #25282c for railings, ambient occlusion for depth, warm white key from upper right front, soft shadow edges. No bloom, no contrast curve, grain 0.014, vignette 0.07. FOV 30 deg.
Scene / Shots: the bridge as a procedural clay model built to its real span and width from the sources, standing on a strip of clay riverbank, with three faceless matte mannequins (extras #b9b2a6, 1.80 / 1.68 m) walking across at 1.2 m/s, feet planted, 0.95 m apart. A public-domain or CC-BY Commons photo of the real bridge sits in a white print frame (#fbfbfa, 14 px border, soft shadow) 520 px wide in the empty right third, rising in 22 px at 1.5 s; caption Inter 800 19 px, credit mono 14 px.
Motion: a slow arc of 20 deg around the model over 6 s, eased, starting from a 30 deg high angle; never pass behind the print.
Words on screen: a black name tag "[NAME: ASHFORD LANE FOOTBRIDGE]" with a 2 px leader to a dot on the deck at 3.0 s, kept in empty space left of the model and 40 px inside the frame; nothing covers a walker.
Sound: soft outdoor wind bed at -30 dB, no other effects.
Checks: show me frames at 1.0, 3.5 and 6.5 s; confirm the photo is never magnified above 1.5x and the credit is legible.
~~~

### P22 Vertical dark route map

- Makes: a 10 s 9:16 dark map shot showing a journey between two real places with a date tag
- Route: three.js
- Settings: 1080x1920, 30 fps, 10 s, investigation look, dark map, portrait lens 1.45x

~~~text
Make a 10-second vertical (1080x1920) dark map shot that follows [JOURNEY: a delivery truck's overnight drive between two real towns, give both latitude and longitude].
Look: investigation look map. Real relief from free terrain tiles, smoothed, exaggerated 1.6x; land #2a2c30, water #10161d with a #1c2731 shore band, real OpenStreetMap roads in #787c82, background #07080a with an 8 % edge fade. Low warm raking sun #ffdcb4 at 22 deg elevation so the relief reads; fog only far past the frame. One crimson accent #d30007. Grade: contrast 1.18, desaturate 55 %, cap 0.9, vignette 0.35, grain 0.03; no depth of field.
Scene / Shots: frame the route running up the screen (start low, end high). A crimson line with a glowing head draws along the real road on one arc-length curve; crimson marker dots with soft rings rest on the ground at both towns. Keep it all in the centre column, clear of the top 190 px and bottom 400 px.
Motion: top-down descend from the whole route to 30 % of it with a 25 deg turn, eased over the full 10 s; the line starts at 1.0 s and arrives at 8.0 s.
Words on screen: a place and date tag "[PLACE+DATE: NORTH ROAD, MARCH 1987]" in #e1e7e7, 34 px, unscrambling in 0.4 s at 0.5 s and held 2.8 s, inside the safe area; a second tag at the end town at 8.0 s held to the end; 2 to 3 word captions at 62 % height with the active word in #d30007; credit line in mono 16 px: OpenStreetMap contributors, ODbL; AWS Terrain Tiles.
Sound: dark ambient bed under the voice, no sound effects.
Checks: show me frames at 1.0, 5.0 and 9.5 s at full 1080x1920; confirm frame mean brightness is at least 45 of 255 and every tag is inside the safe area.
~~~

## Low poly shorts (game-capture people, one shot per clause)

### P23 Whole vertical low-poly short

- Makes: a complete 9:16 narrated low-poly game-capture short, one shot per clause
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, about 40 s, internal 320x568 (Bright) or 270x480 (Moody), sharpen 0.28 / 0.75, fringe 0.35 / 1.0

~~~text
Make a 40 second vertical (1080x1920, 30 fps) low-poly 3D short about [TOPIC: why a hotel in the desert keeps every clock stopped at 4:10]. Look: [LOOK: Moody].
Look: a capture from a modern low-poly game. Draw the 3D at 270x480 (Moody) or 320x568 (Bright), scale it up bilinear, sharpen (unsharp 0.75 Moody / 0.28 Bright, visible 1 px halos), red-blue edge fringe about 1 px at centre and 3 px at corners (Moody) or a third of that (Bright), bloom on lamps and screens only, vignette 0.5 in Moody. Moody: near-black rooms #070408, one warm key #ffc98a above and in front of the subject, blue rim #4a6fb0, glowing lamps #ffc070, soft shadows. Bright: flat daylight, sky #659dda, no shadows, saturated colours.
Scene / Shots: write a 130 word script at 3.3 words per second, hook in the first sentence, 3 to 6 concrete steps, one number that grows, a dry ending that loops into the first line. Split it at every clause: one clause = one shot of 1.2 to 2.5 s (about 24 shots a minute Moody, 30 Bright). Each shot is a literal picture of its clause. Cast: one invented protagonist (rigged CC0 low-poly person, drawn face) in a dark green suit #1d3a2a plus 2 roles. Sets: a hotel lobby, an office, a street; abstract beats go to a black void with one object and a label.
Motion: people always act (talk, point, type, sit, fall); feet never slide; the camera always moves (push-in 5 percent per second, dutch 16 degrees on inserts, a 0.33 s pull-out once). 85 percent hard cuts, one white flash at 70 percent on the twist.
Words on screen: captions Inter 800 50 px white with 7 px black outline at 75 percent height, 2 to 5 words (Bright: Inter 700 46 px yellow #f0f000 lowercase at 67.5 percent, 2 to 4 words). Every number from the voice appears once as an 8-bit pixel banner, white on red #e8231d, 70 px tall, next to its object.
Sound: voice on top, effects only on picture events, no music, -14 LUFS.
Checks: show me one test frame at 2.0 s and a 12-frame sheet before rendering.
~~~

### P24 Moody casino number banner

- Makes: one 3 s Moody shot where an 8-bit banner number pops next to a slot cabinet
- Route: three.js
- Settings: 1080x1920, 30 fps, 3 s, internal 270x480, sharpen 0.75, fringe 1.0, bloom 0.4, vignette 0.5

~~~text
Make a 3 second vertical shot (1080x1920, 30 fps) for the line [LINE: "and the machine had eaten 9,400 dollars"].
Look: low-poly game capture, Moody. Render at 270x480, upscale bilinear, unsharp 0.75 so edges halo, red-blue fringe 1 px at centre rising to 3 px at the corners, bloom threshold 0.82 at 0.4 on the cabinet screen only, vignette 0.5. Room near-black #070408 with fog #06080f, carpet in dark red, rows of upright slot cabinets 1.9 m tall with glowing reels. One warm spot #ffc98a, cone 44 degrees, 3 m above the player; blue rim #4a6fb0 from behind left.
Scene: an invented gambler, 1.78 m, grey hoodie #3b3f4a, drawn face, stands 0.9 m in front of a cabinet called "LUCKY OASIS" (original name), right hand pressing the button.
Shots: camera at 42 degrees vertical FOV, low three-quarter angle from the cabinet side so the face and the screen both read, slow push-in 5 percent per second, eased.
Motion: press clip from 0.0 s, the expression changes from neutral to shocked exactly on the word "9,400". The reels stop one after another at 0.6, 0.9 and 1.5 s (the last one crawls).
Words on screen: on "9,400" an 8-bit banner "-$9,400" pops beside the cabinet (not on the face, not below 70 percent height): original 5x7 pixel font, 70 px tall, white letters on a red #e8231d bar with a 35 percent darker shadow bar offset one font pixel, pops in 0.25 s with a slight overshoot, floats 4 px. Captions Inter 800 50 px white, 7 px black outline, at 75 percent height.
Sound: button click at 0.1 s, reel ticks, a low thud on the banner.
Checks: show me frames at 0.5, 1.6 and 2.8 s; the banner must be fully inside the frame and off the face.
~~~

### P25 Bright clinic walk and track

- Makes: a 4 s Bright tracking shot of a nurse walking a hospital corridor with a callout counter
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 4 s, internal 320x568, sharpen 0.28, fringe 0.35, no shadows, no vignette

~~~text
Make a 4 second vertical shot (1080x1920, 30 fps) for the line [LINE: "she walked eleven kilometres every single shift"].
Look: low-poly game capture, Bright. Render at 320x568, upscale bilinear, light unsharp 0.28, faint red-blue fringe, bloom 0.18 above 0.88 brightness only, no vignette, no shadows. Flat daylight: hemisphere light sky #dcebf9 over ground #8c8a62 at high strength plus one soft sun #fff3e0 from high front right. Walls pale mint #cfe7dc, floor light grey tiles, window light, saturated accents.
Scene: a hospital corridor 2.4 m wide and 18 m long, closed ceiling with panel lights, beds and a drip stand along the left wall, a door sign "WARD 7" on the right wall, two extras in the background. The nurse: invented, 1.68 m, teal scrubs #4fa3a5, dark bun, drawn face with a tired smile.
Shots: tracking camera beside her at hip height 0.6 m, 3 m to her side, vertical FOV 56 degrees, moving with her; keep her head in the upper third.
Motion: she walks 6 m along the corridor at the walk clip's own speed (about 2 steps a second, feet planted, no sliding); at 3.0 s she glances at the camera.
Words on screen: a yellow #ffd21a number callout "11 KM", Inter 800 110 px with a thick black outline and drop shadow, follows a point 0.4 m above her head from 1.0 s, pops in over 0.25 s. Captions: Inter 700 46 px, lowercase, yellow #f0f000 with a 5.5 px black outline, centred at 67.5 percent height, 2 to 4 words per caption.
Sound: soft footsteps on tile, a pop on the callout, no music.
Checks: show me frames at 0.5, 2.0 and 3.5 s and three frames 0.1 s apart at 2.0 s to prove the feet do not slide.
~~~

### P26 Lab void explainer orbit

- Makes: a 3.5 s symbolic void shot, one object orbiting with a pixel label
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 3.5 s, internal 320x568, Bright post, teal void

~~~text
Make a 3.5 second vertical shot (1080x1920, 30 fps) for the line [LINE: "because one gram of the crystal holds a whole battery"].
Look: low-poly game capture, Bright. Render at 320x568, upscale bilinear, unsharp 0.28, faint red-blue fringe, bloom 0.18 on the glowing object only, no vignette.
Scene: an abstract void. Flat teal #34808d floor and backdrop that meet with no visible horizon line, haze to the same teal. In the centre on a small dark grey pedestal (0.4 m tall, 0.5 m wide) floats one faceted low-poly crystal, 0.3 m tall, 12 facets, colour #6fe3ff with a soft self-glow, turning 30 degrees per second. Beside it a small invented battery shape, 0.25 m, yellow #f2c200 with black stripes, so the comparison is clear. Nothing else in the frame. Light: hemisphere white over #445566 plus one white key from front right.
Shots: orbit camera at 10 degrees per second around the crystal at 1.6 m distance, vertical FOV 50 degrees, slightly high (0.45 m above the crystal), crystal at 40 percent of frame height, slow push of 5 percent per second at the same time.
Motion: on the word "battery" the battery pops up from the pedestal edge with a 0.25 s overshoot.
Words on screen: a pixel-font label "1 G = 1 BATTERY" in the original 5x7 pixel font, 56 px tall, green #36e24a with dark green outline #04210a, placed above the crystal, never in the lower third. Captions Inter 700 46 px, lowercase, yellow #f0f000, 5.5 px black outline, at 67.5 percent height.
Sound: a soft riser under the orbit, a blip on the label, a pop on the battery.
Checks: show me a frame at 2.0 s and confirm the label is at least 26 px tall and not cut by the frame edge.
~~~

### P27 Office dutch insert pull-out

- Makes: a 2.5 s office insert of a monitor that snaps out to the wide room
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 2.5 s, internal 270x480, Moody post, 10-frame pull-out

~~~text
Make a 2.5 second vertical shot (1080x1920, 30 fps) for the line [LINE: "the spreadsheet said they had lost four hundred customers"].
Look: low-poly game capture, Moody. Render at 270x480, upscale bilinear, strong unsharp 0.75 with visible halos, red-blue edge fringe about 1 px rising to 3 px in the corners, bloom 0.4 above 0.82 on the monitor screen and the desk lamp only, vignette 0.5. Office at night: near-black walls #0a192f, warm desk lamp #ffc070 glowing, one warm key #ffc98a on the worker, blue rim #4a6fb0, soft shadows, fog #06080f.
Scene: an open-plan office, 8 x 8 m closed room with a 3 m ceiling, four desks with dark monitors, one lit monitor showing an invented spreadsheet app "LEDGERLY" with a red falling line chart and the cell "-400" in red #e8231d. At that desk sits an invented manager, 1.80 m, navy suit #1d2230, loosened tie, drawn face, hands on head.
Shots: the shot opens as a macro insert on the monitor (vertical FOV 50 degrees, camera 0.45 m from the screen, 14 degree dutch roll, slow push). At 1.2 s the camera pulls out in 10 frames (0.33 s, eased) to a wide of the room at 42 degrees FOV, level, with the manager at 45 percent of frame height. Hold and keep a gentle push to the end.
Motion: the manager plays a hands-on-head despair loop from 1.2 s, expression worried, then crying on "lost".
Words on screen: no callout (the number is on the screen). Captions Inter 800 50 px, white, 7 px black outline with a soft shadow, at 75 percent height, 2 to 5 words.
Sound: a whoosh on the pull-out, a low thud on "lost", quiet keyboard typing from another desk at -30 dB.
Checks: show me frames at 0.6, 1.4 and 2.3 s; the screen must not blow out to white.
~~~

## 3D cartoon shorts (three.js)

### P28 Whole cartoon explainer short

- Makes: a complete 40 s vertical 3D cartoon explainer with a big-headed hero, dense sets, captions and sound effects
- Route: three.js
- Settings: 1080x1920, 30 fps, 40 s, full-size render, Cinema look (DOF aperture 0.12, bloom 0.32, vignette 0.28, grain 0.006)

~~~text
Make a 40 second vertical 3D cartoon explainer short about [TOPIC: why bread goes stale faster in the fridge], told to "you".
Look: 1080x1920, 30 fps. Big-headed cartoon characters built from primitives: head sphere radius 0.245 m sitting on a bean torso 0.6 m tall, no neck, stick limbs 0.023 m thick, mitten hands, tiny rounded shoes, 1.63 m tall. Faces are ink drawings (#2a1d17) painted on the head that swap instantly, never morph, never lip-sync. Warm ink outlines 4 to 14 px, saturated colours, the hero in a teal #2f9c95 hoodie against warm sets. Cinema look: background melting into bokeh in close-ups, bloom 0.32 on lamps, vignette 0.28, faint grain.
Scene / Shots: write a 140 to 155 word script at about 215 words a minute: a hook in the first sentence, one analogy built as a real place, 3 to 5 numbers each in its own clause, an ending that loops into the first shot. One sentence = one shot (10 to 13 shots), a beat every 1.1 to 1.5 s. Every interior: 12+ story props, three depth layers, 2 glowing practicals, one always-moving thing; one original deadpan joke sign of 4 words or fewer.
Motion: gestures land 4 frames before the stressed word, faces fully on 2 frames before it, holds dead still with no breathing. The camera never stops: creep 6 % a second, 10 % reaction pushes, accelerating into every 6-frame dissolve. Every spoken number changes an object on its word.
Words on screen: 1 to 2 white words, heavy sans 72 px, black stroke 14 px, centred at 70.5 % of the height; no face between 66 and 76 %.
Sound: 12 to 20 effects a minute on visible events (3 to 5 in the first 6 s), no music, mix about -14 LUFS.
Checks: show me the storyboard table and one test frame at 2.0 s before rendering, then a 12-frame contact sheet.
~~~

### P29 Counter-top two-character dialogue

- Makes: a 7 s two-shot where a shop owner answers the hero across a counter with one quoted line
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 7 s, full-size render, Cinema look, 22 deg tele FOV over a blurred foreground

~~~text
Make a 7 second vertical 3D cartoon dialogue shot: the hero shows a broken umbrella to a repair-shop owner, who answers with one short quoted line.
Look: 1080x1920, 30 fps. Two big-headed cartoon characters (head radius 0.245 m, bean torso, no neck, stick limbs, mitten hands). Hero: teal #2f9c95 tee, navy #2b3a52 trousers. Owner: round body (hips 0.232 m, short 0.5 m legs), mustard #f6c945 apron over a cream #f6ecd9 shirt, round glasses. Faces are ink drawings on the heads (white eye ovals 41x45 px with 28 px pupils on a 512 px face). Interior light: warm key #ffd9a8 from the window, cool fill #9fb4e8, warm rim #ffe6c0. Cinema look: depth of field, bloom on the desk lamp, vignette 0.28.
Scene / Shots: an original shop, "Drip and Mend": a 0.92 m counter with the open umbrella on it, a tool wall, a glowing desk lamp, jars of springs, 12+ props. The two stand within 1.2 m, staggered in depth (owner nearer the lens), both three-quarters to the camera. 22 deg FOV from behind a blurred stack of umbrella handles; both pairs of eyes at 30 to 40 % of the height.
Motion: the hero points at the umbrella, the gesture landing 4 frames before "this"; at 2.4 s the owner swaps to skeptical; at 3.2 s he says "Wind wins, every time." (only his mouth moves, 3 mouth shapes); at 5.0 s the hero swaps to a deadpan held 30 frames, then a nod. Rack focus to the owner over 5 frames on his line; slow creep.
Words on screen: 1 to 2 white words, 72 px heavy sans, black stroke, centred at 70.5 %; both faces above 66 %.
Sound: a click as the umbrella opens, a small ding on the bell.
Checks: show me a test frame at 3.3 s and 6 consecutive frames around the point before rendering.
~~~

### P30 Reaction close-up gag

- Makes: a 4 s close-up where the hero's deadpan snaps to ring eyes on the punchline with a gag punch-in
- Route: three.js
- Settings: 1080x1920, 30 fps, 4 s, full-size render, Cinema look, 34 deg FOV, DOF aperture 0.12

~~~text
Make a 4 second vertical 3D cartoon reaction close-up: the hero reads a parking ticket and the amount makes the face snap.
Look: 1080x1920, 30 fps. Big-headed hero (head sphere radius 0.245 m, no neck, light skin #f1d3b3, brown hair cap #5b3a24, orange #f08a2a raincoat). The face is an ink drawing on the head that swaps instantly: first a bored deadpan (half-lid eyes 43x29 px, flat low brows, flat 50 px mouth, on a 512 px face), then shocked rings (eye whites 44x63, pupils shrunk to 8 px, brows high, O mouth). Night street: moonlight key #a8c4ff, blue fill #3c4f9a, cyan rim #9fd8ff, a magenta shop sign glowing behind, wet ground reflecting it. Cinema look: background bokeh about 15 px, bloom 0.32 on the sign, vignette 0.28.
Scene / Shots: MCU (head 40 % of the frame width, head centre 36 % from the top), the ticket held up in both mitten hands at the bottom of the frame, its big printed amount original: "TOWN OF BRELL 380".
Motion: 0 to 1.6 s the deadpan holds dead still, one blink at 0.9 s (3 frames). From 1.6 s a gag punch-in MCU to CU (+15 %, 12 frames, ease in-out) that ENDS exactly on the swap at 2.0 s; the shocked face pops in at 85 % size for 1 frame, the head tips 6 deg; a sweat drop appears 10 frames later and holds 35. A 10 % reaction push starts 5 frames after the swap; the creep runs to the end. Eyes stay above 66 % of the height on the last frame.
Words on screen: 1 to 2 white words, 72 px, black stroke 14 px, centred at 70.5 %.
Sound: a pop on the swap frame, quiet rain underneath.
Checks: show me frames at 1.9, 2.0 and 2.1 s and the last frame before rendering.
~~~

### P31 Number lands on word

- Makes: a 6 s shot where a wall counter rolls and lands exactly on a spoken number while the hero reacts
- Route: three.js
- Settings: 1920x1080, 30 fps, 6 s, full-size render, Clean look (DOF amount 0.45, bloom 0.20, vignette 0.12, no grain)

~~~text
Make a 6 second landscape 3D cartoon shot where a number becomes an object, on the line "a dripping tap wastes fifteen litres a day".
Look: 1920x1080, 30 fps, Clean look: bright and flat, light depth of field, bloom 0.20 only on screens and lamps, vignette 0.12, no grain. Big-headed hero (head radius 0.245 m on a bean torso, stick limbs, mitten hands) in a green #5fae4a cardigan. Morning kitchen: key #ffd9a8 from a window on the left, fill #9fb4e8, rim #ffe6c0, soft shadows, wood #a46a3c cabinets, cream #f6ecd9 tiles, ink outlines #2a1d17.
Scene / Shots: MS of the hero by the sink with a dripping tap; on the tiled wall a chunky original LED meter labelled "DRIP-O-METER" with red seven-segment digits. 12+ props (kettle, dish rack, mugs, spice jars, calendar, radio, fridge with notes). A blurred plant in the near foreground. Joke note on the fridge: "PLEASE STOP. LOVE, SINK".
Motion: the counter rolls from 0, starting 0.7 s before "fifteen", in accelerating per-frame steps with two 1-frame holds, and lands on 15 exactly at the start of "fifteen", flashing 8 frames. The hero's pupils go to it first, the head 2 frames later; surprised rings 2 frames before "fifteen", then annoyed with crossed arms on "day" (gesture landing 4 frames early). A 10 % push toward the meter starts within 3 frames of "fifteen", then a creep, then an accelerating exit into a dissolve.
Words on screen: 1 to 2 white words, 86 px heavy sans, black stroke, centred at 80 % of the height.
Sound: a tick under the roll, a ding on the landing, one soft drip per second.
Checks: show me the frame on "fifteen" and the one 2 frames before it, before rendering.
~~~

### P32 Dive into the machine

- Makes: a 9 s travelling shot that pushes into a vending machine, flies through its opening panel and settles on the part that decides
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 9 s, full-size render, Cinema look, 40 deg then 60 deg FOV, 9-frame zoom transition

~~~text
Make a 9 second vertical 3D cartoon travelling shot for the line "Your coin drops in, rolls past a little gate, and the gate decides."
Look: 1080x1920, 30 fps. Big-headed hero (head radius 0.245 m, bean torso, stick limbs, mitten hands) in a purple #7a4fc4 jacket. An original chunky vending machine "SNAKKO", 1.85 m, glowing front, rounded edges, ink outlines #2a1d17. Night hallway: cool fill #3c4f9a, the machine as the warm key. Cinema look: depth of field, bloom 0.32 on the glow, vignette 0.28, faint grain.
Scene / Shots: 0 to 2.5 s, MS of the hero glaring at the machine (angry face: brows 25 deg down, tooth-grid mouth), coin in the right hand; it goes in on "drops". 2.5 to 3.3 s, the camera dives at the slot with an accelerating push (ease in-cubic) while the front panel swings open toward the lens in 4 frames; a 9-frame zoom-through at full speed. 3.3 to 9 s, inside, built as a tiny lit factory at 60 deg FOV: a brass ramp, turning gears, a gate with a small ink face, a sign "TOO LIGHT? BYE". The coin, with a worried face, rolls and spins down the ramp; the camera rides alongside and decelerates; the gate swaps to smug 2 frames before "decides" and its arm flips.
Motion: holds dead still, no camera stops.
Words on screen: 1 to 2 white words, 72 px heavy sans, black stroke 14 px, centred at 70.5 %; the gate's face above 66 % of the height.
Sound: a click as the coin goes in, a whoosh on the dive, a thud when the gate flips.
Checks: show me 6 consecutive frames around the panel opening and one frame at 7.0 s before rendering.
~~~

## 3D cartoon shorts (Blender)

### P33 Whole cartoon short

- Makes: a complete 40 to 45 s vertical 3D cartoon short with narration, lip-synced quotes and captions
- Route: Blender MCP (three.js fallback: S07)
- Settings: 1080x1920, 30 fps, ~42 s, EEVEE 48 samples, Standard view, DOF on, motion blur 0.3

~~~text
Make a 42-second vertical 3D cartoon short in Blender about [TOPIC: why a small-town lighthouse keeper kept a second, secret lamp]. Write a narration of about 110 words with two short quoted lines, voice it, time every word.
Look: original big-headed toon characters from primitives: white ball heads 0.48 m wide (#f4f3ef) with drawn soft grey faces that change on the words, coloured bean torsos, black noodle limbs #14100c, ball hands, coloured shoes on dark soles, near-black ink outlines about 7 px. EEVEE, Standard colour management, soft cel shading (diffuse lifted with gamma 0.62, AO 0.35 m), soft area shadows, depth of field on the speaking head (f/2.2 to 2.4 close, f/5 to 7 wide), motion blur shutter 0.3. Grade: bloom 0.5, saturation 1.2, light grain.
Scene / Shots: two sets: a cluttered lamp room by day (warm sun panes on the floor, key 900 W #fff0dc) and the same room at night (bright blue-violet, moon #7ea6ff, one warm lantern #ffa24a). Shelves full, painted walls with wear, one foreground object per shot. Three characters, one strong shirt colour each (#1e6a6a, #8c2f2a, #c08a1e). About 20 framings: wides 18 to 24 mm, MCUs 30 to 35 mm, one top-down insert.
Motion: the camera flies between framings in 16 to 20 frames with an in-out ease, lands 0 to 3 frames before its word, creeps 0.19 % per frame in holds, pushes into the set change, 10-frame dissolve on the time jump. Faces change on the stressed word, gestures 3 to 5 frames earlier, heads turned 15 to 20 degrees.
Words on screen: 1 to 3 word captions, heavy white sans 74 px, dark outline, 70 % down the frame, small pop.
Sound: warm narrator about 160 words per minute, sparse soft SFX (whoosh on long flights, pop on face takes), no music, about -14 LUFS.
Checks: show me the cast lineup, then test frames at 2.0 s and in the night set before the full render; confirm no limb inside any object and no floating sitter.
~~~

### P34 Two on a bench

- Makes: a 7 s seated two-character dialogue beat with lip-sync and one reaction take
- Route: Blender MCP
- Settings: 1080x1920, 30 fps, 7 s, 48 samples, 24 mm then 35 mm, f/4 then f/2.4, shutter 0.3

~~~text
Make a 7-second vertical 3D cartoon shot in Blender: two original toon characters sit side by side on a low wooden bus-stop bench at dusk; one says a line that surprises the other.
Look: white ball heads 0.48 m wide (#f4f3ef) with drawn grey faces, bean torsos (left: plum #5a3f7a cardigan, grey bun; right: mustard #c08a1e raincoat, dark brown hair #2e180b), black noodle limbs, ball hands, coloured shoes, ink outlines about 7 px. EEVEE, Standard view, soft cel light, AO contact shading. Dusk: low warm sun #ffc890 from screen left at 14 degrees, cool fill #8aa0e0 at 40 % of it, a rim from behind, the shelter's tube light 60 W #e6f4ff overhead. Background: a timetable board, a bin, a lamp post, soft out-of-focus shopfronts with invented signs.
Scene / Shots: bench seat 0.34 m high, 0.4 m deep (these characters have 0.42 m legs). Each root 5 cm behind its seat spot, hips exactly on the seat top, thighs flat, knees 6 cm past the front edge, shins down, feet flat on the pavement. Framing 1 (0.0 s): two-shot MS at 24 mm, f/4, 15 degrees right of centre, both faces visible. Framing 2 (4.2 s): MCU on the listener, 35 mm, f/2.4, 18-frame flight.
Motion: she turns her head 20 degrees to him and says [LINE: "I sold the house. Yesterday."], lip-synced on twos with a small nod on the stressed word. On "Yesterday" he blinks, then does a surprised take (head squash 10 % for 2 frames, stretch, settle by frame 11), ring eyes. Hands rest on laps, never inside the thighs. Camera creeps 0.19 % per frame in holds.
Words on screen: the quoted line in 1 to 3 word captions, white heavy sans 74 px, dark outline, 70 % height.
Sound: her voice warm and dry, distant bus hiss, a soft pop on the take.
Checks: render 1.0 s and 4.8 s first; run a contact check for legs inside the bench and hips floating over 5 cm; show me before the full shot.
~~~

### P35 Night laundromat interior

- Makes: a 9 s lit night interior with a slow truck, practical lights and a lonely character
- Route: Blender MCP
- Settings: 1080x1920, 30 fps, 9 s, 48 samples, 20 mm then 40 mm, f/5 then f/2.4, world #1c1f4a 0.8

~~~text
Make a 9-second vertical 3D cartoon shot in Blender: a 24-hour laundromat at 2 a.m., one original toon character waits alone on a plastic chair while a single dryer spins.
Look: white ball head 0.48 m wide (#f4f3ef) with a drawn grey face, teal #1e6a6a hoodie, black noodle limbs, ball hands, grey slippers on dark soles, near-black ink outlines about 7 px. EEVEE, Standard colour management, soft cel shading, AO, soft shadows, motion blur 0.3. The night is blue-violet and BRIGHT, not realistic: world #1c1f4a at 0.8, blue ceiling fills totalling about 3000 W (#6a78e0). Practicals carry the key: tube panels (two of three on, AREA 1.6 m #e6f4ff, 400 W each), the dryer window glowing #ffb466 with an 80 W point inside, a vending machine glowing #5ee0ff, a neon OPEN sign at emission 1.3. A big street window with a real hole: wet street, one passing car light.
Scene / Shots: a 6 x 4 x 2.7 m room, all four walls: 8 washers, 4 dryers, a folding table with a basket and a lost sock, a notice board with invented flyers, a coin changer, a mop bucket as foreground object. Plastic chairs with 0.34 m seats, hips on the seat top. Framing 1 (0.0 s): wide at 20 mm, f/5, eye 1.4 m high, trucking 1.2 m right over 4 s. Framing 2 (5.0 s): long-lens CU at 40 mm, f/2.4, the dryer window a soft orange disc behind the head.
Motion: the drum turns once per 1.5 s; the character's eyes follow it, one slow blink at 3.0 s, a sleepy face at 6.5 s; breathing only, no idle wobble.
Words on screen: none, or [CAPTION: "Two a.m. Again."] in heavy white sans 74 px with dark outline at 70 % height.
Sound: dryer hum, a coin drop at 2.2 s, distant rain, no music.
Checks: render 1.0 s and 6.0 s at 40 % size first; the wide must read bright at phone size; no shadow warnings in the log.
~~~

### P36 Doorway entrance reveal

- Makes: a 6 s entrance: a character walks in through a real door, the camera flies from a wide to an MCU on the word
- Route: Blender MCP
- Settings: 1080x1920 or 1920x1080, 30 fps, 6 s, 48 samples, 18 mm then 32 mm, f/5 then f/2.2

~~~text
Make a 6-second 3D cartoon shot in Blender, [FORMAT: vertical 1080x1920], of an original toon baker bursting into a small bakery kitchen with big news, landing on the word [WORD: "gone"] at 4.0 s.
Look: white ball head 0.48 m wide (#f4f3ef) with a drawn soft grey face, brick red #8c2f2a apron over a cream shirt, a chef cap (cylinder plus puffed sphere), black noodle limbs, ball hands, dark shoes, near-black ink outlines about 7 px. EEVEE, Standard view, soft cel shading (gamma 0.62), AO 0.35 m. Morning: sun 3.5 #ffe2b0 through a real window hole at 35 degrees making pane shapes on the floury floor; fill 360 W #c8d8ff; rim 320 W #e8f0ff; oven glow 80 W #ffa24a. Dense dressing: loaf racks, flour sacks, a scale, hanging pans, a chalkboard with invented prices, a calendar, a blurred foreground rolling pin.
Scene / Shots: a real 0.9 x 2.0 m door opening; the leaf swings open over 8 frames as he enters, starting 0.12 m behind it on frame 1. Framing 1 (0.0 s): wide 18 mm, f/5, eye 1.3 m high, door on the left third. He walks 1.6 m to the counter in 1.3 s (stride 0.34 m, bob 0.07 m, arms opposite legs, 0.45 m from furniture). Framing 2 lands at 3.95 s: MCU 32 mm, f/2.2, focus on his head, 18-frame in-out flight; the lens changes in the hold, not mid-flight.
Motion: hands up and wide (0.42 m out, 0.14 m forward, 0.8 m above the hips) with a 3-frame anticipation 4 frames before the word; a shocked take ON the word, brows over the hairline; creep 0.19 % per frame.
Words on screen: 1 to 3 word captions, heavy white sans 74 px, dark outline, 70 % height (82 % if wide).
Sound: door bang, quick footsteps, a soft whoosh under the flight, his shout lip-synced.
Checks: show 0.3 s, 2.0 s and 4.1 s first; the camera never ends inside the door leaf, arms never pass through the counter.
~~~

## Stick stories ("What if you..." silhouette stories)

### P37 What-if face memory film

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

### P38 Breakfast inserts with counter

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

### P39 Route across the map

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

### P40 Night street walk vertical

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

## Editorial paper collage

### P41 Whole desk-collage short

- Makes: a complete 30 s vertical editorial collage explainer
- Route: three.js
- Settings: 1080x1920, 30 fps, 30 s, theme editorial, FOV 28 deg, drift 4.5%, halftone 0.14, grain 0.045

~~~text
Make a 30 second vertical editorial paper-collage explainer about [TOPIC: why most supermarket bananas are one single variety], 1080x1920, 30 fps.
Look: a magazine page being assembled on a desk, filmed from above with a 28 degree lens. Theme editorial: paper #efe8d8 and #e3d8c1, ink #1f1d1a, accent yellow #f5c518, marker red #e2462c, sticker white #fbf7ee, grid lines #b8c4c8. Warm desk light from the upper left (key #fff0da), soft shadows under every card. Post: halftone screen 0.14 at 45 degrees, paper texture 0.3, grain 0.045, vignette 0.3, blacks lifted to warm dark grey.
Scene / Shots: one shot per sentence, 1.5 to 3.5 s each, about 12 shots. Boards rotate between graph grid, plain paper, cork and tinted newsprint, never flat colour. Each shot: one hero (a halftone printed photo from Wikimedia Commons with credits, or a cut-out drawn in code) in the middle 60% of the frame, 1 to 3 supporting pieces, pins, tape or a paperclip. Stay inside x -4 to +4.
Motion: the hero is on the board at each shot's first frame; secondary pieces drop (0.42 s) or pop (0.38 s) on their spoken words. The camera always creeps in 4.5% and eases to new elements. Transitions rotate: slide-left, slide-up, rack focus, slide-right, push-through, paper wipe; slides cut at peak speed with motion blur.
Words on screen: one text animation at a time: numbers in League Gothic rolling like an odometer, headlines in Playfair that fill yellow then settle to ink, a marker circle in red on the key number. Text in the upper or lower third, held 1.5 s after it settles. No verdict stamps.
Sound: paper drops, pops, marker squeaks, whooshes on slides, a snap on rack focus, a plucked bed 16 dB under the voice.
Checks: show me frames at 2.0 s and a 12-frame sheet before rendering; no empty board during a transition.
~~~

### P42 Odometer stat on grid

- Makes: a 3.5 s stat shot, a huge number rolling in on an index card on graph paper
- Route: three.js
- Settings: 1080x1920, 30 fps, 3.5 s, board grid, odometer 0.9 s, zoom 1.1, drift 5%

~~~text
Make a 3.5 second vertical editorial collage shot, 1080x1920, 30 fps, showing the number [STAT: 47%] for the line [LINE: nearly half of all bananas sold are one variety].
Look: graph-grid board (paper #efe8d8, grid lines #b8c4c8 every 0.5 units), warm key light from the upper left, soft shadows. A cream index card 7.4 x 5.2 units at height 0.18 with a faint torn top edge, held by a red pushpin (#e2462c) at its top centre and a strip of masking tape at 88% opacity on one corner. Post: halftone 0.14, grain 0.045, vignette 0.3, lifted blacks.
Scene / Shots: the card and pin are present at frame 0. On the card, the number in League Gothic 2.4 units tall, ink #1f1d1a, left of centre; to its right a small Playfair italic caption [CAPTION: of all bananas sold], 0.45 units. Frame at zoom 1.1, camera centred 0.5 units above the card centre.
Motion: on the spoken number the digits roll in like a slot machine (0.9 s, digits staggered over the first half), with a tick sound. On the word [WORD: one] a red marker underline draws under the caption in 0.35 s. The camera drifts +5% zoom and 0.1 units right over the shot. Nothing else moves.
Words on screen: only this one text animation at a time; the underline starts after the roll has settled.
Sound: odometer ticks, a marker squeak, soft room tone.
Checks: show me the frame at 0.3 s (card visible, digits not yet rolled) and at 3.0 s (number readable, underline complete) before rendering.
~~~

### P43 Rack focus to cork board

- Makes: a 6 s sequence, a rack-focus change of topic into a cork board with pins and red string
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 6 s, rack focus 0.42 s, DOF 0.7, board cork, light desk

~~~text
Make a 6 second vertical editorial collage sequence, 1080x1920, 30 fps, about [TOPIC: three countries that grow most of the world's cocoa], with invented place cards only (no real logos).
Look: theme editorial, paper #efe8d8, ink #1f1d1a, yellow #f5c518, red #e2462c. Warm desk key from the upper left, soft shadows, depth of field. Post: halftone 0.14, grain 0.045, vignette 0.3.
Scene / Shots: shot A (0 to 2.2 s): a torn newspaper clipping on plain paper with a Playfair headline [HEADLINE: Where cocoa grows]; a pencil lies diagonally in the foreground at height 3, out of focus (DOF 0.7). Rack-focus transition at 2.2 s, 0.42 s: A blurs out while zooming 5%, B starts blurred at 105% and sharpens. Shot B (2.2 to 6 s): a cork board with a hand-drawn outline map card (no names inside), three index cards with country names in EB Garamond, each held by a red pushpin; red string (#b3261e, slight sag) runs from each card to a pin on the map.
Motion: B's map card is present at its first frame. The three name cards drop in on their spoken names (0.42 s each, shadow tightens), each pin pops 0.1 s after its card, then its string draws from card to map in 0.4 s. Camera drifts 4.5% and eases 0.6 units towards the last card as it lands.
Words on screen: one text animation at a time; country names readable on a phone (at least 0.45 units tall).
Sound: film-camera snap on the rack focus, paper drops, a pin click for each pin.
Checks: show me the middle of the rack focus and the last frame before rendering; nothing cut by the edge, strings never cross a card.
~~~

### P44 Archive spotlight document

- Makes: a 5 s history shot, an old document under a spotlight on a wood desk with a wax-red highlight
- Route: either (better: Blender MCP for the lamp light, three.js for speed)
- Settings: 1080x1920, 30 fps, 5 s, theme archive, spot light, duotone photo, push-in 2.5 s

~~~text
Make a 5 second vertical editorial collage shot in the archive look, 1080x1920, 30 fps, for the line [LINE: in 1854 the first ledger recorded every shipment].
Look: theme archive: dark wood board #5e4027 with visible grain, paper #e9d7b1 and #d7bd8c, ink #2a1c10, wax red #b3322a, gold #c89b3c. A warm spotlight (#ffd29a, narrow cone, very soft edge) makes a pool of light in the middle; the frame edges fall to dark. Post: halftone 0.14, grain 0.045, vignette 0.3, blacks lifted to warm dark brown, never pure black.
Scene / Shots: in the pool, an aged ledger page card 6 x 7.5 units at height 0.1 with ruled lines and invented handwritten entries; above it, a duotone printed photo (dark #2a1c10, light #e9d7b1) of [PHOTO: a 19th century harbour warehouse], a public-domain Wikimedia Commons image with credits in assets/credits.csv, with a white sticker border, held by a gold paperclip. A dark plaque tag with a gold keyline reads the year in EB Garamond.
Motion: all present at frame 0 except the plaque and highlight. The camera pushes in slowly from zoom 1.0 to 1.12 over 2.5 s with strong ease in and out, tilted 0.25 rad to show the paperclip's depth. On the spoken year the plaque pops in (0.38 s); on [WORD: every] a wax-red marker swipe highlights one ledger line from left to right in 0.4 s.
Words on screen: one animation at a time; the year at least 0.6 units tall.
Sound: a soft pop, a marker swipe, vinyl crackle under a music-box bed.
Checks: show me the first and last frame before rendering; the photo and ledger stay lit and readable.
~~~

## PS1-style low-poly film

### P45 Airport gate walk film

- Makes: a complete 50 s PS1-style low-poly film with voiceover, a small cast, pixel captions and sound
- Route: three.js
- Settings: 1920x1080, 30 fps, 50 s, internal 960x540 upscaled x2, vertex snap to whole internal pixels, 15-bit colour + Bayer, pixel captions on

~~~text
Make a 50 second PS1-style low-poly film about [TOPIC: why airports make you walk so far to reach your gate].

Look: render at 960x540 and upscale x2 with hard nearest pixels to 1920x1080, 30 fps. Faceted low-poly geometry, per-vertex lighting, vertex positions snapped to whole pixels of the 960x540 render every frame (visible wobble), affine texture warp 0.4 on floors and walls, final colour quantised to 32 levels per channel with a 4x4 Bayer dither. No CRT, scanline or bloom filters. Textures are tiny code-drawn canvases (16 to 128 px, nearest filtering). Everything original: no logos, no real airline names.

Cast: a tired traveller (navy hoodie #2a3a6a, rolling suitcase), a smug terminal planner in a grey suit with a red tie, two or three seeded background passengers. Realistic proportions: hips 0.94 m, head centre 1.62 m. Faces are 64x64 pixel-art textures that change expression on the words (confused, shock, smug, devastated, relieved). Idle breathing on everyone.

Set: one long terminal (subdivided 0.5 m floor quads, patterned carpet, glass wall canvas with a sky, moving walkway, duty-free shop "SKYMART" with glowing pixel sign, gate sign "GATE 88"). Cool light #9090a0 with warm shop lamps #ffc080 as point lights of 3 to 4 m range, fog #101018 from 15 to 45 m.

Shots: 15 to 20 shots of 1.5 to 4 s cut on clauses: wide establishing, top-down of the terminal as a maze, a POV of a sign arrow, an insert of a hand on the suitcase handle, the planner's close-up rubbing his hands, a counter of steps ticking up, a slumped traveller at the gate, a final over-the-shoulder shot.

Motion: slow push-ins on key lines, subtle handheld always, whip pans with motion blur on two energetic cuts, a snap zoom FOV 60 to 40 in 0.3 s on the reveal. Floating "$" and "?" sprites as metaphors.

Words on screen: 5x7 pixel font captions, 56 px caps, 2 to 3 words, thick black outline, current word yellow #ffe23a, others white, 150 px from the bottom.

Sound: lively narrator about 175 wpm, airport room tone, whoosh on whips, ding on the step counter, light music ducked under the voice.

Checks: show me one test frame at 2.0 s and a 12-frame contact sheet before the full render.
~~~

### P46 Diner reaction close-up

- Makes: a 3.5 s close-up where one character's pixel face reacts on two words
- Route: three.js
- Settings: 1920x1080, 30 fps, 3.5 s, internal 960x540 x2, FOV 34 to 32, warm close-up light, captions on

~~~text
Make a 3.5 second PS1-style low-poly close-up for the line [LINE: "Then the bill arrived. Forty-two dollars for toast."].

Look: render at 960x540, upscale x2 with hard pixels to 1920x1080, 30 fps. Per-vertex lit faceted geometry, vertices snapped to whole pixels of the 960x540 render, colours quantised to 32 levels per channel with 4x4 Bayer dither. Original character, no real person.

Character: a woman in her 30s, short bob of dark hair #2a1a14 (flush cap, bangs lying 0.7 rad over the forehead, behind the face plane), mustard cardigan #c89a3a with a 32 px knit texture, pearl-less collar. Head an 8x6 segment sphere, face a 64x64 pixel texture: starts "happy" (arched eyes, smile), switches to "shock" (wide eyes, o mouth, brows up 0.8) exactly on "bill", then to "devastated" (closed sad eyes, wavy mouth, a pixel sweat drop) on "toast". She blinks once in the first second.

Set: a diner booth corner: red vinyl seat #8a2a2a, chrome edge, a 0.5 m-quad table with a checker canvas, a toast plate and a slip of paper reading "$42.00" in pixel font, a hanging lamp behind her as a point light #ffc080, range 3 m, with a soft halo. Ambient fill #3a3034, fog #100808 from 6 to 14 m.

Camera: FOV 34 to 32 deg push-in, camera at 1.35 m height, 0.9 m from her face, slightly to her left; gentle handheld (0.004 rad). Her hands stay below the chin, never covering the face.

Words on screen: 5x7 pixel font captions, 56 px caps, thick 5 px black outline, current word #ffe23a, said words white, upcoming #b8b8b8, max 3 words, 150 px from the bottom.

Sound: diner room tone, a blip on each expression change, a low thud on "toast".

Checks: show me test frames at 0.4 s, 1.6 s and 3.2 s before rendering; the face must be front-lit and fully visible in all three.
~~~

### P47 Hotel corridor whip chase

- Makes: a 4 s energetic chase shot with whip pans in and out and motion blur
- Route: three.js
- Settings: 1920x1080, 30 fps, 4 s, internal 960x540 x2, whip 0.16 s each side, blur 4 subframes 0.05 s, fog near 4 far 18 m

~~~text
Make a 4 second PS1-style low-poly chase shot for the line [LINE: "So he ran. Down the corridor, past room after room, looking for any way out."].

Look: 960x540 rendered, upscaled x2 with nearest pixels to 1920x1080, 30 fps. Faceted low-poly, per-vertex lighting, vertex snapping to whole pixels of the 960x540 render, affine texture warp 0.5 on the carpet and wallpaper, 15-bit colour with 4x4 Bayer dither. All original: the hotel is the invented "Hotel Marrowgate".

Set: a long hotel corridor 2.2 m wide, 30 m long, floor in 0.5 m quads with a maroon-and-gold carpet canvas (64 px, repeated), wallpaper canvas with a stripe, wall sconces every 3 m as point lights #ffb070 range 2.5 m with halos (use the 6 nearest the runner), doors with pixel-font numbers 401 to 420, a glowing green exit sign at the far end. Fog #0a0606 from 4 to 18 m so the end dissolves.

Cast: a man in a rumpled white shirt and loose tie, realistic proportions, face texture "shock" then "determined" on "way". Running pose: legs swing 0.55 rad, knees up to 0.8, arms pumping, root moving 4 m/s toward the camera.

Camera: starts low (0.9 m) and backs away ahead of him, FOV 46, handheld amount doubled. Whip pan in: yaw ramp from 0.9 rad to 0 over the first 0.16 s; whip pan out over the last 0.16 s. Motion blur 4 subframes over 0.05 s during the whips and while he passes the camera; the rest crisp.

Words on screen: pixel captions, 56 px caps, 5 px black outline, current word yellow #ffe23a, max 3 words, bottom at 150 px.

Sound: footsteps on carpet (soft thuds every 0.3 s), whoosh on both whips, a riser under the last second.

Checks: show me frames at 0.1 s, 2.0 s and 3.9 s; the runner's face must be visible at 2.0 s and no sconce may block it.
~~~

### P48 Token kiosk POV insert

- Makes: a 3 s first-person insert where a hand trades coins for a token and a counter pops
- Route: either (better: three.js)
- Settings: 1920x1080, 30 fps, 3 s, internal 960x540 x2, FOV 50 POV, unlit screen, floaters, captions on

~~~text
Make a 3 second PS1-style low-poly POV insert for the line [LINE: "Real money goes in. Shiny tokens come out. And just like that, it stops feeling like money."].

Look: render at 960x540, upscale x2 with hard pixels to 1920x1080, 30 fps. Per-vertex lit faceted meshes, vertex snapping to whole render pixels, 32-level colour with Bayer dither, tiny nearest-filtered canvas textures. Everything invented: the arcade is "Pixie Pier Arcade", tokens show a star, no real currency art.

Scene: first-person view at 1.5 m height, FOV 50, looking down 25 deg at a token kiosk: a slanted metal panel (#80848f to #c3d2dd), a coin slot, a tray, and a small screen (unlit, pixel font) that reads "CREDITS 0" then counts to "CREDITS 20" in steps. Background: blurred-by-fog arcade cabinets with glowing marquees in #ff3ea5 and #19d3e8, fog #120a18 from 3 to 10 m. One warm point light #c0a080 above the kiosk, range 2.5 m.

Action: from the bottom of the frame a hand and sleeve enter (palm box plus five finger boxes, sleeve a 5-sided cylinder in denim canvas) holding a stack of 4 coins. 0.0 to 1.0 s: hand moves to the slot; coins drop with a springy pop. 1.0 to 2.0 s: 20 gold tokens (#d9a62a, star canvas) spill into the tray with seeded bounces, all computed from time. 2.0 to 3.0 s: the counter lands on 20 on the word "tokens"; small "+" sparkles float up and fade over 1.2 s. Slow push-in of 0.2 m, gentle handheld.

Words on screen: 5x7 pixel captions, 56 px caps, 5 px black outline, current word #ffe23a, said words white, 3 words max, 150 px from the bottom; keep them clear of the screen on the kiosk.

Sound: coin clinks as ticks, a cascade of pops for the tokens, a ding on the counter.

Checks: show me frames at 0.5 s, 1.5 s and 2.6 s; the hand must hold the coins until the slot, nothing floats.
~~~

## PS1-style shorts (vertical, hard cuts, wobbling low-res 3D)

### P49 Whole PS1-style vertical short

- Makes: a complete 34 s 9:16 PS1-style explainer, one hard cut per clause
- Route: three.js
- Settings: 1080x1920 (or 2160x3840), 30 fps, about 34 s, internal 540x960, snap 1.5, 5-bit Bayer dither, nearest upscale

~~~text
Make a 34 second vertical short (1080x1920, 30 fps) in a PS1-style look about [TOPIC: why pilots and co-pilots are served different meals].
Look: first-generation console 3D, but lit bright and readable. Draw the 3D at 540x960 and scale up with nearest neighbour only. Vertices snap to a 1.5 px grid (visible wobble), textures swim slightly (affine 0.7 on props, 0.35 on floors and walls, faces subdivided to 0.5 m), per-vertex lighting, 15-bit colour with 4x4 Bayer dither at 0.5, code-painted textures at 64 texels per metre with nearest filtering. Bloom at most 0.3, vignette at most 0.2, grain at most 0.015. Each set has one warm and one cool motivated light; keys near-white; fog colour equals the background. Blob shadows under everything grounded. All brands, signs and characters invented.
Scene / Shots: first write a 115 word script at 3.4 words per second: the hook is a concrete picture with its consequence in the first sentence, "You see," at about 30 percent, escalation chained with and, so, but, one deadpan joke near the end, no outro. Fact-check every claim in a separate pass. One beat per clause, hard cuts 0.05 s before each anchor word, shots 1 to 3.5 s (median 2.3 s). Recurring invented hero: 1.75 m, mustard bomber jacket #c89a2a, grey trousers, short black hair, big expressive face. Sets at real sizes: an aircraft galley, a cockpit, a void with a liquid-noise background for the body-science beat.
Motion: characters act (anticipation, snap, 8 percent overshoot, settle); camera mostly locked or slow drift, 45 degree FOV, eye height 1.6 m.
Words on screen: bold sans captions, yellow #ffe52a, lowercase, 1 to 4 words, about 45 px at 1080 wide, black outline, centred at 66.5 percent height, drawn at internal resolution as hard pixels. At most 3 big green #6aff3a numbers.
Sound: voice only, fast TTS, first word under 0.1 s.
Checks: show me frames at 0.15 s and 2.0 s and a 12-frame sheet before rendering.
~~~

### P50 POV hands hook shot

- Makes: a 2.5 s first-person opening shot with hands holding an object toward the lens
- Route: three.js
- Settings: 1080x1920, 30 fps, 2.5 s, internal 540x960, snap 1.5, LOOK interior

~~~text
Make a 2.5 second vertical opening shot (1080x1920, 30 fps), PS1-style, for the first line [LINE: "If you open a hotel minibar at 3 a.m., a sensor bills you before you touch anything"].
Look: first-generation console 3D lit bright. Render at 540x960, nearest upscale x2. Vertex snap 1.5 px (wobble), affine warp 0.7 on props and 0.35 on walls, per-vertex lighting, 5-bit colour with 4x4 Bayer dither at 0.5, bloom 0.28 above 0.82, vignette 0.2, grain 0.012. Code-painted textures, 64 texels per metre, nearest filtering.
Scene: a hotel room at night, readable: warm bedside lamp #ffd9a0 on one side, cool blue light #a8c8ff from the open minibar on the other. Minibar 0.5 m tall under a desk at 0.75 m, its shelves stocked with invented cans ("FIZZO" lime, "NORTHPEAK" water). A small red sensor LED glows on the door.
Shots: first-person POV at seated eye height 1.2 m, 45 degree vertical FOV, looking down 20 degrees. Two low-poly forearms enter from the bottom, 0.075 m either side of centre, raised 0.2 m, rolled inward; the right hand pulls the door open, the left hovers near a can. The frame is busy and lit from the very first frame, the pose already settled at 0.0 s.
Motion: the door swings 70 degrees between 0.2 and 0.9 s (eased); at 1.4 s the LED flashes and the hand jerks back (0.1 s anticipation, 0.26 s move, small overshoot). Handheld noise 6 mm.
Words on screen: big number "$12.50" in a 900-weight black sans, green #6aff3a, black outline, pops in at 1.4 s with overshoot, fitted so it never touches the frame edge at its peak, placed in the upper third. Captions lowercase yellow #ffe52a bold sans, about 45 px at 1080, at 66.5 percent height.
Sound: voice only.
Checks: show me the frame at 0.1 s (it is the thumbnail) and at 1.6 s.
~~~

### P51 Concept void number reveal

- Makes: a 3 s abstract beat, one object over an animated liquid background with a 3D callout
- Route: three.js
- Settings: 1080x1920, 30 fps, 3 s, internal 540x960, snap 1.5, LOOK void

~~~text
Make a 3 second vertical shot (1080x1920, 30 fps), PS1-style, for the line [LINE: "because your stomach lining replaces itself every four days"].
Look: first-generation console 3D, void look: bloom 0.35 above 0.78, vignette 0.12, grain 0.01, saturation 1.15. Render at 540x960, nearest upscale. Vertex snap 1.5 px, per-vertex lighting, 5-bit colour with 4x4 Bayer dither at 0.5, nearest-filtered textures.
Scene: no room. Background: an animated liquid-noise field in flesh reds (#7a1020 to #e0506a), slowly flowing, filling the frame; fog to black far away. In the centre floats one low-poly stomach about 0.35 m tall, 300 to 600 triangles, pink #e88a8a with a darker inner fold texture painted at 64 texels per metre, turning 15 degrees per second. Lighting: white key from the upper left at 0.8, cool rim #c8d8ff at 0.35 from the right, near-white key colours only.
Shots: camera at 50 degree vertical FOV, 1.4 m from the organ, 5 degrees above, slow push of 8 cm over the shot with soft ends. Subject centre at 40 percent of frame height, filling about 60 percent of the frame width.
Motion: at "replaces" the stomach surface flickers through four quick texture swaps (2 frames each) as if renewing.
Words on screen: a 3D callout anchored to a point on the organ's surface: 1 px stepped leader in #ffe14a, a 3x3 px dot at the anchor, label "4 DAYS" in a pixel font, white with a 1 px black outline, 16 px at internal resolution; it must follow the turning organ. Captions lowercase yellow #ffe52a bold sans, about 45 px at 1080, black outline, at 66.5 percent height, hard pixel edges.
Sound: voice only; optionally one soft blip on the callout.
Checks: show me frames at 0.2, 1.5 and 2.8 s; the callout must stay above 62 percent height and never cross the caption.
~~~

### P52 Same-framing state change dissolve

- Makes: a 3.5 s locked-off shot where one object changes state through a 0.35 s match-dissolve
- Route: three.js
- Settings: 1080x1920, 30 fps, 3.5 s, internal 540x960, snap 1.5, LOOK interior, one dissolve

~~~text
Make a 3.5 second vertical shot (1080x1920, 30 fps), PS1-style, for the line [LINE: "and after nine days in the vending machine the sandwich looked exactly the same"].
Look: first-generation console 3D lit bright: interior look, bloom 0.28 above 0.82, vignette 0.2, grain 0.012, saturation 1.1. Render at 540x960 and upscale with nearest only. Vertex snap 1.5 px, affine warp 0.7 on props, 0.35 on the floor and walls, per-vertex lighting, 15-bit colour with 4x4 Bayer dither at 0.5. Code-painted textures, nearest filtering.
Scene: an office corridor with a glass-front vending machine, 1.8 m tall, 0.9 m wide, invented brand "SNAKZ-O-MAT" on its header, rows of invented snacks, a lit interior (cool white #e8f0ff) against a warm wall lamp #ffd9a0 (two-temperature rule). Centre row: one triangular sandwich in a clear pack. A wall calendar to the left of the machine at 1.5 m height. Blob shadow under the machine.
Shots: locked-off, 40 degree vertical FOV, camera 1.3 m from the glass at 1.35 m height, the sandwich at the upper-middle of frame; only a 4 cm slow push.
Motion: from 1.6 s a 0.35 s match-dissolve to the SAME framing nine days later: the calendar page now shows a later date, dust specks on the glass, a coin on the floor, the sandwich unchanged. An invented office worker, 1.75 m, teal cardigan #2f8f88, walks past behind the machine during the second half at 1.2 m/s, feet planted.
Words on screen: big green #6aff3a number "DAY 9" in a 900-weight black sans with black outline, popping in on "nine" in the upper third. Captions lowercase yellow #ffe52a, bold sans, about 45 px at 1080, black outline, at 66.5 percent height.
Sound: voice only.
Checks: show me frames at 1.0, 1.75 and 3.2 s and confirm both halves have identical framing.
~~~

## Hand-drawn ink and watercolour

### P53 Whole ink-and-wash essay

- Makes: a complete 90 s hand-drawn ink and watercolour explainer on paper
- Route: three.js
- Settings: 1920x1080, 30 fps, 90 s, sketchbook look, boil every 3 frames, 0.45 s crossfades, captions off

~~~text
Make a 90 second landscape video (1920 x 1080, 30 fps) in a hand-drawn ink and watercolour style about [TOPIC: how a single rule can make a traffic jam out of nothing].
Write a 210 to 230 word script at a calm essay pace, record or synthesise the voice, and time every word.

Look:
Warm paper #f4ecdb with fine grain, soft mottling, faint fibres and a warm vignette. Ink lines #231c18, 3.2 px, wobbly (offset about 1.5 px by smooth noise), drawn twice (a solid pass and a thinner 45 % pass). Watercolour washes laid under the ink in coral #e2624b, teal #2f8f8a, ochre #e0a53a, sage #86a86b, blue #4a78b5: three translucent jittered layers multiplied onto the paper, with slightly darker edges. The ink and wash edges boil: they re-jitter every 3 frames (10 fps) while motion stays smooth.

Scenes:
One scene per sentence, 3 to 15 s each, about 12 scenes. Each is one visual metaphor: a ring road drawn on; little ink cars with ochre washes; one car braking (coral wash pulse); the slowdown travelling backwards around the ring as a wave; a simple rule written as a handwritten headline; the jam dissolving when spacing grows. Content stays inside x 80 to 1840, y 60 to 900.

Motion:
Every noun is drawn the instant it is spoken: strokes draw on along their length in 0.4 to 1 s, washes fill after the outline is 40 % drawn, icons pop from 60 % to full size with a small overshoot. Something always moves: the cars run as a deterministic simulation. Slow 2.5 % push-in per scene, 0.45 s crossfade between scenes, fade to blank paper over the last 0.8 s.

Words on screen:
Few words. Handwritten headlines 90 to 120 px with a coral underline that draws on; labels 40 to 56 px beside what they name. No captions.

Sound:
Voice only, or a sparse piano bed about 30 dB under the voice.

Checks:
Show me one test frame at 2.0 s and a 12-frame sheet before the final render.
~~~

### P54 Growing ink tree diagram

- Makes: a 10 s shot of a recursive tree drawing itself as the narrator lists its parts
- Route: three.js
- Settings: 1920x1080, 30 fps, 10 s, sketchbook paper, boil on threes, word-synced draw-on

~~~text
Make a 10 second landscape shot (1920 x 1080, 30 fps) in a hand-drawn ink and watercolour style for: [NARRATION: "Every idea starts as one branch, splits into two, then four, until the whole thing looks like a tree."].

Look:
Cream paper #f4ecdb with grain, fibres and a warm vignette. Ink #231c18 lines with a gentle wobble (about 1.5 px of smooth noise) drawn as a 3.2 px pass plus a thinner 45 % pass; the wobble re-jitters every 3 frames. Watercolour washes multiplied onto the paper in sage #86a86b and ochre #e0a53a, three translucent layers each, edges slightly darker than the middle.

Scene:
A recursive tree grows from the bottom centre (trunk base at x 960, y 900, trunk 220 px tall, 6 px ink at the trunk, thinning to 2 px at the tips). Each branch splits into two at angles of +-24 degrees, length x 0.72 per level, 6 levels. Leaves at the tips are small sage wash blobs (radius 14 px) with a 2 px ink outline.

Motion:
On "one branch": the trunk draws upward over 0.8 s. On "two": level 2 draws on. On "four": level 3. On "whole": levels 4 to 6 draw on in a 1.5 s cascade, each branch starting when its parent finishes. On "tree": leaves pop in from 60 % to full size with a small overshoot, 0.04 s apart, then the whole tree sways gently (tips move up to 4 px on a slow sine). A handwritten label "one idea" (48 px) writes on letter by letter beside the trunk at the start, with a small ink leader line.

Words on screen:
Only the label. No captions. Keep everything inside x 80 to 1840, y 60 to 900.

Sound:
Voice only.

Checks:
Show one frame at 2.0 s and one right after "tree" before rendering.
~~~

### P55 Flock of ink birds

- Makes: an 8 s shot of a flocking simulation drawn in ink and wash
- Route: three.js
- Settings: 1920x1080, 30 fps, 8 s, sketchbook paper, deterministic simulation, boil on threes

~~~text
Make an 8 second landscape shot (1920 x 1080, 30 fps) in a hand-drawn ink and watercolour style for: [NARRATION: "No starling leads. Each one only watches its seven nearest neighbours, and the whole flock turns as one."].

Look:
Warm paper #f4ecdb with grain, faint fibres and a warm vignette. Ink #231c18, 2.4 px wobbly strokes (two passes, the second thinner at 45 % alpha). Washes multiplied onto the paper: sky #8cc3dd as a big pale wash behind the flock (one loose blob 1200 x 500 px, three translucent layers, darker rim), plum #8a5a8f on the bird bodies. Line edges boil every 3 frames.

Scene:
60 small ink birds (each a 3-stroke chevron, 22 px wide, plum wash body) in a deterministic flocking simulation: separation, alignment, cohesion with the 7 nearest neighbours, speed 180 to 260 px/s, kept inside x 120 to 1800, y 100 to 860. Fixed step 1/120 s, re-run from the start whenever time goes backwards, seeded start positions.

Motion:
On "starling": the birds pop in one by one from 60 % to full size in a 0.8 s wave, scattered. On "seven": one bird gets a coral #e2624b ink ring (radius 40 px) that draws on, and 7 thin ink lines draw from it to its nearest neighbours, following them as they move. On "turns": the whole flock banks in one smooth arc to the right. Slow 2.5 % push-in over the shot.

Words on screen:
A handwritten label "7 neighbours" (44 px) writes on beside the highlighted bird with a small leader line, following it smoothly. No captions.

Sound:
Voice only, optional soft wind under it.

Checks:
Show three frames: before "seven", during the neighbour lines, and after the turn; confirm the highlighted bird keeps its lines.
~~~

### P56 Illustrated navy night chart

- Makes: a 9 s illustrated-variant shot on a dark navy ground with hatching and pencil construction lines
- Route: either (better: three.js)
- Settings: 1920x1080, 30 fps, 9 s, illustrated look, navy ground, cream ink, print grain 50 %

~~~text
Make a 9 second landscape shot (1920 x 1080, 30 fps) in the illustrated ink and watercolour variant for: [NARRATION: "Sailors once crossed oceans with nothing but a clock, a sextant and the angle of one bright star."].

Look:
Full-bleed dark navy ground #0e1024 with a faint 60 px grid in #3a4180 at alpha 0.18 and scattered tiny pale stars. Ink flips to cream #ece5d2 on this ground. Every stroke has a solid pass, a thin 45 % pass and a coloured pencil pass (#7b7fe0, #d05aa8, #58c4a8 or #e6c46a at 0.45 alpha, 0.35 x width, wobble 2.6 x). Pencil construction behind everything: two sets of 5 concentric circles slowly breathing, a ring of 72 ticks at radius 400 slowly rotating, two long ruler lines with ticks every 36 px, at alpha 0.35 to 0.4. Washes: ochre #e0a53a and sky #8cc3dd, offset 2.5 px right and 2 px down, with hatched texture inside. Filled shapes cast hatched shadows down-right. Print grain over the frame at 50 %. Lines boil every 3 frames.

Scene:
Left third: an ink pocket clock (radius 120 px, ochre wash, hands at 10:10). Centre: a sextant (an arc of 60 degrees, radius 240 px, sky wash, a pivot arm). Right top: one bright star (8-point, radius 40 px, ochre wash) with a dashed pencil line down to the sextant.

Motion:
On "clock": the clock draws on stroke by stroke and pops slightly; its second hand ticks once per second. On "sextant": the arc and arm draw on in 1 s. On "angle": the dashed line draws from the star to the sextant, and an angle arc with a handwritten "38 degrees" label (44 px) writes on. On "star": the star pops and twinkles (scale +-4 % on a slow sine).

Words on screen:
Only the angle label. No captions. Content inside x 80 to 1840, y 60 to 900.

Sound:
Voice only.

Checks:
Show one frame at 2.0 s and one after "star"; confirm cream ink reads on navy.
~~~

## Editorial mind reel (monochrome kinetic print)

### P57 Whole mind reel

- Makes: a complete 20 s monochrome kinetic-print reel with 3 worlds and seams
- Route: three.js (HTML/canvas page)
- Settings: 1080x1920, 30 fps, 20 s, paper #e2dfd9 / dark #131313, halftone 7 px 0.3, grain 12 fps

~~~text
Make a 20 second vertical editorial mind reel, 1080x1920, 30 fps, on the voiceover line [LINE: A great chef doesn't just cook with her hands. She cooks with her memory. She tastes in advance, sees the whole service, and controls the rhythm of the entire kitchen].
Look: monochrome print only. Paper world #e2dfd9 with ink #1b1b1b and #3a3a3a; dark world #131313 with chalk #ebe9e3 and #b9b6b0; blue channel x0.97 for warmth. Halftone dot overlay (7 px cell, multiply, 0.3), vignette darkening to 0.8 at the corners, a soft drifting light leak, dust specks, film grain changing at 12 fps. Magazine HUD: top-left issue mark "No. 12" plus a series line, top-right running timecode, bottom-left figure label per world ("Fig. 01, The Cook"), corner crop marks, mono 19 px, 64 px margins.
Scene / Shots: world 1 (paper): a procedural hand-silhouette card, octagon-clipped with torn tape, backlit, generic figure. World 2 (paper): a procedural brain in side view with halftone in its shadows and two callouts (dot, leader line, mono label). World 3 (dark): a top-down kitchen pass drawn in chalk lines with a spotlight cone and stations as dots.
Motion: every phrase has one hero word (HANDS, MEMORY, ADVANCE, SERVICE, RHYTHM, KITCHEN) in a heavy condensed sans 200 to 262 px, over a Libertine-style italic lead-in 60 to 74 px that lands first. Words slide up out of masks in 0.4 s (expo-out) on their exact start times, hero words squash from 130% height. Phrases exit in 0.22 s (fade, up 40 px, blur 8 px). Seams: zoom-through 0.3 s into world 2, a rack-in into world 3, and a 1.35 s pull-back on "entire kitchen" that then pops the stations in.
Words on screen: every spoken word visible, one hero per phrase, nothing over the HUD.
Sound: the voice, soft whooshes on seams, small blips on callouts.
Checks: show me frames at 0.7 s and a 12-frame sheet before rendering; no text before its time.
~~~

### P58 Hero word squash-in

- Makes: a 4 s paper-world beat, lead-in then a huge hero word landing on the voice
- Route: three.js (HTML/canvas page)
- Settings: 1080x1920, 30 fps, 4 s, paper world, hero 250 px, reveal 0.4 s expo-out

~~~text
Make a 4 second vertical kinetic-print beat, 1080x1920, 30 fps, for the phrase [PHRASE: she never forgets a flavour] with the hero word [HERO: FLAVOUR].
Look: monochrome paper world #e2dfd9 with cloudy paper texture, ink #1b1b1b for the hero, #3a3a3a for the lead-in. Halftone overlay 7 px cell, multiply 0.3. Vignette clear to 32% of the radius, 0.32 black at 68%, 0.8 at the corners. Grain cycling 4 frames at 12 fps, overlay 0.12. HUD with "No. 04" top-left (34 px heavy sans) and a mono 19 px timecode top-right, 64 px margins.
Scene / Shots: centre of frame: a procedural spoon silhouette card (500 x 680 px, octagon clip, backlit rim light, two torn tape strips at plus and minus 32 degrees), drop shadow 10 px right, 28 px down, 26 px blur. Lead-in "she never forgets a" in italic serif 70 px centred at y 380 px; hero word in heavy condensed caps, tracking -0.035 em, 250 px, top at 440 px.
Motion: each lead-in word slides up from 115% below its mask in 0.4 s expo-out at its spoken start time. The hero reveals per letter, 0.045 s apart, each letter squashing from scaleY 1.3 to 1. The card's world scale creeps from 1.00 to 1.04 across the beat. 0.15 s before the beat ends, the whole phrase exits: fade, up 40 px, blur 8 px in 0.22 s.
Words on screen: all words fully inside 64 px side margins; nothing visible before its word starts.
Sound: the voice and one low soft thud as the hero word lands.
Checks: show me frames at the hero word start plus 0.1 s and plus 0.5 s before rendering.
~~~

### P59 Eye dive seam

- Makes: a 5 s beat, a procedural eye with saccades, then a dive through the pupil into a dark world
- Route: three.js (HTML/canvas page)
- Settings: 1080x1920, 30 fps, 5 s, eye 520 px, saccades 0.07 s, dive x42 in 0.36 s

~~~text
Make a 5 second vertical kinetic-print beat, 1080x1920, 30 fps, for the phrase [PHRASE: she reads the room in a glance] with hero words [HERO: READS] and [HERO: GLANCE].
Look: monochrome. Paper world #e2dfd9, ink #1b1b1b and #3a3a3a; dark world #131313 with chalk #ebe9e3. Halftone overlay 7 px, multiply 0.3, vignette, grain at 12 fps, HUD with a figure label "Fig. 02, The Glance" bottom-left.
Scene / Shots: a procedural eye 520 px wide centred at y 1000 px: sclera with a radial gradient, mottling and fine branching veins; an iris canvas 220 px with 60 radial fibres, a wavy collarette ring, crypts and a dark limbal ring; an 80 px pupil; a fixed glossy window reflection on top. A thin horizontal line crosses the frame at the eye's centre. Lead-in and hero words sit at y 300 to 372 px.
Motion: on [WORD: reads] the hero word spreads in, each letter starting at (k - mid) x 70 px with 10 px blur and settling. Then four saccades: the iris jumps left, right, up, centre in 0.07 s each with a slight horizontal squash, the gloss stays fixed. On [WORD: glance] the hero smears in: three ghost copies at -60, -130, -210 px collapsing in 0.28 s. Then the dive: centre the pupil and scale the eye world x42 around it in 0.36 s (expo-in), cut to black, and fade the black off a dark chalk-line world that opens at scale 1.6 and settles to 1.
Words on screen: one hero word at a time; old phrase exits (fade, up 40 px, blur 8 px, 0.22 s) before the dive.
Sound: tiny ticks on saccades, a whoosh into the dive.
Checks: show me a frame mid-dive and the first dark-world frame before rendering.
~~~

### P60 Pull-back board reveal

- Makes: a 6 s dark-world ending, a spotlight cone then a pull-back that reveals the whole board
- Route: three.js (HTML/canvas page)
- Settings: 1080x1920, 30 fps, 6 s, dark #131313, pull-back 2.85 to 1 in 1.35 s, cone screen blend

~~~text
Make a 6 second vertical kinetic-print ending, 1080x1920, 30 fps, for the phrase [PHRASE: she controls not only her station but the entire floor] with hero words [HERO: CONTROLS], [HERO: STATION], [HERO: FLOOR].
Look: dark world #131313 with chalk lines #ebe9e3 and #b9b6b0, light dust motes, grain at 12 fps overlay 0.12, vignette to 0.8 at the corners. HUD switches to chalk colour: "No. 12" top-left, timecode top-right, "Fig. 03, The Floor" bottom-left, 64 px margins.
Scene / Shots: a top-down floor plan drawn in chalk: long counters, a centre circle, station boxes, one line extended far past the frame edges so it never shows an end. A volumetric light cone (400 px wide, 1300 px long, soft edges, smoky noise, brighter core, screen blend) falls from the top onto one station; a 290 px disc with a small procedural brain icon sits in its pool. The world starts at scale 2.85, framed on that station.
Motion: "controls" lands low (lead-in at y 1440, hero 210 px at y 1512), expo-out 0.4 s. "station" lands high (hero 200 px at y 192). On [WORD: entire] the world pulls back from 2.85 to 1 in 1.35 s (power3 in-out) and the cone rotates out. Then populate: 8 station dots pop with 0.1 s stagger (overshoot), 4 pass lines draw on in 0.4 s each, one target ring pings. "FLOOR" lands at 262 px at y 216 and holds 1.5 s to the end.
Words on screen: chalk on dark, every spoken word shown, nothing over the HUD.
Sound: a soft riser into the pull-back, blips for the dots, the voice ending clean.
Checks: show me frames at the start of the pull-back and the final frame before rendering.
~~~

## Roblox-style story shorts (block characters)

### P61 Lie-growing shoes short

- Makes: a complete 40 s vertical block-character story short with captions, booms and a payoff close-up
- Route: three.js
- Settings: 1080x1920, 30 fps, 40 s, full resolution, ACES tone mapping, vignette 0.28, captions at 22 % height

~~~text
Make a 40 second vertical block-character story short about [PREMISE: in this world, every time you tell a lie, your shoes grow one size].
Look: 1080x1920. Original blocky avatars built from six rounded boxes: torso 2x2x1, arms and legs 1x2x1, head 1.25x1.2x1.2 with rounded edges, about 5.3 units tall. Hero Milo: skin #f2c99b, yellow shirt #f2c933 with short sleeves, denim trousers #4d79b8, red shoes that visibly lengthen by 0.4 units per lie. Mum: skin #c98d5e, purple shirt #6a3fc9, bun hair. Faces are flat ink drawings (#111111 lines 12 px on a 512 px texture) made in code: smile, smug, shocked, scared with a sweat drop, sad, sob, angry. Bright simple sets: a kitchen (wall #f1e6cf, check tiles), a classroom (wall #ece4d2, desks), a school hallway with blue lockers #3a6fd8. Soft sun shadows, ACES tone mapping, a soft vignette. No platform logos or catalogue items; all names invented.
Scene / Shots: 30 to 40 shots, 0.3 to 2.0 s each (median about 1.15 s), cut on word starts, one literal picture per clause: the rule, three escalating lies (homework, a broken vase, a fake sick day) each with a punchline, a twist where Milo's shoes jam in the classroom door, and a final big close-up of his face as he finally tells the truth and the shoes shrink with a pop.
Motion: every shot moves: a slow automatic push-in of 12 to 30 % of the distance (every 5th shot pulls out), punchy 12 % pushes on shots under 1 s; poses blend in 0.22 s; faces swap on the stressed word; close-ups at head height 4.4 units from the face, FOV 50.
Words on screen: rounded heavy white captions 66 px with a 12 px dark outline and a soft shadow, centred at 22 % of the height, 3 to 6 words each; no other text in the top 22 %.
Sound: fast deadpan narrator, a deep boom at the end of each punchline (6 total), pops when shoes grow, a riser ending on the twist, whooshes on big moves.
Checks: show me one test frame at 2.0 s and a 12-frame sheet before rendering.
~~~

### P62 Hallway jaw-drop reveal

- Makes: a 4 s reveal sequence in a school hallway: walk, turn, shocked close-up, boom
- Route: three.js
- Settings: 1080x1920, 30 fps, 4 s, full resolution, indoor light rig, auto push-ins, captions on

~~~text
Make a 4 second vertical block-character sequence for the line [LINE: "You open your locker. It's full of frogs."].
Look: 1080x1920. Original block avatar Juno: torso 2x2x1, limbs 1x2x1, rounded head 1.25x1.2x1.2, skin #e0b48a, green shirt #2bb04a with long sleeves, black trousers #2a2a2a, a ponytail in #5a3a20. Face drawn in code as ink #111111 on a transparent 512 px texture. School hallway 12 units wide: tiles #f3f5f8 / #9fb8d8, wall #e9e6df, rows of lockers 1.9 x 6.4 in blue #3a6fd8 with every fourth one red #c83a3a, ceiling panels glowing white, warm point lights #fff4e0 at y 9, fog to the far end. Frogs are small green block animals (#5e9a3c body 0.6 x 0.4 x 0.8, white eye cubes with ink pupils).
Scene / Shots: (1) 0.0-1.2 s medium shot from 9 units away, camera height 4: Juno walks to the locker (walk pose, 1.6 steps a second) and stops; face smile. (2) 1.2-2.0 s close-up over her shoulder on the locker door swinging open 100 deg in 0.25 s. (3) 2.0-2.8 s insert: eight frogs tumble out with a fast camera punch of 12 %. (4) 2.8-4.0 s close-up of Juno's face, camera 4.4 units in front at height 4.6, FOV 50: face swaps to "shocked" (huge white eyes radius 62 px, tiny pupils, tiny o mouth) exactly on "frogs", a 0.3 unit camera shake decaying over 0.45 s.
Motion: automatic push-in on every shot, poses blend over 0.22 s, door and frogs on gravity.
Words on screen: captions "You open your locker." then "It's full of FROGS." in white 66 px with a 12 px dark outline at 22 % height.
Sound: a locker creak, a short whoosh on the door, a deep boom at the end of "frogs" plus 0.05 s, three quiet pops for frogs landing.
Checks: show me frames at 1.6 s and 3.4 s and confirm nothing sits between the camera and the face.
~~~

### P63 Kitchen argument two-shot

- Makes: a 5 s kitchen exchange with alternating angry and sob faces and a cut to a wide
- Route: either (better: three.js)
- Settings: 1080x1920, 30 fps, 5 s, full resolution, indoor light rig, vignette 0.28

~~~text
Make a 5 second vertical block-character scene for the line [LINE: "Dad finds the empty cookie jar. Your little brother starts crying before anyone says a word."].
Look: 1080x1920. Original six-part block avatars with rounded edges (torso 2x2x1, limbs 1x2x1, head 1.25x1.2x1.2). Dad: skin #f7e0cc, white shirt #ffffff, grey trousers #3b3b44, a drawn moustache that stays on every face. Little brother Ozzie: scaled 0.75, skin #7a4a2e, orange shirt #e05a1a, spiky hair #111111. Faces are flat ink drawings made in code on a 512 px transparent texture. Kitchen 20 x 18 units: wall #f1e6cf, check tiles #f2efe8 / #d8d2c4, a counter 8 long, a fridge 3 x 7.5, a table 5 x 3.2 with a glass cookie jar (empty) on top, warm ceiling light #fff1d8, sun shadows, ACES tone mapping.
Scene / Shots: (1) 0.0-1.3 s low-angle medium on Dad lifting the jar to eye level (arm up pose), face neutral then angry (V brows, frown) on "empty". (2) 1.3-2.0 s insert on the empty jar turning in his hand. (3) 2.0-3.6 s close-up of Ozzie, camera at his head height (3.5), 3.3 units in front: face swaps to sob (squeezed eyes, wide mouth with a teeth band, two tear streams #7fc8ff) on "crying", cry pose with a fast shudder. (4) 3.6-5.0 s wide from 18 units: both in the kitchen, Dad holding the jar, Ozzie crying, a slow pull-out of 15 %.
Motion: automatic push-ins on shots 1 to 3, punch on the insert, faces swap on the stressed word, poses blend in 0.22 s.
Words on screen: white rounded captions 66 px with a 12 px dark outline at 22 % height, 3 to 5 words each, nothing else in the top band.
Sound: a glass clink, a "huh"-style confused sting on the empty jar, a sad wobbly sting and a deep boom at the end of "word".
Checks: show me frames at 0.9 s, 2.8 s and 4.5 s before rendering.
~~~

### P64 Park poof payoff

- Makes: a 4 s outdoor payoff: a jump, a teleport puff and a big final face
- Route: three.js
- Settings: 1080x1920, 30 fps, 4 s, full resolution, day light rig with sky gradient and fog

~~~text
Make a 4 second vertical block-character payoff shot for the line [LINE: "So you jump one last time and land on the moon. Worth it."].
Look: 1080x1920. Original six-part block avatar Kip (torso 2x2x1, limbs 1x2x1, rounded head 1.25x1.2x1.2): skin #f2c99b, pink shirt #ff7aa8, navy trousers #1d2a44, a beanie in #7a1a2a. Faces are flat ink drawings made in code. Park: grass plane #5e9a3c, a concrete path #b9b9b4, round block trees (trunk 5 tall, sphere crowns radius 2.2 to 3), sky gradient #3d8ff0 to #9ccaf7, fog #cfe6fb from 60 to 160 units, sun #fff6e8 at 2.4 with soft shadows. Moon set 300 units away on x: a grey #c9c9c9 cratered block ground, black sky with stars, a blue-and-green planet sphere on the horizon, the night light rig (hemisphere #5a6fb0 at 0.55).
Scene / Shots: (1) 0.0-1.4 s low-angle wide from height 1.5: Kip crouches then jumps (arms straight up) and rises 6 units over 0.5 s. (2) 1.4-1.9 s white puff of 8 overlapping spheres where he was, a 0.25 s white flash. (3) 1.9-2.6 s wide on the moon: Kip lands in the jump pose, a dust puff, a 0.3 unit shake. (4) 2.6-4.0 s the payoff: a big close-up, camera 4.4 units in front at head height, the face filling the frame, swapping to "happy" (open D mouth, eye highlights) on "Worth", slow push-in of 20 %.
Motion: auto push-ins, poses blend in 0.22 s, the light rig switches at the cut to the moon.
Words on screen: captions white 66 px with a 12 px dark outline at 22 % height: "So you jump one last time", "and land on the moon.", "Worth it."
Sound: a power whoosh on the jump, a pop on the puff, a heavy landing thud, a deep boom at the end of "it".
Checks: show me frames at 1.0 s and 3.5 s; the final face must fill at least 45 % of the frame width.
~~~

## Talking-head recut

### P65 Full tutorial recut

- Makes: a tight, verified edit of a raw tutorial recording with every restart and dead stretch removed
- Route: ffmpeg + overlay page
- Settings: source resolution and fps, 20 ms crossfades, -55 dBFS gated threshold, playback <= 15 s, no overlays

~~~text
Make a finished edit of my raw recording: [FILES: tutorial_raw.mp4 (screen + good mic) and cam_a.mp4, cam_b.mp4]. Goal: [GOAL: a 15 to 20 minute tutorial on building a budget spreadsheet, drop the warm-up chatter].
What to make: one edited screen file and one continuous facecam file, same length, same start, plus a 32-bit float WAV master and script.md.
Look: picture untouched, source resolution and frame rate, no zooms, no transitions, hard cuts only. Encode x264 CRF 16, 24-bit PCM audio.
Scene / Shots: build the edit script-first. Read the whole per-utterance transcript in order and list only the sentences the viewer needs, each from its LAST clean take, only the words I meant. Drop echoes, thinking aloud, waiting commentary, reactions that say nothing, fragments, transitions said twice, other-language lines, off-mic talk. Keep every fact, number, price and call to action. Obey spoken orders in the recording such as "cut this part". Keep screen playback only for what must be seen, 8 to 15 s each.
Motion: none. Every cut sits on the quietest 10 ms frame near a word edge; never clip a word ending or a soft first sound; remove in-sentence gaps over 150 ms; 20 ms equal-power crossfade at every join.
Words on screen: none.
Sound: speech threshold -55 dBFS if my mic is gated, else 15 dB over the noise floor. No music, no effects, no loudness change.
Checks: before rendering video, read the edit back against script.md and fail on any filler, doubled word or more than 120 ms of sound that is no kept word; scan every join for clicks. After rendering, frame counts must equal duration x fps exactly, lipsync of each camera within half a frame, and show me a contact sheet of 4 points plus every camera switch. Report raw length to edited length, takes used, playback kept, factual slips you noticed but did not fix.
~~~

### P66 Short clip with captions

- Makes: a 45 to 60 s vertical clip cut from one long talk, with burned word captions and a name plate
- Route: ffmpeg + overlay page
- Settings: 1080x1920, 30 fps, 45 to 60 s, centre crop of the speaker, keyed caption overlay

~~~text
Make a 45 to 60 second vertical clip from my long recording [FILE: garden_talk.mp4] about [MOMENT: why I stopped watering my tomatoes every day].
What to make: 1080x1920 at 30 fps, the speaker centre-cropped from the 16:9 source (crop 608x1080 around the face, scale to 1080x1920), one MP4 with sound.
Look: footage untouched apart from the crop. Hard cuts only, no zoom bounce, no shake, no transitions.
Scene / Shots: find the strongest continuous answer to the moment above. Open on the sentence that states the point, then the reasons, then one closing line. Use each sentence's last clean take, only the words meant; remove restarts, ums, inhales and pauses over 150 ms with 20 ms crossfades at every join, cuts on the quietest 10 ms frame. Never cut a word ending.
Motion: captions swap instantly on each word group, no pop or bounce. A name plate enters at 1.0 s: a 260x10 px accent rule `#34C759` grows from the left in 0.6 s, the name slides up from a mask in 0.7 s, decelerating; it leaves upward at 5.0 s in 0.45 s, accelerating.
Words on screen: captions 2 to 4 words each, bold sans 64 px white `#FFFFFF` with a 6 px `#111111` stroke, centred at 78 % of the height, each group on screen 3 frames before its first word, held until the next group, cleared after a pause over 0.7 s. Name plate text: [NAME: Mara Ellison, allotment grower], 72 px bold over 40 px medium `#E5E5EA`, left edge at x 80, y 1500. No soft shadows, solid shapes only so the overlay keys cleanly.
Sound: original voice only, levelled to about -14 LUFS, true peak -1 dBTP. No music.
Checks: show me one test frame at 2.0 s with the plate and a caption before rendering, and a 12-frame sheet of the final. No caption may cover the mouth; no green fringe on caption edges.
~~~

## Intro edit

### P67 Full intro with glass cards

- Makes: a 30 to 45 s on-camera intro with 6 to 8 glass UI cards, one zoom per beat and a keyed sound pass
- Route: ffmpeg + overlay page
- Settings: 1920x1080, source fps, clip length, plate drawn in page, one accent, no music

~~~text
Make a finished intro from my on-camera read [FILE: intro_take3.mp4] for a video about [TOPIC: how I cut my grocery bill in half in three months].
What to make: the same length as the read (splice out false starts only, 20 ms crossfades), 1920x1080 at the clip's frame rate, footage untouched apart from zoom.
Look: graphics sit beside me, never on my face: measure the face-and-hands box from 8 stills first. Dark glass cards: radius 20 px, fill rgba(28,28,30,.78), 20 px backdrop blur, 1.5 px inner stroke rgba(255,255,255,.18), shadow 0 12px 30px rgba(0,0,0,.35). Inter: headlines 86 px bold, tracking -0.02 em; labels 24 px medium `#8E8E93`. White text, one accent: `#FF9500` if my room is warm, `#007AFF` if cool.
Scene / Shots: one card per spoken thought, 6 to 8 cards, each visualising the idea rather than captioning it: a receipt card whose total counts down from 412 to 198, chips for three habits, a bar that drains, a weekly calendar ticking off. Leave the frame clean on personal lines and the first second.
Motion: entrances cubic-bezier(0.08,0.98,0.18,1), 0.67 to 1.0 s, starting 0.08 s before the stressed word; exits cubic-bezier(0.70,0,0.84,0) in 0.45 s; repositions cubic-bezier(0.70,0,0.30,1). Word ramps: 0.5 s per word, 0.085 s stagger, 0.12 em blur only. The next card starts at the midpoint of the previous exit. Anything held over 1.5 s drifts 12 px. Zoom: punch to 106 % in 0.45 s on two key words, drift to 108 %, release in 0.7 s; final push to 112 % into the cut. No shake, no crossfades, no glow, no bounce.
Words on screen: headlines 5 words per line at most, 2 lines max, left-aligned in the free column, 100 px from every edge at full zoom.
Sound: my voice plus short effects on moves: whoosh on each card's fastest moment, click on each landing, ticks under the counter, one soft thud on the big number. Effects 12 to 20 dB under the voice. No music.
Checks: show me stills at every landing and every zoom peak before rendering; nothing inside my face box.
~~~

### P68 Counter card beat

- Makes: a single 6 to 9 s beat: a stat card slides in, counts up on the spoken number, holds, exits
- Route: ffmpeg + overlay page
- Settings: 1920x1080, 30 fps, 6 to 9 s window of the clip, right column card 560 px wide, one punch-in

~~~text
Make one 6 to 9 second beat over my clip [FILE: intro_take3.mp4] from [WINDOW: 14.2 s to 22.0 s], where I say [LINE: "we went from zero to twelve hundred subscribers in one winter"].
What to make: 1920x1080 at 30 fps, exactly that window, my footage untouched apart from one gentle zoom.
Look: one dark glass card in the free right column (x 1280 to 1810, centred on y 520), 560 px wide, radius 20 px, fill rgba(28,28,30,.78), 20 px backdrop blur, 1.5 px inner stroke rgba(255,255,255,.18). Inside: a 24 px medium label "Subscribers" in `#8E8E93`, a 150 px bold tabular number in white, a 17 px tall progress bar track rgba(255,255,255,.14) filling in accent `#34C759`, and a small pill "one winter" with a 13 px green dot.
Scene / Shots: the card is the only graphic; my face box stays clear.
Motion: the card enters from the right 0.45 s before "zero": from x +110 px, y +30 px, rotation 3 deg, scale 0.96, 0.8 s with cubic-bezier(0.08,0.98,0.18,1), opacity only over the first 5 frames. The number counts 0 to 1200 with the same ease, running from "zero" to the end of "hundred". The bar fills with it. The pill slides up from a mask on "winter". While holding, the card drifts 12 px left. Exit right in 0.45 s with cubic-bezier(0.70,0,0.84,0) on the last word plus 0.3 s. Camera: punch to 105 % on "twelve" in 0.45 s, origin between my face and the card, drift to 106.5 %, release in 0.7 s before the exit.
Words on screen: only the card content; no captions.
Sound: whoosh peaking 0.1 s into the entrance at -26 dB, panned right; quiet ticks under the count, rising slightly, -30 dB; a click when the pill lands, -24 dB; a soft whoosh on the exit, -29 dB.
Checks: show me frames at the card landing, at "twelve" and mid-exit before rendering.
~~~
