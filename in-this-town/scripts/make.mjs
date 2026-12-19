import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { once } from 'node:events';
import { spawn, execFileSync } from 'node:child_process';
import { parseArgs } from 'node:util';
const { values: o } = parseArgs({
  options: Object.fromEntries(
    ['plan', 'out', 'width', 'fps', 'audio', 'still', 'voice', 'limit', 'sheet', 'silent'].map((k) => [
      k,
      { type: ['silent', 'sheet'].includes(k) ? 'boolean' : 'string' },
    ]),
  ),
});
const story = JSON.parse(fs.readFileSync(o.plan || new URL('../examples/animals.json', import.meta.url)));
const W = +(o.width || (o.sheet ? 288 : 1080)),
  fps = +(o.fps || 30),
  end = Math.min(+(o.limit || story.duration), story.duration);
if (!Number.isInteger(W) || W % 18 || W < 180 || !(fps >= 1 && fps <= 60) || !(end > 0))
  throw Error('Width must be a positive multiple of 18 (e.g. 540, 720, 1080). Check fps and duration.');
if (
  story.shots[0].at !== 0 ||
  story.shots.some((s, i) => s.at >= story.duration || s.at <= story.shots[i - 1]?.at)
)
  throw Error('Start at zero and keep shots in order.');
if (!story.words?.length) {
  story.words = (story.lines || []).flatMap(([start, line], i) => {
    const list = line.trim().split(/\s+/);
    const step = ((story.lines[i + 1]?.[0] ?? story.duration) - start) / list.length;
    return list.map((w, j) => [start + step * j, start + step * (j + 1), w.toLowerCase().replace(/[.,!?]/g, '')]);
  });
}
const out = path.resolve(o.out || (o.sheet ? 'shots.jpg' : o.still != null ? 'frame.jpg' : 'town.mp4'));
if (o.audio && out === path.resolve(o.audio)) throw Error('Choose a different output file from the audio source.');
fs.mkdirSync(path.dirname(out), { recursive: true });
const chrome = [
  process.env.CHROME_PATH,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
].find((p) => p && fs.existsSync(p));
if (!chrome) throw Error('Set CHROME_PATH to your Chrome or Chromium executable.');
const browser = await puppeteer.launch({
  executablePath: chrome,
  headless: true,
  args: [
    '--allow-file-access-from-files',
    '--enable-unsafe-swiftshader',
    '--enable-gpu',
    '--ignore-gpu-blocklist',
  ],
});
const dir = fs.mkdtempSync(path.join(tmpdir(), 'town-'));
try {
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.error(e.message));
  page.on('console', (m) => {
    if (m.type() === 'error') console.error(m.text());
  });
  await page.goto(new URL('stage.html', import.meta.url).href);
  if (!(await page.evaluate(() => !!window.frame))) throw Error('Scene module failed to load');
  const still = o.still != null;
  const ff = (...args) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...args]);
  let audio = [];
  if (!still && !o.sheet && !o.silent) {
    if (o.audio) audio = ['-i', o.audio];
    else {
      const { score } = await import('./sound.mjs');
      audio = ['-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', score(story, dir, o.voice, end)];
    }
  }
  await page.evaluate((w, plan) => window.setup(w, plan), W, story);
  const render = async (t) => Buffer.from(await page.evaluate((time) => window.frame(time), t), 'base64');
  if (still) fs.writeFileSync(out, await render(+o.still));
  else if (o.sheet) {
    let i = 0;
    for (const [j, shot] of story.shots.entries()) {
      const stop = story.shots[j + 1]?.at ?? story.duration;
      fs.writeFileSync(path.join(dir, ++i + '.jpg'), await render(shot.at + (stop - shot.at) * 0.58));
    }
    ff(
      '-start_number',
      '1',
      '-i',
      dir + '/%d.jpg',
      '-vf',
      'tile=6x' + Math.ceil(i / 6),
      '-q:v',
      '2',
      '-frames:v',
      '1',
      out,
    );
  } else {
    const enc = spawn(
      'ffmpeg',
      [
        '-v',
        'error',
        '-y',
        '-f',
        'image2pipe',
        '-framerate',
        String(fps),
        '-c:v',
        'mjpeg',
        '-i',
        'pipe:0',
        ...audio,
        '-map',
        '0:v',
        ...(audio.length ? ['-map', '1:a:0', '-c:a', 'aac', '-b:a', '192k'] : []),
        '-t',
        String(end),
        '-vf',
        'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
        '-colorspace',
        'bt709',
        '-color_primaries',
        'bt709',
        '-color_trc',
        'bt709',
        '-c:v',
        'libx264',
        '-crf',
        '16',
        '-preset',
        'veryfast',
        '-movflags',
        '+faststart',
        out,
      ],
      { stdio: ['pipe', 'ignore', 'inherit'] },
    );
    const done = once(enc, 'close');
    enc.stdin.on('error', () => {});
    const n = Math.round(end * fps),
      start = Date.now();
    for (let i = 0; i < n; i++) {
      const buf = await render(i / fps);
      if (enc.stdin.destroyed) throw Error('Encoding interrupted');
      if (!enc.stdin.write(buf)) await once(enc.stdin, 'drain');
      if (i % 90 === 0) console.log(i + '/' + n, Math.round((Date.now() - start) / 1000) + 's');
    }
    enc.stdin.end();
    if ((await done)[0]) throw Error('Encoding failed');
  }
  console.log(out);
} finally {
  await browser.close();
  fs.rmSync(dir, { recursive: true, force: true });
}
