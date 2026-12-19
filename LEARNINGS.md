# Project Learnings

- **No em dashes (`—`) anywhere:** Always use `-` (hyphen) instead of `—` in all video text, on-screen captions, scripts, and Instagram post captions.
- **Do NOT use `krishna-jewellers` / `krishna_2d_animated_reel` for learning or production:** Use the pro repo skills and engines (`sculta` + `boris-3d`, `astra-edits`, `in-this-town`, `dark-history-reel`, `youtube-system`, `Animated Short Claude Skill`, `ww_v3`, `flow` R7, and the new 2D puppet rig).
- **Veo 3 / Google Flow (`R7`) realistic `pabuanimation` pattern:** Generate scenes natively in `16:9` (`Omni 1.2 Flash`, `720p`, `1x`, `With Audio ON`), lock characters via `reference_images` (clean matte PBR, overcast/motivated practical lighting, zero neon/glowing AI tropes), put spoken dialogue in `"quotes"` for native lip-sync, specify diegetic SFX (e.g., metallic bell, footsteps), and composite uncropped `1080x608` centered on `1080x1920` with the 2-line white hook above and `( Part N )` below.
- **Instagram Graph API audio requirement:** Always pass `-ar 48000 -movflags +faststart` after `loudnorm` (since `loudnorm` can upsample to `96000 Hz`, which Instagram rejects with error `2207085`).
- **Descriptive reel filenames (no `final.mp4`):** Save client reels under `runs/<client>/<date>/slot0/<client_slug>_<concept_slug>.mp4` (never generic `final.mp4`).
