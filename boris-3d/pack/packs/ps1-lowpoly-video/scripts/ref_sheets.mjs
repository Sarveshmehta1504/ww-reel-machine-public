#!/usr/bin/env node
// Turn a reference video into contact sheets (1 frame/sec, 6x5 tiles) so you can study its
// shot list, compositions, cast and sets before building your own procedural version.
//   node ref_sheets.mjs <video> <outDir> [fps=1]
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
const [video, outDir = 'ref', fps = '1'] = process.argv.slice(2);
if (!video) { console.log('usage: node ref_sheets.mjs <video> <outDir> [fps]'); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });
execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', video, '-vf', `fps=${fps},scale=480:270`, path.join(outDir, 'r%03d.png')], { stdio: 'inherit' });
const n = fs.readdirSync(outDir).filter(f => /^r\d+\.png$/.test(f)).length;
execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(outDir, 'r%03d.png'), '-vf', 'tile=6x5', path.join(outDir, 'sheet%d.png')], { stdio: 'inherit' });
console.log(`${n} frames -> ${Math.ceil(n / 30)} sheets in ${outDir}/sheetN.png (each tile = ${1 / fps}s, read left->right, top->bottom)`);
