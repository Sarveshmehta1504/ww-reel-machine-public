# ps1-shorts: a Claude skill

It makes PS1-style vertical educational shorts end to end with a code-driven Three.js engine: setup, script, voice, sets, characters, mocap animation, editing, automated QA, self-review iteration and final render.

## Install the skill
- **Claude Code:** unzip this folder into `~/.claude/skills/ps1-shorts/` (personal) or `<your-repo>/.claude/skills/ps1-shorts/` (per project). The folder must contain `SKILL.md` at its top level.
- **Claude.ai / Desktop:** Settings → Capabilities → Skills → upload `ps1-shorts.zip`. The engine needs a local machine to render, so use it from Claude Code or the Desktop Code tab.

Then ask Claude something like *"set up the PS1 shorts engine in ~/shorts and make a short about why microwaves spin food"*.

## What's inside
| Path | What |
|---|---|
| `SKILL.md` | the workflow Claude follows (non-negotiables, pipeline, loop, commands) |
| `references/` | the detailed standards: setup, copywriting, voice, scene API, assets, style, measurements, cinematography, visual standard, animation, self-iteration, and the failure log (78 entries) |
| `template/` | the full engine project: engine, renderer, tools, shared kits, the `hello_ps1` starter video, the `_cliplab` rig tester, and the Quaternius CC0 mocap pack |
| `scripts/new-project.mjs` | copies the template into a new project folder |

## Requirements
Node 18+, ffmpeg/ffprobe, and Chrome/Chromium/Edge. An NVIDIA GPU is optional (`ENCODER=cpu` works everywhere). Optional extras: Python + numpy (VO densify) and whisper.cpp (word timing). See `references/SETUP.md`.

## Rules the skill enforces
Original assets only (no real brands, logos, game covers or film characters). Only use downloaded models whose license allows it. Never overwrite a finished version. Every failure goes in the log. A QA pass is not a quality pass: always look at the frames, and get a fresh-eyes review.
