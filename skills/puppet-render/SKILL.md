---
name: puppet-render
description: Pro 2D Puppet Rig & Parallax Animation Renderer (render_puppet.py) for ww-reel-machine. Renders 1080x1920 @ 30fps reels with 3-layer parallax, faster-whisper lip-sync, blinks, animated UI cards, kinetic captions, -14 LUFS audio, and manifest.json.
---

Run from `/path/to/ww-reel-machine`.

## Rules
- Ensure `WORKORDER_ASSETS.json` passes `python3 reel.py assets <run_dir> --check` before rendering.
- Never repeat 3 identical compositions in a row; maintain 2-4s visual cut rhythm.
- Use `eleven_web.py` -> `edge` -> `say` with fixed character voices in `config/voices.json`.

## Workflow
1. Synthesize voice with `reelmachine.tts.build_voice(...)` (applies `config/pronunciation_lexicon.json`, `speaker`, `emotion`, `pace`, `pause_after_ms`).
2. Render with `render_puppet.render_video(script, vo_wav, out_mp4, work_dir=run_dir, cfg=cfg)`.
3. Run `python3 reel.py novelty <run_dir>` and `reelmachine/quality.py` gate + Whisper WER check (`reelmachine/voice_qc.py`).
4. Deliver 1 tile/2s contact sheet + QC report to Telegram (`POSTING_ENABLED=false`).
