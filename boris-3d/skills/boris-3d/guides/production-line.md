# The production line (L1 to L9)

Every job runs these nine steps in order, whatever the style and whichever route. Steps are short on purpose: the
style file holds the look, the toolkit (K1 to K8) holds the mechanics, this file holds the order and the gates.

The method in one sentence: lock the words, agree on one picture, build to that picture, prove it with one frame,
then render.

## L1. Brief

Read the request and fill this in without asking, from the request and the style file's defaults:

```
Style:      <style name>            Route: <shipped engine | three.js page | Blender MCP>
Format:     <1080x1920 | 1920x1080>, <30> fps, <seconds> s
Topic:      <one line>              Angle: <the one idea the viewer leaves with>
Voice:      <user recording | local TTS | none>, <words per minute>
Captions:   <burned | srt only | none>      Music: <none | bed>
Delivery:   <folder>/out/final.mp4
```

Ask the user only for what cannot be inferred and would waste the whole build if guessed wrong: the topic when there
is none, a real person or brand they want shown, their own footage or voice file. Ask once, in one message, together
with the brief. Everything else: choose, state the choice in one line, move on.

Length defaults: shorts 30 to 45 s, explainers 60 to 120 s, single shots 4 to 8 s. If the user gave a length, obey it
within 5 %.

## L2. Reference stills

A still is the contract. Fixing a still costs seconds, fixing a finished render costs the evening.

- The user attached pictures: study layout, palette, type, light, how much is in focus. Take the style, never the
  specifics (no real logos, faces or names from a reference).
- No pictures: the style file's Fingerprint table is the reference. Describe the hero frame in four lines (what is
  in frame and where, palette, light, text on screen) before building.
- An image generator is connected and the user wants it: one generated frame of the hero moment is allowed as a
  target. It is optional and never required by any style here.
- For anything real (a place, a machine, a historical object) look at real photos first and note three facts that
  make it recognisable. Public-domain pictures may be used in the film with the credit recorded.

## L3. Script, voice, word timing

Follow K3. Output of this step: `script.txt`, `audio/voice.wav`, `words.json`, `captions.json`.

- Hook in the first 2 seconds: the strongest claim or picture first, no greeting, no "in this video".
- One idea per sentence, one picture per clause. Cut every sentence that has no picture.
- End on the payoff or on a line that loops back to the first frame. Nothing after the last word.
- Show the script to the user only if they asked to approve it; otherwise continue.
- The voice is final before any picture is built. Re-recording later moves every cut.

## L4. Shot list timed to the words

A table, one row per shot, built from `words.json`:

```
#  start  end    words spoken              picture (literal)                 camera            text / callout     sfx
1  0.00   1.62   "Casinos have no clocks"  wide of the floor, no clock wall  push in 5 %/s     -                  whoosh@0.0
2  1.62   3.10   "and that is on purpose"  dealer taps bare wrist            close, static     ON PURPOSE @2.4    pop@2.4
```

- Start and end come from word times: a shot starts 0.08 s before its first word and ends on its last word.
- Shot length follows the style file (its Fingerprint table gives the range). No shot shorter than it can be read.
- Vary shot size: never three shots in a row at the same size and angle.
- Mark the hero shot (the one the test frame will show).
- Write the list to `shots.md` in the project. It is the plan the build and the sound cues both follow.

## L5. Build

- Shipped engine route: read `guides/engines.md`, then the engine's own skill folder; write scene files against the
  engine and drive it with `TOOLS/engine.mjs`.
- three.js page route: K1 plus the style file's "Route A".
- Blender MCP route: K2 plus the style file's "Route B".

Order inside the build, on every route: sets and layout, then characters and props, then light, then camera moves,
then acting and element animation, then text, then the finishing passes. Build the hero shot first, completely,
before any other shot: it proves the look, and every other shot reuses its parts.

## L6. One test frame

Render one frame of the hero shot at the final size (K8 step 1). Look at it yourself and compare with the Fingerprint
table and the L2 reference, point by point. Fix what is off. Only then show it to the user, with one line: what it is
and what comes next. If the user said "do not ask, just make it", skip the showing, not the frame.

A shot with two states (before and after a reveal, wide and pushed in) gets one frame of each.

## L7. Fix loop

Run the K8 review on a sheet of the whole film, then fix in this order: wrong content, framing, timing, look, polish.

- Re-render only what changed: single frames with `--t`, parts with `--from --to --scale 0.5`.
- Every fix is checked with a new frame. Never report a fix that was not looked at.
- Check the style file's "Known traps" table before inventing a fix: most problems are already listed there with the
  cure.
- After two rounds that do not converge on a shot, simplify it (fewer objects, a static camera, a closer framing) and
  say so in the report.

## L8. Render, captions, sound, encode

1. Sound cues from the shot list (K5), mix (K6).
2. Full render with the mix (K7). On a slow machine render in parts with `--from --to` and join with ffmpeg concat.
3. Verify the file: duration, size, frame rate, audio stream present, first frame not black, last frame not empty.
4. Run the style file's "Ship check" on the real file. Extract three frames from the mp4 itself
   (`ffmpeg -ss 2 -i out/final.mp4 -frames:v 1 out/check_2s.png`) and look at them: the encode can differ from previews.

## L9. Report

Short and true. Template:

```
Done: <path>/out/final.mp4 (<W>x<H>, <fps> fps, <seconds> s, <MB> MB)
Style and route: <style>, <route>
What is in it: <3 to 6 lines: shots, voice, captions, sound>
Checked: <frames looked at, ship check result, loudness numbers>
Not perfect: <anything that fell short, estimated timing, simplified shots, missing assets>
Credits: <third-party pictures, sounds, models with licence>, or "none, everything was made here"
Change it: <the one command to re-render after an edit>
```

Never write "tested" for something that was not looked at, and never hide a failed step: say what failed and what
was done instead.
