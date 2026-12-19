#!/usr/bin/env node
// Run the toon-blender engine (3D cartoon shorts rendered by Blender) without any app: Blender in background mode,
// the engine's own engine/run.py per shot, ffmpeg for the video. Blender never opens a window.
//   node blender-engine.mjs setup <folder>                              remember where the optional Blender pack was unzipped
//   node blender-engine.mjs where                                       show the Blender, the Python and the engine found
//   node blender-engine.mjs frame <project> --t 1.5 [--scale 0.5] [--samples 16]      one still -> <project>/out/frame_1.50.png
//   node blender-engine.mjs check <project>                             build every shot, print the contact report, no frames
//   node blender-engine.mjs render <project> [--from s] [--to s] [--scale 1] [--samples 48] [--audio file]  -> <project>/out/final.mp4
// Options for every command:
//   --blender <path>   the Blender binary (or env BORIS_BLENDER; default: the usual install places for this OS)
//   --python <path>    a Python 3 with Pillow, used by the engine to draw the faces (or env CZ_PY; default: python3 / python on PATH)
//   --dry              print the Blender command lines and stop (nothing is rendered)
//   --verbose          print Blender's whole log (it is always kept in <project>/out/.blender/*.log)
// A project is a folder with project.json ("engine": "toon-blender"), audio/timeline.json (the words), and the shot files
// (s01.py, s02.py ...: each has a line "F0, F1 = <first>, <last>" and a build(ctx) function) next to helpers like cast.py.
// Frames are global: 30 fps, frame 1 = 0.0 s. The engines pack is found like engine.mjs finds it.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { parseArgs, fail, ffmpeg, ensureDir, fmtTime, TOOLS_DIR, SHARED_DIR, findPack, renderLock } from './lib.mjs';

const args = parseArgs();
const cmd = args._.shift();
const WIN = process.platform === 'win32';
const FPS = 30;
const ENGINE_ID = 'toon-blender';
// ---------- where the Blender cartoon engine is ----------
// Inside the engines pack (engines/toon-blender), or in the optional Blender pack unzipped on its own:
// BORIS_BLENDER_PACK, the path saved by "blender-engine.mjs setup <folder>", or a boris-3d-blender-pack folder in the usual places.
const BMARK = path.join(SHARED_DIR, 'blender-pack-path.txt');
const hasEngine = (d) => !!d && fs.existsSync(path.join(d, 'engines', ENGINE_ID, 'engine', 'run.py'));
function findBlenderPack() {
  const home = os.homedir();
  const cands = [process.env.BORIS_BLENDER_PACK, findPack()];
  try { cands.push(fs.readFileSync(BMARK, 'utf8').trim()); } catch {}
  const spots = [path.join(TOOLS_DIR, '..', '..', '..'), path.join(TOOLS_DIR, '..', '..', '..', '..'), home, path.join(home, 'Downloads'),
    path.join(home, 'Documents'), path.join(home, 'Desktop'), process.cwd(), path.join(process.cwd(), '..')];
  for (const sp of spots) for (const n of ['boris-3d-blender-pack', 'pack']) { cands.push(path.join(sp, n)); cands.push(path.join(sp, n, n)); }
  for (const c of cands) if (hasEngine(c)) return path.resolve(c);
  return null;
}
function needEngine() {
  const pack = findBlenderPack();
  if (!pack) fail('the Blender cartoon engine was not found.\n  1. Download boris-3d-blender-pack.zip and unzip it (anywhere).\n' +
    '  2. Run:  node blender-engine.mjs setup <the unzipped boris-3d-blender-pack folder>\n  3. Run your command again.\n' +
    'Without it, build the Blender cartoon style from its style guide (Route B) through a Blender MCP connection.');
  return path.join(pack, 'engines', ENGINE_ID);
}

