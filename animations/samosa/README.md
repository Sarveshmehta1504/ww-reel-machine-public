# Web Wizard • 100 samose

A fictional lunch rush, told in three chapters. A missed phone call costs Raju an order. His shop adds a WhatsApp menu and pickup choices. The next buyer chooses a pickup time and Raju confirms the order. The ₹15 price and shop are illustrative. This is a cartoon demonstration, not a customer testimonial. No inbox or live ordering service was connected.

[Full Reel](Web-Wizard-Samosa.mp4) · [Cover](Poster.jpg) · [Preview](Reel-Preview.jpg) · [Post copy](post.txt) · [Subtitles](Samosa.srt) · [Quality report](final-checks.json)

The three files in `parts/` are sequential excerpts. Use the 32-second movie for a single Instagram Reel. It carries the complete arc, original score and the DM prompt. No posting or scheduling step is included.

## Rebuild from the Reel Machine root

Use this project's Python with NumPy, SciPy, Pillow and edge-tts, plus Node 22.19+ with npm, Chrome, Git, FFmpeg and FFprobe. The project keeps packages local. The Windows-only Studio GUI is outside this build. The default R12 route remains unchanged.

```sh
python3 scripts/web_wizard_cartoon.py setup
python3 scripts/web_wizard_cartoon.py preview
python3 scripts/web_wizard_cartoon.py build
python3 scripts/web_wizard_cartoon.py verify
```

The setup command links the three named project skills into .agents/skills and .claude/skills when the paths are free. The launcher also accepts `parts` and `cover`. It assumes the original Web Wizard workspace for verification. The sources can be rendered separately from this directory with `npm ci --ignore-scripts`, `python3 rig.py`, `python3 sound.py`, `node render.mjs` and `node cover.mjs`.

Edit voice.txt for narration, record.py for takes, sound.py for the per-take cuts and subtitle text, rig.py for hand targets, film.js for art, extras.js for motion and phone messages, and poster-stage.js for the animated cover. The take files are cached. To change a line, move its takeN.mp3 and takeN.jsonl aside, run `python3 record.py`, then update timings in sound.py and the corresponding scene cuts before rebuilding. No voice service is needed to use the cached recordings.

The opening master had a sliver of the previous frame above the awning. The release used finish.py to reflect 68 pixels inside the two kitchen shots and encode an upload copy. The source now paints the full background before moving the camera. Future builds encode from this corrected source. The contact sheet is sampled, and the automated safe-area check does not read captions. The episode was reviewed visually. HyperFrames reported full-bleed art touching the edge of the canvas on the poster. The headline stays inside.

## All sixteen tools

The five entries missing from the excerpt were inferred from a matching longer list. Projects have their own license terms. Package versions are locked in package-lock.json. The four source checkouts are pinned in setup.py. No third-party sample footage, character, script, voice or song was included.

| Tool | Role in this project |
|---|---|
| [Stickman Video Director](https://github.com/doorlessai/stickman-video-director) | Checked 84 Hindi word boundaries against the script using its speech alignment module. Project skill directing-stickman-videos. |
| [Explainer Video](https://github.com/i-amraj/free_stick_man_video_skill) | Five export checks from its production harness. Project skill make-2d-video. |
| [Stickman Studio](https://github.com/atharv01h/Stickman-Studio) | Analytic arm joints in rig.py using its MIT kinematics module. |
| [Character Skills](https://github.com/krishnagoswami52/stickman-skill) | Stereo decode and audio measurements with its audio kit. Project skill stickman. |
| [Anime.js](https://github.com/juliangarnier/anime) | Camera and gesture easing. |
| [Two.js](https://github.com/jonobr1/two.js) | Radial ink panels behind characters. |
| [Konva](https://github.com/konvajs/konva) | Timed conversation, menu and pickup controls. |
| [GSAP](https://github.com/greensock/GSAP) | Seekable poster timeline. |
| [Zdog](https://github.com/metafizzy/zdog) | Animated notification bell. |
| [Three.js](https://github.com/mrdoob/three.js) | Perspective projection and tumbling confetti. |
| [Lottie Web](https://github.com/airbnb/lottie-web) | Original animated confirmation mark. |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | Timed pop easing for entrances and props. |
| [Matter.js](https://github.com/liabru/matter-js) | Falling samosa trajectories for the cover. |
| [p5.js](https://github.com/processing/p5.js) | Cover canvas and sparkle artwork. |
| [Remotion](https://github.com/remotion-dev/remotion) | Spring keyframes for the cover headline. |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Editable three-second poster composition and browser checks. |

Original drawings and character design are in code. The project uses Madhur Hindi neural narration, a Sound instrumental edited to the voice, and synthesized kitchen and phone effects. The pre-existing Web Wizard logo folder was empty, so the brand appears as a text wordmark and handle. The stored local voice script uses Hindi spelling for TTS and the subtitles use Roman Hinglish.
