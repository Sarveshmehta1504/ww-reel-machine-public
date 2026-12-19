// Boris 3D tools: shared helpers. Node 18+ and ffmpeg. One npm dependency: puppeteer.
import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

export const TOOLS_DIR = path.dirname(fileURLToPath(import.meta.url));
// shared folder for the one-time npm install and the remembered pack paths (BORIS_HOME moves it)
export const SHARED_DIR = process.env.BORIS_HOME || path.join(os.homedir(), '.boris-3d');
const WIN = process.platform === 'win32';

// ---------- arguments ----------
// parseArgs(['my-video','--t','2','--draft']) -> { _: ['my-video'], t: '2', draft: true }
export function parseArgs(argv = process.argv.slice(2)) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const eq = a.indexOf('=');
      if (eq > 2) { out[a.slice(2, eq)] = a.slice(eq + 1); continue; }
      const key = a.slice(2);
      const next = argv[i + 1];
      if (next === undefined || next.startsWith('--')) out[key] = true;
      else { out[key] = next; i++; }
    } else out._.push(a);
  }
  return out;
}

export function fail(msg) {
  console.error('ERROR: ' + msg);
  process.exit(1);
}

export function projectDir(args) {
  const dir = path.resolve(args._[0] || '.');
  if (!fs.existsSync(path.join(dir, 'index.html')) && !fs.existsSync(path.join(dir, 'project.json'))) {
    fail(`no index.html or project.json in ${dir}. Make a project first: node new.mjs <folder>  (or: node engine.mjs new <engine> <folder>)`);
  }
  return dir;
}

export function parseSize(s) {
  if (!s) return null;
  const m = /^(\d+)x(\d+)$/i.exec(String(s));
  if (!m) fail(`--size must look like 1080x1920, got "${s}"`);
  return { width: +m[1], height: +m[2] };
}

// ---------- ffmpeg ----------
let ffmpegPath = null;
export function findFfmpeg() {
  if (ffmpegPath) return ffmpegPath;
  const names = [process.env.FFMPEG, 'ffmpeg', '/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg',
    '/usr/bin/ffmpeg', 'C:\\ffmpeg\\bin\\ffmpeg.exe'].filter(Boolean);
  for (const n of names) {
    const r = spawnSync(n, ['-version'], { encoding: 'utf8' });
    if (r.status === 0) { ffmpegPath = n; return n; }
  }
  fail('ffmpeg not found. Install it (macOS: brew install ffmpeg, Windows: winget install ffmpeg) or set FFMPEG=/path/to/ffmpeg');
}

export function run(cmd, args, opts = {}) {
  return new Promise((resolve, reject) => {
    const p = spawn(cmd, args, { stdio: ['ignore', 'pipe', 'pipe'], ...opts });
    let out = '', err = '';
    p.stdout && p.stdout.on('data', (d) => { out += d; });
    p.stderr && p.stderr.on('data', (d) => { err += d; });
    p.on('error', reject);
    p.on('close', (code) => {
      if (code === 0 || opts.allowFail) resolve({ code, out, err });
      else reject(new Error(`${path.basename(cmd)} exited ${code}\n${err.split('\n').slice(-12).join('\n')}`));
    });
  });
}

export async function ffmpeg(args, opts) {
  return run(findFfmpeg(), ['-hide_banner', '-y', ...args], opts);
}

// duration in seconds of any media file (parsed from ffmpeg's own report, so ffprobe is not needed)
export async function mediaDuration(file) {
  const r = await run(findFfmpeg(), ['-hide_banner', '-i', file], { allowFail: true });
  const m = /Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)/.exec(r.err);
  if (!m) fail(`cannot read duration of ${file}`);
  return (+m[1]) * 3600 + (+m[2]) * 60 + (+m[3]);
}

// ---------- npm packages (three, puppeteer) ----------
function resolveFrom(base, name) {
  try { return createRequire(path.join(base, 'noop.js')).resolve(name); } catch { return null; }
}

// Find a package starting at the project folder (walks up through parents), then the tools folder, then ~/.boris-3d
export function findPackageDir(name, dir) {
  for (const base of [dir, TOOLS_DIR, SHARED_DIR].filter(Boolean)) {
    // three hides its package.json behind "exports", so look for the folder itself while walking up
    let cur = path.resolve(base);
    for (;;) {
      const cand = path.join(cur, 'node_modules', name);
      if (fs.existsSync(path.join(cand, 'package.json'))) return cand;
      const up = path.dirname(cur);
      if (up === cur) break;
      cur = up;
    }
  }
  return null;
}