// ---------- Blender ----------
const exists = (p) => { try { return fs.statSync(p).isFile(); } catch { return false; } };
function onPath(name) {
  for (const d of (process.env.PATH || '').split(path.delimiter)) {
    if (!d) continue;
    for (const ext of WIN ? ['.exe', ''] : ['']) { const p = path.join(d, name + ext); if (exists(p)) return p; }
  }
  return null;
}
const verKey = (s) => (String(s).match(/\d+/g) || []).map(Number);
const byVersionDesc = (a, b) => { const x = verKey(a), y = verKey(b); for (let i = 0; i < Math.max(x.length, y.length); i++) { const d = (y[i] || 0) - (x[i] || 0); if (d) return d; } return 0; };
function findBlender() {
  const given = args.blender || process.env.BORIS_BLENDER || process.env.CZ_BLENDER;
  if (given) return exists(given) ? given : null;
  const c = [];
  if (process.platform === 'darwin') {
    c.push('/Applications/Blender.app/Contents/MacOS/Blender', path.join(os.homedir(), 'Applications', 'Blender.app', 'Contents', 'MacOS', 'Blender'));
  } else if (WIN) {
    for (const root of [process.env.ProgramFiles || 'C:\\Program Files', 'C:\\Program Files']) {
      const base = path.join(root, 'Blender Foundation');
      let dirs = []; try { dirs = fs.readdirSync(base).filter((d) => /^Blender/i.test(d)).sort(byVersionDesc); } catch {}
      for (const d of dirs) c.push(path.join(base, d, 'blender.exe'));
    }
  } else {
    const p = onPath('blender'); if (p) c.push(p);
    c.push('/snap/bin/blender', '/usr/bin/blender', '/usr/local/bin/blender');
    try { for (const d of fs.readdirSync('/opt').filter((d) => /^blender/i.test(d)).sort(byVersionDesc)) c.push(path.join('/opt', d, 'blender')); } catch {}
  }
  return c.find(exists) || null;
}
function needBlender() {
  const given = args.blender || process.env.BORIS_BLENDER || process.env.CZ_BLENDER;
  const hit = findBlender();
  if (!hit && given) fail(`Blender not found at ${given}`);
  if (!hit) fail('Blender was not found. Install Blender 5.x (blender.org), or pass --blender <path to the Blender binary>' +
    ' (or set BORIS_BLENDER). macOS: /Applications/Blender.app/Contents/MacOS/Blender, Windows: C:\\Program Files\\Blender Foundation\\Blender 5.x\\blender.exe');
  return hit;
}

// The engine draws the faces with an outside Python + Pillow (Blender's own Python has no Pillow): CZ_PY
function findPython() {
  const given = args.python || process.env.CZ_PY;
  const cands = given ? [given] : ['python3', 'python', '/opt/homebrew/bin/python3', '/usr/local/bin/python3', '/usr/bin/python3'];
  for (const p of cands) {
    const r = spawnSync(p, ['-c', 'import PIL'], { encoding: 'utf8', windowsHide: true });
    if (r.status === 0) return p;
  }
  return null;
}

