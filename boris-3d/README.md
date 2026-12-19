# Boris 3D

One command, `/boris-3d`, that turns a sentence into a finished animated video in 15 code-built styles: pixel art
explainer, newspaper collage, flat explainer, MS Paint stick figures, 3D reconstruction, low poly shorts, 3D cartoon
shorts (three.js and Blender), stick stories, editorial paper collage, PS1-style film and shorts, hand-drawn ink and
watercolour, kinetic type reel, and Roblox-style block character story shorts. Two bonus editing kits are included.

## Use it

1. Add the plugin: in Claude open Plugins, choose Add, then Upload plugin, and drop this zip in (do not unzip it).
   In Claude Code you can also start with `claude --plugin-dir boris-3d.zip`.
2. Have Node 18 or newer and ffmpeg installed. For the Blender route, open Blender with a Blender MCP connection and
   click Allow when Claude asks to control it. Without Blender everything runs through three.js pages rendered by a
   headless browser.
3. Type `/boris-3d` and one or two sentences, for example:
   `/boris-3d make a 45 s low poly short about why casinos have no clocks`

Claude picks the style and the engine, writes the script, makes the voiceover with a local voice, times captions to
the words with a local transcriber, builds the scenes, shows one test frame, then renders an mp4 with sound.

## What is inside

- `skills/boris-3d/SKILL.md`: the router. It picks the style and the route and loads only what the job needs.
- `skills/boris-3d/styles/`: one guide per style with the look in numbers, build routes, prompts, traps and checks.
- `skills/boris-3d/guides/`: the production line, the shared toolkit, the engines guide and the ground rules.
- `skills/boris-3d/prompts/`: the numbered prompt library.
- `skills/boris-3d/tools/`: small Node scripts for project setup, previews, rendering, captions and the audio mix.
- `pack/` (in the full edition): the style engines, their own skill folders, sample projects and asset libraries.

## Data

Everything runs on your computer. The plugin sends nothing anywhere. The first project setup downloads the npm
packages three and puppeteer (puppeteer fetches its own test browser). Some styles can fetch public-domain pictures,
open map data or free 3D models when the film needs them; every such file is recorded in the project's credits file.
Third-party licences are listed in `THIRD-PARTY-NOTICES.txt`.
