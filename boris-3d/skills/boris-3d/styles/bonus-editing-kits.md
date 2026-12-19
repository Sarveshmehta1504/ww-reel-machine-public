# Bonus: editing kits (talking-head recut, intro edit)

## B1. Talking-head recut

### What it does
Turns raw talking-head footage (one screen recording or main camera with the good mic, plus optional extra camera
clips of the same session) into a tight edit: only the sentences the video needs, each from its last clean take, no
restarts, stutters, inhales, fillers or dead air, joins that never click, picture frame-exact to the audio.
Inputs: the raw files, a one-line goal ("keep the tutorial, drop the warm-up"), optional spoken orders inside the
recording. Output: `edit.mp4` (or one file per camera angle on the same timeline), `edit.wav` (32-bit float master),
`script.md` (what was kept), a short report. Optional: captions or a lower third over the edit, YouTube chapters.

### Numbers
| Property | Value |
|---|---|
| Analysis audio | master track decoded to 48 kHz float (cuts) and 16 kHz mono 16-bit (transcriber); 8 kHz copies for sync |
| Loudness envelope | RMS per 10 ms frame, in dBFS |
| Speech threshold | -55 dBFS if the mic is noise-gated (20th percentile of frames <= -100 dB); otherwise min(-40, p20 + 15) dB |
| Utterances | regions above threshold; gaps < 300 ms merged; blips < 80 ms dropped |
| Transcription | each utterance on its own, 0.5 s padding, with forced alignment: about 20 ms word times |
| "Audible" in cut logic | -50 dBFS on the 10 ms envelope |
| Word start | soft onset (f, s, th, h at -60 to -45 dB) kept up to 150 ms before the aligned start; else last -50 dB moment within 100 ms; a steady hiss into the word kept up to 250 ms |
| Mouth click | burst <= 20 ms then a dip >= 8 dB to <= -45 dB before a non-plosive word: start at the dip (p t k b d g keep their burst) |
| Word end | over after >= 40 ms below -50 dB; a release burst <= 50 ms (the t of "can't") stays; new sound >= 60 ms rising >= 10 dB over the dip = cut at the dip |
| Drawn-out tail | followed up to 0.45 s past the aligned end, then until it drops under -45 dB; hard limit 0.8 s or 20 ms before the next word |
| Cut point | moved to the quietest 10 ms frame in the search window (100 ms before a word, +-30 to 50 ms after one) |
| Gaps inside a kept sentence | removed only if > 150 ms or holding >= 80 ms of sound that is no kept word |
| Joins | 20 ms equal-power (sine/cosine) crossfade, every join |
| Click scan | flag a join if the biggest sample step from 4 ms before to 25 ms after it exceeds 1.5 x the edit's 99.9th-percentile step |
| Numbers in speech | need >= 0.12 s per spoken syllable; shorter = the aligner lost them, take the sound between the neighbours |
| Last-take rule | a later take with >= 0.85 text similarity within the next 60 utterances wins |
| Playback kept on screen | 8 to 15 s, only what is shown; > 15 s needs a written reason; never > 25 s |
| Script check fail | >= 120 ms of audible sound that belongs to no kept word; any filler or doubled word heard on read-back |
| Camera sync | locate with 30 s envelope windows, refine with 3 s windows; reject points > 60 ms off the trend (speaker playback arrives 150 to 200 ms late) |
| Camera drift | fit only on clips with >= 600 s of points; typical -40 to -55 ppm (114 ms over 51 min seen) |
| Lipsync gate | 300 to 3400 Hz band-pass, 2 ms envelope, +-50 ms search, spans >= 2.5 s; every span within half a camera frame (16.7 ms at 29.97 fps); a constant 5 ms clip median is normal |
| Video | span i covers output frames round(o_i x fps) to round(o_(i+1) x fps) on one absolute grid; x264 CRF 16 (or hardware CQ 18), source fps and size; 24-bit PCM audio |
| Real results (for sanity) | 51:15 to 27:30; 39:07 to 20:04; 64:21 to 13:35; 25:41 to 13:56; lipsync within about +-14 ms |
| Chapters | first at 00:00, >= 10 s apart, times from the FINAL export; tags <= 500 characters |
| Overlay captions (optional) | 1080p: 2 to 4 words, bold sans 64 px, white `#FFFFFF`, 6 px stroke `#111111`, centre at 78 % of height (own choice); 4K: double |

### Method
1. Probe every file (`ffprobe`: duration, fps, variable frame rate, audio tracks, bitrate). List stray files. Never
   modify the originals; work in `work/`.
