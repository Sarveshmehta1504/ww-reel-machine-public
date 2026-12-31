# Project Learnings

- **No em dashes (`—`) anywhere:** Always use `-` (hyphen) instead of `—` in all video text, on-screen captions, scripts, and Instagram post captions.
- **Do NOT use `krishna-jewellers` / `krishna_2d_animated_reel` for learning or production:** Use the pro repo skills and engines (`sculta` + `boris-3d`, `astra-edits`, `in-this-town`, `dark-history-reel`, `youtube-system`, `Animated Short Claude Skill`, `ww_v3`, `flow` R7, and the new 2D puppet rig).
- **Veo 3 / Google Flow (`R7`) realistic `pabuanimation` pattern:** Generate scenes natively in `16:9` (`Omni 1.2 Flash`, `720p`, `1x`, `With Audio ON`), lock characters via `reference_images` (clean matte PBR, overcast/motivated practical lighting, zero neon/glowing AI tropes), put spoken dialogue in `"quotes"` for native lip-sync, specify diegetic SFX (e.g., metallic bell, footsteps), and composite uncropped `1080x608` centered on `1080x1920` with the 2-line white hook above and `( Part N )` below.
- **Instagram Graph API audio requirement:** Always pass `-ar 48000 -movflags +faststart` after `loudnorm` (since `loudnorm` can upsample to `96000 Hz`, which Instagram rejects with error `2207085`).
- **Descriptive reel filenames (no `final.mp4`):** Save client reels under `runs/<client>/<date>/slot0/<client_slug>_<concept_slug>.mp4` (never generic `final.mp4`).
- **Veo/Flow watermark removal (`gwt` vs `vwr`):** After `vwr`, inspect bottom-right `240x240` corners across all scenes; if bright specular highlights distract `vwr` and leave a relocated 4-pointed star around `(576, 1136)` on `720x1280`, run `GeminiWatermarkTool-Video --no-banner --veo -f --denoise ns` (`backend="gwt"`) which locks the relocated Veo star with NCC matching and zero corner smudge.
- **Blender 5.3.1 EEVEE + `rust-blender-mcp` + Sculta realism pipeline (`scripts/ww-2027-blender/`):**
  - Use `bpy.ops.render.render(animation=True)` with `use_raytracing = False`, `use_persistent_data = True`, `SUBSURF` `render_levels = 1`, and a `frame_change_pre` stage-culling handler (`~0.8s/frame` at `720x1280` vs `~10s/frame` in Python `write_still` loops).
  - For MediaPipe 468-landmark 3D heads (`canonical.obj`), forehead top `k=10` sits around `y = -0.125`; anchor 3D hair curve roots at `y0 = -0.130` so hair fibers sit cleanly on the forehead instead of burying inside the skull.
  - Import Sculta `.obj` hero props with `bpy.ops.wm.obj_import(..., forward_axis='Y', up_axis='Z')` so upright Z-up models stay upright.
  - For ElevenLabs Web v4 (`eleven_web.py --account 3`), select verified Recents Hindi voices (`Ayush M`, `Adii`, `Vikram S`) directly from the dialog without failing on old `VOICE_BTN` selectors.

## R12 vehicle realism

The [Saltwind guide](animations/saltwind/README.md) records a twelve-step approach derived from the opening comparison in [this reference](https://www.instagram.com/p/DhiOmJTSbOR/). Reuse the scene through the R12-desert variant of scripts/scene_routes.py. For new vehicles, test a low rear camera and a reverse angle before rendering. Use the four tire contact points for suspension. Emit grit from earlier tire positions so the trail follows the bend. Thin the dust until the tracks remain visible and inspect tire contact in the offline viewer with Dust off. Vary material roughness and weathering by panel height.
