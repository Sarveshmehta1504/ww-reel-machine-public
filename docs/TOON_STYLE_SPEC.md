# TOON_STYLE_SPEC — `ww-series` Animated Cartoon Series

## Visual & Structural Standard (1080x1920, 30fps, 9:16)
1. **Characters:** Solid rounded 2D cel-shaded vector cartoon puppets behind a shop counter (`Aarav`, `Priya`, `Seth Ji`, `Zappify Rep`). No thin stickman lines; no static images.
2. **Lip-Sync & Motion:** Mouth opens only while `speaker` is actively speaking (`beat.start <= t <= beat.start + beat.voice_sec`); periodic eye blinking, head bob, and arm gestures on every frame.
3. **Camera Framing (`cam`):** Varies across `wide`, `mid`, `close`, and `two`.
4. **UI Cards & Visual Events (`vis`):** At least one UI card/event every ~2.5s: `call_hook`, `vote_bars`, `famous_celebration`, `receipt`, `app_map_28`, `plate_math`, `strike`, `split_vote`.
5. **Background Blur:** Background blurs (`blur(5px)`) whenever a foreground modal card is displayed.
6. **Safe Area & Captions:** Captions and speaker chip sit above the bottom 20% (`y <= 1536`), with speaker chip color matching the character (`AARAV` yellow, `PRIYA` teal, `SETH JI` orange, `ZAPPIFY` purple, `VOTE` sky blue).
7. **Hook & Ending:** Frame 0 (`t = 0`) already displays a hook card; last 3 seconds display the split vote card + `"Part N+1"` CTA.
