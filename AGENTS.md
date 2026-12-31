# Agents
Follow skills/web-wizard-reel-machine/SKILL.md. Rules that never change:
- Secrets live in .env only. Never print, log, commit or zip .env or .ig_session.json.
- Instagram posting is enabled when `POSTING_ENABLED=true` (via Postiz API or Instagram Graph API) for approved or owner-requested posts.
- Verify tool commands from official docs / --help (Agent Reach, Antigravity skill folder, ElevenLabs voices). Do not guess. Write findings to NOTES.md.
- Never claim something "works" unless you ran it. Report status as Built / Tested / Needs key.
- Learn patterns from other creators; never copy their script, footage, voice or music.

## Default animation route

For new animated videos, reels and 3D explainers, default to R12 (`three_d_cutaway`) and use the `$r12-3d-animation` skill at `~/.codex/skills/r12-3d-animation/SKILL.md`. Use the full 3D Window Seat style with original subject-specific content unless the user requests another approach. This preference does not apply to ordinary UI motion.

## Web Wizard logo

Always use the owner's approved files in `clients/web-wizard/brand/` for Web Wizard. Use `tm_logo.png` on dark surfaces or `tm_logo_black.png` on light surfaces. Keep the full mark, lettering, TM and aspect ratio. Only omit transparent margins in placement. Check the actual rendered logo on every exported reel, end card and cover. Other clients keep their own branding.
