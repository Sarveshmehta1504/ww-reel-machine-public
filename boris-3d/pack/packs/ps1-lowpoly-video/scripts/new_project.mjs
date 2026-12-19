#!/usr/bin/env node
// Create a new PS1 video project from the bundled template.
//   node new_project.mjs <projectDir> [narration.wav|.mp3|.mp4 ...]
// - copies the engine/template into <projectDir>
// - if a media file is given: extracts audio.wav (48k stereo, for the final mux)
//   and vo16.wav (16k mono, for whisper), and writes DURATION into scenes.js
// - runs `npm install` (three + puppeteer-core)
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const tpl = path.join(here, '..', 'assets', 'template');
const [dest, media] = process.argv.slice(2);
if (!dest) { console.log('usage: node new_project.mjs <projectDir> [media file]'); process.exit(1); }
fs.mkdirSync(dest, { recursive: true });
for (const f of fs.readdirSync(tpl)) fs.copyFileSync(path.join(tpl, f), path.join(dest, f));
console.log('template copied ->', path.resolve(dest));

if (media) {
  const run = (args) => execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', media, ...args], { stdio: 'inherit' });
  run(['-vn', '-c:a', 'pcm_s16le', '-ar', '48000', path.join(dest, 'audio.wav')]);
  run(['-vn', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', path.join(dest, 'vo16.wav')]);
  const dur = parseFloat(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path.join(dest, 'audio.wav')]).toString());
  const sp = path.join(dest, 'scenes.js');
  fs.writeFileSync(sp, fs.readFileSync(sp, 'utf8').replace(/export const DURATION = [\d.]+;/, `export const DURATION = ${dur.toFixed(2)};`));
  console.log(`audio.wav + vo16.wav extracted, DURATION = ${dur.toFixed(2)}s`);
}
const r = spawnSync('npm install --no-fund --no-audit', { cwd: dest, stdio: 'inherit', shell: true });
if (r.status !== 0) console.log('npm install failed - run it manually inside', dest);
console.log('next: transcribe vo16.wav, then node scripts/whisper_to_words.mjs <whisper.json> ' + path.join(dest, 'words_clean.json'));
