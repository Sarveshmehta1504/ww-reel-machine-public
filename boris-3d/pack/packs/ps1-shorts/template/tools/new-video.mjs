#!/usr/bin/env node
// Scaffold a new short:  node tools/new-video.mjs <slug>
// Copies videos/hello_ps1/scene.js as a starting point, writes an empty vo.txt + script.md (fact-check table).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const slug = process.argv[2];
if (!slug || !/^[a-z0-9_]+$/.test(slug)) { console.log('usage: new-video <slug>   (lowercase, digits, underscores)'); process.exit(1); }
const dir = path.join(ROOT, 'videos', slug);
if (fs.existsSync(dir)) { console.error(`videos/${slug} already exists (never overwrite a video: make ${slug}_v2 instead)`); process.exit(1); }
fs.mkdirSync(dir, { recursive: true });
fs.copyFileSync(path.join(ROOT, 'videos/hello_ps1/scene.js'), path.join(dir, 'scene.js'));
fs.writeFileSync(path.join(dir, 'vo.txt'), '');
fs.writeFileSync(path.join(dir, 'script.md'), `# ${slug}\n\n## Phenomenon (one sentence)\n\n## Clause -> shot map\n| # | VO clause | Set | Subject | Shot size / move | What proves it on screen |\n|---|---|---|---|---|---|\n\n## Fact check (separate pass, after writing)\n| Claim | Source | Status (✅ / ⚠️ softened / ❌ removed) |\n|---|---|---|\n`);
console.log(`videos/${slug}/ created. scene.js is the hello_ps1 starter: its beat phrases must be changed to phrases from YOUR vo.txt.
next: write vo.txt -> lint-script -> fake-words (or ingest-vo) -> edit scene.js -> stills/qa`);
