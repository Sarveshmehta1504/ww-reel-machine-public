# Local scene render routes

The scripted examples are reusable starting points with editable timing, audio and automatic checks.

| Route | Example | Character and camera treatment |
|---|---|---|
| R11 | Churchill ARK, second cut | Ink characters and modeled vehicles in a 3D historical setting. Wide establishing angles, mechanical details and a moving cutaway. |
| R12 | Window Seat | Fully modeled passenger, aircraft and window assembly. Macro reveals, exploded views and animated loads. |
| R12-desert | Saltwind | Full 3D rally truck, suspension, sunset dunes, wheel spray, ground-level tracking and crane pullback. |
| R13 | Third Umpire | Native Blender EEVEE action and comedy, an animated tea seller, cricket and a catch in a metal strainer. |
| R14 | [Sun Relay](anime/README.md) | Vertical anime short with a storm chase, layered cels, solar effects and a 45-second score. |

The local catalog lives in config/scene_routes.json. These entries have dedicated scripts and stay separate from automatic daily route selection and publishing. The examples can be rebuilt as supplied. A different subject will require new staging, models and dialogue.

## Native Blender cinema

R13 uses the authored Blender scene in scripts/chai-umpire. See its README for dependencies. No Node or Chrome installation is needed for this route.

```sh
python3 scripts/scene_routes.py R13 doctor
python3 scripts/scene_routes.py R13 proof 0.54 5.65 8.36
python3 scripts/scene_routes.py R13 render
python3 scripts/scene_routes.py R13 check
python3 scripts/scene_routes.py R13 viewer
```

## WebGL examples from the root

Install each example’s dependencies with npm ci in its folder after extracting the archive. Use Chrome with WebGL 2, Python 3, Node.js, FFmpeg and FFprobe. Refer to each README for the voice and optional modeling dependencies. Replace R12 with R11 to select the other example.

```sh
python3 scripts/scene_routes.py R12 doctor
python3 scripts/scene_routes.py R12 proof 3.5 8.2 15.6 25.8
python3 scripts/scene_routes.py R12 render
python3 scripts/scene_routes.py R12 viewer
python3 scripts/scene_routes.py R12 check
```

Proof writes stills under the selected episode’s proof directory. Render writes the MP4 and runs checks. Viewer creates and tests an offline WebGL player. Check inspects an existing MP4. No command publishes externally.

## Saltwind vehicle study

Read [the twelve-step production guide](../animations/saltwind/README.md) for modeling, lighting and motion decisions. The R12-desert variant is a separate project under animations. From a fresh source copy run `npm ci --no-audit --no-fund` and `python3 sound.py` in animations/saltwind first. Run these commands at the repository root.

```sh
python3 scripts/scene_routes.py R12-desert doctor
python3 scripts/scene_routes.py R12-desert proof 0 3.4 3.7 6.4 9.9
python3 scripts/scene_routes.py R12-desert render
python3 scripts/scene_routes.py R12-desert check
python3 scripts/scene_routes.py R12-desert viewer
```

Open the generated saltwind-viewer.html in Chrome to compare the same shot with the airborne particles on and off.

## Comparing changes

In the original workspace, open scripts/ark-v2/Compare.html in Chrome. It plays the three local files at the same elapsed time. Scene notes identify differences in blocking, timing, and artwork. The reference and the first render are separate files and stay out of the source archive. The two standalone viewers in the archive need no footage files.

## One More  /  V3

[One More](one-more/README.md) is an original 16-second Hindi wedding short. Its R13-one-more entry runs the native Blender EEVEE scene in scripts/one-more. The comparison viewer uses an existing local clip as a visual reference. All production commands are local.

```sh
python3 scripts/scene_routes.py R13-one-more doctor
python3 scripts/scene_routes.py R13-one-more proof 0.44 5.9 14.35
python3 scripts/scene_routes.py R13-one-more render
python3 scripts/scene_routes.py R13-one-more check
python3 scripts/scene_routes.py R13-one-more viewer
```

## One More • V4 • The red pencil

[The extended film](one-more-v4/performance/README.md) runs for 50 seconds. Its R13-one-more-v4 route uses four Blender stages and 29 cuts. The original V3 is preserved. Run the following from the project root as needed.

```sh
python3 scripts/scene_routes.py R13-one-more-v4 doctor
python3 scripts/scene_routes.py R13-one-more-v4 proof 2.9 8.3 21.7 39.9 48.6
python3 scripts/scene_routes.py R13-one-more-v4 render
python3 scripts/scene_routes.py R13-one-more-v4 check
python3 scripts/scene_routes.py R13-one-more-v4 viewer
```

## R15 • Night racing

[Last Turn](monsoon/README.md) uses a closed course, three original GT cars, a 48-second Blender edit and the custom Apple Metal renderer. The driver speaks in Hindi. The captioned movie is [Last-Turn.mp4](monsoon/Last-Turn.mp4). The source is in [monsoon](monsoon). Rebuild in an extracted copy to preserve the production exports.

```sh
python3 scripts/scene_routes.py R15 doctor
python3 scripts/scene_routes.py R15 proof 0.6 9.34 15.1 35.46 44
python3 scripts/scene_routes.py R15 render
python3 scripts/scene_routes.py R15 check
python3 scripts/scene_routes.py R15 viewer
```
