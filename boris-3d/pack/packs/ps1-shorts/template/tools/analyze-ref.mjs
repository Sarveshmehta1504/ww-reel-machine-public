#!/usr/bin/env node
// Reference-video analyser (research only; outputs stay local in research/).
//   node tools/analyze-ref.mjs <dir-with-mp4s> [--only id] [--sheets]
// Per video -> <dir>/../analysis/<id>/: cuts.json (shot boundaries + lengths + motion), words.json (whisper),
// sheet.png (one frame per shot, numbered), summary.json. Aggregate -> analysis/_summary.json
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';

import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const WHISPER = process.env.WHISPER_DIR || path.join(ROOT, '..', 'whisper.cpp'); // folder with build/bin/whisper-cli(.exe) + ggml-large-v3-turbo.bin
const dir = path.resolve(process.argv[2]);
const opt = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : (process.argv[i + 1] ?? true); };
const out = opt('out', null) ? path.resolve(opt('out')) : path.join(dir, '..', 'analysis'); fs.mkdirSync(out, { recursive: true });
const only = opt('only', null);
const match = opt('match', null);
const files = fs.readdirSync(dir).filter((f) => f.endsWith('.mp4') && (!only || f.startsWith(only)) && (!match || new RegExp(match).test(f)));

const probe = (f) => JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-print_format', 'json', '-show_streams', '-show_format', f]).toString());

