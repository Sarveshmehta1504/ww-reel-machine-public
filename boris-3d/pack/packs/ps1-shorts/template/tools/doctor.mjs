#!/usr/bin/env node
// Environment check:  node tools/doctor.mjs
// Verifies Node, ffmpeg (+ which encoders exist), Chrome, three.js install, fonts, the mocap pack, and optional whisper.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
let bad = 0;
const ok = (m) => console.log('  OK    ' + m), no = (m, fix) => { bad++; console.log('  FAIL  ' + m + (fix ? `\n        fix: ${fix}` : '')); }, warn = (m) => console.log('  WARN  ' + m);
const run = (cmd, a) => { try { return execFileSync(cmd, a, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }); } catch { return null; } };

console.log('PS1 engine doctor\n');
const nv = +process.versions.node.split('.')[0];
nv >= 18 ? ok('node ' + process.versions.node) : no('node ' + process.versions.node + ' (need >= 18)', 'install Node 20+ from nodejs.org');
const ffv = run('ffmpeg', ['-hide_banner', '-version']);
if (!ffv) no('ffmpeg not on PATH', 'install ffmpeg (winget install Gyan.FFmpeg | brew install ffmpeg | apt install ffmpeg)');
else {
  ok(ffv.split('\n')[0]);
  const enc = run('ffmpeg', ['-hide_banner', '-encoders']) || '';
  const has = (e) => enc.includes(' ' + e + ' ');
  const hw = ['hevc_nvenc', 'h264_nvenc', 'hevc_videotoolbox', 'libx264', 'libx265'].filter(has);
  ok('encoders: ' + hw.join(', '));
  const want = process.env.ENCODER || (process.platform === 'darwin' ? 'videotoolbox' : process.platform === 'win32' ? 'nvenc' : 'cpu');
  if (want === 'nvenc' && !has('hevc_nvenc')) warn('no NVENC: set ENCODER=cpu before rendering');
  if (want === 'cpu' && !(has('libx264') && has('libx265'))) no('ENCODER=cpu needs libx264 + libx265 in ffmpeg', 'use a full ffmpeg build');
  if (!run('ffprobe', ['-version'])) no('ffprobe missing', 'it ships with ffmpeg');
}
const chrome = process.env.CHROME || ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find((p) => fs.existsSync(p));
chrome ? ok('browser ' + chrome) : no('no Chrome/Chromium/Edge found', 'install Chrome or set CHROME=/path/to/chrome');
fs.existsSync(path.join(ROOT, 'node_modules/three/build/three.module.js')) ? ok('three.js installed') : no('three.js missing', 'npm install');
fs.existsSync(path.join(ROOT, 'node_modules/puppeteer-core')) ? ok('puppeteer-core installed') : no('puppeteer-core missing', 'npm install');
['vt323', 'silkscreen', 'press-start-2p'].forEach((f) => (fs.existsSync(path.join(ROOT, 'node_modules/@fontsource', f)) ? ok('font ' + f) : no('font ' + f + ' missing', 'npm install')));
fs.existsSync(path.join(ROOT, 'assets/anim/quaternius_ual/UAL_Standard.glb')) ? ok('mocap library (Quaternius UAL, CC0)') : warn('mocap library missing: assets/anim/quaternius_ual/UAL_Standard.glb (see docs/ANIMATION.md)');
const wd = process.env.WHISPER_DIR || path.join(ROOT, '..', 'whisper.cpp');
fs.existsSync(path.join(wd, 'ggml-large-v3-turbo.bin')) ? ok('whisper.cpp at ' + wd) : warn('whisper.cpp not found (only needed for real VO timing): set WHISPER_DIR, see docs/VOICE.md');
console.log(bad ? `\n${bad} problem(s). Fix them, then run: node render/render.mjs gpu` : '\nAll good. Next: node render/render.mjs gpu   (should name your real GPU, not SwiftShader)');
process.exitCode = bad ? 1 : 0;
