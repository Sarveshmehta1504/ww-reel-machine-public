#!/usr/bin/env node
// Run the shipped style engines without any app: a local page server + a headless browser + ffmpeg.
//   node engine.mjs setup <path-to-boris-3d-engines>     remember where the engines pack was unzipped
//   node engine.mjs where | list                          show the pack folder / the engines inside it
//   node engine.mjs new <engine> <folder> [--format portrait|landscape]   start a project from the engine's sample
//   node engine.mjs timeline <folder>                     words.json / captions.json -> audio/timeline.json (for cue())
//   node engine.mjs info <folder>                         what the engine sees: size, length, shots, errors
//   node engine.mjs frame <folder> --t 1.5 [--scale 0.5]  one still -> out/frame_1.50.png
//   node engine.mjs sheet <folder> [--n 12]               a time stamped sheet of stills -> out/sheet.png
//   node engine.mjs check <folder> [--layout]             draw every frame once, list the shots that throw (and layout findings)
//   node engine.mjs events <folder>                       sound events -> out/events.json + a draft cues.engine.json
//   node engine.mjs render <folder> [--from s] [--to s] [--fps 30] [--audio out/mix.m4a]   -> out/final.mp4
// A project is a folder with project.json ("engine", "scenes", "end", "settings"), scenes/*.js and audio/timeline.json.
// The engine's own files (engine.js, models.js, lib, fonts, vendor) are served from the pack: nothing is copied.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import http from 'node:http';
import { spawnSync } from 'node:child_process';
import { parseArgs, fail, ffmpeg, launchBrowser, ensureDir, fmtTime, findFfmpeg, TOOLS_DIR, SHARED_DIR, findPack, isPack, PACK_MARK, ENGINE_ALIAS, ensureDeps } from './lib.mjs';

const args = parseArgs();
const cmd = args._.shift();
const MARK = PACK_MARK;
function needPack() {
  const p = findPack();
  if (!p) fail('the engines pack was not found.\n  1. Download boris-3d-engines.zip and unzip it (anywhere, for example your home folder).\n' +
    '  2. Run:  node engine.mjs setup <the unzipped boris-3d-engines folder>\n  3. Run your command again.\n' +
    'Without the pack the skill still works: it builds the style from its guide with plain three.js or Blender.');
  return p;
}
const ALIAS = ENGINE_ALIAS;
function readProject(dir) {
  const f = path.join(dir, 'project.json');
  if (!fs.existsSync(f)) fail(`no project.json in ${dir}. Start one with: node engine.mjs new <engine> <folder>`);
  let P; try { P = JSON.parse(fs.readFileSync(f, 'utf8')); } catch (e) { fail('project.json is not valid JSON: ' + e.message); }
  const id = ALIAS[P.engine || P.style] || P.engine || P.style;
  if (!id) fail('project.json needs "engine": the name of a shipped engine (see: node engine.mjs list)');
  return { P, id };
}
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.css': 'text/css', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.otf': 'font/otf', '.glb': 'model/gltf-binary',
  '.gltf': 'model/gltf+json', '.mp4': 'video/mp4', '.bin': 'application/octet-stream', '.txt': 'text/plain; charset=utf-8', '.wasm': 'application/wasm' };

// /p/x/            the project folder, then the engine's own runtime files
// /p/x/__suite/    the host page;  POST /p/x/__suite/append/<name> receives the engine's encoded video
// /p/x/__lib/      the project's own library folder, then the low poly asset library
// /p/x/__library/  the shared library of reusable modules
function serve(dir, pack, id, sinkFile) {
  const runtime = path.join(pack, 'engines', id);
  if (!fs.existsSync(path.join(runtime, 'engine.js'))) fail(`engine "${id}" is not in the pack (${path.join(pack, 'engines')}). See: node engine.mjs list`);
  const roots = (url) => {
    if (url.startsWith('/p/x/__suite/')) return [[path.join(pack, 'host'), url.slice(13)]];
    if (url.startsWith('/p/x/__lib/')) return [[path.join(dir, 'library'), url.slice(11)], [path.join(pack, 'engines', 'lowpoly', 'library'), url.slice(11)]];
    if (url.startsWith('/p/x/__library/')) return [[path.join(dir, 'library'), url.slice(15)], [path.join(pack, 'library'), url.slice(15)]];
    if (url.startsWith('/p/x/assets/sprites/')) return [[dir, url.slice(5)], [path.join(runtime, 'sprites'), url.slice(20)]];   // seed sprites that ship with an engine
    if (url.startsWith('/p/x/')) return [[dir, url.slice(5)], [runtime, url.slice(5)]];
    return [];
  };
  const state = { posts: 0, bytes: 0, missing: [] };
  const server = http.createServer((req, res) => {
    const url = decodeURIComponent((req.url || '/').split('?')[0]);
    if (req.method === 'POST') {
      const chunks = []; req.on('data', (c) => chunks.push(c));
      req.on('end', () => {
        const body = Buffer.concat(chunks);
        if (/\/__suite\/append\/[\w-]+$/.test(url) && sinkFile) {
          if ((req.url || '').includes('reset=1')) fs.writeFileSync(sinkFile, body); else fs.appendFileSync(sinkFile, body);
          state.posts++; state.bytes += body.length;
        }
        res.writeHead(204); res.end();
      });
      return;
    }
    for (const [root, rel] of roots(url)) {
      const f = path.normalize(path.join(root, rel));
      if (!f.startsWith(root)) continue;
      if (fs.existsSync(f) && fs.statSync(f).isFile()) {
        res.writeHead(200, { 'Content-Type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
        if (req.method === 'HEAD') return res.end();
        return fs.createReadStream(f).pipe(res);
      }
    }
    state.missing.push(url); res.writeHead(404); res.end();
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port, state })));
}