export async function loadPuppeteer(dir) {
  for (const name of ['puppeteer', 'puppeteer-core']) {
    for (const base of [dir, TOOLS_DIR, SHARED_DIR]) {
      const entry = resolveFrom(base, name);
      if (entry) {
        const mod = await import(pathToFileURL(entry).href);
        return { puppeteer: mod.default || mod, name };
      }
    }
  }
  fail('puppeteer is not installed. Run: node new.mjs <folder>  (it installs three and puppeteer), or  npm install puppeteer  inside the project folder.');
}

export function npmInstall(dir, pkgs) {
  // only the small headless shell is needed, not the full test browser (saves about 400 MB on the first run)
  const env = { ...process.env, PUPPETEER_CHROME_SKIP_DOWNLOAD: process.env.PUPPETEER_CHROME_SKIP_DOWNLOAD || 'true' };
  const r = spawnSync(WIN ? 'npm.cmd' : 'npm', ['install', '--no-audit', '--no-fund', ...pkgs],
    { cwd: dir, stdio: 'inherit', shell: WIN, env });
  return r.status === 0;
}

// ---------- the engines pack ----------
// Looked for in this order: BORIS_ENGINES, the path saved by "engine.mjs setup", the pack inside the plugin,
// then a separately unzipped boris-3d-engines folder in the usual places.
export const PACK_MARK = path.join(SHARED_DIR, 'engines-path.txt');
export const isPack = (d) => !!d && fs.existsSync(path.join(d, 'host', 'host.html')) && fs.existsSync(path.join(d, 'engines'));
export function findPack() {
  const home = os.homedir();
  const cands = [process.env.BORIS_ENGINES];
  try { cands.push(fs.readFileSync(PACK_MARK, 'utf8').trim()); } catch {}
  cands.push(path.join(TOOLS_DIR, '..', '..', '..', 'pack'), path.join(TOOLS_DIR, '..', 'pack'));
  const names = ['boris-3d-engines', 'boris-3d-engines-main'];
  const spots = [path.join(TOOLS_DIR, '..', '..', '..', '..'), home, path.join(home, 'Downloads'), path.join(home, 'Documents'),
    path.join(home, 'Desktop'), process.cwd(), path.join(process.cwd(), '..')];
  for (const s of spots) for (const n of names) { cands.push(path.join(s, n)); cands.push(path.join(s, n, n)); cands.push(path.join(s, n, 'pack')); }
  for (const c of cands) if (isPack(c)) return path.resolve(c);
  return null;
}
export const ENGINE_ALIAS = { 'pixel-art': 'pixel', collage: 'newspaper-collage', blender: 'toon-blender', paper: 'paper-editorial' };
// the runtime folder of the engine a project names in project.json ("engine"), or null
export function engineRuntime(dir) {
  try {
    const P = JSON.parse(fs.readFileSync(path.join(dir, 'project.json'), 'utf8'));
    const id = ENGINE_ALIAS[P.engine || P.style] || P.engine || P.style;
    const pack = findPack();
    const rt = id && pack ? path.join(pack, 'engines', id) : null;
    return rt && fs.existsSync(rt) ? rt : null;
  } catch { return null; }
}

// ---------- local static server (ES modules do not load from file://) ----------
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.css': 'text/css; charset=utf-8', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.svg': 'image/svg+xml',
  '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json', '.bin': 'application/octet-stream',
  '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.ogg': 'audio/ogg', '.mp4': 'video/mp4',
  '.webm': 'video/webm', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.otf': 'font/otf',
  '.txt': 'text/plain; charset=utf-8', '.wasm': 'application/wasm', '.hdr': 'application/octet-stream',
  '.ktx2': 'image/ktx2', '.srt': 'text/plain; charset=utf-8',
};

