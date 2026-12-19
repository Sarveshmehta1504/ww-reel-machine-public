#!/usr/bin/env node
// Final audio mix:  node tools/mix.mjs <slug> [--music preset] [--seed n] [--musicdb -20]
// Inputs : videos/<slug>/vo.wav, out/<slug>/cues.json ({duration, music:{preset,seed,db}, sfx:[{t,name,db}]})
// Output : videos/<slug>/mix.wav  (48k stereo, -14 LUFS integrated, -1 dBTP)
// Music is sidechain-ducked under the VO; SFX come from assets/sfx (tools/synth.mjs sfx).
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { music, writeWav } from './synth.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const slug = process.argv[2];
const opt = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const vdir = path.join(ROOT, 'videos', slug), odir = path.join(ROOT, 'out', slug);
const cuesPath = path.join(odir, 'cues.json');
const cues = fs.existsSync(cuesPath) ? JSON.parse(fs.readFileSync(cuesPath, 'utf8')) : { sfx: [] };
const vo = path.join(vdir, 'vo.wav');
const dur = cues.duration || +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vo]).toString();
// Per user direction (2026-09-23): VO only, no generated music/SFX unless a video explicitly opts in.
const M = { preset: 'none', seed: 3, db: -21, ...(cues.music || {}) };
if (opt('music')) M.preset = opt('music'); if (opt('seed')) M.seed = +opt('seed'); if (opt('musicdb')) M.db = +opt('musicdb');

const musicPath = path.join(odir, 'music.wav');
if (M.preset !== 'none') { const [l, r] = music({ dur: dur + 0.5, preset: M.preset, seed: M.seed }); writeWav(musicPath, l, r); }

const inputs = ['-i', vo]; let fc = '[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][sc];';
let mixIn = '[vo]'; let n = 1;
if (M.preset !== 'none') {
  inputs.push('-i', musicPath);
  fc += `[${n}:a]highpass=f=45,lowpass=f=9000,volume=${M.db}dB[mus];[mus][sc]sidechaincompress=threshold=0.03:ratio=5:attack=60:release=700:makeup=1[duck];`;
  mixIn += '[duck]'; n++;
} else fc += '[sc]anullsink;';
for (const c of cues.sfx || []) {
  const f = path.join(ROOT, 'assets', 'sfx', c.name + '.wav'); if (!fs.existsSync(f)) { console.warn('missing sfx', c.name); continue; }
  inputs.push('-i', f); const ms = Math.max(0, Math.round(c.t * 1000));
  fc += `[${n}:a]adelay=${ms}|${ms},volume=${c.db ?? -8}dB[s${n}];`; mixIn += `[s${n}]`; n++;
}
const count = mixIn.split('[').length - 1;
fc += `${mixIn}amix=inputs=${count}:normalize=0:duration=first,atrim=0:${dur.toFixed(3)}[pre]`;
const pre = path.join(odir, 'premix.wav');
const ff = (a, capture = false) => execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...a], { stdio: capture ? ['ignore', 'pipe', 'pipe'] : ['ignore', 'ignore', 'inherit'] });
ff([...inputs, '-filter_complex', fc, '-map', '[pre]', '-ar', '48000', '-ac', '2', pre]);
// two-pass loudnorm
const { spawnSync } = await import('node:child_process');
const r = spawnSync('ffmpeg', ['-hide_banner', '-i', pre, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'], { encoding: 'utf8' });
const txt = r.stderr; const meas = JSON.parse(txt.slice(txt.lastIndexOf('{'), txt.lastIndexOf('}') + 1));
const out = path.join(vdir, 'mix.wav');
ff(['-i', pre, '-af', `loudnorm=I=-14:TP=-1.0:LRA=11:measured_I=${meas.input_i}:measured_TP=${meas.input_tp}:measured_LRA=${meas.input_lra}:measured_thresh=${meas.input_thresh}:offset=${meas.target_offset}:linear=true,alimiter=limit=0.87:level=false:attack=2:release=60`, '-ar', '48000', out]);
console.log(`mix -> ${out}  (music ${M.preset}/${M.seed} @${M.db}dB, ${cues.sfx?.length || 0} sfx, in ${meas.input_i} LUFS)`);