function cuts(f) {
  // scene score per frame via select+metadata; threshold 0.28 catches hard cuts in stylised low-poly footage
  const r = spawnSync('ffmpeg', ['-hide_banner', '-i', f, '-vf', "scale=180:-1,select='gt(scene,0.28)',metadata=print:file=-", '-an', '-f', 'null', '-'], { encoding: 'utf8', maxBuffer: 1 << 28 });
  const txt = r.stdout; const ts = [];
  for (const m of txt.matchAll(/pts_time:([\d.]+)/g)) ts.push(+m[1]);
  return ts;
}
function motion(f, dur) {
  // mean luma difference between consecutive frames (YDIF) sampled at 10 fps
  const r = spawnSync('ffmpeg', ['-hide_banner', '-i', f, '-vf', 'fps=10,scale=160:-1,signalstats,metadata=print:key=lavfi.signalstats.YDIF:file=-', '-an', '-f', 'null', '-'], { encoding: 'utf8', maxBuffer: 1 << 28 });
  const vals = []; let t = null;
  for (const line of r.stdout.split('\n')) { const a = line.match(/pts_time:([\d.]+)/); if (a) t = +a[1]; const b = line.match(/YDIF=([\d.]+)/); if (b && t != null) vals.push([t, +b[1]]); }
  return vals;
}
function transcribe(f, id) {
  const w16 = path.join(out, id, 'a16.wav');
  execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-i', f, '-ar', '16000', '-ac', '1', w16]);
  execFileSync(path.join(WHISPER, "build", "bin", process.platform === "win32" ? "whisper-cli.exe" : "whisper-cli"), ['-m', `${WHISPER}/ggml-large-v3-turbo.bin`, '-f', w16, '-ojf', '-of', path.join(out, id, 'wh'), '-t', '16', '-l', 'en', '-mc', '0'], { stdio: 'ignore' });
  const J = JSON.parse(fs.readFileSync(path.join(out, id, 'wh.json'), 'utf8')); const words = [];
  for (const s of J.transcription) for (const tk of s.tokens) { const t = tk.text; if (/^\[/.test(t)) continue; const isP = /^[.,!?;:'")\]-]+$/.test(t.trim()); if (!words.length || (/^\s/.test(t) && !isP)) words.push({ w: t.trim(), t0: tk.offsets.from / 1000, t1: tk.offsets.to / 1000 }); else { const w = words[words.length - 1]; w.w += t.trim(); w.t1 = tk.offsets.to / 1000; } }
  fs.unlinkSync(w16); fs.unlinkSync(path.join(out, id, 'wh.json'));
  return words;
}
function sheet(f, id, shots, W) {
  const mids = shots.map((s) => (s.t0 + s.t1) / 2); const dirF = path.join(out, id, 'fr'); fs.mkdirSync(dirF, { recursive: true });
  mids.forEach((t, i) => execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-ss', t.toFixed(3), '-i', f, '-frames:v', '1', '-vf', `scale=180:-1,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='${i} ${shots[i].len.toFixed(1)}s':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black`, path.join(dirF, `f_${String(i).padStart(3, '0')}.png`)]));
  const cols = 10, rows = Math.ceil(mids.length / cols);
  execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-framerate', '1', '-i', path.join(dirF, 'f_%03d.png'), '-vf', `tile=${cols}x${rows}:padding=2:color=0x202020`, '-frames:v', '1', path.join(out, id, 'sheet.png')]);
  fs.rmSync(dirF, { recursive: true, force: true });
}

const all = [];
for (const file of files) {
  const id = file.replace(/\.mp4$/, ''); const f = path.join(dir, file); fs.mkdirSync(path.join(out, id), { recursive: true });
  const sumPath = path.join(out, id, 'summary.json');
  if (fs.existsSync(sumPath) && !opt('force')) { all.push(JSON.parse(fs.readFileSync(sumPath, 'utf8'))); continue; }
  const p = probe(f); const v = p.streams.find((s) => s.codec_type === 'video'); const dur = +p.format.duration;
  const c = cuts(f).filter((t) => t > 0.15 && t < dur - 0.1);
  const bounds = [0, ...c, dur]; const shots = [];
  for (let i = 0; i < bounds.length - 1; i++) if (bounds[i + 1] - bounds[i] > 0.12) shots.push({ t0: +bounds[i].toFixed(3), t1: +bounds[i + 1].toFixed(3), len: +(bounds[i + 1] - bounds[i]).toFixed(3) });
  const mo = motion(f, dur); shots.forEach((s) => { const m = mo.filter(([t]) => t > s.t0 + 0.05 && t < s.t1 - 0.05).map(([, y]) => y); s.motion = m.length ? +(m.reduce((a, b) => a + b, 0) / m.length).toFixed(2) : 0; });
  let words = []; try { words = transcribe(f, id); } catch (e) { console.warn('whisper failed', id); }
  fs.writeFileSync(path.join(out, id, 'words.json'), JSON.stringify(words));
  fs.writeFileSync(path.join(out, id, 'cuts.json'), JSON.stringify(shots));
  if (opt('sheets', true)) sheet(f, id, shots, +v.width);
  const info = fs.existsSync(f.replace(/\.mp4$/, '.info.json')) ? JSON.parse(fs.readFileSync(f.replace(/\.mp4$/, '.info.json'), 'utf8')) : {};
  const lens = shots.map((s) => s.len).sort((a, b) => a - b);
  const speech = words.length ? words[words.length - 1].t1 - words[0].t0 : 0;
  const S = { id, title: info.title, views: info.view_count, dur: +dur.toFixed(2), w: v.width, h: v.height, fps: v.r_frame_rate, shots: shots.length,
    asl: +(dur / shots.length).toFixed(2), medianShot: lens[Math.floor(lens.length / 2)], minShot: lens[0], maxShot: lens.at(-1),
    words: words.length, wps: speech ? +(words.length / speech).toFixed(2) : 0, firstWordAt: words[0]?.t0 ?? null,
    hook: words.filter((w) => w.t0 < 4).map((w) => w.w).join(' '), meanMotion: +(shots.reduce((a, s) => a + s.motion, 0) / shots.length).toFixed(2) };
  fs.writeFileSync(sumPath, JSON.stringify(S, null, 1)); all.push(S);
  console.log(`${id}  ${S.dur}s  shots ${S.shots}  ASL ${S.asl}s  wps ${S.wps}  "${(S.title || '').slice(0, 40)}"`);
}
fs.writeFileSync(path.join(out, '_summary.json'), JSON.stringify(all, null, 1));
const mean = (k) => (all.reduce((a, s) => a + (s[k] || 0), 0) / all.length).toFixed(2);
console.log(`\n${all.length} videos | mean dur ${mean('dur')}s | mean shots ${mean('shots')} | mean ASL ${mean('asl')}s | mean wps ${mean('wps')} | mean motion ${mean('meanMotion')}`);
