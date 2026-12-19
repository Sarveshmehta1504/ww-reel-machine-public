#!/usr/bin/env node
// Headless GPU renderer.
//   node render/render.mjs stills <slug> <t,t,t|shots> [--scale 3]     -> out/<slug>/stills/*.png + contact.png
//   node render/render.mjs qa <slug> [--step 0.2]                        -> out/<slug>/qa.json + qa.md (exit 1 on errors)
//   node render/render.mjs video <slug> [--from s] [--to s] [--scale 6] [--noaudio] [--preview]
//   node render/render.mjs gpu                                           -> print WebGL renderer string
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
// Chrome/Chromium/Edge binary: set CHROME=... to override. Auto-detects the usual install paths per OS.
const CHROME = process.env.CHROME || [
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
].find((p) => fs.existsSync(p));
if (!CHROME) { console.error('No Chrome found: set the CHROME env var to your chrome/chromium/edge executable'); process.exit(2); }
// Encoder: ENCODER=nvenc (NVIDIA, default on Windows) | cpu (libx264/libx265, works everywhere) | videotoolbox (macOS)
const ENCODER = process.env.ENCODER || (process.platform === 'darwin' ? 'videotoolbox' : process.platform === 'win32' ? 'nvenc' : 'cpu');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.woff': 'font/woff', '.png': 'image/png', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.css': 'text/css' };

const args = process.argv.slice(2);
const cmd = args[0], slug = args[1];
const opt = (k, d) => { const i = args.indexOf('--' + k); return i < 0 ? d : (args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : true); };

