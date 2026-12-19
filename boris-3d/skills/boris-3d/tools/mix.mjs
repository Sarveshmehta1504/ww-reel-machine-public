#!/usr/bin/env node
// Simple, repeatable audio mix: voice (untouched) + music bed (ducked under the voice) + sound effects on cues.
//   node mix.mjs my-video --voice audio/voice.wav --music audio/music.mp3 --cues cues.json --dur 40
//   node mix.mjs my-video --voice audio/voice.wav --cues cues.json --mux out/final.mp4     (also puts the mix on a video)
// Output: out/mix.m4a (48 kHz stereo AAC), levelled to --lufs (default -14 for shorts; use -16 for long 16:9 films).
// cues.json: [{ "t": 1.20, "sfx": "pop", "gain": -8 }, { "t": 3.0, "sfx": "assets/sfx/door.wav" }]
//   built-in sounds (synthesized here, no downloads): pop click tick blip ding thud whoosh riser
//   t is the moment of the picture event: a whoosh PEAKS at t, a riser ENDS at t, every other sound STARTS at t.
// Options: --music-gain -14 (dB)  --duck 4 (ratio, 1 = no ducking)  --lufs -14  --tp -1.5  --dur seconds  --mux video.mp4
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs, projectDir, ffmpeg, findFfmpeg, run, mediaDuration, ensureDir, fail } from './lib.mjs';

const args = parseArgs();
if (args.help) { console.log('usage: node mix.mjs <folder> [--voice file] [--music file] [--cues cues.json] [--dur s] [--music-gain -14] [--duck 4] [--lufs -14] [--tp -1.5] [--mux video.mp4] [--out out/mix.m4a]'); process.exit(0); }
const dir = projectDir(args);
const out = ensureDir(path.join(dir, 'out'));
const inProject = (p) => (p ? path.resolve(dir, p) : null);
const voice = inProject(args.voice);
const music = inProject(args.music);
for (const f of [voice, music]) if (f && !fs.existsSync(f)) fail(`file not found: ${f}`);
const cuesFile = args.cues ? inProject(args.cues) : path.join(dir, 'cues.json');
let cues = [];
if (fs.existsSync(cuesFile)) {
  try { cues = JSON.parse(fs.readFileSync(cuesFile, 'utf8')); } catch (e) { fail(`cues file is not valid JSON: ${e.message}`); }
}
if (!Array.isArray(cues)) fail('cues.json must be a list: [{ "t": 1.2, "sfx": "pop" }]');
if (!voice && !music && !cues.length) fail('nothing to mix: give --voice, --music or a cues.json with cues');

// ---------- built-in sound effects (48 kHz, made with ffmpeg's own signal sources) ----------
// lead = seconds from the start of the sound to the moment that should sit on the cue time
const SYNTH = {
  pop:   { lead: 0, src: "aevalsrc='0.9*sin(2*PI*(900*t-3200*t*t))*exp(-38*t)':d=0.09:s=48000" },
  click: { lead: 0, src: "aevalsrc='0.5*sin(2*PI*1050*t)*exp(-140*t)+0.18*sin(2*PI*1585*t)*exp(-140*t)+0.35*sin(2*PI*70*t)*exp(-55*t)':d=0.08:s=48000" },
  tick:  { lead: 0, src: "aevalsrc='0.7*sin(2*PI*9000*t)*exp(-600*t)+0.25*sin(2*PI*4500*t)*exp(-300*t)':d=0.07:s=48000" },
  blip:  { lead: 0, src: "aevalsrc='0.6*sin(2*PI*1318.5*t)*exp(-30*t)*lt(t,0.075)+0.6*sin(2*PI*1975.5*(t-0.075))*exp(-22*(t-0.075))*gte(t,0.075)':d=0.3:s=48000" },
  ding:  { lead: 0, src: "aevalsrc='(0.6*sin(2*PI*880*t)+0.24*sin(2*PI*1320*t)+0.09*sin(2*PI*1768.8*t))*exp(-5.5*t)*min(1,t/0.003)':d=0.9:s=48000" },
  thud:  { lead: 0, src: "aevalsrc='0.95*sin(2*PI*(70*t-45*t*t))*exp(-9*t)*min(1,t/0.004)':d=0.5:s=48000" },
  whoosh: { lead: 0.275, src: "anoisesrc=d=0.55:c=pink:r=48000:a=1:seed=7",
    af: "bandpass=f=1100:width_type=h:w=1800,volume='7*pow(sin(PI*t/0.55),2.5)':eval=frame,alimiter=limit=0.7:level=false" },
  riser: { lead: 1.4, src: "aevalsrc='(0.5*(random(0)*2-1)+0.25*sin(2*PI*(180*t+330*t*t)))*pow(t/1.4,2.6)':d=1.4:s=48000",
    af: 'highpass=f=150,afade=t=out:st=1.37:d=0.03' },
};
const sfxDir = ensureDir(path.join(out, '.sfx'));
const made = new Map();
async function builtin(name) {
  if (made.has(name)) return made.get(name);
  const file = path.join(sfxDir, name + '.wav');
  const a = ['-f', 'lavfi', '-i', SYNTH[name].src];
  if (SYNTH[name].af) a.push('-af', SYNTH[name].af);
  a.push('-ac', '1', '-ar', '48000', '-c:a', 'pcm_s16le', file);
  await ffmpeg(a);
  made.set(name, file);
  return file;
}

