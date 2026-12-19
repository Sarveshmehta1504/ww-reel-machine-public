# No-API-Key Voice & Production Guide (`NOKEY_GUIDE.md`)

`ww-reel-machine` runs with **zero paid API keys** (`ELEVEN_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `YOUTUBE_API_KEY` are never required).

## Voice Chain (`eleven_web.py` -> local/Edge -> `say`)
1. **Primary (`eleven_web.py`)**: Real-browser Playwright/CDP ElevenLabs Web UI (`.eleven_chrome_profile` / `.eleven_session.json`), failing over automatically from Account 1 to Account 2 (`.eleven_chrome_profile_2` / `.eleven_session_2.json`).
2. **Gujarati (`lang="gu"`)**: Enforces `eleven_v3` and `assert_gujarati()` before synthesis.
3. **Fallbacks**: Local neural TTS -> Microsoft `edge-tts` neural voices -> macOS `say` offline fallback.
4. **Safety**: If ElevenLabs presents a login prompt, 2FA, or CAPTCHA, `eleven_web.py` stops immediately for manual owner completion in Chrome and falls back cleanly without bypassing checks.

## Per-Character Casting & Performance Direction
- Fixed character voices live in `config/voices.json` (`characters` map) so the same character uses the same voice in every episode.
- Beats in `script.json` carry `speaker`, `emotion`, `pace`, and `pause_after_ms`.
- `reelmachine/voice_qc.py` runs a local `faster-whisper` round-trip WER check and logs mispronounced words into `config/pronunciation_lexicon.json`.
