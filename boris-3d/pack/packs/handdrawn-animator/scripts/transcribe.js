// Extract audio from a video/audio file and produce word-level timestamps with whisper.cpp.
//   node transcribe.js <input> <project> [--start 0] [--duration 300] [--whisper <whisper.cpp dir>] [--model <ggml .bin>]
// Writes <project>/audio.m4a, audio16k.wav, words.json ([{t0,t1,w}]), transcript.txt (sentences w/ times).
// whisper.cpp dir can also come from WHISPER_CPP env. Uses the CUDA build automatically if present.
const { execFileSync } = require('child_process'); const fs = require('fs'); const path = require('path');
const a = process.argv.slice(2); const opt = (k, d) => { const i = a.indexOf('--' + k); return i >= 0 ? a[i + 1] : d; };
const IN = path.resolve(a[0]), P = path.resolve(a[1]); fs.mkdirSync(P, { recursive: true });
const ss = opt('start', '0'), dur = opt('duration', null);
const WDIR = opt('whisper', process.env.WHISPER_CPP);
if (!WDIR) throw new Error('Pass --whisper <whisper.cpp dir> or set WHISPER_CPP');
const exe = ['build/bin/whisper-cli.exe', 'build/bin/Release/whisper-cli.exe', 'build/bin/whisper-cli', 'main.exe', 'main'].map(p => path.join(WDIR, p)).find(fs.existsSync);
if (!exe) throw new Error('whisper-cli not found under ' + WDIR);
const model = opt('model', [path.join(WDIR, 'ggml-large-v3-turbo.bin'), path.join(WDIR, 'models/ggml-large-v3-turbo.bin')].find(fs.existsSync));
if (!model) throw new Error('model not found; pass --model');
const cut = ['-ss', ss, ...(dur ? ['-t', dur] : [])];
const run = (cmd, args) => execFileSync(cmd, args, { stdio: ['ignore', 'ignore', 'inherit'] });
run('ffmpeg', ['-v', 'error', '-y', ...cut, '-i', IN, '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', path.join(P, 'audio16k.wav')]);
run('ffmpeg', ['-v', 'error', '-y', ...cut, '-i', IN, '-vn', '-c:a', 'aac', '-b:a', '256k', path.join(P, 'audio.m4a')]);
const t0 = Date.now();
// -ml 1 + -sow = one segment per word, giving word-level start/end times
run(exe, ['-m', model, '-f', path.join(P, 'audio16k.wav'), '-l', opt('lang', 'en'), '-ml', '1', '-sow', '-ojf', '-of', path.join(P, 'whisper_raw'), '-np']);
const j = JSON.parse(fs.readFileSync(path.join(P, 'whisper_raw.json'), 'utf8'));
const words = j.transcription.map(s => ({ t0: s.offsets.from / 1000, t1: s.offsets.to / 1000, w: s.text.trim() })).filter(x => x.w && !/^\[/.test(x.w));
fs.writeFileSync(path.join(P, 'words.json'), JSON.stringify(words));
// Human-readable transcript: one sentence per line with its start time, plus every word timed.
let line = '', st = 0; const lines = [];
for (const x of words) { if (!line) st = x.t0; line += x.w + ' '; if (/[.?!]$/.test(x.w)) { lines.push(`${st.toFixed(1)}  ${line.trim()}`); line = ''; } }
if (line) lines.push(`${st.toFixed(1)}  ${line.trim()}`);
fs.writeFileSync(path.join(P, 'transcript.txt'), lines.join('\n') + '\n\n--- words ---\n' + words.map(x => x.t0.toFixed(2) + ':' + x.w).join(' ') + '\n');
console.log(`${words.length} words in ${((Date.now() - t0) / 1000).toFixed(1)}s -> ${P}`);