2. Extract the master audio (48 kHz float + 16 kHz mono). Build the 10 ms envelope, choose the threshold, cut the
   recording into utterances. A local voice-activity model is optional and only a second opinion: it mis-handles
   restarts and quiet word endings, the envelope decides.
3. Transcribe EVERY utterance on its own with the local Whisper-style transcriber (see K3) and word timestamps.
   Never trust one full-file pass: it silently drops whole passages and can repeat a sentence over silence.
   Load the model once for all utterances. Spell digits as spoken before aligning.
4. Extra cameras: find each clip in the master by envelope correlation, fit offset + drift per clip, mark warm-up
   clips that match nothing and report them.
5. Write `script.md` by reading the transcript in order (chunks of about 80 lines): one line per sentence the video
   needs, from its last clean take, only the words you mean. Select, never filter: anything not listed is gone.
   Apply the viewer test to every line (would the viewer miss it?): drop echoes, thinking aloud, waiting commentary,
   reactions that state nothing, fragments, a transition said twice. Never drop facts, numbers, prices, offers or
   calls to action. Spoken orders in the recording ("cut this whole part") are obeyed.
6. Turn the script into a cut list: find each line's words, read every edge from the waveform with the rules in
   the table, snap cuts to the quietest frame. Refuse earlier takes, reused words and out-of-order lines.
7. Render the audio with 20 ms crossfades, then read it back: transcribe the edit in chunks and compare with the
   script; scan for unaccounted sound and clicks. Fix only through `script.md`, never by hand-nudging joins.
8. Render the video per span on the absolute frame grid, concat losslessly, mux the edited audio. Frame count must
   equal round(duration x fps) exactly.
9. Lipsync gate per camera, then a contact sheet (4 points across the edit, plus 0.5 s either side of every camera
   switch). Look at it.
10. Optional overlays: transcribe the finished edit for word times (see K4), build an overlay page and composite it
   (step 11). Optional chapters from the final export.
11. Overlay compositing (no alpha output in the tools): for flat captions and lower thirds, the page fills the
   `film` canvas with key green `#00FF00` and draws solid shapes only (no soft shadows, no blur, a 6 px dark stroke
   instead); render it and key it over the edit with ffmpeg. For glass cards or soft shadows use the B2 plate
   method on just that time window.

Cut list shape (seconds in the source; `o` = start in the output, each join overlaps 0.020 s):
```json
{ "fps": 30, "xfade": 0.020,
  "spans": [ { "src": 12.415, "end": 19.880, "o": 0.000,  "line": "U18 | I built the whole deck in one night." },
             { "src": 23.105, "end": 27.640, "o": 7.445,  "line": "U21 | Then the real work started." } ] }
```
Per-span video on the absolute grid, then lossless concat and mux (frames k0 = round(o x fps), n = next k0 - k0):
```bash
ffmpeg -ss 12.415 -i raw.mp4 -frames:v 224 -an -c:v libx264 -crf 16 -pix_fmt yuv420p -r 30 seg/0001.mp4
printf "file 'seg/%s'\n" $(ls seg) > list.txt
ffmpeg -f concat -safe 0 -i list.txt -i edit.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s24le edit.mov
```
Keying flat overlays over the edit:
```bash
ffmpeg -i edit.mov -i overlay.mp4 -filter_complex "[1:v]colorkey=0x00FF00:0.30:0.04[k];[0:v][k]overlay=0:0" -c:a copy edit_captioned.mov
```

### Shot cards

#### P65 Full tutorial recut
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

#### P66 Short clip with captions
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

