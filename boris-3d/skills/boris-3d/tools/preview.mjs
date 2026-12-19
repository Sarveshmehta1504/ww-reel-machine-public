#!/usr/bin/env node
// One frame, or a sheet of frames, before any full render.
//   node preview.mjs my-video --t 2.0          -> out/preview_2.00.png
//   node preview.mjs my-video --sheet 12       -> out/sheet.png (12 frames, evenly spaced, time stamped)
//   node preview.mjs my-video --times 0.5,3,7  -> one png per listed second
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs, parseSize, projectDir, openFilm, ffmpeg, ensureDir, fmtTime, fail } from './lib.mjs';

const args = parseArgs();
if (args.help) { console.log('usage: node preview.mjs <folder> [--t 2.0 | --times 1,2,3 | --sheet 12] [--size WxH] [--cols 4]'); process.exit(0); }
const dir = projectDir(args);
const out = ensureDir(path.join(dir, 'out'));
const film = await openFilm(dir, { size: parseSize(args.size), fps: args.fps && +args.fps });
const { duration, width, height } = film.film;

try {
  if (args.sheet) {
    const n = Math.max(2, Math.min(60, +args.sheet || 12));
    const cols = +args.cols || (width > height ? Math.min(4, n) : Math.min(6, n));
    const rows = Math.ceil(n / cols);
    const tmp = ensureDir(path.join(out, '.sheet'));
    const times = [];
    for (let i = 0; i < n; i++) {
      const t = Math.min(duration - 1 / film.film.fps, (i + 0.5) * duration / n);
      times.push(t);
      await film.page.evaluate((txt) => {
        let d = document.getElementById('__stamp');
        if (!d) {
          d = document.createElement('div'); d.id = '__stamp';
          d.style.cssText = 'position:fixed;left:14px;top:14px;z-index:99999;font:700 ' + Math.round(innerWidth * 0.05) +
            'px monospace;color:#fff;background:rgba(0,0,0,.7);padding:6px 14px;border-radius:8px';
          document.body.appendChild(d);
        }
        d.textContent = txt;
      }, fmtTime(t) + ' s');
      const png = await film.frameAt(t);
      fs.writeFileSync(path.join(tmp, String(i).padStart(3, '0') + '.png'), png);
    }
    const cellW = Math.round(Math.min(480, 1920 / cols) / 2) * 2;
    const cellH = Math.round(cellW * height / width / 2) * 2;
    const dest = path.join(out, 'sheet.png');
    await ffmpeg(['-framerate', '1', '-i', path.join(tmp, '%03d.png'),
      '-vf', `scale=${cellW}:${cellH},tile=${cols}x${rows}:padding=6:margin=6:color=0x101014`,
      '-frames:v', '1', '-update', '1', dest]);
    fs.rmSync(tmp, { recursive: true, force: true });
    console.log(`sheet: ${dest}`);
    console.log(`frames (left to right, top to bottom) at seconds: ${times.map(fmtTime).join(', ')}`);
  } else {
    const list = args.times ? String(args.times).split(',').map(Number) : [args.t !== undefined ? +args.t : duration / 2];
    for (const t of list) {
      if (!(t >= 0) || t > duration) fail(`time ${t} is outside 0..${duration}`);
      const png = await film.frameAt(t);
      const dest = path.join(out, `preview_${fmtTime(t)}.png`);
      fs.writeFileSync(dest, png);
      console.log(`frame at ${fmtTime(t)} s: ${dest}`);
    }
  }
  if (film.errors.length) console.log('page errors:\n  ' + [...new Set(film.errors)].slice(0, 10).join('\n  '));
} finally {
  await film.close();
}
