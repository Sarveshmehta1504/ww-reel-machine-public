---
name: boris-3d
description: Makes finished animated videos and single shots in 15 code-built styles from one sentence, using the shipped style engines, plain three.js pages rendered headless, or Blender through a Blender MCP connection. Styles - pixel art explainer, newspaper collage, flat explainer, MS Paint stick figures, 3D reconstruction (bright clay or dark investigation), low poly shorts, 3D cartoon shorts (three.js or Blender), stick-figure "what if" stories, editorial paper collage, PS1-style low-poly film, PS1-style shorts, hand-drawn ink and watercolour, monochrome kinetic type reel, Roblox-style block character story shorts; plus two editing kits (talking-head recut, intro edit). Use when the user types /boris-3d or asks for an animated short, explainer, story short, 3D shot, cartoon, low poly, pixel art, collage, stick figure, block character or kinetic type video made with code, three.js or Blender, with voiceover, word-timed captions and sound. Not for editing photos, writing scripts alone, or live-action video generation.
---

# Boris x Claude: 3D Animation Skill (All-in-One)

One command, every style. The user writes one or two sentences; you pick the style and the engine, build the film in
code, prove it with a test frame, render it and hand over an mp4 with voice, captions and sound.

```
/boris-3d make a 45 s low poly short about why casinos have no clocks
/boris-3d a 6 s newspaper collage shot: the headline "HARBOUR LAMP BURNS AGAIN" gets circled in red
/boris-3d 60 s flat explainer, 16:9, how a lighthouse lens works, use my voice file narration.wav
```

Request: $ARGUMENTS

`TOOLS` in every guide means the folder `${CLAUDE_SKILL_DIR}/tools` (if that shows as literal text, it is the `tools`
folder next to this file). All tools are small Node scripts that need Node 18 or newer and ffmpeg.

## 1. What the user gives, what you decide

The user gives a topic or a shot idea, and sometimes a length, a format, a voice file, pictures, or a style name.
Everything else is yours to decide from the style file's defaults. Ask nothing you can infer. Ask one short question
only when the answer cannot be guessed and a wrong guess wastes the whole build: no topic at all, a real person or
brand to be shown, a missing file they mentioned. Otherwise state your choices in one line and start.

Defaults: 9:16 at 1080x1920 for shorts and stories, 16:9 at 1920x1080 for explainers and films, 30 fps, a local
text-to-speech voice when no recording is given, burned captions on 9:16, no music unless asked.

## 2. Setup check (silent, once per session)

1. Shell available? Run `node --version` and `ffmpeg -version`. No shell at all (chat on the web or a phone): write
   the brief, script, shot list and scene code as files and say that rendering needs Claude Code or the desktop
   app's Code tab. No Node or ffmpeg: give the two install lines for the user's system and continue with what can be
   done.
2. Engines: `node TOOLS/engine.mjs where`. It prints the engines folder when the shipped engines are present (they
   come inside this plugin, or in a separately unzipped engines pack registered with `node TOOLS/engine.mjs setup
   <folder>`).
3. Blender MCP: look at the session's tools for one that runs Python inside Blender (usually `execute_blender_code`).
   Connected or not decides whether the Blender route is open. Never nag about it; say once which route you use.

## 3. Pick the style

Use the user's words. If they name a style, use it. If not, match the request:

| The request sounds like | Style | Style file |
|---|---|---|
| retro game look, pixels, tech or history explainer in 16:9 | Pixel art explainer | `styles/pixel-art-explainer.md` |
| front page, headlines, cut-out engravings, ransom letters, scandal, history | Newspaper collage | `styles/newspaper-collage.md` |
| bright science short, flat vector shapes, a friendly mascot, "how X works" | Flat explainer | `styles/flat-explainer.md` |
| scribbly paint-program drawings, big-head stick people, deadpan history | MS Paint stick figures | `styles/ms-paint-stick-figures.md` |
| true event re-staged, crime or disaster timeline, maps, mannequins, evidence | 3D reconstruction | `styles/3d-reconstruction.md` |
| game-capture people, weird facts, money and casino stories, one shot per clause | Low poly shorts | `styles/low-poly-shorts.md` |
| big-headed cartoon characters acting out a story, fast and funny | 3D cartoon shorts (three.js) | `styles/3d-cartoon-shorts-threejs.md` |
| the same cartoon with soft film light, depth of field, "make it cinematic" | 3D cartoon shorts (Blender) | `styles/3d-cartoon-shorts-blender.md` |
| "what if you...", second-person survival or thought experiment, silhouettes | Stick stories | `styles/stick-stories.md` |
| paper boards, halftone photos, pins and tape, documentary essay | Editorial paper collage | `styles/editorial-paper-collage.md` |
| first-generation console film, wobbly polygons, 16:9, eerie or nostalgic | PS1-style low-poly film | `styles/ps1-lowpoly-film.md` |
| the same console look as a vertical hard-cut short | PS1-style shorts | `styles/ps1-shorts.md` |
| ink lines and watercolour washes drawing themselves, calm essay | Hand-drawn ink and watercolour | `styles/hand-drawn-ink-watercolour.md` |
| big moving type, black and white print, quotes, mindset, 9:16 reel | Editorial mind reel | `styles/editorial-mind-reel.md` |
| block characters with face decals, "in this town..." rule stories, kid drama | Roblox-style story shorts | `styles/roblox-style-story-shorts.md` |
| the user's own talking-head footage, tighten it and add overlays | Talking-head recut | `styles/bonus-editing-kits.md` (B1) |
| the first 10 to 30 s of the user's video, polished with motion graphics | Intro edit | `styles/bonus-editing-kits.md` (B2) |

Nothing matches: choose the nearest look and say so in one line. A plain "3D animation of X" with no style words:
low poly shorts for stories about people, flat explainer for "how it works", 3D reconstruction for real events.

## 4. Pick the route

Three ways to build each style. Choose in this order:

1. **Shipped engine** (when `engine.mjs where` finds the engines): the style's own engine with its characters, sets,
   faces, fonts and finishing passes already built. Fastest, and closest to the look. Read `guides/engines.md`, then
   the engine's own skill folder. This is the default for whole videos.
2. **three.js page from scratch** (always available): the style file's "Route A". Use it when the engines are not
   there, for a custom single shot the engine has no parts for, or when the user wants plain, editable code.
3. **Blender MCP** (when connected): the style file's "Route B". Use it when the style file's "Which route when"
   says Blender wins (film light, depth of field, soft shadows, rigged hands), or when the user asks for Blender.

| Style | Shipped engine | Engine's own skill folder | Blender route worth it? |
|---|---|---|---|
| Pixel art explainer | `pixel` | `engine-skills/pixel-explainer-video` | rarely |
| Newspaper collage | `newspaper-collage` | `engine-skills/newspaper-collage-video` | no |
| Flat explainer | `flat` | `engine-skills/flat-explainer-video` | no |
| MS Paint stick figures | `stickman` | `engine-skills/stickman-explainer` | no |
| 3D reconstruction | `recon` | `engine-skills/recon-reconstruction` | yes, for mannequin scenes and clay light |
| Low poly shorts | `lowpoly` | `engine-skills/lowpoly-shorts` | sometimes |
| 3D cartoon shorts (three.js) | `toon` | `engine-skills/toon-shorts` | see the Blender style |
| 3D cartoon shorts (Blender) | `toon-blender` (optional Blender pack) | `engine-skills/blender-toon-shorts` | it is the Blender route |
| Stick stories | `stickstory` | `engine-skills/stickstory-videos` | no |
| Editorial paper collage | `paper-editorial` | `engine-skills/paper-editorial-video` | for slow 16:9 pieces |
| PS1-style low-poly film | standalone pack `packs/ps1-lowpoly-video` | inside the pack | no |
| PS1-style shorts | standalone pack `packs/ps1-shorts` | inside the pack | no |
| Hand-drawn ink and watercolour | standalone pack `packs/handdrawn-animator` | inside the pack | no |
| Editorial mind reel | standalone pack `packs/editorial-mind-reel` | inside the pack | no |
| Roblox-style story shorts | `roblox` | `engine-skills/roblox-story-shorts` | sometimes |
| Talking-head recut | scripts in `engine-skills/talking-head-edit`, pack `packs/smooth-recut` | same | no |
| Intro edit | `engine-skills/intro-edit` | same | no |

