# Sun Relay • Action cut

A motorcycle courier carries a fragment of daylight across a broken sea bridge to relight the coast. The 45-second film plays without dialogue. It has 24 shots at 24 fps, a 1080 × 1920 vertical frame and stereo audio.

After extraction, open **scripts/anime-action/Sun-Relay-Action.mp4** or **scripts/anime-action/Sun-Relay-Action.html**. The local screening room has shot selection, a timeline, frame stepping, shot looping and half-speed playback. The HTML needs the neighboring files. The silent **preview.gif** shows selected moments at normal speed. **shots.jpg** shows all shots. **exposures.csv** uses inclusive frame numbers beginning at 1.

## Directing and animation

The new cut retains the original Sun Relay premise, a few coastal background plates and the project's original Sound score and effects. Every shot has a new animation setup. The courier turns the throttle, ducks into a bank, launches, lands and runs to the lens. Body pose, limbs, the wheel spokes, eyes, hair and cloth have separate controls. The motion uses fixed shot framing, lateral tracking, perspective projection and hard cuts. There are no animated image zooms.

The reference was the opening of the [Joyus22 post](https://www.threads.com/@joyus22/post/Dhe1coEEdwQ). Further playback was blocked. None of that post's footage, audio or characters appears here. The three new ImageGen pose sheets are more painterly than the custom vector character. Interpolation can soften or distort fast motion. The close-up of the pickup reuses the installation gestures in reverse. Some drawings are exposed for more than one output frame. No Google Flow was used.

## Local rebuild

The portable archive contains the prepared assets and only the R14-action scene route. Use the extracted project root. The tested host used Apple Silicon, Node 26 with npm, Python 3, NumPy, OpenCV, Pillow and FFmpeg 9.1 with FFprobe and libx264. Install NumPy, opencv-python and Pillow in your Python environment if absent. The initial npm install needs a registry connection or a populated npm cache. Rebuilding the cached film requires no service keys or GPU checkpoints.

```sh
npm ci --prefix scripts/anime-action
python3 scripts/scene_routes.py R14-action doctor
python3 scripts/scene_routes.py R14-action proof
python3 scripts/scene_routes.py R14-action render
python3 scripts/scene_routes.py R14-action viewer
cd scripts/anime-action
node verify.cjs
sh preview.sh
python3 package.py
```

**route.py** renders 120-frame batches through one FFmpeg encoder. Render also runs a complete decode. The separate check command uses the same tests. The full workspace runs Reel Machine's additional quality gate. The portable copy includes the original quality report. The decoder counts frames and compares reduced adjacent images. Weather and lighting also affect that metric. Review character motion using the viewer's frame controls.

Edit **cuts.json** on 1/24-second boundaries. Keep the runtime at 45 seconds unless you also adjust the mix, board durations, weather length, frame count, proof samples and player. **film.cjs** handles staging and timing. **courier.cjs** defines limbs and gait, **machine.cjs** animates the motorbike and **ink.cjs** draws the face and light source. **sound.py** rebuilds the mix from the two supplied stems using SciPy. With the upstream Storyboarder source installed, run **node boards.cjs** from the episode directory after changing timings. Rebuild proofs before refreshing the viewer.

## Twelve projects used

The preparation scripts use these projects at different stages. The final frame compositor is the custom JavaScript renderer.

| Project | Contribution |
|---|---|
| Storyboarder | Board and scene code generated the 24-shot **boards/Action.storyboarder** and checked 45,000 ms. |
| IP-Adapter | ViT-H and the SD 1.5 projection weights compared 16 key drawings with the earlier courier. **studio/reference.json** guides poster selection. Similarity is only a visual cue. |
| ComfyUI | Tensor resizing and center cropping in **draw.py**. |
| ToonCrafter | Its resize helper prepared the eight poses in each of three sequences. |
| FramePack | Its aspect ratio helper selected 480 × 832. |
| Practical-RIFE | RIFE 4.26 interpolated 63 frames between 24 keys for the lock, turn and brake. |
| OpenToonz | **weather.sh** compiles the project's Perlin noise source for a 1,080-frame atmospheric layer. |
| Anime Segmentation | IS-Net in ONNX Runtime created eight key masks to place speed lines behind the rider. |
| AniDoc | Its 14-frame sampler extracted the reverse pickup sequence in **passes.py**. |
| Natron | NatronRenderer rendered the lighthouse background to **studio/beacon.png**. |
| waifu2x | The official VGG-7 art_y scale weights processed luminance in PyTorch. |
| LTX-Video | The image conditioning loader prepared the nighttime running background at 704 × 1216. |

Full video diffusion in ToonCrafter, FramePack and LTX-Video and AniDoc color diffusion were not run. The image generator reached its usage limit after the three new pose sheets. Most shots use authored code.

## Optional source preparation

**repos.json** and **revisions.json** record exact checkouts. The archive omits upstream trees, applications, virtual environments, weights and npm binaries. **setup.py** uses Git with support for clone --revision and skips LFS demo media. **models.py** uses Python 3.11 or later, curl and uv to create two Python 3.12 environments. Neural preparation uses Apple Metal and requires substantial local disk space. The paths below assume a Mac with NatronRenderer installed. Precomputed cels are reused when present. When making new pose sheets use a fresh output folder or set aside the old sequence first.

```sh
cd scripts/anime-action
python3 setup.py
python3 setup.py --check
python3 models.py
node boards.cjs
sh weather.sh
../../tools/creative_stack/.anime/bin/python draw.py
../../tools/creative_stack/.anime/bin/python passes.py
../../tools/creative_stack/.anime/bin/python identity.py
../../tools/creative_stack/.anime-ltx/bin/python plates.py
NatronRenderer -w Beacon 1-1 natron.py
```

