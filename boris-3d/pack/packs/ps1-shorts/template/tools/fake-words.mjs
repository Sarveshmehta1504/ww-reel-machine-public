#!/usr/bin/env node
// Placeholder timing before any TTS exists:  node tools/fake-words.mjs <slug> [--wps 3.4] [--lead 0.03]
// Reads videos/<slug>/vo.txt and writes videos/<slug>/words.json with evenly paced words (sentence ends get +0.25 s),
// so E.beats({at:'phrase'}) and captions work while you block the edit. ingest-vo.mjs overwrites it with real timing.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const slug = process.argv[2];
const opt = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : +process.argv[i + 1]; };
if (!slug) { console.log('usage: fake-words <slug> [--wps 3.4]'); process.exit(1); }
const dir = path.join(ROOT, 'videos', slug);
const txt = fs.readFileSync(path.join(dir, 'vo.txt'), 'utf8').replace(/\s+/g, ' ').trim();
const wps = opt('wps', 3.4), per = 1 / wps; let t = opt('lead', 0.03);
const words = txt.split(' ').map((w) => { const r = { w, t0: +t.toFixed(3), t1: +(t + per * 0.85).toFixed(3) }; t += per + (/[.!?]$/.test(w) ? 0.25 : /[,;:]$/.test(w) ? 0.1 : 0); return r; });
fs.writeFileSync(path.join(dir, 'words.json'), JSON.stringify(words, null, 1));
console.log(`words.json: ${words.length} words, ${t.toFixed(1)} s (placeholder timing at ${wps} w/s)`);