async function openHost(dir, { sink } = {}) {
  const pack = needPack();
  const { P, id } = readProject(dir);
  const { server, port, state } = await serve(dir, pack, id, sink);
  const browser = await launchBrowser(dir);
  const page = await browser.newPage();
  const logs = [];
  page.on('console', (m) => { const t = m.text(); if (!/^(PROGRESS|CZKEY)/.test(t)) logs.push(t); else if (args.verbose) console.log('  ' + t); });
  page.on('pageerror', (e) => logs.push('PAGE ERROR ' + (e.message || e)));
  const close = async () => { try { await browser.close(); } catch {} server.close(); };
  try {
    await page.goto(`http://127.0.0.1:${port}/p/x/__suite/host.html?mode=render`, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction('window.suite && typeof window.suite.info === "function"', { timeout: 120000 });
    let ok = false;                      // engines with big libraries boot slowly: wait until info() answers
    for (let i = 0; i < 360 && !ok; i++) {
      ok = await page.evaluate(() => { try { window.suite.info(); return true; } catch { return false; } });
      if (!ok) { const dead = await page.evaluate(() => window.bootError || null); if (dead) throw new Error(dead); await new Promise((r) => setTimeout(r, 500)); }
    }
    if (!ok) throw new Error('the engine did not finish loading');
    // info() answers before slow engines have built their shots (stills would be black): wait for the host's ready flag
    await page.waitForFunction('window.ready === true || !!window.bootError', { timeout: 240000 }).catch(() => {});
    const dead = await page.evaluate(() => window.bootError || null);
    if (dead) throw new Error(dead);
  } catch (e) {
    await close();
    fail(`the ${id} engine did not start: ${String(e.message).split('\n')[0]}\n` + logs.slice(-12).join('\n') +
      (state.missing.length ? '\nmissing files: ' + [...new Set(state.missing)].slice(0, 12).join(', ') : ''));
  }
  const info = await page.evaluate(() => { try { return window.suite.info(); } catch (e) { return { error: String(e) }; } });
  return { page, info, P, id, close, logs, state };
}
const pngOf = (dataUrl) => Buffer.from(String(dataUrl).split(',')[1], 'base64');
const endOf = (h) => +(h.P.end || h.info.end || h.info.END || 0);
function report(h) {
  const bad = h.logs.filter((l) => /error|fail|throw/i.test(l) && !/Failed to load resource/.test(l));
  if (args.verbose && h.state.missing.length) console.log('files asked for but not found: ' + [...new Set(h.state.missing)].join(', '));
  if (bad.length) console.log('engine messages:\n  ' + [...new Set(bad)].slice(0, 12).join('\n  '));
}

// ---------- commands ----------
if (!cmd || args.help) {
  console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').slice(1, 13).map((l) => l.replace(/^\/\/ ?/, '')).join('\n'));
  process.exit(0);
}
if (cmd === 'setup') {
  const p = path.resolve(args._[0] || '');
  const real = isPack(p) ? p : (isPack(path.join(p, 'boris-3d-engines')) ? path.join(p, 'boris-3d-engines') : null);
  if (!real) fail(`${p} is not the engines pack (it should contain the folders host and engines)`);
  ensureDir(SHARED_DIR); fs.writeFileSync(MARK, real + '\n');
  console.log(`engines pack remembered: ${real}`);
} else if (cmd === 'where') {
  const p = findPack();
  console.log(p ? p : 'not found. Unzip boris-3d-engines.zip, then run: node engine.mjs setup <folder>');
  process.exit(p ? 0 : 1);
} else if (cmd === 'list') {
  const pack = needPack();
  for (const e of fs.readdirSync(path.join(pack, 'engines')).sort()) {
    const d = path.join(pack, 'engines', e);
    if (!fs.statSync(d).isDirectory()) continue;
    const own = fs.existsSync(path.join(pack, 'samples', e, 'index.html'));
    const runs = !fs.existsSync(path.join(d, 'engine.js')) ? 'runs in Blender (blender-engine.mjs)' : own ? 'page engine with its own runner page' : 'page engine (host page)';
    console.log(`${e.padEnd(20)} ${runs}${fs.existsSync(path.join(pack, 'samples', e)) ? ', sample project included' : ''}`);
  }
} else if (cmd === 'new') {
  const pack = needPack();
  const id = ALIAS[args._[0]] || args._[0];
  const dir = path.resolve(args._[1] || '');
  if (!id || !args._[1]) fail('usage: node engine.mjs new <engine> <folder>');
  const sample = path.join(pack, 'samples', id);
  if (!fs.existsSync(sample)) fail(`no sample project for "${id}". Engines with samples: ${fs.existsSync(path.join(pack, 'samples')) ? fs.readdirSync(path.join(pack, 'samples')).join(', ') : 'none'}`);
  if (fs.existsSync(path.join(dir, 'project.json'))) fail(`${dir} already has a project.json`);
  fs.cpSync(sample, dir, { recursive: true });
  for (const sub of ['audio', 'assets', 'out', 'scenes']) ensureDir(path.join(dir, sub));
  await ensureDeps(dir, ['puppeteer']);          // one shared install; the engines bring their own three.js
  if (args.format) {
    const f = path.join(dir, 'project.json'); const P = JSON.parse(fs.readFileSync(f, 'utf8'));
    // engines name the 9:16 format differently: some read 'portrait', others only 'vertical'
    let fmt = String(args.format);
    const src = fs.existsSync(path.join(pack, 'engines', id, 'engine.js')) ? fs.readFileSync(path.join(pack, 'engines', id, 'engine.js'), 'utf8') : '';
    if (/^(portrait|vertical|9:16)$/i.test(fmt)) fmt = /'portrait'/.test(src) ? 'portrait' : 'vertical';
    if (/^(landscape|horizontal|16:9)$/i.test(fmt)) fmt = 'landscape';
    P.settings = { ...(P.settings || {}), format: fmt }; fs.writeFileSync(f, JSON.stringify(P, null, 2) + '\n');
  }
  console.log(`project ready: ${dir}  (engine: ${id})`);
  console.log(`the engine skill folders (read the matching SKILL.md first): ${path.join(pack, 'engine-skills')}`);
  console.log(id === 'toon-blender' ? 'next: node blender-engine.mjs frame <folder> --t 1.0' : 'next: node engine.mjs frame <folder> --t 1.0');
} else if (cmd === 'timeline') {
  const dir = path.resolve(args._[0] || '.');
  const capF = path.join(dir, 'captions.json'), wordF = path.join(dir, 'words.json');
  let phrases = [];
  const words = fs.existsSync(wordF) ? JSON.parse(fs.readFileSync(wordF, 'utf8')) : [];
  if (!words.length) fail('words.json is empty: run captions.mjs first');
  // phrases = stretches of speech between real pauses (0.28 s, or 0.18 s after a sentence end)
  let cur = [];
  const flush = () => { if (cur.length) { phrases.push({ text: cur.map((w) => w.w).join(' '), s: cur[0].s, e: cur[cur.length - 1].e, start: cur[0].s, end: cur[cur.length - 1].e, words: cur }); cur = []; } };
  words.forEach((w, i) => {
    cur.push(w);
    const gap = i + 1 < words.length ? words[i + 1].s - w.e : 9;
    if (gap >= 0.28 || (gap >= 0.18 && /[.!?]["')\]]?$/.test(w.w)) || cur.length >= 14) flush();
  });
  flush();
  ensureDir(path.join(dir, 'audio'));
  fs.writeFileSync(path.join(dir, 'audio', 'timeline.json'), JSON.stringify(phrases, null, 1) + '\n');
  fs.writeFileSync(path.join(dir, 'audio', 'script_timed.txt'), phrases.map((p) => `[${p.s.toFixed(2)}-${p.e.toFixed(2)}] ${p.text}`).join('\n') + '\n');
  console.log(`wrote audio/timeline.json (${phrases.length} phrases, ${words.length} words) and audio/script_timed.txt`);
} else if (['frame', 'sheet', 'render'].includes(cmd) && fs.existsSync(path.join(path.resolve(args._[0] || '.'), 'index.html'))) {
  // an engine that brings its own page (window.FILM + window.renderAt, for example roblox): the page tools drive it;
  // the engine's files are served from the pack, nothing is copied
  const dir = path.resolve(args._[0] || '.');
  const tool = cmd === 'render' ? 'render.mjs' : 'preview.mjs';
  const pass = process.argv.slice(3).filter((a) => a !== args._[0]);
  const extra = cmd === 'sheet' ? ['--sheet', String(args.n || 12)] : [];
  const r = spawnSync(process.execPath, [path.join(TOOLS_DIR, tool), dir, ...pass.filter((a, i, l) => !(cmd === 'sheet' && (a === '--n' || l[i - 1] === '--n'))), ...extra], { stdio: 'inherit' });
  process.exit(r.status ?? 1);
} else if (['info', 'frame', 'sheet', 'check', 'render', 'events'].includes(cmd)) {
  const dir = path.resolve(args._[0] || '.');
  const out = ensureDir(path.join(dir, 'out'));
  if (cmd === 'events') {
    // shot starts, hits and cards as the engine sees them: the raw material for cues.json (K5)
    const h = await openHost(dir);
    try {
      const ev = await h.page.evaluate(() => window.suite.events());
      fs.writeFileSync(path.join(out, 'events.json'), JSON.stringify(ev, null, 1) + '\n');
      // the scenes' own sound events become a first draft of cues.json for mix.mjs (review it, then copy it over cues.json)
      const MAP = [[/swish|slide|whip|whoosh|wipe|pan/, 'whoosh'], [/impact|door|paper|thud|land|drop|slam/, 'thud'], [/marker|typ|tick|count/, 'tick'],
        [/sparkle|glint|ding|chime|bell|coin/, 'ding'], [/pin|tape|click|snap/, 'click'], [/riser|rise|swell/, 'riser'], [/blip|beep|ui/, 'blip']];
      const sfx = Array.isArray(ev && ev.sfx) ? ev.sfx : [];
      if (sfx.length) {
        const cues = sfx.filter((e) => typeof e.t === 'number').map((e) => ({ t: +e.t.toFixed(3), sfx: (MAP.find(([re]) => re.test(String(e.type || e.name || ''))) || [0, 'pop'])[1], gain: typeof e.gain === 'number' && e.gain < 0 ? e.gain : -12, was: e.type || e.name || '' }));
        fs.writeFileSync(path.join(dir, 'cues.engine.json'), JSON.stringify(cues, null, 1) + '\n');
        console.log(`wrote cues.engine.json (${cues.length} cues mapped to the built-in sounds)`);
      }
      console.log(`wrote out/events.json (${Object.entries(ev || {}).map(([k, v]) => `${k}: ${Array.isArray(v) ? v.length : typeof v}`).join(', ')})`);
      report(h);
    } finally { await h.close(); }
  } else
  if (cmd === 'info') {
    const h = await openHost(dir);
    console.log(JSON.stringify(h.info, null, 1).slice(0, 6000)); report(h); await h.close();
  } else if (cmd === 'frame' || cmd === 'sheet') {
    const h = await openHost(dir);
    try {
      const end = endOf(h);
      if (cmd === 'frame') {
        const times = args.times ? String(args.times).split(',').map(Number) : [args.t !== undefined ? +args.t : end / 2];
        const shots = await h.page.evaluate((ts, sc) => window.suite.stills(ts, sc), times, +(args.scale || 1));
        shots.forEach((u, i) => {
          if (!u) { console.log(`frame at ${fmtTime(times[i])} s: the shot threw an error (see engine messages)`); return; }
          const f = path.join(out, `frame_${fmtTime(times[i])}.png`); fs.writeFileSync(f, pngOf(u)); console.log(`frame at ${fmtTime(times[i])} s: ${f}`);
        });
      } else {
        const n = Math.max(2, Math.min(60, +(args.n || args.sheet || 12)));
        const times = Array.from({ length: n }, (_, i) => +((i + 0.5) * end / n).toFixed(3));
        const shots = await h.page.evaluate((ts, sc) => window.suite.stills(ts, sc), times, 0.5);
        const tmp = ensureDir(path.join(out, '.sheet'));
        let w = 0, hh = 0;
        shots.forEach((u, i) => { if (u) fs.writeFileSync(path.join(tmp, String(i).padStart(3, '0') + '.png'), pngOf(u)); });
        const dims = await h.page.evaluate(() => { const i = window.suite.info(); return [i.FW || i.width || 0, i.FH || i.height || 0]; }).catch(() => [0, 0]);
        w = dims[0] || 1080; hh = dims[1] || 1920;
        const cols = +args.cols || (w > hh ? Math.min(4, n) : Math.min(6, n)), rows = Math.ceil(n / cols);
        const cw = Math.round(Math.min(480, 1920 / cols) / 2) * 2, ch = Math.round(cw * hh / w / 2) * 2;
        const dest = path.join(out, 'sheet.png');
        await ffmpeg(['-framerate', '1', '-i', path.join(tmp, '%03d.png'), '-vf', `scale=${cw}:${ch},tile=${cols}x${rows}:padding=6:margin=6:color=0x101014`, '-frames:v', '1', '-update', '1', dest]);
        fs.rmSync(tmp, { recursive: true, force: true });
        console.log(`sheet: ${dest}\nframes (left to right, top to bottom) at seconds: ${times.map(fmtTime).join(', ')}`);
      }
      report(h);
    } finally { await h.close(); }
  } else if (cmd === 'check') {
    const h = await openHost(dir);
    try {
      const r = await h.page.evaluate((f) => window.suite.sweep(f), +(args.fps || 10));
      console.log(`${r.frames} frames drawn, ${r.errors.length} problems`);
      for (const e of r.errors) console.log(`  at ${fmtTime(e.t)} s ${e.where}: ${e.message}`);
      if (args.layout) {                                  // the engine's own layout pass (text off frame, overlaps, hidden faces ...)
        const lay = await h.page.evaluate(async () => (typeof window.suite.layout === 'function' ? await window.suite.layout() : null));
        const issues = lay && (lay.issues || lay.findings || (Array.isArray(lay) ? lay : null));
        if (!lay) console.log('layout: this engine has no layout check');
        else { console.log(`layout: ${issues ? issues.length : 0} findings`); for (const i of (issues || []).slice(0, 60)) console.log('  ' + (typeof i === 'string' ? i : JSON.stringify(i))); if (issues && issues.length) process.exitCode = 1; }
      }
      report(h);
      if (r.errors.length) process.exitCode = 1;
    } finally { await h.close(); }
  } else {
    const sink = path.join(out, '.video.h264');
    if (fs.existsSync(sink)) fs.rmSync(sink);
    const h = await openHost(dir, { sink });
    const fps = +(args.fps || 30);
    const end = endOf(h);
    const from = Math.max(0, +(args.from || 0)), to = args.to !== undefined ? Math.min(+args.to, end || +args.to) : end;
    if (!(to > from)) { await h.close(); fail('nothing to render: project.json needs "end" (seconds), or pass --to'); }
    console.log(`rendering ${fmtTime(from)} to ${fmtTime(to)} s at ${fps} fps with the ${h.id} engine ...`);
    const started = Date.now();
    try { await h.page.evaluate((o) => window.suite.exportVideo(o), { name: 'video', fps, from, to }); }
    catch (e) { await h.close(); fail('the export stopped: ' + String(e.message).split('\n')[0] + '\n' + h.logs.slice(-10).join('\n')); }
    report(h);
    await h.close();
    if (!fs.existsSync(sink) || !fs.statSync(sink).size) fail('the engine produced no video data');
    const partial = from > 0 || (end && to < end);
    const dest = path.resolve(dir, args.out || path.join('out', partial ? 'draft.mp4' : 'final.mp4'));
    const audio = args.audio ? path.resolve(dir, args.audio) : null;
    if (audio && !fs.existsSync(audio)) fail(`audio file not found: ${audio}`);
    const a = ['-fflags', '+genpts', '-r', String(fps), '-i', sink];
    if (audio) a.push('-ss', String(from), '-i', audio);
    a.push('-map', '0:v:0');
    if (audio) a.push('-map', '1:a:0', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000');
    a.push('-c:v', 'copy', '-t', (to - from).toFixed(3), '-movflags', '+faststart', dest);   // -t, not -shortest: -shortest can drop the sound
    await ffmpeg(a);
    fs.rmSync(sink, { force: true });
    console.log(`done: ${dest}  (${(fs.statSync(dest).size / 1048576).toFixed(1)} MB, ${fmtTime(to - from)} s, ${Math.round((Date.now() - started) / 1000)} s to render)`);
  }
} else fail(`unknown command "${cmd}". Run: node engine.mjs --help`);
