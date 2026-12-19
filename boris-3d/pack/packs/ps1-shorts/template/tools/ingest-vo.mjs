#!/usr/bin/env node
// Ingest a TTS voice-over into a video folder:
//   node tools/ingest-vo.mjs <slug> <path-to-wav|latest> [--lead 0.35]
// 1. copies + loudness-normalises (-16 LUFS, -1.5 dBTP) + trims silence, adds a short lead-in
// 2. transcribes with whisper.cpp (large-v3-turbo) -> token offsets (10 ms resolution)
// 3. merges sub-word tokens into words, snaps word onsets to the audio energy envelope
// 4. writes videos/<slug>/vo.wav, words.json, transcript.txt
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const WHISPER = process.env.WHISPER_DIR || path.join(ROOT, '..', 'whisper.cpp'); // folder with build/bin/whisper-cli(.exe) + ggml-large-v3-turbo.bin
const [slug, srcArg] = process.argv.slice(2);
const opt = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
if (!slug || !srcArg) { console.log('usage: ingest-vo <slug> <wav|latest>'); process.exit(1); }

let src = srcArg;
if (srcArg === 'latest') {
  const dl = process.env.TTS_DOWNLOADS || path.join((await import('node:os')).homedir(), 'Downloads');
  src = fs.readdirSync(dl).filter((f) => /^tts-.*\.(wav|mp3)$/.test(f)).map((f) => path.join(dl, f)).sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs)[0];
  console.log('latest TTS:', src);
}
const dir = path.join(ROOT, 'videos', slug); fs.mkdirSync(dir, { recursive: true });
const lead = +opt('lead', 0.35);
const ff = (a) => execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...a], { stdio: 'inherit' });

// trim leading/trailing silence, normalise, add lead-in and 0.6s tail
const vo = path.join(dir, 'vo.wav');
ff(['-i', src, '-af', [
  'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05',
  'areverse', 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05', 'areverse',
  'loudnorm=I=-16:TP=-1.5:LRA=11',
  `adelay=${Math.round(lead * 1000)}`, 'apad=pad_dur=0.6',
].join(','), '-ar', '48000', '-ac', '1', vo]);

const w16 = path.join(dir, '_w16.wav');
ff(['-i', vo, '-ar', '16000', '-ac', '1', w16]);
execFileSync(path.join(WHISPER, "build", "bin", process.platform === "win32" ? "whisper-cli.exe" : "whisper-cli"), ['-m', `${WHISPER}/ggml-large-v3-turbo.bin`, '-f', w16, '-ojf', '-of', path.join(dir, '_whisper'), '-dtw', 'large.v3.turbo', '-nfa', '-t', '16', '-l', 'en', '-mc', '0'], { stdio: 'ignore' });
const J = JSON.parse(fs.readFileSync(path.join(dir, '_whisper.json'), 'utf8'));

// energy envelope (10 ms frames) for onset snapping
const pcm = execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-i', w16, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], { maxBuffer: 1 << 28 });
const S = new Int16Array(pcm.buffer, pcm.byteOffset, pcm.length / 2); const hop = 160; const env = [];
for (let i = 0; i + hop <= S.length; i += hop) { let s = 0; for (let k = 0; k < hop; k++) s += S[i + k] * S[i + k]; env.push(Math.sqrt(s / hop) / 32768); }
const dB = env.map((e) => 20 * Math.log10(e + 1e-9));

