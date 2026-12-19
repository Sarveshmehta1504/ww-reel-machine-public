#!/usr/bin/env node
// Create a fresh PS1 shorts project from this skill's template:
//   node scripts/new-project.mjs <target-folder>
// Copies template/ (engine, renderer, tools, kits, starter videos, CC0 mocap pack) and seeds docs/ with the
// reference docs, so the project's own docs/FAILURES.md and docs/ASSETS.md can grow as you work.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const target = process.argv[2];
if (!target) { console.log('usage: node scripts/new-project.mjs <target-folder>'); process.exit(1); }
const dst = path.resolve(target);
if (fs.existsSync(dst) && fs.readdirSync(dst).length) { console.error(`${dst} exists and is not empty. Pick a new folder (this never overwrites).`); process.exit(1); }
const skip = new Set(['node_modules', 'out']);
const copy = (s, d) => {
  fs.mkdirSync(d, { recursive: true });
  for (const e of fs.readdirSync(s, { withFileTypes: true })) {
    if (skip.has(e.name)) continue;
    const a = path.join(s, e.name), b = path.join(d, e.name);
    e.isDirectory() ? copy(a, b) : fs.copyFileSync(a, b);
  }
};
copy(path.join(SKILL, 'template'), dst);
copy(path.join(SKILL, 'references'), path.join(dst, 'docs'));
console.log(`project created at ${dst}\n\nnext:\n  cd "${dst}"\n  npm install\n  node tools/doctor.mjs\n  node render/render.mjs stills hello_ps1 mid --cols 4 --sheet 0.5`);
