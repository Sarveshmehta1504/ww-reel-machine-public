# The shipped engines

The engines folder holds the real style engines: for each style its runtime (engine code, characters, sets, props,
faces, fonts, sounds, vendored three.js), the engine's own skill folder (how to write scenes for it), a small sample
project, and shared asset libraries. They run in a headless browser page driven by `TOOLS/engine.mjs`. No app, no
account, no server besides a local page server that the tool starts and stops by itself.

## Find the engines

```
node TOOLS/engine.mjs where      # prints the engines folder, or says it is not found
node TOOLS/engine.mjs list       # the engines inside it
```

The tool looks in this order: the environment variable `BORIS_ENGINES`, the folder remembered by `setup`, the `pack`
folder inside this plugin, then a separately unzipped `boris-3d-engines` folder in the home, Downloads, Documents or
Desktop folder. If the user unzipped the engines somewhere else, ask once where, then run
`node TOOLS/engine.mjs setup <that folder>`; it is remembered for every later session.

Not found and the user does not want to install them: build the style from its style file with Route A (three.js
page) or Route B (Blender). Say once that the shipped engine would be faster and closer to the look.

```
<engines folder>/
  host/               the page that loads an engine, a project's scenes and its word timeline
  engines/<id>/       engine.js, models.js, lib/, fonts/, vendor/ ... one folder per engine
  engine-skills/<name>/   SKILL.md + references (scene API, catalogue of cast and props, pitfalls) + scripts
  samples/<id>/       a 4 to 6 second project that renders as it is: the pattern to copy
  library/            reusable modules, recipes and recorded pitfalls
  packs/<name>/       standalone style packs with their own renderers
  voice-tools/        local voice and word-timing scripts (Python), optional
```

## The loop for a page engine

```
node TOOLS/engine.mjs new <engine> my-video --format vertical     # or landscape; copies the sample
#   write script.txt, make audio/voice.wav (K3)
node TOOLS/captions.mjs my-video --audio audio/voice.wav --script script.txt
node TOOLS/engine.mjs timeline my-video        # words.json -> audio/timeline.json, the engine's word cues
#   write scenes/*.js against the engine (read its skill folder first), list them in project.json "scenes", set "end"
node TOOLS/engine.mjs frame my-video --t 2.0 --scale 0.5          # one still -> out/frame_2.00.png
node TOOLS/engine.mjs sheet my-video --n 12                       # the whole film on one sheet
node TOOLS/engine.mjs check my-video --layout                     # every frame drawn once + the engine's layout pass
node TOOLS/engine.mjs events my-video                             # the scenes' sound events -> draft cues.engine.json
node TOOLS/mix.mjs my-video --voice audio/voice.wav --cues cues.json --dur <end>
node TOOLS/engine.mjs render my-video --audio out/mix.m4a         # -> out/final.mp4
```

A project is small because the engine files are served from the engines folder, never copied:

```
my-video/
  project.json          { "engine": "<id>", "title": "...", "scenes": ["s01_open", "s02_..."], "end": 42.5,
                          "settings": { "format": "vertical" | "landscape", "look": "...", ... } }
  scenes/s01_open.js    imports from '../engine.js' and '../models.js', declares shots
  audio/timeline.json   phrases with word times (made by `engine.mjs timeline`)
  audio/voice.wav       the narration
  assets/               pictures and other files the scenes load ("images" in project.json maps names to files)
  out/                  stills, sheets, the mix, final.mp4
```

Rules that hold for every page engine:

- Read the engine's own skill folder before writing a scene: `engine-skills/<name>/SKILL.md`, then
  `references/engine_api.md`, the catalogue file (cast, poses, props, places) and the pitfalls file. The style file in
  this skill gives the look and the prompts; the engine skill folder gives the exact scene API.
- Start from the sample: `samples/<id>/scenes/*.js` shows a correct, small scene for that engine.
- Times come from spoken words: scenes ask the timeline for the moment a word is said (each engine has a `cue` or
  `at` function). So `audio/timeline.json` must exist and contain the words the scenes ask for, in order.
- `"end"` in `project.json` is the film length in seconds: the last word's end plus a short tail (0.3 to 0.6 s).
- The 9:16 format is spelled `vertical` for most engines and `portrait` for the flat engine; `engine.mjs new --format`
  writes the right word. `landscape` is 16:9 everywhere.
- The engine draws its own captions from the timeline when its settings turn them on. Do not add a second caption
  layer on top.
- `engine.mjs render` uses the engine's own encoder inside the page (fast, hardware where available) and ffmpeg only
  joins picture and sound. If an export stops, run `check` first: a shot that throws stops the encoder.

## What the engine skill folders mention that you do not have

The engine skill folders were written for a desktop app that wrapped these engines. They name app tools and app
steps. Nothing is missing; use these instead:

