# smooth-recut - install

1. Unzip so the folder is named `smooth-recut`.
2. Move it to your personal Claude Code skills folder:
   - Windows: `C:\Users\<you>\.claude\skills\smooth-recut`
   - macOS/Linux: `~/.claude/skills/smooth-recut`
3. Restart your Claude Code session. Type `/smooth-recut` and give it a clip:
   `/smooth-recut edit my-intro.mp4 with graphics and captions in my style`

Requirements: Node 22+, FFmpeg, `npm i -g hyperframes`, and either whisper.cpp or `pip install faster-whisper`
for the word-level transcript. Everything else (fonts, GSAP, motion library, doctrine) is inside this folder.

What is inside:
- `SKILL.md` - the workflow Claude follows.
- `references/editing-style.md` - the motion doctrine (three eases, overlapping nulls, word ramps, subtle zooms, no shake).
- `references/WORKFLOW.md`, `API.md`, `CHECKLIST.md`, `LAYOUT.md` - procedure, motion library reference, pre-render gate, layout specs.
- `references/transcripts/` - the nine After Effects tutorials the doctrine was distilled from.
- `assets/motion/smooth.js` - the motion helpers (window.SMOOTH). `assets/fonts/` - Inter, Montserrat, Kalam. `assets/vendor/gsap.min.js`.
- `templates/composition-skeleton.html` - empty wired composition.
- `templates/generator/build_base.py` + `beats-example.py` - the Python generator used for the full builds
  (captions, hand-drawn notes, lists, prompt panels, step cards, blank reference slots, centered overlays).
- `templates/example-intro.html` - a finished 52 s build.
