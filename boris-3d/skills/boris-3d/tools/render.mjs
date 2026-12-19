#!/usr/bin/env node
// Render the whole film: headless browser -> PNG frames -> ffmpeg -> mp4 (H.264, yuv420p).
//   node render.mjs my-video                          -> out/final.mp4 (silent)
//   node render.mjs my-video --audio out/mix.m4a      -> out/final.mp4 with sound
//   node render.mjs my-video --from 3 --to 6 --scale 0.5   -> a half-size draft of seconds 3 to 6
// Options: --size WxH  --fps 30|60  --from s  --to s  --scale 0.5  --crf 16  --out file.mp4  --keep-frames
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { parseArgs, parseSize, projectDir, openFilm, findFfmpeg, ensureDir, fmtTime, fail } from './lib.mjs';

const args = parseArgs();
if (args.help) { console.log('usage: node render.mjs <folder> [--audio file] [--size WxH] [--fps 30|60] [--from s] [--to s] [--scale 0.5] [--crf 16] [--out file.mp4] [--keep-frames]'); process.exit(0); }
const dir = projectDir(args);
const out = ensureDir(path.join(dir, 'out'));
const film = await openFilm(dir, { size: parseSize(args.size), fps: args.fps && +args.fps });
const { width, height, fps, duration } = film.film;
const from = Math.max(0, +(args.from || 0));
const to = Math.min(duration, args.to !== undefined ? +args.to : duration);
if (!(to > from)) { await film.close(); fail('--to must be greater than --from'); }
const first = Math.round(from * fps);
const count = Math.round((to - from) * fps);
const scale = args.scale ? +args.scale : 1;
const partial = from > 0 || to < duration || scale !== 1;
const dest = path.resolve(dir, args.out || path.join('out', partial ? 'draft.mp4' : 'final.mp4'));
const audio = args.audio ? path.resolve(dir, args.audio) : null;
if (audio && !fs.existsSync(audio)) { await film.close(); fail(`audio file not found: ${audio}`); }
const framesDir = args['keep-frames'] ? ensureDir(path.join(out, 'frames')) : null;

const ff = ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', 'pipe:0'];
if (audio) ff.push('-ss', String(from), '-i', audio);
const vf = [];
if (scale !== 1) vf.push(`scale=trunc(iw*${scale}/2)*2:trunc(ih*${scale}/2)*2:flags=lanczos`);
else if (width % 2 || height % 2) vf.push('scale=trunc(iw/2)*2:trunc(ih/2)*2');
if (vf.length) ff.push('-vf', vf.join(','));
ff.push('-c:v', 'libx264', '-preset', 'medium', '-crf', String(args.crf || 16), '-pix_fmt', 'yuv420p',
  '-r', String(fps), '-movflags', '+faststart');
if (audio) ff.push('-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', String(count / fps));
ff.push(dest);

const enc = spawn(findFfmpeg(), ff, { stdio: ['pipe', 'inherit', 'pipe'] });
let encErr = '';
enc.stderr.on('data', (d) => { encErr += d; });
const encDone = new Promise((res) => enc.on('close', res));
enc.stdin.on('error', () => {});

console.log(`rendering ${count} frames (${fmtTime(from)} to ${fmtTime(to)} s) at ${width}x${height}, ${fps} fps`);
const started = Date.now();
let lastLog = 0;
try {
  for (let i = 0; i < count; i++) {
    const t = (first + i) / fps;
    const png = await film.frameAt(t);
    if (framesDir) fs.writeFileSync(path.join(framesDir, String(first + i).padStart(6, '0') + '.png'), png);
    if (!enc.stdin.write(png)) await new Promise((r) => enc.stdin.once('drain', r));
    const now = Date.now();
    if (now - lastLog > 5000 || i === count - 1) {
      lastLog = now;
      const per = (now - started) / (i + 1);
      console.log(`  frame ${i + 1}/${count}  ${(per / 1000).toFixed(2)} s per frame  about ${Math.round(per * (count - i - 1) / 1000)} s left`);
    }
    if (enc.exitCode !== null) break;
  }
} finally {
  enc.stdin.end();
  await film.close();
}
const code = await encDone;
if (code !== 0) fail('ffmpeg failed:\n' + encErr.split('\n').slice(-10).join('\n'));
if (film.errors.length) console.log('page errors:\n  ' + [...new Set(film.errors)].slice(0, 10).join('\n  '));
const mb = (fs.statSync(dest).size / 1048576).toFixed(1);
console.log(`done: ${dest}  (${mb} MB, ${fmtTime(count / fps)} s, ${Math.round((Date.now() - started) / 1000)} s to render)`);