### Known traps
| What went wrong | Do this instead |
|---|---|
| Whisper word stamps had no gaps; 51 min grouped into 38 "phrases" | Cut points come from the waveform envelope; the transcriber only supplies words |
| A full-file transcription repeated one sentence about 20 times over silence and dropped 488 words of a 64-min file | Transcribe every utterance separately; a full pass is only a coverage report |
| Restarts inside one breath survived a silence-based cut (5 to 9 per project) | Script-first: only listed words exist, then read the edit back against the script |
| The aligner showed one "their" for "their their" | End the kept word at the dip when new sustained sound (>= 10 dB rise) follows |
| "you can't" became "you can", "fix" lost its f | Read edges from waveform shape: keep release bursts <= 50 ms, soft onsets from -60 dB, tails up to 0.45 s |
| Numbers clipped in an approved edit ("five point five" became "five", 8 of 22 numbers) | Align numbers in spoken form; a number shorter than 0.12 s per syllable takes the sound between its neighbours |
| Needed sentences dropped because their numbers kept failing a check | Never trade content for a pass; stop and report the line with evidence |
| A lip smack kept before "So"; the long s of "super" lost 85 ms | Mouth-click rule (start at the dip after a <= 20 ms burst); keep a steady hiss into the word up to 250 ms |
| Clicks at joins inside continuous speech | Do not split a sentence unless the gap is > 150 ms or holds >= 80 ms of stray sound |
| One huge ffmpeg select expression with 448 terms failed to parse; trim + concat drifted half a frame per cut | Render each span on the absolute frame grid, concat losslessly, frame counts must match exactly |
| Cluster of sync points at a constant -170 ms | Desktop audio is recorded digitally while the camera hears speakers late: keep voice points only, reject > 60 ms off trend |
| Drift estimates from -79 to +17 ppm on short clips | Fit drift only on clips with >= 600 s of points; short clips take the median |
| Lipsync check showed +-100 ms on half the spans | It compared against a stale render; always regenerate the reference from the current audio |
| 89 s and 2 x 57 s playback blocks kept whole read as dead air | Playback 8 to 15 s, only what is shown; refuse > 25 s |
| A re-cut reused old segment files with a new span list | Sign the segment folder with a hash of the cut list and wipe it when the cut changes |

### Ship check
- [ ] Originals untouched (sizes and timestamps unchanged); everything written under `work/` and the output folder.
- [ ] `script.md` read as flowing text once more: no echo, no waiting talk, every fact and number still present.
- [ ] Cut list refused nothing silently: no earlier takes, no reused words, lines in recording order.
- [ ] Read-back of the edit: zero fillers, zero doubled words, no stretch >= 120 ms of sound outside kept words.
- [ ] Click scan: no flag inside any 20 ms crossfade.
- [ ] Every number in the script audible in full (spot-listen list in the report).
- [ ] Video frame count = round(audio duration x fps) exactly, for every output file.
- [ ] Each camera clip: lipsync spans within 16.7 ms (at 29.97 fps) of the clip median.
- [ ] Contact sheet read: facecam present where expected, same framing across switches, screen matches the words.
- [ ] Playback blocks 8 to 15 s each (any longer has a written reason, none over 25 s).
- [ ] Captions (if any): test frame at 2.0 s viewed, no green fringe, nothing over the mouth, groups 2 to 4 words.
- [ ] Final file probed: duration, fps, audio present, decodes end to end without errors.
- [ ] Report: raw to edited length and percent, takes used, playback kept, slips worth a listen.

## B2. Intro edit

### What it does
Turns a 20 to 75 s on-camera intro read into a remembered opening: small, clean animated graphics beside the
speaker that show each idea (cards, chips, counters, bars, a real waveform), landing on stressed words, with a
light camera zoom and a sound-effects pass keyed to every move. Inputs: the intro clip, optional brief and accent
colour. Output: `out/final.mp4` with voice + effects mixed, `storyboard.json`, a cue table.

