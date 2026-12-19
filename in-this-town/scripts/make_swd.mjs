import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { once } from 'node:events';
import { spawn, execFileSync } from 'node:child_process';
import { parseArgs } from 'node:util';

const { values: o } = parseArgs({
  options: Object.fromEntries(
    ['plan', 'out', 'width', 'fps', 'audio', 'still', 'limit', 'sheet', 'silent'].map((k) => [
      k,
      { type: ['silent', 'sheet'].includes(k) ? 'boolean' : 'string' },
    ]),
  ),
});

const story = JSON.parse(fs.readFileSync(o.plan, 'utf8'));
const W = +(o.width || (o.sheet ? 360 : 1080));
const fps = +(o.fps || 30);
const end = Math.min(+(o.limit || story.duration), story.duration);

if (!Number.isInteger(W) || W % 18 || W < 180 || !(fps >= 1 && fps <= 60) || !(end > 0)) {
  throw Error('Width must be a positive multiple of 18 (e.g. 360, 540, 720, 1080).');
}

// Embed real logo file as base64 data URL (never redrawn)
const logoPath = path.resolve(story.logoPath || '../assets/tm_logo.png');
if (fs.existsSync(logoPath)) {
  const b64 = fs.readFileSync(logoPath).toString('base64');
  story.logoDataUrl = `data:image/png;base64,${b64}`;
}

const out = path.resolve(o.out || (o.sheet ? 'shots.jpg' : o.still != null ? 'frame.jpg' : 'swd.mp4'));
fs.mkdirSync(path.dirname(out), { recursive: true });

const chrome = [
  process.env.CHROME_PATH,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
].find((p) => p && fs.existsSync(p));
if (!chrome) throw Error('Set CHROME_PATH to your Chrome or Chromium executable.');

const browser = await puppeteer.launch({
  executablePath: chrome,
  headless: true,
  args: ['--allow-file-access-from-files', '--enable-unsafe-swiftshader', '--enable-gpu', '--ignore-gpu-blocklist'],
});

const dir = fs.mkdtempSync(path.join(tmpdir(), 'swd-'));
try {
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.error('PAGEERROR:', e.message));
  page.on('console', (m) => {
    if (m.type() === 'error') console.error('CONSOLE_ERR:', m.text());
  });
  await page.goto(new URL('stage_swd.html', import.meta.url).href);
  if (!(await page.evaluate(() => !!window.frame))) throw Error('Scene module failed to load');
  await page.evaluate((w, plan) => window.setup(w, plan), W, story);

  const render = async (t) => Buffer.from(await page.evaluate((time) => window.frame(time), t), 'base64');

  if (o.still != null) {
    fs.writeFileSync(out, await render(+o.still));
    console.log('Wrote still:', out);
  } else if (o.sheet) {
    let i = 0;
    for (const [j, shot] of story.shots.entries()) {
      const stop = story.shots[j + 1]?.at ?? story.duration;
      const sampleT = shot.at + (stop - shot.at) * 0.55;
      fs.writeFileSync(path.join(dir, `${++i}.jpg`), await render(sampleT));
    }
    execFileSync('ffmpeg', [
      '-v', 'error', '-y', '-start_number', '1', '-i', `${dir}/%d.jpg`,
      '-vf', `tile=5x${Math.ceil(i / 5)}`, '-q:v', '2', '-frames:v', '1', out,
    ]);
    console.log('Wrote sheet:', out);
  } else {
    const audio = !o.silent && o.audio ? ['-i', path.resolve(o.audio)] : [];
    const enc = spawn(
      'ffmpeg',
      [
        '-v', 'error', '-y',
        '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', 'pipe:0',
        ...audio,
        '-map', '0:v',
        ...(audio.length ? ['-map', '1:a:0', '-c:a', 'aac', '-b:a', '192k'] : []),
        '-t', String(end),
        '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-movflags', '+faststart',
        out,
      ],
      { stdio: ['pipe', 'ignore', 'inherit'] },
    );
    const done = once(enc, 'close');
    enc.stdin.on('error', () => {});
    const n = Math.round(end * fps);
    const start = Date.now();
    for (let i = 0; i < n; i++) {
      const buf = await render(i / fps);
      if (enc.stdin.destroyed) throw Error('Encoding interrupted');
      if (!enc.stdin.write(buf)) await once(enc.stdin, 'drain');
      if (i % 150 === 0) console.log(`${i}/${n}`, `${Math.round((Date.now() - start) / 1000)}s`);
    }
    enc.stdin.end();
    if ((await done)[0]) throw Error('Encoding failed');
    console.log('Wrote video:', out);
  }
} finally {
  fs.rmSync(dir, { recursive: true, force: true });
  await browser.close();
}