| The engine docs say | Use |
|---|---|
| "render frames", "check the preview", stills, motion strips | `engine.mjs frame --t` (several times 1/30 s apart for motion), `engine.mjs sheet` |
| "list shots", project info | `engine.mjs info` |
| "check layout" | `engine.mjs check --layout` |
| the export, the render queue | `engine.mjs render` |
| voiceover step, "clean audio", "time words", the timeline being "ready" | K3: your voice file, `captions.mjs`, then `engine.mjs timeline` |
| the sound design step, `scripts/sound_design.py`, beds, the event pass | `engine.mjs events` for the draft cues, then `mix.mjs` (K5, K6). The Python sound scripts in the skill folders also work if Python with numpy and scipy is installed; they are optional |
| image generation or sprite generation tools | Optional, and never required. Free path: public-domain pictures with credits, pictures drawn in code, and the seed sprites that ship with the engine. The style file says exactly how |
| web image tools, model and terrain fetch scripts | The scripts in the engine skill folder run on their own (Python); they use free public sources and record credits |
| library tools (modules, recipes, pitfalls) | Read the files in `library/` directly |
| project settings panels, looks, sliders | The `"settings"` object in `project.json`; the engine card in the style file lists the keys |
| character maker, asset uploads | Write the character or asset entries by hand as the engine card describes |
| editor steps ("click", "open the panel"), accounts, plans | Ignore: there is no app |

The same list by the tool names that appear in the engine documents:

| Name in the engine docs | Here |
|---|---|
| `render_frames`, `check_preview` | `engine.mjs frame`, `engine.mjs sheet` |
| `check_layout` | `engine.mjs check --layout` |
| `list_shots` | `engine.mjs info` |
| `narration` | read `script.txt` and `audio/script_timed.txt` (written by `engine.mjs timeline`) |
| `get_selection` | does not apply (it read the app editor's selection) |
| `web_image` | find a public-domain or openly licensed picture yourself, save it under `assets/`, record the credit |
| `make_image`, `make_sprites` | optional: an image generator if the user has one connected; otherwise the free path in the style file |
| `remember_rule` | write the rule into a `NOTES.md` in the project so the next session reads it |

Any other tool name in an engine document (prop viewers, target painters, texture makers and the like) was an app
convenience. Build the thing in a scene and look at it with `engine.mjs frame`; skip steps that need a paid service.

## The engines

| Engine id | Style file | Engine skill folder | Notes |
|---|---|---|---|
| `pixel` | pixel-art-explainer | `pixel-explainer-video` | 16:9 |
| `newspaper-collage` | newspaper-collage | `newspaper-collage-video` | pictures come from you (public-domain cut-outs or code-drawn art) |
| `flat` | flat-explainer | `flat-explainer-video` | its 9:16 word is `portrait` |
| `stickman` | ms-paint-stick-figures | `stickman-explainer` | ships seed sprites; more people need drawing in code or your own sprites |
| `recon` | 3d-reconstruction | `recon-reconstruction` | two looks; map, terrain and model fetch scripts are optional |
| `lowpoly` | low-poly-shorts | `lowpoly-shorts` | large asset library (characters, animation clips, sets, props, sounds) |
| `toon` | 3d-cartoon-shorts-threejs | `toon-shorts` | cartoon cast, painted faces, dressed sets |
| `stickstory` | stick-stories | `stickstory-videos` | silhouette cast, layered sets |
| `paper-editorial` | editorial-paper-collage | `paper-editorial-video` | boards, halftone pictures, text animators |
| `roblox` | roblox-style-story-shorts | `roblox-story-shorts` | brings its own page: the same commands work, `check` does not apply |
| `starter` | (none) | `starter-style` | a plain base engine for building a new look of your own |
| `toon-blender` | 3d-cartoon-shorts-blender | `blender-toon-shorts` | optional Blender pack, runs in Blender: see below |

Each style file has a section "Route 0: the shipped engine" with that engine's settings, reading order and limits.

## The Blender cartoon engine

It is a separate, optional download (large) and runs in Blender, not in the page host.

```
node TOOLS/blender-engine.mjs setup <the unzipped boris-3d-blender-pack folder>    # once
node TOOLS/blender-engine.mjs where          # shows the engine, the Blender and the Python it found
node TOOLS/engine.mjs new toon-blender my-video
node TOOLS/blender-engine.mjs frame my-video --t 1.5 --scale 0.5 --samples 16
node TOOLS/blender-engine.mjs check my-video
node TOOLS/blender-engine.mjs render my-video --audio out/mix.m4a
```

It needs Blender 5.x (the engine sets options that 4.x does not have) and a Python 3 with Pillow for the face
drawings. Pass `--blender <path>` or set `BORIS_BLENDER` when Blender is not in the usual place. With a Blender MCP
connection the same engine scripts can be executed inside the open Blender in small blocks; the engine card in the
Blender cartoon style file gives the order. Renders are slow compared with the page engines: do the test frame at
half scale and low samples, time it, and say how long the full film will take before starting.

## The standalone packs

Four styles and one editing kit come as complete packs with their own template project and render scripts:
`packs/ps1-lowpoly-video`, `packs/ps1-shorts`, `packs/handdrawn-animator`, `packs/editorial-mind-reel`,
`packs/smooth-recut` (plus `packs/pixel-explainer-video`, a self-contained edition of the pixel engine). Read the
pack's own SKILL.md and follow its setup section: most need `npm install` inside their template folder (puppeteer or a
canvas library) and ffmpeg. Their documents may name the same app steps as above; the same replacements apply. The
voice, caption and mix tools of this skill work with every pack.

## Honesty about what was run

Before release, each page engine (`flat`, `toon`, `lowpoly`, `pixel`, `roblox`, `stickstory`, `starter`,
`paper-editorial`, `stickman`, `newspaper-collage`, `recon`) rendered its sample through `engine.mjs` on a Mac with
no app present. The Blender cartoon runner and the standalone packs were packaged from working sources but were not
run again through these tools: expect one extra round of fixes on the first run, and tell the user so if they ask
how sure the result is.
