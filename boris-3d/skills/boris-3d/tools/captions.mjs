#!/usr/bin/env node
// Word-timed captions from a voiceover, with a local transcriber (nothing is uploaded).
//   node captions.mjs my-video --audio audio/voice.wav --script script.txt --max-words 3
// Writes words.json, captions.json and captions.srt into the project folder.
// Transcribers it knows (first one found is used): whisper-cli / whisper-cpp (whisper.cpp), whisper-ctranslate2,
// mlx_whisper, whisper (openai-whisper). Pick one with --engine, name the model with --model.
// No transcriber installed: add --estimate (needs --script). Timing is then spread over the spoken parts of the
// audio by word length. Good enough for a draft; say so in the report and re-time before publishing.
// Already have word timings: --words my-words.json (same shape as words.json) skips transcription.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { parseArgs, projectDir, ffmpeg, run, findFfmpeg, mediaDuration, fail } from './lib.mjs';

const args = parseArgs();
if (args.help) { console.log('usage: node captions.mjs <folder> --audio audio/voice.wav [--script script.txt] [--max-words 3] [--max-chars 18] [--engine name] [--model name] [--lang en] [--estimate] [--words file.json]'); process.exit(0); }
const dir = projectDir(args);
const maxWords = Math.max(1, +(args['max-words'] || 3));
const maxChars = +(args['max-chars'] || 18);
const lang = args.lang || 'en';
const scriptText = args.script ? fs.readFileSync(path.resolve(dir, args.script), 'utf8') : null;
const audio = args.audio ? path.resolve(dir, args.audio) : null;
if (!args.words && (!audio || !fs.existsSync(audio))) fail('give the voiceover: --audio audio/voice.wav');

const norm = (w) => w.toLowerCase().normalize('NFKD').replace(/[^\p{L}\p{N}]+/gu, '');
const has = (cmd) => spawnSync(cmd, ['--help'], { stdio: 'ignore' }).error === undefined;
const round = (x) => Math.round(x * 1000) / 1000;

// ---------- 1. get word timings ----------
async function toWav16k(src, dest) {
  await ffmpeg(['-i', src, '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', dest]);
}

function findCppModel() {
  if (args.model && fs.existsSync(args.model)) return path.resolve(args.model);
  if (process.env.WHISPER_MODEL && fs.existsSync(process.env.WHISPER_MODEL)) return process.env.WHISPER_MODEL;
  const names = [args.model, 'ggml-small.en.bin', 'ggml-small.bin', 'ggml-base.en.bin', 'ggml-base.bin',
    'ggml-medium.en.bin', 'ggml-medium.bin', 'ggml-large-v3-turbo.bin', 'ggml-large-v3.bin', 'ggml-tiny.en.bin', 'ggml-tiny.bin'].filter(Boolean);
  const dirs = [dir, path.join(dir, 'models'), path.join(os.homedir(), '.boris-3d', 'models'),
    path.join(os.homedir(), '.cache', 'whisper.cpp'), path.join(os.homedir(), 'whisper.cpp', 'models'),
    '/opt/homebrew/share/whisper-cpp', '/usr/local/share/whisper-cpp'];
  for (const d of dirs) for (const n of names) { const f = path.join(d, n); if (fs.existsSync(f)) return f; }
  return null;
}

async function transcribe() {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'boris-cap-'));
  const wav = path.join(tmp, 'voice.wav');
  await toWav16k(audio, wav);
  const order = args.engine ? [args.engine] : ['whisper-cli', 'whisper-cpp', 'whisper-ctranslate2', 'mlx_whisper', 'whisper'];
  for (const eng of order) {
    if (!has(eng)) continue;
    console.log(`transcribing locally with ${eng} ...`);
    let words = [];
    if (eng === 'whisper-cli' || eng === 'whisper-cpp') {
      const model = findCppModel();
      if (!model) { console.log('  whisper.cpp found but no model file. Pass --model /path/to/ggml-small.en.bin or set WHISPER_MODEL.'); continue; }
      await run(eng, ['-m', model, '-f', wav, '-l', lang, '-ml', '1', '-sow', '-oj', '-of', path.join(tmp, 'out')]);
      const j = JSON.parse(fs.readFileSync(path.join(tmp, 'out.json'), 'utf8'));
      for (const seg of j.transcription || []) {
        const w = String(seg.text || '').trim();
        if (!w || /^\[.*\]$/.test(w)) continue;
        const s = seg.offsets.from / 1000, e = seg.offsets.to / 1000;
        // whisper.cpp splits some words into pieces: glue a piece without a leading space onto the previous word
        if (words.length && !/^\s/.test(seg.text) && !/^[\p{L}\p{N}]/u.test(w) ) { words[words.length - 1].w += w; words[words.length - 1].e = e; }
        else words.push({ w, s, e });
      }
    } else {
      const common = eng === 'mlx_whisper'
        ? [wav, '--word-timestamps', 'True', '--output-format', 'json', '--output-dir', tmp, '--language', lang]
        : [wav, '--word_timestamps', 'True', '--output_format', 'json', '--output_dir', tmp, '--language', lang];
      if (args.model) common.push('--model', args.model);
      else if (eng !== 'mlx_whisper') common.push('--model', 'small');
      await run(eng, common);
      const j = JSON.parse(fs.readFileSync(path.join(tmp, 'voice.json'), 'utf8'));
      for (const seg of j.segments || []) for (const w of seg.words || []) {
        const text = String(w.word || '').trim();
        if (text) words.push({ w: text, s: +w.start, e: +w.end });
      }
    }
    fs.rmSync(tmp, { recursive: true, force: true });
    if (words.length) return { words, engine: eng };
    console.log(`  ${eng} returned no words, trying the next one`);
  }
  fs.rmSync(tmp, { recursive: true, force: true });
  return null;
}