// F-057 guard: an inline `//` comment followed by code on the same line silently disables that code (it happened twice
// in one night). Scans the scene + shared kit before any render; exits unless --force.
function swallowLint(files) {
  const hits = [];
  for (const f of files) {
    if (!fs.existsSync(f)) continue;
    fs.readFileSync(f, 'utf8').split('\n').forEach((line, i) => {
      let q = null, cut = -1;
      for (let k = 0; k < line.length - 1; k++) {
        const c = line[k];
        if (q) { if (c === '\\') { k++; continue; } if (c === q) q = null; continue; }
        if (c === "'" || c === '"' || c === '`') { q = c; continue; }
        if (c === '/' && line[k + 1] === '/' && line[k - 1] !== ':') { cut = k; break; }
      }
      if (cut < 0 || !line.slice(0, cut).trim()) return; // whole-line comments are fine
      const rest = line.slice(cut + 2);
      if (/(\bconst |\blet |\.set\(|\)\s*;|\b[\w.]+\s*=\s*[\w{[(-]|\bE\.\w+\()/.test(rest)) hits.push(`${path.relative(ROOT, f)}:${i + 1}: //${rest.slice(0, 90)}`);
    });
  }
  return hits;
}
if (['stills', 'qa', 'video'].includes(cmd) && slug) {
  const hits = swallowLint([path.join(ROOT, 'videos', slug, 'scene.js'), path.join(ROOT, 'videos', '_kit', 'v2kit.js')]);
  if (hits.length) { console.error('F-057 guard: code after an inline // comment is commented out:\n  ' + hits.join('\n  ')); if (!opt('force')) process.exit(1); }
}

function serve() {
  return new Promise((res) => {
    const srv = http.createServer((req, rsp) => {
      const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      fs.createReadStream(p).pipe(rsp);
    });
    srv.listen(0, '127.0.0.1', () => res(srv));
  });
}

async function open(slug) {
  const srv = await serve(); const port = srv.address().port;
  const browser = await puppeteer.launch({
    executablePath: CHROME, headless: 'new',
    args: ['--enable-gpu', process.platform === 'win32' ? '--use-angle=d3d11' : process.platform === 'darwin' ? '--use-angle=metal' : '--use-angle=vulkan','--ignore-gpu-blocklist', '--enable-webgl', '--disable-gpu-driver-bug-workarounds', '--autoplay-policy=no-user-gesture-required', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'],
    protocolTimeout: 0,
  });
  const page = await browser.newPage();
  const logs = [];
  page.on('console', (m) => { const t = m.text(); logs.push(t); if (m.type() === 'error' || m.type() === 'warning') console.error('[page]', t); });
  page.on('pageerror', (e) => console.error('[pageerror]', e.message));
  const url = slug ? `http://127.0.0.1:${port}/render/player.html?mode=render&v=videos/${slug}/scene.js` : `http://127.0.0.1:${port}/render/player.html`;
  // fail fast on page errors during init instead of waiting out the timeout (F-042)
  let initErr = null; page.on('pageerror', (e) => { if (!initErr) initErr = e; });
  await page.goto(url);
  if (slug) {
    const t0 = Date.now();
    while (!(await page.evaluate('window.READY === true'))) {
      if (initErr) { await browser.close(); srv.close(); throw new Error('scene init failed: ' + initErr.message); }
      if (Date.now() - t0 > 180000) throw new Error('scene init timeout');
      await new Promise((r) => setTimeout(r, 100));
    }
  }
  const info = slug ? await page.evaluate('window.INFO') : null;
  return { srv, browser, page, info, close: async () => { await browser.close(); srv.close(); } };
}

function ff(argv, { stdin = false } = {}) {
  const p = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...argv], { stdio: [stdin ? 'pipe' : 'ignore', 'inherit', 'inherit'] });
  const done = new Promise((res, rej) => p.on('close', (c) => (c === 0 ? res() : rej(new Error('ffmpeg exit ' + c)))));
  return { p, done };
}

async function grab(page, times) {
  return page.evaluate((times) => times.map((t) => { window.E.renderAt(t); return window.E.readPixelsB64(); }), times);
}

async function stills() {
  const R = await open(slug); const { info, page } = R;
  let spec = args[2] || 'shots';
  let times;
  if (spec === 'shots') times = info.shots.flatMap((s) => [s.t0 + 0.05, (s.t0 + s.t1) / 2, s.t1 - 0.1]);
  else if (spec === 'mid') times = info.shots.map((s) => (s.t0 + s.t1) / 2);
  else if (spec.startsWith('every')) { const st = +spec.slice(5) || 2; times = []; for (let t = 0; t < info.duration; t += st) times.push(t); }
  else times = spec.split(',').map(Number);
  if (opt('cam')) await page.evaluate((c, l, f) => { window.E.camOverride = { pos: c.split(',').map(Number), look: l.split(',').map(Number), fov: f ? +f : null }; }, opt('cam'), opt('look', '0,0,0'), opt('fov', null));
  const scale = +opt('scale', 3); const dir = path.join(ROOT, 'out', slug, opt('dir', 'stills'));
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const bufs = []; for (let i = 0; i < times.length; i += 8) bufs.push(...(await grab(page, times.slice(i, i + 8))));
  const raw = Buffer.concat(bufs.map((b) => Buffer.from(b, 'base64')));
  const rawPath = path.join(dir, 'frames.raw'); fs.writeFileSync(rawPath, raw);
  const { W, H } = info;
  await ff(['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-i', rawPath, '-vf', `vflip,scale=${W * scale}:${H * scale}:flags=neighbor`, '-start_number', '0', path.join(dir, 's_%03d.png')]).done;
  // contact sheet at 1x with time labels
  const cols = Math.min(times.length, +opt('cols', 6)), rows = Math.ceil(times.length / cols);
  await ff(['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-i', rawPath, '-vf', `vflip,scale=${Math.round(W * +opt('sheet', 1))}:-1:flags=neighbor,tile=${cols}x${rows}:padding=4:color=0x202020`, '-frames:v', '1', path.join(dir, 'contact.png')]).done;
  fs.unlinkSync(rawPath);
  fs.writeFileSync(path.join(dir, 'index.json'), JSON.stringify(times.map((t, i) => ({ i, t: +t.toFixed(3), shot: info.shots.find((s) => t >= s.t0 && t < s.t1)?.name })), null, 1));
  console.log(`stills: ${times.length} -> ${dir}`);
  await R.close();
}

async function qa() {
  const R = await open(slug); const step = +opt('step', 0.2);
  const issues = await R.page.evaluate((s) => window.E.validate(s), step);
  const dir = path.join(ROOT, 'out', slug); fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'qa.json'), JSON.stringify(issues, null, 1));
  const errs = issues.filter((i) => i.level === 'error'), warns = issues.filter((i) => i.level !== 'error');
  const line = (i) => `- **${i.code}** ${i.t != null ? `${i.t}s${i.t1 && i.t1 !== i.t ? `-${i.t1}s` : ''}` : ''} [${i.shot || i.set}] ${i.msg}${i.count > 1 ? ` (x${i.count})` : ''}`;
  const md = `# QA ${slug}\n\n${errs.length} errors, ${warns.length} warnings\n\n## Errors\n${errs.map(line).join('\n') || 'none'}\n\n## Warnings\n${warns.map(line).join('\n') || 'none'}\n`;
  fs.writeFileSync(path.join(dir, 'qa.md'), md); console.log(md);
  await R.close(); process.exitCode = errs.length ? 1 : 0;
}

async function video() {
  const R = await open(slug); const { info, page } = R; const { W, H, fps } = info;
  if (!opt('preview') && !opt('force')) { // QA gate (F-027): never ship a final render with validator errors
    const errs = (await page.evaluate(() => window.E.validate(0.25))).filter((i) => i.level === 'error');
    if (errs.length) { console.error(`QA gate: ${errs.length} errors - run "qa ${slug}" or pass --force`); errs.slice(0, 8).forEach((e) => console.error(' ', e.code, e.t, e.shot, e.msg)); await R.close(); process.exit(1); }
  }
  const from = +opt('from', 0), to = Math.min(+opt('to', info.duration), info.duration);
  const scale = +opt('scale', opt('preview') ? Math.max(1, Math.round(720 / W)) : Math.round(2160 / W)); // final = 2160x3840 whatever the internal res
  const f0 = Math.round(from * fps), f1 = Math.round(to * fps);
  const dir = path.join(ROOT, 'out', slug); fs.mkdirSync(dir, { recursive: true });
  const outName = opt('out', opt('preview') ? 'preview.mp4' : `${slug}.mp4`); const out = path.join(dir, outName);
  const audioPath = info.audio ? path.join(ROOT, 'videos', slug, info.audio) : null;
  const mix = path.join(ROOT, 'videos', slug, 'mix.wav');
  if (audioPath && fs.existsSync(audioPath) && !opt('noaudio')) {
    fs.writeFileSync(path.join(dir, 'cues.json'), JSON.stringify({ duration: info.duration, ...(info.cues || {}) }, null, 1));
    const { execFileSync } = await import('node:child_process');
    execFileSync('node', [path.join(ROOT, 'tools', 'mix.mjs'), slug], { stdio: 'inherit' });
  }
  const aud = !opt('noaudio') && (fs.existsSync(mix) ? mix : (audioPath && fs.existsSync(audioPath) ? audioPath : null));
  const CODECS = {
    nvenc: [['-c:v', 'h264_nvenc', '-preset', 'p4', '-cq', '23'],
      ['-c:v', 'hevc_nvenc', '-preset', 'p7', '-tune', 'hq', '-rc', 'vbr', '-cq', '14', '-b:v', '80M', '-maxrate', '140M', '-bufsize', '200M', '-profile:v', 'main', '-tag:v', 'hvc1']],
    videotoolbox: [['-c:v', 'h264_videotoolbox', '-b:v', '12M'], ['-c:v', 'hevc_videotoolbox', '-b:v', '90M', '-tag:v', 'hvc1']],
    cpu: [['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23'], ['-c:v', 'libx265', '-preset', 'medium', '-crf', '16', '-tag:v', 'hvc1']],
  };
  const vcodec = (CODECS[ENCODER] || CODECS.cpu)[opt('preview') ? 0 : 1];
  const argv = ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(fps), '-i', '-'];
  if (aud) argv.push('-ss', String(from), '-t', String(to - from), '-i', aud);
  argv.push('-vf', `vflip,scale=${W * scale}:${H * scale}:flags=neighbor,format=yuv420p`, ...vcodec, '-r', String(fps));
  if (aud) argv.push('-c:a', 'aac', '-b:a', '320k', '-ar', '48000');
  argv.push('-movflags', '+faststart', out);
  const enc = ff(argv, { stdin: true });
  const t0 = Date.now(); const B = 12;
  for (let f = f0; f < f1; f += B) {
    const times = []; for (let k = f; k < Math.min(f + B, f1); k++) times.push(k / fps);
    const bufs = await grab(page, times);
    for (const b of bufs) { if (!enc.p.stdin.write(Buffer.from(b, 'base64'))) await new Promise((r) => enc.p.stdin.once('drain', r)); }
    if ((f - f0) % (B * 20) === 0) process.stdout.write(`\r${f - f0}/${f1 - f0} frames  ${((f - f0) / ((Date.now() - t0) / 1000)).toFixed(1)} fps   `);
  }
  enc.p.stdin.end(); await enc.done;
  console.log(`\nvideo: ${out}  (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
  await R.close();
}

async function gpu() {
  const R = await open(null);
  const s = await R.page.evaluate(() => { const gl = document.createElement('canvas').getContext('webgl2'); const e = gl.getExtension('WEBGL_debug_renderer_info'); return gl.getParameter(e.UNMASKED_RENDERER_WEBGL); });
  console.log(s); await R.close();
}

({ stills, qa, video, gpu })[cmd]?.().catch((e) => { console.error(e); process.exit(2); }) ?? console.log('usage: stills|qa|video|gpu <slug>');
