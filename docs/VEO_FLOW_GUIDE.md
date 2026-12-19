# Google Flow & Veo Guide (Verified)

Last verified: 2026-12-14 against `~/flow-mcp` (`src/flow.ts`), `vendor_skills/google-flow-scripting-skill/`, `vendor_skills/google-flow-browser-mcp/`, official Google Flow support docs (`support.google.com/flow`), and `/path/to/external-ssd/code/veo-watermark-remover/`.

## 1. Boundaries & Account Safety
- **Zero paid API keys required**: Drive Google Flow via Playwright/CDP (`~/flow-mcp` / `~/.flow-mcp/accounts/`) using Flow's own account credits, never `GEMINI_API_KEY` or Vertex AI.
- **Login / 2FA / CAPTCHA**: Never automate Google login, 2FA, or CAPTCHAs. If any appears, stop immediately and ask the owner to complete it manually in the browser.
- **Secret hygiene**: Never print, log, commit, or zip `.env`, `.ig_session.json`, `.eleven_session*.json`, or `config/flow_accounts*.json`.

## 2. Google Flow Models & Capabilities
Verified from `vendor_skills/google-flow-scripting-skill/reference/FLOW-FEATURES.md` and `~/flow-mcp/src/flow.ts`:
- **Omni 1.2 Flash** (replaced Omni 1.1 Flash on 2026-12-05):
  - Supports **Length slider** (`3 Sec` to `15 Sec`, `<input type="range">` `0..12`, checked via `"Length <N> Sec"` in `.cdk-overlay-pane:has(.credit-cost-label)`).
  - Supports **With Audio ON** (native synchronized dialogue, SFX, and ambience).
  - Supports **Ingredients / References to Video** (characters, props, locations) and conversational editing.
- **Veo 3.1 Lite / Fast / Quality**:
  - Standard durations `4s`, `6s`, `8s`; up to 3 subject reference images in Veo reference mode.
- **Image Generation**:
  - Nano Banana / Imagen models for portraits, full-body character sheets, props, and storyboards.

## 3. Target Agent Mode Settings (Pre-flight Enforced)
Before every Flow Agent Mode video generation (`R7 flow_agent`):
- **Aspect ratio**: `9:16`
- **Model**: `omni1.2 flash` (Omni 1.2 Flash)
- **Audio**: `With Audio ON`
- **Resolution**: `720p`
- **Duration**: Max duration (`15 sec` as needed, via Length slider)
- **Variations / Count**: Always `1x` clip only (never `2x`; retry `1x` if QC fails)
- **Credits**: Read balance from Flow UI before starting; respect `MAX_FLOW_CLIPS_PER_REEL` and session cooldowns. On cooldown, out-of-credits, login, or CAPTCHA, fall back cleanly to `R2 puppet_2d` or `R4 boris_3d` / `R3 town_3d`.

## 4. Verified Playwright / CDP Selectors (`~/flow-mcp/src/flow.ts` + `google-flow-browser-mcp`)
- **Agent Mode toggle**: `agentToggle(page)` (`aria-pressed="true"` / `"false"`). Always close Agent panel/settings before toggling (`clearBackdrops`, `closeAgentSettings`, `closeAgentPanel`).
- **Agent Settings**: `page.locator("flow-base-prompt-box").getByRole("button", { name: /^(Agent s|S)ettings$/ })` -> opens `flow-agent-panel` (`heading "Agent settings"`), confirmation radio (`"Never"` during batch, restored to `"Always"` in `finally`), `"Image defaults"` sub-panel, `"x1"` radio.
- **Scene Settings**: `Settings trigger` -> `.cdk-overlay-pane:has(.credit-cost-label)`, radios for `Video` / `Image`, `Ingredients` / `Frames`, aspect ratio (`9:16`), resolution (`720p`), `Length` slider (`3..15 Sec`), `x1` count, and credit quote link (`/^\d[\d,]*\s+credits?$/`).
- **Characters (`/character`)**:
  - Navigate via `openProjectNav(page, "Characters")` -> `button` `"New character"` -> `/character`.
  - Upload (`button "Upload"` -> filechooser) or `"Add from project"` (`listbox "Asset list"` -> `"Add media"`).
  - Fields on `/character/<uuid>`: `textbox "Character name"`, `textbox "Character personality"`, `button "Select a voice"` (`listbox "Asset list"` + `"Customize performance"` for custom voice + `"Add to character"`), `button /^Done( editing)?$/`.
  - Prompting: Reference saved characters with `@PascalCase` handles (e.g., `@BharatKaka`) and attach assets before enabling Agent Mode.

## 5. Watermark Removal Pipeline (`/path/to/external-ssd/code/veo-watermark-remover`)
Verified CLI tools on this Mac:
1. **`wmr-macos-arm64/wmr` (v1.10.1, native ARM64 C++/libx264)**:
   - **Video**: `wmr video <input> -o <output>` (optional `--variant 720p-1|720p-2|1080p`, `-f` force).
   - **Image**: `wmr remove <input> -o <output>` (or `GeminiWatermarkTool-Video --no-banner -i <in> -o <out>`).
   - **Measured performance**: `720x1280` 8.04s 24fps H.264+AAC clip completed in **15.0s** (`crf=14, preset=slow`), preserving `aac` audio stream (377 packets) and exact `8.042667s` duration.
2. **`GeminiWatermarkTool-Video` (Standalone C++ + NcnnDenoiser)**:
   - **Image**: `GeminiWatermarkTool-Video --no-banner -i <in> -o <out>`. Auto-detects watermark (threshold `0.25`); exits with code `1` and `[SKIP]` if no watermark is detected (handled gracefully by `reelmachine/watermark.py`).
   - **Video**: `GeminiWatermarkTool-Video --no-banner --veo -i <in> -o <out>`. Uses per-frame adaptive NCC relocation + CPU `NcnnDenoiser` (accurate for relocated watermarks, e.g., `720p-1` at `(576, 1136)`, but much slower on CPU than `wmr`).
3. **`video_watermark_remover.py` (`venv_cv/bin/python`, Python 3.14.3, OpenCV 5.0.0)**:
   - Temporal median + Navier-Stokes inpainting + `ffmpeg` H.264 (`crf=14`) + `-c:a copy`. Batch-oriented (`videos/in/` -> `videos/out/`).

### Pipeline Position
- **Images**: Watermark removal runs on Flow-generated character/prop/scene images **immediately after download**, before storing in `clients/<slug>/cast/` or `assets/`.
- **Videos / Reels**: The video watermark-removal pass runs as the **second-to-last step right before final encode (`1080x1920`, `30fps`, `-14 LUFS`) & QC**, with content-hash caching in `cache/clean_flow/` and `ffprobe` pre/post verification.