// spoken stretches of the audio, from ffmpeg silencedetect
async function voicedSpans() {
  const total = await mediaDuration(audio);
  const r = await run(findFfmpeg(), ['-hide_banner', '-i', audio, '-af', 'silencedetect=noise=-35dB:d=0.22', '-f', 'null', '-'], { allowFail: true });
  const sil = [];
  const re = /silence_start:\s*(-?[\d.]+)[\s\S]*?silence_end:\s*([\d.]+)/g;
  let m; while ((m = re.exec(r.err))) sil.push([Math.max(0, +m[1]), +m[2]]);
  const tail = /silence_start:\s*(-?[\d.]+)(?![\s\S]*silence_end)/.exec(r.err);
  if (tail) sil.push([Math.max(0, +tail[1]), total]);
  const spans = []; let cur = 0;
  for (const [a, b] of sil) { if (a - cur > 0.08) spans.push([cur, a]); cur = b; }
  if (total - cur > 0.08) spans.push([cur, total]);
  return spans.length ? spans : [[0, total]];
}

async function estimate(tokens) {
  const spans = await voicedSpans();
  const weight = (w) => Math.max(2, norm(w).length) + (/[.,!?;:]$/.test(w) ? 2 : 0);
  const totalW = tokens.reduce((a, w) => a + weight(w), 0);
  const speech = spans.reduce((a, [s, e]) => a + (e - s), 0);
  const words = []; let si = 0, pos = spans[0][0];
  for (const tok of tokens) {
    let need = weight(tok) / totalW * speech;
    const start = pos;
    while (need > 1e-6) {
      const room = spans[si][1] - pos;
      if (need <= room + 1e-6 || si === spans.length - 1) { pos += need; need = 0; }
      else { need -= room; si++; pos = spans[si][0]; }
    }
    const end = pos;
    words.push({ w: tok, s: start, e: Math.max(end, start + 0.06) });
    if (spans[si][1] - pos < 0.03 && si < spans.length - 1) { si++; pos = spans[si][0]; }
  }
  return words;
}

// put the script's own spelling on the recognised timings (global alignment, then fill the gaps)
function alignToScript(tokens, heard) {
  const a = tokens.map(norm), b = heard.map((h) => norm(h.w));
  const n = a.length, m = b.length;
  const W = m + 1;
  const score = new Int32Array((n + 1) * W), move = new Uint8Array((n + 1) * W);
  for (let i = 1; i <= n; i++) { score[i * W] = -i; move[i * W] = 1; }
  for (let j = 1; j <= m; j++) { score[j] = -j; move[j] = 2; }
  for (let i = 1; i <= n; i++) for (let j = 1; j <= m; j++) {
    const same = a[i - 1] === b[j - 1] ? 2 : (a[i - 1] && b[j - 1] && (a[i - 1].startsWith(b[j - 1]) || b[j - 1].startsWith(a[i - 1])) ? 1 : -1);
    const d = score[(i - 1) * W + j - 1] + same, u = score[(i - 1) * W + j] - 1, l = score[i * W + j - 1] - 1;
    if (d >= u && d >= l) { score[i * W + j] = d; move[i * W + j] = 0; }
    else if (u >= l) { score[i * W + j] = u; move[i * W + j] = 1; }
    else { score[i * W + j] = l; move[i * W + j] = 2; }
  }
  const hit = new Array(n).fill(null);
  let i = n, j = m;
  while (i > 0 || j > 0) {
    const mv = move[i * W + j];
    if (i > 0 && j > 0 && mv === 0) { hit[i - 1] = heard[j - 1]; i--; j--; }
    else if (i > 0 && (j === 0 || mv === 1)) i--;
    else j--;
  }
  const out = tokens.map((w, k) => (hit[k] ? { w, s: hit[k].s, e: hit[k].e } : { w, s: null, e: null }));
  const lastEnd = heard.length ? heard[heard.length - 1].e : 0;
  for (let k = 0; k < out.length; k++) {
    if (out[k].s !== null) continue;
    let q = k; while (q < out.length && out[q].s === null) q++;
    const left = k > 0 ? out[k - 1].e : 0;
    const right = q < out.length ? out[q].s : Math.max(lastEnd, left + 0.25 * (q - k));
    const step = (right - left) / (q - k);
    for (let r = k; r < q; r++) { out[r].s = left + step * (r - k); out[r].e = left + step * (r - k + 1); }
    k = q - 1;
  }
  const matched = hit.filter(Boolean).length;
  return { words: out, matched };
}

