# Sun Relay

A courier carries a tiny sun over a broken bridge to light a coastal beacon. This original 45-second short uses limited cel animation, animated effects and tracked shots. Some close-ups hold a single drawing while the camera, weather and lighting move. The sound design tells the story without dialogue.

Open **Sun-Relay.mp4** for the clean film or **Sun-Relay.html** for the offline screening room. The timeline, thumbnail buttons and native video controls work from the same folder. The ZIP should be extracted first. The film is 1080 × 1920, 24 fps, H.264 and stereo AAC. See **shots.jpg** for the contact sheet, **checks.json** for the full decode and **quality.json** for Reel Machine's quality gate.

## Rebuild from the cached artwork

Use the project root containing scripts and config. The portable copy has an R14-only catalog. Python 3, NumPy, OpenCV, Pillow, FFmpeg with libx264 and FFprobe are required. SciPy is used only to rebuild the score mix. The rendered title is supplied as a raster matte. No generation service, model install or account is needed for a cached rebuild.

```sh
python3 scripts/scene_routes.py R14 doctor
python3 scripts/scene_routes.py R14 proof
python3 scripts/scene_routes.py R14 render
python3 scripts/scene_routes.py R14 check
python3 scripts/scene_routes.py R14 viewer
```

Proof writes one still per cut or accepts times in seconds. Render replaces the episode MP4 after encoding and runs checks. The full checkout also runs Reel Machine's quality gate. To test the viewer's timeline and board links, run `node verify.cjs` from scripts/anime. No route command posts anything.

Edit the shot list in **cuts.json**. Each row gives the start time in seconds, the art key or animation, the shot label and optional camera center and zoom endpoints. **film.py** contains the choreography, light, weather, multiplane tracking and six-pose sprint. **prepare.py** builds the model-derived artwork. **sound.py** assembles the two original Sound stems and synthesized foley into **mix.wav**. Run it from this directory to rebuild the mix. Keep cuts on 1/24-second boundaries. This episode has 18 cuts and 1,080 frames. Change the duration, cut checks, soundtrack, viewer, scene samples and board timings together if retiming.

For a new anime film, copy the episode into a new folder, replace the visual and audio sources, adapt the sprite coordinates and motion, and add a distinct catalog entry. The route rebuilds this authored film. It does not automatically turn any prompt into a finished episode.

## The twelve projects

The [Threads post](https://www.threads.com/@joyus22/post/Dhe1coEEdwQ) informed the close detail shots and separate timeline view. The opening played, then the login prompt interrupted review. The creator's pictures, video, script, voice and music are absent from the project. ImageGen supplied the original drawings. Sound supplied the score and effects. R14 renders motion and layers in Python and encodes with FFmpeg.

| Upstream project | What was tested or supplied |
|---|---|
| [Storyboarder](https://github.com/wonderunit/storyboarder) | Used its JavaScript board and scene models to build **boards/Sun-Relay.storyboarder** and verify 45,000 ms. Desktop app installed separately. |
| [IP-Adapter](https://github.com/tencent-ailab/IP-Adapter) | Tested the SD 1.5 image projection weights with a synthetic input. **adapter.py** handles the moved Diffusers import. Full image generation needs an image encoder and SD backbone. |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Local Apple Metal startup test. Its resize utility prepared the chroma plates for the 12 enhanced key drawings. |
| [ToonCrafter](https://github.com/Doubiiu/ToonCrafter) | Its resize helper prepared paired 512 × 320 inputs and a prompt in **handoff/ToonCrafter**. Diffusion requires the checkpoint and a suitable GPU. |
| [FramePack](https://github.com/lllyasviel/FramePack) | Its native aspect-ratio selector produced a 480 × 832 input. The upstream generator targets NVIDIA hardware. |
| [Practical-RIFE](https://github.com/hzwer/Practical-RIFE) | Ran 4.26 interpolation on four rider poses to make nine intermediate drawings. The finished chase uses these cels. |
| [OpenToonz](https://github.com/opentoonz/opentoonz) | The app was already on the SSD. **handoff/OpenToonz** contains an XDTS exposure sheet and numbered PNG level. Its GUI import and rendering remain unverified. |
| [Anime Segmentation](https://github.com/SkyTNT/anime-segmentation) | Ran SkyTNT IS-Net in ONNX Runtime to separate five foregrounds for atmospheric effects. |
| [AniDoc](https://github.com/robbyant-research/AniDoc) | Ran its actual 14-frame preprocessor on the chase. Color diffusion still needs SVD, AniDoc, tracking weights and suitable GPU memory. |
| [Natron](https://github.com/NatronGitHub/Natron) | Installed 2.5.0 on the SSD. **natron.py** rendered the single-frame proof **handoff/Courier.png** with NatronRenderer. The movie compositor is **film.py**. |
| [waifu2x](https://github.com/nagadomi/waifu2x) | Applied the official VGG-7 art_y 2× weights using a PyTorch implementation of the convolution and leaky ReLU layers. |
| [LTX-Video](https://github.com/Lightricks/LTX-Video) | Tested its native image conditioning in a separate environment. **handoff/LTX.safetensors** is a 1 × 3 × 1 × 768 × 448 input tensor. No video diffusion weights were run. |

## Optional local tools

The SSD setup uses **tools/creative_stack** for sources, weights and isolated Python 3.12 environments. The apps live in the SSD Applications folder. The portable archive excludes third-party source trees, installed applications, virtual environments and model weights. The following commands recreate source checkouts and local preparation on a Mac with Git 2.49 or later, Git LFS, uv, curl and Node. The scripts verify commit IDs and weight checksums. Upstream LFS demo media and Windows libraries stay as pointers. Desktop applications are separate installs.

```sh
python3 scripts/anime/setup.py
python3 scripts/anime/setup.py --check
python3 scripts/anime/models.py
tools/creative_stack/.anime/bin/python scripts/anime/adapter.py
tools/creative_stack/.anime/bin/python scripts/anime/prepare.py
python3 scripts/scene_routes.py R14 proof
python3 scripts/scene_routes.py R14 viewer
python3 scripts/anime/handoff.py
tools/creative_stack/.anime/bin/python scripts/anime/keyframes.py
tools/creative_stack/.anime-ltx/bin/python scripts/anime/condition.py
```

The optional source check preserves existing worktrees. **repos.json** and **revisions.json** record each upstream and exact commit. ComfyUI's built-in CI check can be run with `tools/creative_stack/.anime/bin/python tools/creative_stack/ComfyUI/main.py --quick-test-for-ci`. **models.lock** and **ltx.lock** separate the two incompatible Transformers versions. Source and weight downloads need network access. Full upstream video generation was not tested on the 16 GB Apple Silicon host.

Open **handoff/OpenToonz/Sun-Relay.xdts** and associate the Sun level with **Sun.0001.png** if prompted. The sheet holds 18 storyboard poses. **exposures.csv** lists the inclusive frame ranges. **handoff/motion.txt** and **headlight.jpg** provide a shot brief and starter for later generative tests. **handoff/AniDoc/ignition.mp4** is a short color control clip, not a second edit of the movie.
