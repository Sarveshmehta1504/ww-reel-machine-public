# Churchill ARK • Second cut

A 54.6-second, 30 fps vertical short about the British bridging tank. The tank advances along world +X. One world unit represents one metre. The render uses WebGL 2, with Blender scenery, Sculta wheels and animated ink figures. The stylized vehicles, illustrated workshop crew, driver, control layout and tea gag are dramatic interpretations. The sepia image is a rendered shot.

## Play and inspect

Open **ARK-Viewer.html** in Chrome. It contains the scene, font, textures, and compressed audio. Click any shot name, drag the time slider, or turn captions off. It renders at 540 × 960 and playback speed depends on the GPU. The MP4 is the full-resolution fixed-frame-rate version. The SRT is optional for editing. Captions are already on the picture.

## Rebuild

Use a current Node.js version, npm, Google Chrome with WebGL 2, FFmpeg with libx264, and FFprobe. Run commands in this folder. The score, recorded synthetic dialogue, timing data, generated meshes and maps are included.

```sh
npm ci --no-audit --no-fund
node render.mjs 0.4 3.8 16 23 35.6 38.1 44.9 50 53
node render.mjs
python3 deliver.py
node viewer.mjs
node test-viewer.mjs
```

The first render command makes individual JPEG proofs at specified seconds. The second renders 1,638 native 1080 × 1920 frames to Churchill-ARK-v2.mp4. The delivery script extracts a storyboard and SRT, checks audio and video, and invokes Reel Machine's quality gate when run inside this repository. The duration check uses the requested source length instead of the daily schedule's 45-second cap. The check for caption safe areas needs visual inspection.

## Edit the animation

- **film.js** controls camera paths, blocking, the descent, the two ramp drops, the title and grading. The 12 shot navigation points are in viewer.html.
- **armor.js** assembles the Churchill and Sherman. The pose function takes distance in metres and front and back ramp angles in radians. The in-repo command `node wheel.mjs` regenerates wheel.js from wheel.sculta using the sibling Sculta checkout. The generated geometry is included for standalone builds.
- **crew.js** draws expressions and poses. **cabin.js** handles the interior shot, gauges, tea and overhead tracks.
- **water.js** computes reflected scenery and impact ripples. **valley.js** builds the terrain, ditches, foliage, road, stonework and lighting. Open maps/orchard.blend to inspect the farmhouse and trees. To build those models again from scratch use `blender -b --factory-startup --python-exit-code 1 -P orchard.py`. This replaces the scenery files. The time animation and cameras live in JavaScript.
- **sound.py** has the script, cue times, score and effects. `python3 sound.py` uses NumPy, SciPy, FFmpeg and the supplied takes. Changed dialogue needs edge-tts 7.3.1 and network access to generate new takes with the en-GB-OliverNeural synthetic voice. Rerender after changing captions.json or mix.wav.
- **fetch.py** can restore missing ground textures from Poly Haven. The assets are already included.

## Credits

The [reference reel](https://www.instagram.com/reel/DgkVmguOWkH/) informed the visual treatment, subject and edit rhythm. All scene geometry, animation, dialogue, music and effects were made for this production. The source video and audio are excluded.

Historical context for the crossing comes from [IWM photograph NA 19759](https://commons.wikimedia.org/wiki/File:Armoured_Ramp_Carrier_03.jpg) and [The Royal Engineers Journal, September 1946](https://www.instre.org/wp-content/uploads/1946-September-1.pdf#page=31).

Ground and normal maps from Poly Haven, CC0: [Dirt Aerial 02](https://polyhaven.com/a/dirt_aerial_02), [Rocks Ground 05](https://polyhaven.com/a/rocks_ground_05), [Sparse Grass](https://polyhaven.com/a/sparse_grass), [Withered Grass](https://polyhaven.com/a/withered_grass). The Inter font is from the local Boris 3D pack and distributed under the SIL Open Font License. The offline player includes Three.js under MIT. Both licenses are included.