export function startServer(dir) {
  const threeDir = findPackageDir('three', dir);
  const runtime = engineRuntime(dir);
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      let p = decodeURIComponent((req.url || '/').split('?')[0]);
      if (p === '/') p = '/index.html';
      if (p === '/favicon.ico') { res.writeHead(204); res.end(); return; }
      let root = dir;
      if (p.startsWith('/__three/')) {
        if (!threeDir) { res.writeHead(404); res.end('three is not installed'); return; }
        root = threeDir; p = p.slice('/__three'.length);
      }
      let file = path.normalize(path.join(root, p));
      if (!file.startsWith(root)) { res.writeHead(403); res.end(); return; }
      if (runtime && root === dir && !fs.existsSync(file)) {          // an engine project: engine.js, models.js, faces, fonts, vendor ...
        const alt = path.normalize(path.join(runtime, p));
        if (alt.startsWith(runtime) && fs.existsSync(alt)) file = alt;
      }
      fs.stat(file, (e, st) => {
        if (e || !st.isFile()) { res.writeHead(404); res.end('not found: ' + p); return; }
        res.writeHead(200, {
          'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream',
          'Content-Length': st.size, 'Cache-Control': 'no-store', 'Access-Control-Allow-Origin': '*',
        });
        fs.createReadStream(file).pipe(res);
      });
    });
    server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port, hasThree: !!threeDir }));
  });
}

// Optional queue for busy machines: set BORIS_RENDER_LOCK=<folder path> and only one render or preview runs at a time.
export async function renderLock() {
  const lock = process.env.BORIS_RENDER_LOCK;
  if (!lock) return;
  const pidFile = path.join(lock, 'pid');
  for (let i = 0; i < 3600; i++) {
    try { fs.mkdirSync(lock); fs.writeFileSync(pidFile, String(process.pid)); break; }
    catch {
      let alive = true;
      try { process.kill(+fs.readFileSync(pidFile, 'utf8'), 0); } catch (e) { alive = e.code === 'EPERM'; }
      if (!alive) { try { fs.rmSync(lock, { recursive: true, force: true }); } catch {} continue; }
      if (i % 30 === 0) console.log('waiting for another render to finish ...');
      await new Promise((r) => setTimeout(r, 1000));
    }
  }
  const free = () => { try { if (+fs.readFileSync(pidFile, 'utf8') === process.pid) fs.rmSync(lock, { recursive: true, force: true }); } catch {} };
  process.on('exit', free);
  for (const sig of ['SIGINT', 'SIGTERM']) process.on(sig, () => { free(); process.exit(1); });
}

// ---------- the headless browser ----------
// Never opens a visible window. The small "headless shell" build is tried first (it starts in background
// sessions where the full browser cannot); the full test browser in headless mode is the fallback.
const BROWSER_FLAGS = () => {
  const flags = ['--mute-audio', '--hide-scrollbars', '--force-device-scale-factor=1', '--ignore-gpu-blocklist',
    '--enable-webgl', '--enable-gpu', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling',
    '--disable-renderer-backgrounding', '--autoplay-policy=no-user-gesture-required', '--font-render-hinting=none'];
  if (process.platform === 'darwin') flags.push('--use-angle=metal');
  if (process.platform === 'linux') flags.push('--no-sandbox');
  return flags;
};
async function tryLaunch(puppeteer) {
  let lastErr;
  for (const mode of process.env.BORIS_CHROME ? [true] : ['shell', true]) {
    const launch = { headless: mode, args: BROWSER_FLAGS() };
    if (process.env.BORIS_CHROME) launch.executablePath = process.env.BORIS_CHROME;
    try { return { browser: await puppeteer.launch(launch) }; } catch (e) { lastErr = e; }
  }
  return { error: lastErr };
}

