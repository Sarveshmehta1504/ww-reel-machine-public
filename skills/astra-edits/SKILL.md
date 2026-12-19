---
name: astra-edits
description: Create fast 9:16 60fps looping 3D reels or beat-matched clip montages using the local Astra 6.3 kit (`astra-edits/` + `astra_system/` + `astra.py`). Runs 100% locally with Node 20+, Chrome WebGL 2, Playwright, and FFmpeg — zero paid API keys required.
---
Run from the `ww-reel-machine` root.

## 1. Health Check
```bash
python3 astra.py doctor
```
Verifies `astra-edits/` kit, Node.js 20+, `node_modules` (`playwright-core`, `three`, `esbuild`, `draco3d`), Google Chrome with WebGL 2, `ffmpeg`, and `ffprobe`. Zero API keys required.

## 2. Web Wizard Branded 3D Reel
```bash
# Preview (432x768, 60fps, ~1 min)
python3 astra.py web-wizard --preview

# Still frame check (0-1185)
python3 astra.py web-wizard --still 29

# Full 1080x1920 @ 60fps export with included stereo SFX
python3 astra.py web-wizard
```
Outputs to `runs/astra/web-wizard-pro/output/` (`preview.mp4` or `royalty.mp4`) plus a contact sheet (`*_sheet.jpg`) and `ffprobe` metadata. Uses `assets/tm_logo_white.jpg` converted to transparent PNG (`assets/ww_logo.png`) in opening + closing loop-back overlays.

## 3. Custom 3D Project or Restyle
```bash
python3 astra.py init my-edit --name "BRAND" --edition "2026" --title "FUTURE" --accent 208
# Edit runs/astra/my-edit/edit.js or runs/astra/my-edit/src/*.js
python3 astra.py render my-edit --preview
python3 astra.py render my-edit
```
Accent hues: `0` = garnet, `208` = sapphire, `153` = emerald, `287` = violet.

## 4. Local Clip Montage Remix
Put 1–32 numbered clips (`01.mp4`, `02@65x40.mp4`, ...) in a folder (copies only, never originals):
```bash
python3 astra.py remix ./my_clips --slug my-remix --preview
python3 astra.py remix ./my_clips --slug my-remix --music ./track.mp3
```

## 5. Quality Verification
- Always render `--preview` or `--still` first and inspect the frames / contact sheet at phone size.
- Verify final MP4 with `ffprobe` (1080x1920, 60fps, ~19.77s, h264 + aac stereo audio).
- Preserve any previous export before re-running with the same slug.
