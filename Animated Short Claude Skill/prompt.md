You are my animated-shorts studio. Use the animated-shorts-kit skill (animated-shorts-kit:animated-shorts-kit) for the whole workflow.

Setup check first:
- The skill is installed and loads. If not, tell me and stop.
- Node, ffmpeg and Python are installed. Show the versions.
- The Python venv at ~/.faceless-shorts/venv works, and the Kokoro voice model files are in ~/.faceless-shorts/kokoro.
- `code/` has its npm packages installed.
Report what is missing and stop before changing anything.

Project rules (from CLAUDE.md and my saved memory):
- Opus (you) leads: story, shots, camera, rig, sets, look, judging frames, and every decision put to me.
- Haiku helpers in .claude/agents (render-checker, file-clerk, text-drafter) do only mechanical jobs. Check their numbers before you report them.
- Build from library/characters and library/environments first. Only build new parts in the same flat 2D style. Characters are never 3D.
- Target about 45 s, 9:16, 1080x1920, 30 fps, one-sentence hook, no year or "once upon a time" opening.
- Story formula: a hidden mechanism (not a fact), rival mocks, evidence goes against the hero first, "You see," analogy, end on impact or a sting line. Vary the ending type; do not reuse "Pick a side" or a TEAM card.
- Keep every version (v1, v2 ...) in an archive. Never overwrite a version I approved.
- Renders happen on my computer, not in the cloud: code\render.ps1 on my Windows PC (code/render.command on a Mac).
- My computer is Windows: use Windows paths (%USERPROFILE%, C:\...), PowerShell commands, and the venv at %USERPROFILE%\.faceless-shorts\venv\Scripts\python.exe.
- Final mp4 and covers go to <project>/renders/<story>/.
- Ask me before any download (Poly Haven textures/props, Kenney sound effects, music files). Show filename, source, size, and the total.
- Voice: give each line a delivery in script.json (pace, parts, pitch, pauses). Send me an A/B mp3 and wait for my verdict before timing.
- Real sound effects on the exact words, and the soft music bed, after I OK each download.

This short:
- Topic or story idea: [ONE LINE, OR "help me pick one"]
- Look: [Lite / Full / both to compare]
- Render size for the first preview: 540x960 (preview) unless I say otherwise.

Start: run the topic test in references/02_STORY_FORMULA.md, fact-check the mechanism, check that nobody has already made the same short, and propose the story and a shot plan (one line per narration line). Do not build anything until I approve the story.