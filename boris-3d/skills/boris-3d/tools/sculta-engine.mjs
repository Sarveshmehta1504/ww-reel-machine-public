#!/usr/bin/env node
// Sculta 3D modeling bridge for Boris 3D (replaces headless Blender / bpy).
// Evaluates Sculta-Pipe scripts into watertight PBR .glb assemblies, 4-view studio PNGs,
// and dimensioned SVG blueprints using the pure-Rust/WASM sculta-3d engine.
//
// Usage:
//   node sculta-engine.mjs eval <script.sculta> --out assets/model.glb [--render out/sculta_quad.png] [--draw out/blueprint.svg] [--scene]
//   node sculta-engine.mjs lint <script.sculta>
//   node sculta-engine.mjs spec [--topic deform|curves|uv|remesh|scene]
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { parseArgs, SHARED_DIR, findPackageDir, ensureDir, fail } from './lib.mjs';

const args = parseArgs();
const cmd = args._[0];

if (!cmd || args.help) {
  console.log(`usage:
  node sculta-engine.mjs eval <script.sculta> [--out model.glb] [--render quad.png] [--draw blueprint.svg] [--scene] [--no-strict]
  node sculta-engine.mjs lint <script.sculta>
  node sculta-engine.mjs spec [--topic deform|curves|uv|remesh|scene]`);
  process.exit(args.help ? 0 : 1);
}

function findScultaBin() {
  const roots = [process.cwd(), SHARED_DIR, path.resolve(SHARED_DIR, '..')];
  const pkgDir = findPackageDir('sculta-3d', process.cwd()) || findPackageDir('sculta-3d', SHARED_DIR);
  if (pkgDir) {
    const bin = path.join(pkgDir, 'bin', 'sculta.js');
    if (fs.existsSync(bin)) return { cmd: process.execPath, prefix: [bin] };
    const pkgJson = JSON.parse(fs.readFileSync(path.join(pkgDir, 'package.json'), 'utf8'));
    const binRel = typeof pkgJson.bin === 'string' ? pkgJson.bin : pkgJson.bin?.sculta || pkgJson.bin?.['sculta-3d'];
    if (binRel && fs.existsSync(path.join(pkgDir, binRel))) {
      return { cmd: process.execPath, prefix: [path.join(pkgDir, binRel)] };
    }
  }
  return { cmd: 'npx', prefix: ['-y', 'sculta-3d'] };
}

function runSculta(subArgs) {
  const { cmd: binCmd, prefix } = findScultaBin();
  const r = spawnSync(binCmd, [...prefix, ...subArgs], { encoding: 'utf8' });
  if (r.status !== 0) {
    fail(`sculta failed (${r.status}):\n${r.stderr || r.stdout}`);
  }
  return r;
}

if (cmd === 'spec') {
  const sArgs = ['spec'];
  if (args.topic) sArgs.push('--topic', String(args.topic));
  const r = runSculta(sArgs);
  process.stdout.write(r.stdout);
  process.exit(0);
}

const scriptPath = args._[1] ? path.resolve(args._[1]) : null;
if (!scriptPath || !fs.existsSync(scriptPath)) fail(`script not found: ${args._[1] || '(missing)'}`);

if (cmd === 'lint') {
  const r = runSculta(['lint', '--json', scriptPath]);
  process.stdout.write(r.stdout);
  process.exit(0);
}

if (cmd === 'eval') {
  const sArgs = ['eval'];
  if (!args['no-strict']) sArgs.push('--strict');
  if (args.scene !== false) sArgs.push('--scene');
  if (args.out) {
    const outPath = path.resolve(args.out);
    ensureDir(path.dirname(outPath));
    sArgs.push('--out', outPath);
  }
  if (args.render) {
    const renPath = path.resolve(args.render);
    ensureDir(path.dirname(renPath));
    sArgs.push('--render', renPath);
  }
  if (args.draw) {
    const drawPath = path.resolve(args.draw);
    ensureDir(path.dirname(drawPath));
    sArgs.push('--draw', drawPath);
  }
  sArgs.push(scriptPath);
  const r = runSculta(sArgs);
  if (r.stdout) process.stdout.write(r.stdout);
  if (r.stderr) process.stderr.write(r.stderr);
  process.exit(0);
}

fail(`unknown command: ${cmd}`);
