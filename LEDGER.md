# LEDGER - Autonomous Loop Log

| Check # | Name | Attempt | Status | Evidence / Notes |
|---|---|---|---|---|
| 1 | Environment (`reel.py doctor`) | 1 | GREEN | 0 FAIL; ffmpeg, ffprobe, numpy, PIL, faster_whisper, edge_tts, soundfile, pango-view, Inter font, playwright, ELEVEN_API_KEY OK. WARN: ANTHROPIC_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID empty. |
| 2 | Unit tests (`unittest discover -s tests`) | 1 | GREEN | 51 tests passed in 0.011s. |
| 3 | Keyless dry run (`--script samples/ww_v3_example.json --tts silent --no-send`) | 1 | GREEN | `runs/web-wizard/2026-12-06/slot0/final.mp4` rendered; `gate.pass: true` ("all checks passed"). |
| 4 | Resume (rerun #3) | 1 | GREEN | Every stage (`preflight`, `plan`, `script`, `voice`, `render_gate`, `approval`) printed `stage_skipped`. |
| 5 | Voice route (`--tts edge` / `elevenlabs_web`) | 1 | PARTIAL / BLOCKED on login | `edge_tts` (`hi-IN-MadhurNeural`) generated real Hindi MP3 (`/tmp/edge_hindi_test.mp3`), `slot1` hit `silence_gaps: 2 gap(s) over 0.7s: [(1.95, 2.87), (18.63, 19.6)]` due to `beat_min` padding on `+18%` edge speed. `elevenlabs_web` needs owner Chrome sign-in (`task-238` timed out waiting for login). |
| 6 | Claude script (`reel.py daily --client web-wizard`) | 1 | BLOCKED (Owner Key) | `ANTHROPIC_API_KEY` is empty in `.env`. |
| 7 | Telegram (`reel.py daily` without `--no-send`) | 1 | BLOCKED (Owner Key) | `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are empty in `.env`. |
| 8 | Research (`research-task` + Agent Reach) | 1 | PARTIAL | `research/web-wizard/TASK.md` generated; `agent-reach 1.6.0` installed (`instagram` unverified). `config/watchlist.txt` is empty (needs 5-10 handles). |
| 9 | Playbook used | 1 | BLOCKED (Owner Key) | Depends on Check 6 (`ANTHROPIC_API_KEY`) + Check 8 (`research`). |
| 10 | Variety (`plan --client web-wizard --days 3`) | 1 | PARTIAL | `reel.py plan --days 3` rotated 3 distinct topics (`problem`, `offer`, `proof`). Note: `reel.py daily` does not accept `--date` flag. |
| 11 | Multi-client (`royal-roots`, `krishna-jewellers`) | 1 | BLOCKED (Owner Key) | Failed at `script` stage: `ANTHROPIC_API_KEY missing in .env (or pass --script <file>)`. |
| 12 | Scheduler (`crontab.txt`, `deploy/`) | 1 | NOT INSTALLED | `crontab -l` shows no crontab for `sarveshmehta`; `crontab.txt` and `deploy/ww-reel-listener.service` exist. |
| 13 | Posting (`POSTING_ENABLED=false`) | 1 | GREEN | Verified `POSTING_ENABLED: False` via `reelmachine.posting`. |
| 14 | Learning loop (`learn-perf`) | 1 | GREEN | `python3 reel.py learn-perf --client web-wizard --file /tmp/sample_posts.json` exited 0 and returned summary JSON. |

### ElevenLabs Login + Voice Fix Loop
| Step | Evidence | Hypothesis | Fix | Result |
|---|---|---|---|---|
| `eleven_web.py login --auto` | `signin_no_email_field.png` showed TTS editor already signed in | `auto_signin()` didn't check `signed_in_state` after `SIGNIN_URL` redirect | Added early return in `auto_signin()` when `url_looks_signed_in` + `signed_in_state` are true | **GREEN:** `SIGNED IN automatically. Session saved (.eleven_session.json, .eleven_chrome_profile/).` |
| `eleven_web.py check --headed` | Ran after login fix | Profile session valid | None needed | **GREEN:** `SIGNED IN. Selected voice label: Adam - Dominant, Firm` |
| `eleven_web.py speak --voice Vikram` | `my_voices_vikram_check.png` + `after_mv_click` | `Vikram` wasn't in `My Voices`; `select_voice()` matched `<input>` instead of list item | Added `Vikram - Influencer for Reels & Shorts` & `Saanvik` to `My Voices`; updated `select_voice()` to click `My Voices` tab + `p, span` filter | **GREEN:** `Saved: /tmp/t_hindi.mp3` (`duration=2.925688s`, `size=63748`), `unittest` 51/51 OK |
| `reel.py daily --tts elevenlabs_web --slot 2` | `1796561096_no_audio.png` | ElevenLabs free web tier IP-blocked after repeated calls | Observed modal: `"Unusual activity detected — Free tier usage disabled"` | **BLOCKED (ElevenLabs Free Tier IP Limit)** |
| Route C (`--tts edge --slot 3`) | `slot3/final.mp4` rendered | Free native Hindi fallback (`hi-IN-MadhurNeural`) | No login needed | **Rendered** (`slot3/final.mp4`); `silence_gaps` gate flagged 2 short beats padded by `beat_min` at `+18%` rate |

### `ww-series` (`toon` Renderer) Autonomous Loop
| Proof # | Check | Status | Evidence / Notes |
|---|---|---|---|
| 1 | `python3 reel.py doctor` | **GREEN** | `0 FAIL`; `client ww-series: renderer=toon, 6 topics`. |
| 2 | `python3 -m unittest discover -s tests` | **GREEN** | `Ran 51 tests in 0.012s — OK`. |
| 3 | Keyless dry run (`--script samples/toon_episode_example.json --tts silent --no-send`) | **GREEN** | `runs/ww-series/2026-12-07/slot0/final.mp4` (`34.21s`), `gate.pass: true` ("all checks passed"). |
| 4 | Visual review (12 frames vs `ref_2.mp4` rubric a–i) | **GREEN** | Solid rounded 2D cartoon characters, lip-sync only on speaker, UI events every ~2.5s, 0.25x offscreen blur behind modals, monitor raised so faces stay 100% visible (`slot1_contact_12.jpg`), captions above bottom 20%, hook on frame 0, vote + `NEXT: PART 4` at end. |
| 5 | Voices (`--tts elevenlabs`, `--slot 1`) | **GREEN** | `runs/ww-series/2026-12-07/slot1/final.mp4` (`31.17s`), `gate.pass: true, approved_ready: true`. (`--tts edge` hit transient `No audio was received`; `elevenlabs_web` IP-blocked on multi-beat free tier). |
| 6 | Real Claude episode (`--no-send`) | **BLOCKED (Owner Key)** | `ANTHROPIC_API_KEY` is empty in `.env`. |
| 7 | Telegram approval | **BLOCKED (Owner Key)** | `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are empty in `.env`. |
| 8 | 3 episodes on 3 dates (`--date`) | **PARTIAL / BLOCKED** | `reel.py daily` has no `--date` flag, and auto-script generation needs `ANTHROPIC_API_KEY`. |
| 9 | Performance (`toon.frame`) | **GREEN** | Optimized `ctx.filter = 'blur(4px)'` -> `0.25x` offscreen downscale-upscale blur: dropped from `1705.8s` to **`48.0s`** for `935` frames (`31.17s` episode). |

### Art-Pack + Free Hindi Edge-TTS + Review Loop (Latest)
| Check | Status | Evidence / Notes |
|---|---|---|
| `python3 reel.py selftest` | **GREEN** | `ALL GOOD` (ffmpeg, ffprobe, numpy, PIL, playwright, edge_tts, toon:index.html, 1.5s render 318,150 bytes in 5.2s). |
| `python3 reel.py art-check aarav priya` | **GREEN** | `heads=20/20 torso=yes rig=yes size=(1000, 1200) bad_alpha=0 bad_size=0` for both `aarav` and `priya` in `assets/toon/`. |
| `python3 -m unittest discover -s tests` | **GREEN** | `Ran 56 tests in 31.235s — OK`. |
| `python3 reel.py daily --client ww-series --script samples/toon_episode_example.json --tts edge --slot 2 --redo --no-send` | **GREEN** | Rendered `995` frames (`33.17s`) in `53.8s` -> `runs/ww-series/2026-12-07/slot2/final.mp4`; `gate.pass: true, approved_ready: true` after adding internal pause trim (`stop_periods=-1:stop_duration=0.35`) in `tts.py` and `beat_min: 1.0` for `toon`. |
| `python3 reel.py review --video ...slot2/final.mp4 --ref ...ref_2.mp4` | **PARTIAL** | `hard_cuts_per_10s: 3.9 vs 6.2 (0.63x) -> OK`; `events_per_10s: 9.3 vs 18.3 (0.51x)` and `motion: 12.0 vs 20.7 (0.58x)`. Contact sheet `review/video_sheet.png` verified. |