### Numbers
| Property | Value |
|---|---|
| Canvas | 1920x1080 (or 3840x2160 for 4K sources; every px below doubles); source fps (30 default, 60 max) |
| Read clean-up | splice only false starts and dead air: keep 0.08 s before a kept range's first word and 0.15 s after its last; 20 ms equal-power crossfades; ranges >= 0.1 s |
| Safe zone | measured per clip from 8 stills; typical centred face + gestures x 675 to 1175, y 175 to 800 |
| Columns (1080p) | left x 130 to 650; right x 1280 to 1810; vertical anchor y 520 (eye line); chest band top y 860 |
| Edge margin | >= 100 px from every edge at maximum zoom |
| Type | Inter (any similar open-licence grotesque): headline 86 px 700, tracking -0.02 em, line-height 1.0; h2 66 px; sub 34 px 500 `#E5E5EA`; label 24 px 500 `#8E8E93`; big stat 150 px 700, tracking -0.04 em, tabular |
| Text shadow over footage | `0 3px 12px rgba(0,0,0,.45)`; none inside cards; no glow; sentence case |
| Palette | `#FFFFFF` text, `#E5E5EA` secondary, `#8E8E93` muted, `#3A3A3C` subtle UI, `#1C1C1E` dark card, accents `#007AFF` blue, `#34C759` green, `#FF9500` orange, `#FF3B30` red; ONE accent per video (warm light: orange, cool or neutral: blue) |
| Glass card | radius 20 px, fill `rgba(28,28,30,.78)` (or top-light gradient white .15 to .03 over `rgba(18,18,20,.34)`), backdrop blur 20 px, 1.5 px inner stroke `rgba(255,255,255,.18)`, shadow `0 12px 30px rgba(0,0,0,.35)`, padding 24/28, row gap >= 14 px; panels 25 to 75 % of frame width |
| Pill | radius 999, 36 px 700 text, leading 13 px accent dot |
| Ease: snapOut (every entrance) | cubic-bezier(0.08, 0.98, 0.18, 1) |
| Ease: mid (repositions, zoom-outs) | cubic-bezier(0.70, 0.00, 0.30, 1) |
| Ease: exitIn (every exit) | cubic-bezier(0.70, 0.00, 0.84, 0.00) |
| Ease: drift (holds) | cubic-bezier(0.30, 0.00, 0.70, 1) or linear |
| Durations (30 fps) | entrance 20 to 40 f (0.67 to 1.33 s); opacity helper 5 f (0.17 s) inside the move; reaction 10 f; exit 12 to 18 f (0.4 to 0.6 s); punch 12 to 15 f; zoom-out 20 to 24 f |
| Word ramp | per word y +0.9 em, opacity 0, blur 0.12 em to rest; 0.5 s, stagger 0.085 s; optional line scale 1.06 to 1.0 over 0.6 s |
| Card entrance | from x +-110 px, y +30 px, rotation +-3 deg, scale 0.96, opacity 0; 0.8 s snapOut; then drift 12 px along travel |
| Mask slide-up | y 115 % to 0, 0.7 s; mask side padding 200 px so sideways exits are not clipped |
| Exits | slide away 0.45 s exitIn, or scale 1.0 to 1.08 + fade 0.4 s for centred items |
| Overlap rule | next movement starts at the midpoint of the previous one: at = prevStart + 0.5 x prevDur |
| Hold rule | anything on screen > 1.5 s drifts (20 to 40 px at 4K, or +-1 % scale) |
| Zooms | punch 1.05 to 1.09 in 0.45 to 0.5 s, then drift to +1.5 to 2 % linearly over 2 to 3 s; zoom-out 0.7 to 0.8 s mid; opening push 1.00 to 1.03; final push to 1.12 into the cut; origin between face and active column |
| Peak travel | <= 7 px per frame at 1080p (no motion blur available; never fake it with big blurs) |
| Sync | entrance start = stressed word start - 0.08 s; rows on their own words; counters run the length of their phrase |
| Pace | one card per thought: about 5 s for dense reads, 8 to 12 s for reflective; >= 5 cards; empty frames on personal lines |
| SFX levels | whooshes -22 to -31 dB, clicks -20 to -28, ticks -28 to -32, blips -20 to -24; SFX median 12 to 20 dB under the voice |
| SFX density | <= 8 cues per 5 s; never the same sound twice within 1.5 s; pan left column -0.35, right +0.35 |
| Mix | voice + effects about -14 LUFS (K5) |

### Method
1. Make the project (K1) at the source size and fps, duration = clip length. Copy the clip; never modify the original.
2. Transcribe the read to `words.json` (K3/K4). If it has false starts or long dead air, splice them out first
   with ffmpeg (ranges and padding from the table, 20 ms crossfades) and transcribe again; never trim a good read.
3. Frame study: 8 stills across the clip into one sheet. Write `safeZone`, `columns` and `accent` into
   `storyboard.json`.
4. Plate: extract the clip's frames into `assets/plate/` at the project fps (snippet below). The page draws frame
   round(t x fps) + 1 into the `film` canvas, so glass blur and soft shadows composite correctly (the tools have no
   alpha output). Wait for the first plate image in `FILM.ready`.
5. Storyboard one card per spoken thought: id, start/end, column, content (kicker, headline <= 5 words per line,
   <= 2 lines, rows, pills, bars, counter), motion in/hold/out, zoom. Visualise, do not caption: a card is a small
   piece of UI that shows the idea, text is its label. A card that is only a kicker for more than 0.5 s is a bug.
6. Build `shots.js`: one table of named times at the top (from `words.json`), every element's transform a pure
   function of t through the four eases. Each moving thing gets its own wrapper per movement (entrance, drift,
   exit never fight over one transform). The camera zoom scales the plate and the graphics layer together.
7. Preview stills at every landing, every mid-transition and every zoom peak; fix collisions with the safe zone,
   clipped exits, crowding at zoom; re-preview. Then a 12-frame sheet.
8. Sound: write `cues.json` from the same named times. Whoosh on the fastest part of a move (start of an entrance,
   middle of a slide, end of an exit), click/blip on the landing frame, ticks for counters and rows, one `thud` or
   `riser` at most for the biggest moment. Silence on clean-footage moments and slow zooms. Mix voice + cues (K5).
9. Render with the mix as audio; probe; report a table time / card / motion / zoom / sound.