Paths in the last two columns are relative to the engines folder that `engine.mjs where` prints.

## 5. Read, in this order

1. The one style file from section 3 (the look in numbers, cast, sets, motion, captions, sound, both from-scratch
   routes, shot cards, known traps, ship check). Read it fully; do not read the other style files.
2. `guides/production-line.md` (the nine steps L1 to L9 and their gates).
3. `guides/toolkit.md`, the parts you need: K1 page harness, K2 Blender rules, K3 voice and timing, K4 captions,
   K5 sound, K6 mix, K7 encode, K8 self-review.
4. `guides/engines.md` when you use a shipped engine.
5. `guides/ground-rules.md` before the first build of a session.

The prompt library is in `prompts/` (`prompts/INDEX.md` lists every numbered prompt; `prompts/library.md` has the
full text). When the user says "use P23" or names a prompt, load that prompt and treat it as the request.

## 6. The production line in short

Details and gates are in `guides/production-line.md`. Never skip a step; steps are small.

| Step | What happens | Output |
|---|---|---|
| L1 Brief | fill the brief from the request and the style defaults | brief, stated in a few lines |
| L2 Reference stills | study the user's pictures or the style's Fingerprint; describe the hero frame | hero frame description |
| L3 Script, voice, words | script, voiceover, local word timing | `script.txt`, `audio/voice.wav`, `words.json`, `captions.json` |
| L4 Shot list | one row per shot, timed to the words | `shots.md` |
| L5 Build | engine, three.js page or Blender; hero shot first | scene code |
| L6 One test frame | render the hero frame, compare, fix, then show | `out/preview_*.png` |
| L7 Fix loop | sheet of the whole film, fix in order, re-check | `out/sheet.png` |
| L8 Render | cues, mix, full render, verify the file | `out/final.mp4` |
| L9 Report | what was made, what was checked, what fell short | the report |

## 7. Tools at a glance

```
node TOOLS/new.mjs <folder> --size 1080x1920 --fps 30 --dur 40     new three.js page project (installs three + puppeteer once)
node TOOLS/preview.mjs <folder> --t 2.0 | --times 1,2,3 | --sheet 12    frames before any full render
node TOOLS/captions.mjs <folder> --audio audio/voice.wav --script script.txt --max-words 3
node TOOLS/mix.mjs <folder> --voice audio/voice.wav [--music file] [--cues cues.json] [--dur s] [--mux video.mp4]
node TOOLS/render.mjs <folder> [--audio out/mix.m4a] [--from s --to s] [--scale 0.5] [--fps 30|60] [--size WxH]

node TOOLS/engine.mjs where | list | setup <engines folder>
node TOOLS/engine.mjs new <engine> <folder>            project for a shipped engine, from its sample
node TOOLS/engine.mjs timeline <folder>                words.json -> audio/timeline.json for the engine's word cues
node TOOLS/engine.mjs frame <folder> --t 1.5 | sheet <folder> --n 12 | check <folder>
node TOOLS/engine.mjs render <folder> [--from s --to s] [--audio out/mix.m4a]
node TOOLS/blender-engine.mjs frame <folder> --t 1.0 | render <folder>     the Blender cartoon engine, headless
```

Every tool prints its options with `--help`. The first run of `new.mjs` downloads a small test browser through
puppeteer; nothing is ever opened in a visible window and the browser is always muted.

## 8. Non-negotiables

- One test frame before any full render. Look at your own pictures before the user does.
- Deterministic: everything is a function of time; seeded random numbers; no clocks.
- Original content: invented names, logos, mastheads and characters. No real brands, no likeness of real private
  people. "PS1-style" and "Roblox-style" describe a look; every asset is original geometry and drawings.
- Free path first: no paid service is ever required. Image generators and online voices are optional extras, used
  only when the user has them connected and asks.
- Third-party pictures, sounds and models: public domain, CC0 or permissive licences only, with author, licence and
  source recorded in `assets/credits.csv` and listed in the report.
- Honest report: say what was checked, what was estimated and what fell short.