let words, how;
if (args.words) {
  words = JSON.parse(fs.readFileSync(path.resolve(dir, args.words), 'utf8'));
  how = 'given word timings';
} else {
  const tokens = scriptText ? scriptText.replace(/\s+/g, ' ').trim().split(' ').filter(Boolean) : null;
  const heard = args.estimate ? null : await transcribe();
  if (heard) {
    how = `transcribed with ${heard.engine}`;
    if (tokens) {
      const al = alignToScript(tokens, heard.words);
      words = al.words;
      const pct = Math.round(100 * al.matched / tokens.length);
      how += `, aligned to the script (${pct}% of script words matched)`;
      if (pct < 80) console.log(`WARNING: only ${pct}% of the script matched the audio. Is this the right script?`);
    } else words = heard.words;
  } else {
    if (!tokens) fail('no local transcriber found (looked for whisper-cli, whisper-cpp, whisper-ctranslate2, mlx_whisper, whisper).\nInstall one, or pass --script script.txt --estimate for draft timing.');
    if (!args.estimate) console.log('no local transcriber found: using estimated timing from the script (draft quality).');
    words = await estimate(tokens);
    how = 'ESTIMATED from the script and the pauses in the audio (draft quality, not transcribed)';
  }
}
// tidy: sort, no overlaps, no zero-length words
words = words.filter((w) => w && w.w).map((w) => ({ w: String(w.w), s: +w.s, e: +w.e })).sort((x, y) => x.s - y.s);
for (let k = 0; k < words.length; k++) {
  if (words[k].e <= words[k].s) words[k].e = words[k].s + 0.08;
  if (k && words[k].s < words[k - 1].e) words[k - 1].e = Math.max(words[k - 1].s + 0.04, words[k].s);
  words[k].s = round(words[k].s); words[k].e = round(words[k].e);
}

// ---------- 2. group words into captions ----------
// A caption closes at: the word limit, the character limit, sentence punctuation, or a pause longer than 0.45 s.
const caps = []; let cur = [];
const flush = () => { if (cur.length) { caps.push(cur); cur = []; } };
for (let k = 0; k < words.length; k++) {
  const w = words[k];
  const len = cur.reduce((a, x) => a + x.w.length + 1, 0) + w.w.length;
  if (cur.length && (cur.length >= maxWords || len > maxChars || w.s - cur[cur.length - 1].e > 0.45)) flush();
  cur.push(w);
  if (/[.!?;:]["')\]]?$/.test(w.w) || (/,$/.test(w.w) && cur.length >= 2)) flush();
}
flush();
const captions = caps.map((c, k) => {
  const next = caps[k + 1];
  const start = c[0].s;
  let end = c[c.length - 1].e + 0.18;                 // linger a little after the last word
  if (next) end = Math.min(end, next[0].s);            // never overlap the next caption
  if (end - start < 0.3) end = next ? Math.min(start + 0.3, Math.max(next[0].s, end)) : start + 0.3;
  return { text: c.map((x) => x.w).join(' '), start: round(start), end: round(end), words: c };
});

const srtTime = (t) => { const ms = Math.round(t * 1000); const p = (n, l = 2) => String(n).padStart(l, '0');
  return `${p(Math.floor(ms / 3600000))}:${p(Math.floor(ms / 60000) % 60)}:${p(Math.floor(ms / 1000) % 60)},${p(ms % 1000, 3)}`; };
fs.writeFileSync(path.join(dir, 'words.json'), JSON.stringify(words) + '\n');
fs.writeFileSync(path.join(dir, 'captions.json'), JSON.stringify(captions, null, 1) + '\n');
fs.writeFileSync(path.join(dir, 'captions.srt'), captions.map((c, k) => `${k + 1}\n${srtTime(c.start)} --> ${srtTime(c.end)}\n${c.text}\n`).join('\n'));
const last = words.length ? words[words.length - 1].e : 0;
console.log(`${words.length} words, ${captions.length} captions, speech ends at ${last.toFixed(2)} s`);
console.log(`timing: ${how}`);
console.log('wrote words.json, captions.json, captions.srt');