Plate extraction and the storyboard card shape:
```bash
ffmpeg -i intro.mp4 -vf fps=30,scale=1920:1080 -q:v 3 my-intro/assets/plate/%05d.jpg
```
```json
{ "id": "c3", "start": 7.37, "end": 13.10, "stressedWord": "nine", "column": "right",
  "content": { "kicker": "Last season", "counter": { "from": 0, "to": 9, "unit": "beds" } },
  "motion": { "in": ["cardIn", "count"], "hold": "drift y-12", "out": ["cardOut"] },
  "zoom": { "at": 7.45, "scale": 1.06, "origin": "40% 42%", "driftTo": 1.02, "outAt": 12.2 } }
```
Ease helper (cubic-bezier solved per frame, pure function of t):
```js
const bez = (x1, y1, x2, y2) => (p) => { let lo = 0, hi = 1, s = p;
  for (let i = 0; i < 24; i++) { s = (lo + hi) / 2; const x = 3*(1-s)*(1-s)*s*x1 + 3*(1-s)*s*s*x2 + s*s*s; x < p ? lo = s : hi = s; }
  return 3*(1-s)*(1-s)*s*y1 + 3*(1-s)*s*s*y2 + s*s*s; };
const snapOut = bez(.08,.98,.18,1), mid = bez(.7,0,.3,1), exitIn = bez(.7,0,.84,0);
const k = (t, t0, dur, ease) => ease(Math.min(1, Math.max(0, (t - t0) / dur)));
```

### Shot cards

#### P67 Full intro with glass cards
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

#### P68 Counter card beat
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

### Known traps
| What went wrong | Do this instead |
|---|---|
| Generic fades, back-out pops and 0.3 s crossfades looked like a template | Only the four eases; things move in and out, opacity is a 5-frame helper inside the move |
| 24 to 40 px blurs on whole panels looked messy | Per-word blur of 0.12 em is the only animated blur; a card's backdrop blur is a material and never animates |
| A tiny pause at the end of a move killed the smoothness | Start every chained move at the midpoint of the previous one, each on its own wrapper |
| Cards sat dead still for seconds | Every hold over 1.5 s drifts a few px or 1 % scale; never a wobble or loop |
| Camera shake (wiggle) rejected on sight | Zooms only: punch 5 to 9 %, drift 1.5 to 2 %, mid-ease release |
| Quick zoom jumps read as jarring | Slow and tasteful or clearly intended; dial amounts down, never up |
| Captions of the read felt corny | Visualise the idea (counter, bars, chips, waveform from the real envelope); text is a label |
| A lone 20 px chip or a kicker with nothing under it | Panels 25 to 75 % of the frame width; an empty card visible > 0.5 s is a bug |
| Text drifted into the face at zoom | Measure the safe zone per clip; bias the zoom origin toward the active column; keep 100 px margins at max zoom |
| Sideways exits clipped at the mask edge | Give masks 200 px side padding (negative margin to match) |
| A card arrived long before its first row | Card lands about 0.45 s before its first row's word |
| Tilted yellow "highlighter" jokes did not fit the house taste | No one-off tilted marker texts; nothing over the face |
| The same whoosh twice in a row sounded cheap | Never the same sound within 1.5 s; vary pitch rate 0.94 to 1.08 |
| Sounds on slow drifts and zooms cluttered the mix | Sound only where something moves fast or lands; silence on clean-footage moments |
| Changed animation times, old cue list | Cues read the same named times as the page; re-mix after every timing change |

### Ship check
- [ ] Original clip untouched; splice (if any) only removed false starts or dead air.
- [ ] Stills read at every landing, mid-transition and zoom peak; zero overlaps with the safe zone.
- [ ] Every entrance snapOut, every exit exitIn, every reposition mid; no other ease except a 10-frame reaction.
- [ ] Each chained move starts at the previous move's midpoint; every hold over 1.5 s drifts.
- [ ] No crossfade, no glow, no shake, no blur above 0.12 em.
- [ ] Each graphic starts 0.08 s before its stressed word (check 5 against `words.json`).
- [ ] Headlines <= 5 words per line, <= 2 lines; text >= 100 px from edges at max zoom.
- [ ] Zooms within 1.05 to 1.09 punch, final push <= 1.12.
- [ ] One accent colour only, from the palette.
- [ ] Cue list: <= 8 per 5 s, no repeat within 1.5 s, nothing on clean moments, nothing past the end.
- [ ] Effects 12 to 20 dB under the voice; mix about -14 LUFS.
- [ ] Final probed: size, fps, duration = clip (or spliced clip), audio present; 12-frame sheet read.