// ---------- the project ----------
const SHOT_FILE = /^[a-z]+\d+\.py$/;
function readProject(dir) {
  const f = path.join(dir, 'project.json');
  if (!fs.existsSync(f)) fail(`no project.json in ${dir}. Start from the sample: node engine.mjs new ${ENGINE_ID} <folder>`);
  let P; try { P = JSON.parse(fs.readFileSync(f, 'utf8')); } catch (e) { fail('project.json is not valid JSON: ' + e.message); }
  const id = P.engine || P.style;
  if (id && id !== ENGINE_ID && id !== 'blender') console.log(`note: project.json says engine "${id}", running it as ${ENGINE_ID} anyway`);
  if (!fs.existsSync(path.join(dir, 'audio', 'timeline.json'))) console.log('note: no audio/timeline.json: scenes that call cz.words() will fail');
  let A = {}; try { A = JSON.parse(fs.readFileSync(path.join(dir, 'assemble.json'), 'utf8')); } catch {}
  // shot order: assemble.json "shots", else project.json "scenes", else every sNN.py in the folder
  let names = A.shots || P.scenes;
  if (!names) names = fs.readdirSync(dir).filter((n) => SHOT_FILE.test(n)).sort().map((n) => n.slice(0, -3));
  const shots = names.map((n) => String(n).replace(/\.py$/, '')).map((name) => {
    const file = path.join(dir, name + '.py');
    if (!fs.existsSync(file)) fail(`shot file missing: ${file}`);
    const m = /^F0\s*,\s*F1\s*=\s*(\d+)\s*,\s*(\d+)/m.exec(fs.readFileSync(file, 'utf8'));
    if (!m) fail(`${name}.py has no line "F0, F1 = <first>, <last>" (literal frame numbers at the start of a line)`);
    return { name, file, f0: +m[1], f1: +m[2], r0: +m[1], r1: +m[2] };
  });
  if (!shots.length) fail('no shot files (s01.py ...) in ' + dir);
  const dissolves = (A.dissolves || []).map(([a, b, d0, d1]) => ({ a, b, d0: +d0, d1: +d1 }));
  // a dissolve renders the outgoing shot past its F1 and the incoming one before its F0 (the shot must bake those frames)
  for (const d of dissolves) for (const s of shots) {
    if (s.name === d.a) s.r1 = Math.max(s.r1, d.d1);
    if (s.name === d.b) s.r0 = Math.min(s.r0, d.d0);
  }
  const lastF = Math.max(...shots.map((s) => s.f1));
  const end = +P.end > 0 ? +P.end : (lastF - 1) / FPS;
  return { P, A, shots, dissolves, lastF, end };
}
const frameOf = (t) => Math.round(t * FPS) + 1;
const ownerOf = (shots, f) => { let o = null; for (const s of shots) if (s.f0 <= f && f <= s.f1) o = s; return o; };
function spans(fr) {
  const out = []; let s = null, e = null;
  for (const f of [...fr].sort((a, b) => a - b)) {
    if (s === null) { s = e = f; } else if (f === e + 1) e = f; else { out.push(e > s ? `${s}-${e}` : `${s}`); s = e = f; }
  }
  if (s !== null) out.push(e > s ? `${s}-${e}` : `${s}`);
  return out.join(',');
}

