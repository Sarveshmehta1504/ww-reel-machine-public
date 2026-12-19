# Zip Archives & Reference Kits

This folder stores the original `.zip` kits and skill packs locally so the repository root stays clean and GitHub stays under the 100 MB per-file limit.

> **Note:** `*.zip` files inside `zips/` are gitignored (`zips/*.zip`). Only the extracted, working systems are committed to GitHub so any device can `git clone` and run them immediately.

| Archive | Size | Extracted / Used In | Purpose |
|---|---|---|---|
| `astra-edits-kit.zip` | 3.6 MB | `astra-edits/` (`astra_system/`, `astra.py`) | Astra 6.3 3D & Montage motion system (Three.js + Playwright) |
| `boris-3d.zip` | 99 MB | `boris-3d/` (`boris_system/`, `boris.py`) | Boris 3D cartoon story reel engine (paired with `sculta/`) |
| `boris-3d-blender-pack.zip` | 123 MB | Local reference only | Optional Blender pack (replaced in repo by pure-Rust `sculta-3d`) |
| `boris-3d-engines.zip` | 98 MB | Local reference only | Engine binaries/templates archive |
| `boris-3d-lite.zip` | 387 KB | Local reference only | Lightweight Boris 3D starter archive |
| `darkhistory-skill.zip` | 6.3 MB | `skills/dark-history-reel/` (`.claude/skills/dark-history-reel`) | Dark History Reel skill & examples |
| `in-this-town-skill.zip` | 33 KB | `in-this-town/` (`in_this_town_system/`, `town.py`) | In This Town 3D cartoon reel system (Three.js + Puppeteer) |
