# Voice Experiment & Language Routing (`eleven_web.py` vs Native Flow Audio)

Last updated: 2026-12-14.

## Strategy
- **Native Flow Audio (`Omni 1.2 Flash`, With Audio ON)**:
  - Best for English (`en`) and Hindi/Hinglish (`hi` / `hi-en`) talking-character scenes generated with a saved Flow Character + Custom Voice (`reelmachine/flow_character.py`), where lip-sync and room ambience are natively coupled.
- **`eleven_web.py` Dubbing (`eleven_v3` / `eleven_multilingual_v2`)**:
  - Preferred for **Gujarati (`gu`)** (`eleven_v3` with `assert_gujarati()`), strict brand pronunciation, or multi-route hybrid reels (`R1` + `R2` + `R7`) requiring consistent narrator pacing (`150-175 WPM`).
  - Failover chain: `eleven_web.py` Account 1 -> Account 2 -> Account 3 -> `edge-tts` (`hi-IN-MadhurNeural`, `gu-IN-DhwaniNeural`, `en-US-AndrewNeural`) -> macOS `say`.
  - When dubbing over a Flow clip, keep Flow native ambience/SFX ducked at `0.18` gain (`reelmachine.flow_render.conform_final_reel`) and normalize final mix to `-14 LUFS` (`TP=-1.0`, `LRA=9`).
- **Captions**: Align kinetic word captions via local `faster-whisper` (`small`, `int8`), keeping captions inside vertical safe zones.
