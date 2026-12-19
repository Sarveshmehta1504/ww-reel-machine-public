# PS1 Shorts Engine

A deterministic Three.js engine for 9:16 educational shorts in the PlayStation 1 style: vertex wobble, affine texture warp, Gouraud lighting, 15-bit dither, and low-res nearest textures. Scenes are code, every shot is validated, and the output is a 2160×3840 video.

```bash
npm install
node tools/doctor.mjs                                     # check the environment
node render/render.mjs stills hello_ps1 mid --cols 4 --sheet 0.5   # contact sheet -> out/hello_ps1/stills/contact.png
node render/render.mjs qa hello_ps1                       # validator -> out/hello_ps1/qa.md
node render/render.mjs video hello_ps1 --preview          # fast preview
node render/render.mjs video hello_ps1                    # final (QA-gated)
node render/serve.mjs                                     # player: http://127.0.0.1:8123/render/player.html?v=videos/hello_ps1/scene.js
```
No NVIDIA GPU? Prefix renders with `ENCODER=cpu` (or `videotoolbox` on a Mac).

Start a new short with `node tools/new-video.mjs <slug>`. The whole workflow (script → voice → sets → beats → animation → self-review → delivery) is in `docs/` (start with `docs/FAILURES.md`, then `docs/SELF_ITERATION.md`), or in the Claude skill this came from.

Bundled third-party content: the Quaternius Universal Animation Library (CC0, `assets/anim/quaternius_ual/License.txt`) and, via npm, VT323 / Silkscreen / Press Start 2P fonts (SIL OFL).
