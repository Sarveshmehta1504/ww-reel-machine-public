#!/usr/bin/env node
// Make a new video project folder.
//   node new.mjs my-video --size 1080x1920 --fps 30 --dur 40
// Creates index.html + shots.js (a working starter scene). The first run installs three and puppeteer once
// into a shared folder (~/.boris-3d), so every later project starts instantly and stays small.
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs, parseSize, fail, ensureDeps, findFfmpeg, ensureDir, TOOLS_DIR } from './lib.mjs';

const args = parseArgs();
if (!args._[0] || args.help) {
  console.log('usage: node new.mjs <folder> [--size 1080x1920] [--fps 30] [--dur 10] [--no-install]');
  process.exit(args.help ? 0 : 1);
}
const dir = path.resolve(args._[0]);
const size = parseSize(args.size) || { width: 1080, height: 1920 };
const fps = +(args.fps || 30);
const dur = +(args.dur || 10);
if (![24, 25, 30, 50, 60].includes(fps)) fail('--fps should be 24, 25, 30, 50 or 60');
if (!(dur > 0)) fail('--dur must be a positive number of seconds');

ensureDir(dir);
for (const sub of ['assets', 'audio', 'out']) ensureDir(path.join(dir, sub));

const starter = path.join(TOOLS_DIR, 'starter');
const put = (name, text) => {
  const file = path.join(dir, name);
  if (fs.existsSync(file)) { console.log(`kept   ${name} (already there)`); return; }
  fs.writeFileSync(file, text);
  console.log(`wrote  ${name}`);
};
put('index.html', fs.readFileSync(path.join(starter, 'index.html'), 'utf8'));
put('shots.js', fs.readFileSync(path.join(starter, 'shots.js'), 'utf8')
  .replace('__WIDTH__', size.width).replace('__HEIGHT__', size.height)
  .replace('__FPS__', fps).replace('__DURATION__', dur));
put('package.json', JSON.stringify({ name: path.basename(dir).toLowerCase().replace(/[^a-z0-9-]+/g, '-') || 'video',
  private: true, type: 'module' }, null, 2) + '\n');
put('cues.json', '[]\n');
put('captions.json', '[]\n');
put('words.json', '[]\n');

if (!args['no-install']) await ensureDeps(dir, ['three', 'puppeteer']);
findFfmpeg();
console.log(`\nproject ready: ${dir}`);
console.log(`  ${size.width}x${size.height}, ${fps} fps, ${dur} s`);
console.log('next: edit shots.js, then   node preview.mjs <folder> --t 1.0');