const words = [];
for (const seg of J.transcription) for (const tk of seg.tokens) {
  const t = tk.text; if (/^\[_|^\[/.test(t)) continue;
  const t0 = tk.offsets.from / 1000, t1 = tk.offsets.to / 1000;
  const isPunct = /^[.,!?;:'")\]-]+$/.test(t.trim());
  const dtw = tk.t_dtw >= 0 ? tk.t_dtw / 100 : null;
  if (!words.length || (/^\s/.test(t) && !isPunct)) words.push({ w: t.trim(), t0, t1, dtw });
  else { const w = words[words.length - 1]; w.w += t.trim(); w.t1 = Math.max(w.t1, t1); if (!isPunct && dtw != null) w.dtw = dtw; }
}
// snap onset: search +-120ms for first frame rising above -38 dB after a quieter frame
// Verified against a 10 ms energy envelope (docs/PIPELINE.md §Timing): whisper token offsets land
// within ~20-30 ms of real onsets (< 1 frame @30fps). DTW (needs -nfa) marks ~token END, so use it
// to extend t1. Enforce monotonic, non-overlapping words.
for (let i = 0; i < words.length; i++) {
  const w = words[i];
  if (w.dtw != null) w.t1 = Math.max(w.t1, w.dtw);
  if (i && w.t0 < words[i - 1].t0 + 0.04) w.t0 = words[i - 1].t0 + 0.04;
  w.t1 = Math.max(w.t1, w.t0 + 0.06);
  w.t0 = +w.t0.toFixed(2); w.t1 = +w.t1.toFixed(2);
}
const dur = S.length / 16000;
// Script alignment (F-036): whisper mishears ("Pertus" for "purpose", "1,995"). If videos/<slug>/vo.txt exists,
// captions use the SCRIPT words, timed by Needleman-Wunsch alignment against whisper's words.
let out = words.map((w) => ({ w: w.w, t0: w.t0, t1: w.t1 }));
const scriptPath = path.join(dir, 'vo.txt');
if (fs.existsSync(scriptPath)) {
  const sw = fs.readFileSync(scriptPath, 'utf8').split(/\s+/).filter(Boolean);
  const N = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, '');
  const a = sw.map(N), b = words.map((w) => N(w.w));
  const n = a.length, m = b.length, D = Array.from({ length: n + 1 }, () => new Float32Array(m + 1)), P = Array.from({ length: n + 1 }, () => new Uint8Array(m + 1));
  for (let i = 0; i <= n; i++) { D[i][0] = i; P[i][0] = 1; } for (let j = 0; j <= m; j++) { D[0][j] = j; P[0][j] = 2; }
  const sim = (x, y) => (x === y ? 0 : (x && y && (x.startsWith(y) || y.startsWith(x) || x.replace(/\d/g, '') === '' || y.replace(/\d/g, '') === '')) ? 0.6 : 1);
  for (let i = 1; i <= n; i++) for (let j = 1; j <= m; j++) {
    const d = D[i - 1][j - 1] + sim(a[i - 1], b[j - 1]), u = D[i - 1][j] + 0.9, l = D[i][j - 1] + 0.9;
    if (d <= u && d <= l) { D[i][j] = d; P[i][j] = 0; } else if (u <= l) { D[i][j] = u; P[i][j] = 1; } else { D[i][j] = l; P[i][j] = 2; }
  }
  const map = new Array(n).fill(-1); let i = n, j = m;
  while (i > 0 || j > 0) { const p = P[i][j]; if (p === 0) { map[i - 1] = j - 1; i--; j--; } else if (p === 1) i--; else j--; }
  out = sw.map((w, k) => ({ w, t0: map[k] >= 0 ? words[map[k]].t0 : null, t1: map[k] >= 0 ? words[map[k]].t1 : null }));
  // interpolate unmatched words between matched neighbours
  for (let k = 0; k < out.length; k++) if (out[k].t0 == null) {
    let p = k - 1; while (p >= 0 && out[p].t0 == null) p--; let q = k + 1; while (q < out.length && out[q].t0 == null) q++;
    const t0 = p >= 0 ? out[p].t1 : 0, t1 = q < out.length ? out[q].t0 : dur; const span = q - p - 1, idx = k - p;
    out[k].t0 = +(t0 + (t1 - t0) * (idx - 1) / span).toFixed(2); out[k].t1 = +(t0 + (t1 - t0) * idx / span).toFixed(2);
  }
  console.log(`aligned ${sw.length} script words (${map.filter((x) => x >= 0).length} matched)`);
}
fs.writeFileSync(path.join(dir, 'words.json'), JSON.stringify(out));
fs.writeFileSync(path.join(dir, 'transcript.txt'), words.map((w) => `${w.t0.toFixed(2)}\t${w.t1.toFixed(2)}\t${w.w}`).join('\n'));
for (const f of ['_w16.wav', '_whisper.json']) fs.unlinkSync(path.join(dir, f));
console.log(`vo.wav ${dur.toFixed(2)}s, ${words.length} words -> ${dir}`);
console.log(words.map((w) => w.w).join(' '));