// ---------- one Blender run: engine/run.py on one shot ----------
// The lines worth showing from the log (the engine's own markers, see its skill's engine_api.md)
const NOTE = /^(CZ (built|rendered|CHECKED|CLIP|SITCHECK|CLIPCHECK|PROP FAILED|PLACEHOLDER|DRESS FAILED|FACES MISSING|POSTER MISSING|PICTURE FAILED|SIT|CAM)\b|Traceback|Error:|.*Shadow buffer full)/;
function blenderRun(ctx, shot, extra, logName) {
  const { blender, engine, python, dir } = ctx;
  const logDir = ensureDir(path.join(dir, 'out', '.blender'));
  const log = path.join(logDir, logName + '.log');
  // -b: background, no window. --factory-startup: no user add-ons or prefs. --python-exit-code 1: a Python error ends
  // Blender with exit code 1 (without it Blender exits 0 even when the scene throws).
  const argv = ['-b', '--factory-startup', '--python-exit-code', '1', '-P', path.join(engine, 'engine', 'run.py'), '--', shot.file, ...extra];
  const env = { ...process.env };
  if (python) env.CZ_PY = python;
  if (args.dry) {
    const q = (a) => (/[\s"']/.test(a) ? JSON.stringify(a) : a);
    console.log(`  ${python ? `CZ_PY=${q(python)} ` : ''}${[blender, ...argv].map(q).join(' ')}`);
    return Promise.resolve({ code: 0, notes: [], bad: false, log, dry: true });
  }
  return new Promise((resolve) => {
    const out = fs.createWriteStream(log);
    const p = spawn(blender, argv, { cwd: dir, env, stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true });
    const notes = []; let buf = '', bad = false;
    const onData = (d) => {
      out.write(d); buf += d;
      let i;
      while ((i = buf.indexOf('\n')) >= 0) {
        const line = buf.slice(0, i).replace(/\r$/, ''); buf = buf.slice(i + 1);
        const note = NOTE.test(line);
        if (note) notes.push(line);
        if (args.verbose || note) console.log('  ' + line);
        if (/Traceback|CZ FACES MISSING/.test(line)) bad = true;
      }
    };
    p.stdout.on('data', onData); p.stderr.on('data', onData);
    p.on('error', (e) => { out.end(); fail(`could not start Blender (${blender}): ${e.message}`); });
    p.on('close', (code) => { out.end(); resolve({ code, notes, bad, log }); });
  });
}

function common(dir) {
  const engine = needEngine();
  const blender = needBlender();
  const python = findPython();
  if (!python) console.log('WARNING: no Python 3 with Pillow found (pass --python or set CZ_PY). The engine draws the faces with it:' +
    ' without it the log says "CZ FACES MISSING" and the heads have no faces. Install: python3 -m pip install pillow');
  return { engine, blender, python, dir };
}

function projectArg() {
  const dir = path.resolve(args._[0] || '.');
  if (!fs.existsSync(dir)) fail(`no folder ${dir}`);
  return dir;
}

// ---------- commands ----------
if (!cmd || cmd === 'help' || args.help) {
  console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').filter((l) => l.startsWith('//')).map((l) => l.slice(3)).join('\n'));
  process.exit(0);
} else if (cmd === 'setup') {
  const p = path.resolve(args._[0] || '');
  const real = [p, path.join(p, 'boris-3d-blender-pack'), path.join(p, 'pack')].find(hasEngine);
  if (!real) fail(`${p} does not hold the Blender cartoon engine (it should contain engines/${ENGINE_ID}/engine/run.py)`);
  ensureDir(SHARED_DIR); fs.writeFileSync(BMARK, real + '\n');
  console.log(`Blender pack remembered: ${real}`);
} else if (cmd === 'where') {
  const pack = findBlenderPack();
  console.log('engine:       ' + (pack ? path.join(pack, 'engines', ENGINE_ID) : 'not found (unzip boris-3d-blender-pack.zip, then: node blender-engine.mjs setup <folder>)'));
  console.log('blender:      ' + (findBlender() || 'not found (pass --blender or set BORIS_BLENDER)'));
  console.log('python+PIL:   ' + (findPython() || 'not found (pass --python or set CZ_PY)'));
} else if (cmd === 'frame') {
  const dir = projectArg();
  const { shots, end } = readProject(dir);
  const t = args.t !== undefined ? +args.t : 0;
  if (!(t >= 0)) fail('--t must be a time in seconds');
  if (t > end + 1e-6) console.log(`note: ${t}s is past the project's end (${end}s)`);
  const f = frameOf(t);
  const shot = ownerOf(shots, f) || shots.find((s) => s.r0 <= f && f <= s.r1);
  if (!shot) fail(`no shot covers ${t}s (frame ${f}). Shots: ` + shots.map((s) => `${s.name} ${s.f0}-${s.f1}`).join(', '));
  const ctx = common(dir);
  await renderLock();
  const tmp = path.join(dir, 'out', '.blender', `frame_${f}`);
  fs.rmSync(tmp, { recursive: true, force: true });
  const scale = String(args.scale || 0.5), samples = String(args.samples || 16);
  console.log(`${shot.name}: frame ${f} (${fmtTime(t)}s) at scale ${scale}, ${samples} samples ...`);
  const r = await blenderRun(ctx, shot, ['--frames', String(f), '--scale', scale, '--samples', samples, '--out', tmp], `frame_${f}`);
  if (r.dry) process.exit(0);
  const png = path.join(tmp, String(f).padStart(4, '0') + '.png');
  if (r.code !== 0 || !exists(png)) fail(`Blender did not write the frame (exit ${r.code}). Log: ${r.log}`);
  const dst = path.join(ensureDir(path.join(dir, 'out')), `frame_${fmtTime(t)}.png`);
  fs.copyFileSync(png, dst);
  if (r.bad) console.log(`WARNING: problems in the log (see above). Log: ${r.log}`);
  console.log(dst);
} else if (cmd === 'check') {
  const dir = projectArg();
  const { shots } = readProject(dir);
  const ctx = common(dir);
  await renderLock();
  let problems = 0;
  for (const s of shots) {
    console.log(`${s.name} (frames ${s.f0}-${s.f1}):`);
    const r = await blenderRun(ctx, s, ['--check', '1'], `check_${s.name}`);
    if (r.dry) continue;
    const clean = r.notes.some((l) => /CZ CLIPCHECK clean/.test(l)) || !r.notes.some((l) => /CZ (CLIP|SITCHECK|CLIPCHECK)\b/.test(l));
    if (r.code !== 0 || r.bad || !clean) { problems++; console.log(`  -> needs a look. Log: ${r.log}`); }
  }
  if (args.dry) process.exit(0);
  console.log(problems ? `${problems} shot(s) with problems` : 'all shots built, contact report clean');
  process.exit(problems ? 1 : 0);
} else if (cmd === 'render') {
  const dir = projectArg();
  const { A, shots, dissolves, lastF, end } = readProject(dir);
  const fa = args.from !== undefined ? frameOf(+args.from) : 1;
  const fb = args.to !== undefined ? Math.min(frameOf(+args.to), lastF) : Math.min(lastF, Math.max(fa, frameOf(end)));
  if (!(fb >= fa)) fail('--to must be after --from');
  const ctx = common(dir);
  await renderLock();
  const scale = String(args.scale || 1), samples = String(args.samples || 48);
  const work = path.join(dir, 'out', '.blender', 'render');
  fs.rmSync(work, { recursive: true, force: true });
  const shotDir = ensureDir(path.join(work, 'shots')), frames = ensureDir(path.join(work, 'frames'));
  console.log(`frames ${fa}-${fb} (${fmtTime((fa - 1) / FPS)}-${fmtTime((fb - 1) / FPS)}s), ${shots.length} shot(s), scale ${scale}, ${samples} samples`);
  // each shot renders its own frames in the range, dissolve pads included; one Blender at a time
  for (const s of shots) {
    const want = []; for (let f = Math.max(fa, s.r0); f <= Math.min(fb, s.r1); f++) want.push(f);
    if (!want.length) continue;
    const t0 = Date.now();
    console.log(`${s.name}: ${want.length} frames (${spans(want)}) ...`);
    const r = await blenderRun(ctx, s, ['--frames', spans(want), '--scale', scale, '--samples', samples, '--out', path.join(shotDir, s.name)], `render_${s.name}`);
    if (r.dry) continue;
    if (r.code !== 0) fail(`${s.name}: Blender exited ${r.code}. Log: ${r.log}`);
    if (r.bad) console.log(`  WARNING: problems in the log. Log: ${r.log}`);
    console.log(`  ${s.name} done in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  if (args.dry) process.exit(0);
  const has = (s, f) => exists(path.join(shotDir, s, String(f).padStart(4, '0') + '.png'));
  // the cut: the engine's assemble.py when there are dissolves or match cuts (needs the Pillow Python), else plain cuts here
  if ((dissolves.length || (A.matchcuts || []).length) && ctx.python) {
    const r = spawnSync(ctx.python, [path.join(ctx.engine, 'tools', 'assemble.py'), dir, '--dir', shotDir, '--out', frames],
      { encoding: 'utf8', windowsHide: true });
    if (r.status !== 0) fail('assemble.py failed:\n' + (r.stderr || r.stdout).split('\n').slice(-12).join('\n'));
    console.log('  ' + (r.stdout || '').trim().split('\n').pop());
  } else {
    if (dissolves.length) console.log('note: no Pillow Python, so the dissolves become plain cuts');
    const missing = [];
    for (let f = fa; f <= fb; f++) {
      let own = null; for (const s of shots) if (s.f0 <= f && f <= s.f1 && has(s.name, f)) own = s.name;
      if (!own) own = [...shots].reverse().find((s) => has(s.name, f))?.name;
      if (!own) { missing.push(f); continue; }
      fs.copyFileSync(path.join(shotDir, own, String(f).padStart(4, '0') + '.png'), path.join(frames, String(f).padStart(4, '0') + '.png'));
    }
    if (missing.length) fail(`no shot rendered frames ${spans(missing)}: every frame needs a shot whose F0..F1 covers it`);
  }
  const n = fb - fa + 1;
  const outDir = ensureDir(path.join(dir, 'out'));
  const final = path.join(outDir, 'final.mp4');
  const ff = ['-framerate', String(FPS), '-start_number', String(fa), '-i', path.join(frames, '%04d.png')];
  if (args.audio) ff.push('-ss', ((fa - 1) / FPS).toFixed(3), '-i', path.resolve(String(args.audio)));
  ff.push('-frames:v', String(n), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2');
  if (args.audio) ff.push('-c:a', 'aac', '-b:a', '192k', '-shortest');
  ff.push('-movflags', '+faststart', final);
  await ffmpeg(ff);
  console.log(final);
} else {
  fail(`unknown command "${cmd}". Commands: where, frame, check, render (node blender-engine.mjs help)`);
}
