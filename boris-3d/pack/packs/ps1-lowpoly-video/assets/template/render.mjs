// Headless renderer for the PS1 video project.
//   node render.mjs snap 1.0,2.5,7.25        -> snaps/tX.png + snaps/sheet.png contact sheet (3 per row)
//   node render.mjs full [workers] [from] [to] -> frames/fNNNNN.png (parallel headless Chrome workers)
// Env: CHROME_PATH to override browser detection, FPS (default 30).
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const FPS = parseInt(process.env.FPS || '30');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };

function findChrome() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const c = {
    win32: ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', `${process.env.LOCALAPPDATA}/Google/Chrome/Application/chrome.exe`, 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'],
    darwin: ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'],
    linux: ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/snap/bin/chromium'],
  }[process.platform] || [];
  const hit = c.find(p => p && fs.existsSync(p));
  if (!hit) { console.error('No Chrome/Chromium/Edge found. Set CHROME_PATH=/path/to/chrome'); process.exit(1); }
  return hit;
}
const ANGLE = { win32: ['--use-angle=d3d11'], darwin: ['--use-angle=metal'], linux: ['--use-angle=vulkan', '--enable-features=Vulkan'] }[process.platform] || [];

const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream', 'Cache-Control': 'no-store' }); res.end(d); });
});
await new Promise(r => server.listen(0, r));
const URL0 = `http://127.0.0.1:${server.address().port}/index.html`;

async function openPage() {
  const browser = await puppeteer.launch({
    executablePath: findChrome(), headless: 'new',
    args: [...ANGLE, '--enable-gpu', '--ignore-gpu-blocklist', '--enable-webgl', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox', '--hide-scrollbars', '--mute-audio', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'],
    defaultViewport: { width: 1920, height: 1080, deviceScaleFactor: 1 },
  });
  const page = await browser.newPage();
  page.on('console', m => { const t = m.text(); if ((m.type() === 'error' || m.type() === 'warn') && !/404|Feedback loop/.test(t)) console.log('[page]', t); });
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(URL0);
  await page.waitForFunction('window.ready === true', { timeout: 120000 });
  return { browser, page };
}

const mode = process.argv[2] || 'snap';
if (mode === 'snap') {
  const times = (process.argv[3] || '1').split(',').map(Number);
  const out = path.join(ROOT, 'snaps'); fs.mkdirSync(out, { recursive: true });
  const { browser, page } = await openPage();
  console.log('GPU:', await page.evaluate('window.GPU'));
  for (const t of times) { await page.evaluate((t) => window.renderAt(t), t); await page.screenshot({ path: path.join(out, `t${t.toFixed(2)}.png`) }); }
  await browser.close();
  if (times.length > 1) {
    const cols = 3, rows = Math.ceil(times.length / cols), total = cols * rows, args = [];
    times.forEach(t => args.push('-i', path.join(out, `t${t.toFixed(2)}.png`)));
    let fc = times.map((_, i) => `[${i}:v]scale=640:360[s${i}]`).join(';') + ';';
    for (let i = times.length; i < total; i++) fc += `color=black:s=640x360[s${i}];`;
    fc += Array.from({ length: total }, (_, i) => `[s${i}]`).join('') + `xstack=inputs=${total}:layout=` + Array.from({ length: total }, (_, i) => `${(i % cols) * 640}_${Math.floor(i / cols) * 360}`).join('|') + '[o]';
    await new Promise(r => { const p = spawn('ffmpeg', ['-v', 'error', '-y', ...args, '-filter_complex', fc, '-map', '[o]', '-frames:v', '1', path.join(out, 'sheet.png')], { stdio: 'inherit' }); p.on('close', r); });
    console.log('contact sheet: snaps/sheet.png');
  }
  server.close();
} else if (mode === 'full') {
  const workers = parseInt(process.argv[3] || '8');
  const probe = await openPage();
  const DUR = await probe.page.evaluate('window.DURATION');
  console.log('GPU:', await probe.page.evaluate('window.GPU'), '| duration', DUR);
  await probe.browser.close();
  const f0 = Math.round(parseFloat(process.argv[4] || '0') * FPS), f1 = process.argv[5] ? Math.round(parseFloat(process.argv[5]) * FPS) : Math.ceil(DUR * FPS);
  const out = path.join(ROOT, 'frames'); fs.mkdirSync(out, { recursive: true });
  const per = Math.ceil((f1 - f0) / workers);
  let done = 0; const T0 = Date.now();
  // contiguous chunks per worker: each worker builds a scene once and reuses it across its frames
  await Promise.all(Array.from({ length: workers }, async (_, w) => {
    const a = f0 + w * per, b = Math.min(f1, a + per); if (a >= b) return;
    const { browser, page } = await openPage();
    for (let f = a; f < b; f++) {
      await page.evaluate((t) => window.renderAt(t), f / FPS);
      await page.screenshot({ path: path.join(out, `f${String(f).padStart(5, '0')}.png`) });
      if (++done % 100 === 0) console.log(`${done}/${f1 - f0} frames, ${((Date.now() - T0) / 1000).toFixed(0)}s`);
    }
    await browser.close();
  }));
  console.log('frames done in', ((Date.now() - T0) / 1000).toFixed(0), 's');
  server.close();
}
