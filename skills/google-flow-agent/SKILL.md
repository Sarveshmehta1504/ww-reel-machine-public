---
name: google-flow-agent
description: Create reusable Google Flow Character Assets with custom voices, generate 1x 9:16 Omni 1.2 Flash clips with attached brand/logo assets, and run Veo watermark removal before final render and QC.
---

# Google Flow Agent Mode & Character Pipeline (`R7 flow_agent`)

## Workflow Order (Mandatory)
1. **Script & Character Bible**: Load or create `clients/<slug>/cast/<name>/bible.json` (`reelmachine/flow_character.py`).
2. **Flow Character Asset + Custom Voice** (if new):
   - Portrait prompt -> Full Body prompt -> Base Voice -> Customize Performance (tone, pitch, pacing + 1-line sample dialogue in target language `hi`, `gu`, `en`) -> Name voice the **exact same name as the character** -> Save & verify Character Asset in Flow -> Send Character Info Card to dev Telegram bot before locking (`--unlock` required to edit).
3. **Pre-flight Agent Settings** (`reelmachine.flow_render.preflight_agent_settings`):
   - **Aspect ratio**: `9:16`
   - **Model**: `omni1.2 flash`
   - **Audio**: `With Audio ON` (`with_audio=True`)
   - **Resolution**: `720p`
   - **Duration**: max `15s` (`3..15s` Length slider)
   - **Count**: **Always `1x` clip only** (never `2x`; retry `1x` if QC fails)
   - Verify available credits and `MAX_FLOW_CLIPS_PER_REEL`.
4. **Asset Attachment**: Attach saved Character Asset (`@Handle`) + prop/location/logo assets (`assets/<slug>/`, `tm_logo.png` / `tm_logo_black.png`).
5. **Watermark Removal**:
   - **Images**: `reelmachine.watermark.clean_image()` immediately after download.
   - **Videos / Reels**: `reelmachine.watermark.clean_video()` as the **second-to-last step right before final encode (`1080x1920`, `30fps`, `-14 LUFS`) & QC**.
6. **Voice & Fallback**:
   - Use native Flow audio or dub via `eleven_web.py` (`eleven_v3` for Gujarati with `assert_gujarati()`, Account 1 -> Account 2 -> `edge-tts` / `say`) with Flow ambience ducked.
   - On cooldown, out-of-credits, login, or CAPTCHA: stop cleanly and fall back to `R2 toon_2d` / `R4 boris_3d` / `R3 town_3d`.