// Make sure the npm packages a project needs can be found; install the missing ones ONCE into the shared folder
// (~/.boris-3d), so projects stay small. Then make sure the headless test browser is there.
export async function ensureDeps(dir, pkgs = ['puppeteer']) {
  const have = (p) => !!findPackageDir(p, dir) || (p === 'puppeteer' && !!findPackageDir('puppeteer-core', dir));
  const need = pkgs.filter((p) => !have(p));
  if (need.length) {
    ensureDir(SHARED_DIR);
    const pj = path.join(SHARED_DIR, 'package.json');
    if (!fs.existsSync(pj)) fs.writeFileSync(pj, JSON.stringify({ name: 'boris-3d-shared', private: true }, null, 2) + '\n');
    console.log(`installing ${need.join(' + ')} once into ${SHARED_DIR} (puppeteer brings its own small test browser) ...`);
    if (!npmInstall(SHARED_DIR, need)) fail(`npm install failed. Check that Node and npm work, then run:  npm install ${need.join(' ')}   inside ${SHARED_DIR}`);
  }
  if (!pkgs.includes('puppeteer') || process.env.BORIS_CHROME) return;
  const { puppeteer } = await loadPuppeteer(dir);
  let t = await tryLaunch(puppeteer);
  if (t.browser) { await t.browser.close(); return; }
  // newer npm versions may skip the package's own download step: fetch the browser explicitly
  const where = findPackageDir('puppeteer', dir) ? path.dirname(path.dirname(findPackageDir('puppeteer', dir))) : SHARED_DIR;
  console.log('fetching the headless test browser (one time) ...');
  spawnSync(WIN ? 'npx.cmd' : 'npx', ['--yes', 'puppeteer', 'browsers', 'install', 'chrome-headless-shell'], { cwd: where, stdio: 'inherit', shell: WIN });
  t = await tryLaunch(puppeteer);
  if (t.browser) { await t.browser.close(); return; }
  fail('the headless browser does not start: ' + String(t.error && t.error.message).split('\n')[0] +
    '\nSet BORIS_CHROME to a Chrome for Testing or chrome-headless-shell binary and try again.');
}

export async function launchBrowser(dir) {
  if (!findPackageDir('puppeteer', dir) && !findPackageDir('puppeteer-core', dir)) await ensureDeps(dir, ['puppeteer']);
  const { puppeteer } = await loadPuppeteer(dir);
  await renderLock();
  const t = await tryLaunch(puppeteer);
  if (!t.browser) {
    fail('could not start the headless browser: ' + String(t.error && t.error.message).split('\n')[0] +
      '\nIf the browser is missing run:  npx puppeteer browsers install chrome-headless-shell   (in the folder where puppeteer is installed)' +
      '\nor set BORIS_CHROME to a Chrome for Testing / chrome-headless-shell binary.');
  }
  return t.browser;
}

// ---------- the page ----------
// Opens index.html headless and waits for window.FILM and window.renderAt.
export async function openFilm(dir, { size, fps, quiet } = {}) {
  const browser = await launchBrowser(dir);
  const { server, port } = await startServer(dir);
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e.message || e)));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); else if (!quiet && m.type() === 'warning') { /* ignore */ } });
  page.on('requestfailed', (r) => errors.push('request failed: ' + r.url().replace(/^http:\/\/127\.0\.0\.1:\d+/, '')));
  await page.setViewport({ width: size?.width || 1080, height: size?.height || 1920, deviceScaleFactor: 1 });
  const q = new URLSearchParams();
  if (size) { q.set('w', size.width); q.set('h', size.height); }
  if (fps) q.set('fps', fps);
  const url = `http://127.0.0.1:${port}/index.html${[...q].length ? '?' + q : ''}`;
  const close = async () => { try { await browser.close(); } catch {} server.close(); };
  try {
    await page.goto(url, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction('window.FILM && typeof window.renderAt === "function"', { timeout: 60000 });
  } catch (e) {
    await close();
    fail('the page did not define window.FILM and window.renderAt(t).\n' + errors.slice(0, 8).join('\n'));
  }
  const film = await page.evaluate(async () => {
    if (window.FILM.ready && typeof window.FILM.ready.then === 'function') await window.FILM.ready;
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
    const F = window.FILM;
    return { width: Math.round(F.width), height: Math.round(F.height), fps: +F.fps, duration: +F.duration };
  });
  for (const k of ['width', 'height', 'fps', 'duration']) {
    if (!(film[k] > 0)) { await close(); fail(`window.FILM.${k} must be a positive number`); }
  }
  await page.setViewport({ width: film.width, height: film.height, deviceScaleFactor: 1 });
  const frameAt = async (t) => {
    await page.evaluate(async (time) => {
      await window.renderAt(time);
      // one animation frame so the compositor shows what was just drawn
      await new Promise((r) => requestAnimationFrame(() => r()));
    }, t);
    return page.screenshot({ type: 'png', optimizeForSpeed: true,
      clip: { x: 0, y: 0, width: film.width, height: film.height } });
  };
  return { page, film, frameAt, close, errors };
}

export function ensureDir(d) { fs.mkdirSync(d, { recursive: true }); return d; }
export function fmtTime(s) { return (Math.round(s * 100) / 100).toFixed(2); }