const placed = [];
for (const c of cues) {
  if (!c || typeof c.t !== 'number' || !c.sfx) fail(`bad cue ${JSON.stringify(c)}: each cue needs a number "t" and a name or path "sfx"`);
  let file, lead = 0;
  if (SYNTH[c.sfx]) { file = await builtin(c.sfx); lead = SYNTH[c.sfx].lead; }
  else { file = inProject(c.sfx); if (!fs.existsSync(file)) fail(`cue sound not found: ${c.sfx} (built-in names: ${Object.keys(SYNTH).join(', ')})`); }
  placed.push({ file, at: Math.max(0, c.t - lead), gain: typeof c.gain === 'number' ? c.gain : -10 });
}

// ---------- length ----------
let dur = args.dur ? +args.dur : 0;
if (!dur) {
  if (voice) dur = await mediaDuration(voice) + 0.6;
  for (const p of placed) dur = Math.max(dur, p.at + 1.5);
  if (!dur && music) dur = await mediaDuration(music);
}
if (!(dur > 0)) fail('could not work out the length: pass --dur <seconds>');
const D = dur.toFixed(3);

// ---------- the mix graph ----------
const inputs = [];
const parts = [];
const mixIn = [];
let idx = 0;
if (voice) {
  inputs.push('-i', voice);
  parts.push(`[${idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad=whole_dur=${D},atrim=0:${D}${music ? ',asplit=2[v][vsc]' : '[v]'}`);
  mixIn.push('[v]'); idx++;
}
if (music) {
  const g = args['music-gain'] !== undefined ? +args['music-gain'] : -14;
  const ratio = args.duck !== undefined ? Math.max(1, +args.duck) : 4;
  const fo = Math.min(2.5, dur / 4);
  inputs.push('-stream_loop', '-1', '-i', music);
  parts.push(`[${idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:${D},loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,volume=${g}dB,` +
    `afade=t=in:d=1.2,afade=t=out:st=${(dur - fo).toFixed(3)}:d=${fo.toFixed(3)},apad=whole_dur=${D},atrim=0:${D}[m0]`);
  if (voice && ratio > 1) parts.push(`[m0][vsc]sidechaincompress=threshold=0.03:ratio=${ratio}:attack=80:release=900[m]`);
  else if (voice) parts.push('[vsc]anullsink', '[m0]anull[m]');
  else parts.push('[m0]anull[m]');
  mixIn.push('[m]'); idx++;
}
placed.forEach((p, k) => {
  inputs.push('-i', p.file);
  const ms = Math.round(p.at * 1000);
  parts.push(`[${idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=${p.gain}dB,adelay=${ms}:all=1[s${k}]`);
  mixIn.push(`[s${k}]`); idx++;
});
const I = args.lufs !== undefined ? +args.lufs : -14;
const TP = args.tp !== undefined ? +args.tp : -1.5;
const pre = mixIn.length > 1
  ? `${mixIn.join('')}amix=inputs=${mixIn.length}:normalize=0:duration=longest,atrim=0:${D}[pre]`
  : `${mixIn[0]}atrim=0:${D}[pre]`;
const graph = (tail) => [...parts, pre, `[pre]${tail}[out]`].join(';');

// pass 1 measures the loudness, pass 2 applies one fixed gain (no pumping); if measuring fails, one adaptive pass
let norm = `loudnorm=I=${I}:TP=${TP}:LRA=11`;
let measured = null;
try {
  const r = await run(findFfmpeg(), ['-hide_banner', '-y', ...inputs, '-filter_complex', graph(norm + ':print_format=json'),
    '-map', '[out]', '-f', 'null', '-'], { allowFail: true });
  const j = /\{[^{}]*"input_i"[^{}]*\}/.exec(r.err);
  if (j) measured = JSON.parse(j[0]);
} catch { /* fall through */ }
if (measured && isFinite(+measured.input_i)) {
  norm += `:measured_I=${measured.input_i}:measured_TP=${measured.input_tp}:measured_LRA=${measured.input_lra}` +
    `:measured_thresh=${measured.input_thresh}:offset=${measured.target_offset}:linear=true`;
}
const dest = path.resolve(dir, args.out || path.join('out', 'mix.m4a'));
const r2 = await ffmpeg([...inputs, '-filter_complex', graph(norm + ':print_format=summary,aresample=48000'),
  '-map', '[out]', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-t', D, dest]);
const outI = /Output Integrated:\s*(-?[\d.]+)/.exec(r2.err);
const outTP = /Output True Peak:\s*([+-]?[\d.]+)/.exec(r2.err);
console.log(`mix: ${dest}`);
console.log(`  ${D} s, ${voice ? 'voice' : 'no voice'}${music ? ' + music bed' : ''}${placed.length ? ` + ${placed.length} effects` : ''}`);
if (outI) console.log(`  loudness ${outI[1]} LUFS integrated (target ${I}), true peak ${outTP ? outTP[1] : '?'} dBTP (limit ${TP})`);

if (args.mux) {
  const video = inProject(args.mux);
  if (!fs.existsSync(video)) fail(`video not found: ${video}`);
  const final = path.join(out, 'final.mp4');
  const tmp = path.join(out, '.mux.mp4');
  await ffmpeg(['-i', video, '-i', dest, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'copy', '-movflags', '+faststart', tmp]);
  fs.renameSync(tmp, final);
  console.log(`video with sound: ${final}`);
}
