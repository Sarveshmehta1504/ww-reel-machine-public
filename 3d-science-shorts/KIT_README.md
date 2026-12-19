# 3D Science Shorts

Make a narrated vertical explainer with Claude Code, local Kokoro speech and word-timed captions. The finished MP4 is **1080 × 1920 at 30 fps** with narration only by default. You can add [a short sound you supply](3d-science-shorts/reference/edit.md#add-your-own-whoosh-at-cuts) at each cut.

**Version 2** starts with a script and a shot plan. Make a picture for each shot in your preferred image app. [Living stills](3d-science-shorts/reference/alive.md) give the film a moving picture-book look. The free local effects add rising steam, rolling water or flowing lava to selected areas. People and machines keep their poses. For action such as a firefighter turning the nozzle, supply a clip of that movement. Check the price of any image-to-video service before ordering clips. The [local 3D option](3d-science-shorts/reference/procedural.md) draws the scene from code and requires no image service.

For the [18-shot harbour plan](3d-science-shorts/examples/harbour/plan.json), copy the [clip narration](3d-science-shorts/examples/harbour/clip-script.txt) into your project as `script.txt`. Optional generated clips cost credits, so check the price first. An eight-second clip works for a short shot because `clip_start` selects a [window of consecutive frames](3d-science-shorts/reference/edit.md). The table below links to the separate local 3D stories and their scripts. The kit includes no pictures, clips or voice models.

| Example | What happens | Files |
| --- | --- | --- |
| The turtle that needed wheels | A box turtle pushes a four-wheeled frame with his front legs while his shell heals. | [Story](3d-science-shorts/examples/turtle/story.json) · [Script](3d-science-shorts/examples/turtle/script.txt) · [Sources](3d-science-shorts/examples/turtle/sources.md) |
| The harbour and the lava | A fishing town pumps seawater over advancing lava. Watch what happens to two pipes, one empty and one full. | [Story](3d-science-shorts/examples/harbour/story.json) · [Script](3d-science-shorts/examples/harbour/script.txt) · [Sources](3d-science-shorts/examples/harbour/sources.md) |

## Install

1. Unzip the kit. Copy the entire `3d-science-shorts` folder into your project's `.claude/skills/` directory. You should have `.claude/skills/3d-science-shorts/SKILL.md`.
2. Open that project in Claude Code. Ask Claude to check the setup for 3D Science Shorts. Use Python 3.11. For living stills, ask Claude to check `python scripts/setup.py --stills --alive`. This checks for OpenCV alongside the speech and editing tools. Plain stills need only `--stills`. The local 3D option also needs a WebGL-capable Chrome or Edge browser.
3. Review the first-time downloads and let Claude install the free dependencies in a project virtual environment. Ask it to run the setup check again and confirm that it prints `READY`.

The skill is free. Use a Claude subscription with Claude Code access. Manual mode works with your own pictures or an image app with a free allowance. The optional [paid provider routes](3d-science-shorts/reference/stills.md) need a separate API key and a cost review. Setup downloads Python packages, Kokoro speech files and the tiny.en model for word timing. The imageio-ffmpeg package supplies FFmpeg. After setup, speech and rendering run locally. Leave space for the individual image frames.

## Make your first short

> Use 3D Science Shorts to make the harbour example in a fresh folder. Record the voice, prepare the cast sheet prompt and walk me through making the stills manually. Check the pictures, mark the spray and steam on the first one and review the mask before making a living still. Keep the firefighter and hose steady.

The [step-by-step guide](3d-science-shorts/SKILL.md) explains how to crop one reference per subject, make the numbered pictures and assemble a short. The editor saves the video, cover and contact sheet in `out/`. Keep the script, plan and sources alongside them.

## Make a short entirely from local scene code

> Use the local 3D route to make the turtle example in a fresh folder. Show me the stills sheet first. Then record the narration, check the timing and export the MP4.

The renderer runs a muted browser in the background. The video goes to `out/short.mp4`. Keep `story.json`, `sources.md` and `build/script.txt` with it.

The [scene guide](3d-science-shorts/reference/procedural.md#build-a-scene-from-reusable-blocks) lists **30 reusable scene and object types with 110 named views**. Use the harbour story to see how to combine a coastline, a crew and machinery. Change the cast, camera moves, colours, positions, actions or caption groups in a working copy of the JSON.

For a shorter starting point, copy the [airfield](3d-science-shorts/reference/apron.json) or [clinic](3d-science-shorts/reference/clinic.json) into a fresh folder as `story.json`. Both are fictional demonstrations. Check factual claims against sources before recording a new story. The [story format guide](3d-science-shorts/reference/story_format.md) also explains how to build a custom mechanism from parts. A different animal may need a new rig.

The scenery and geometry are drawn in code. The scene blocks use local Three.js r160 modules. The dedicated turtle and parts formats also support an r128 fallback. The [silent turtle demo](3d-science-shorts/renderer/index.html) displays the opening frame and waits for a time request. Its saved timing may differ from a fresh narration.

See the [licence](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.md).
