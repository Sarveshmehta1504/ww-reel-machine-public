// Chip-scale kit: procedural "die city" (logic blocks as buildings, traces as glowing streets with
// travelling pulses), beige PC tower, keyboard. Die city units: 1 unit = 1 m of "city" (it's a metaphor
// scale; keep camera clearance rules as normal).
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { T, liveTex } from '../core/tex.js';
import { box, mesh, blobShadow, heightAO, plane } from '../core/geo.js';
import { RNG } from '../core/prng.js';

/**
 * Die city: size×size ground with a live circuit texture (pulses along traces) + extruded logic blocks.
 * returns group with userData.update(t, {pulse:0..1, clock}) and userData.blocks
 */
export function dieCity({ size = 24, seed = 3, blocks = 70, base = '#141a22', trace = '#2a6a8a', hot = '#8af0ff', res = 256 } = {}) {
  const r = new RNG(seed); const g = new THREE.Group(); g.name = 'dieCity';
  // traces: manhattan polylines in texture space
  const lines = [];
  for (let i = 0; i < 90; i++) { let x = r.int(0, res), y = r.int(0, res); const pts = [[x, y]]; for (let k = 0; k < 5; k++) { if (r.chance(0.5)) x = Math.max(0, Math.min(res, x + r.int(-60, 60))); else y = Math.max(0, Math.min(res, y + r.int(-60, 60))); pts.push([x, y]); } lines.push({ pts, speed: r.range(0.4, 1.2), off: r.next() }); }
  const lenOf = (pts) => pts.slice(1).reduce((a, p, i) => a + Math.abs(p[0] - pts[i][0]) + Math.abs(p[1] - pts[i][1]), 0);
  lines.forEach((l) => (l.len = lenOf(l.pts)));
  const state = { pulse: 1, clock: 0 };
  const tex = liveTex(res, res, (c, w, h, t) => {
    c.fillStyle = base; c.fillRect(0, 0, w, h);
    c.fillStyle = '#1c2430'; for (let y = 0; y < h; y += 8) c.fillRect(0, y, w, 1); for (let x = 0; x < w; x += 8) c.fillRect(x, 0, 1, h);
    c.strokeStyle = trace; c.lineWidth = 2; c.beginPath();
    for (const l of lines) { c.moveTo(l.pts[0][0], l.pts[0][1]); for (const p of l.pts.slice(1)) c.lineTo(p[0], p[1]); } c.stroke();
    // pulses: bright segments travelling along each trace (driven by state.clock for synchronised ticks)
    c.fillStyle = hot;
    for (const l of lines) {
      const phase = state.clock != null ? ((state.clock * l.speed * 0.5 + l.off) % 1) : ((t * l.speed * 0.25 + l.off) % 1);
      let d = phase * l.len;
      for (let i = 1; i < l.pts.length; i++) { const a = l.pts[i - 1], b = l.pts[i]; const sl = Math.abs(b[0] - a[0]) + Math.abs(b[1] - a[1]); if (d <= sl) { const u = sl ? d / sl : 0; const x = a[0] + (b[0] - a[0]) * u, y = a[1] + (b[1] - a[1]) * u; c.globalAlpha = state.pulse; c.fillRect(x - 2, y - 2, 4, 4); c.globalAlpha = 1; break; } d -= sl; }
    }
  });
  const ground = mesh(plane(size, size, { maxEdge: 1.5 }), { map: tex.tex, emissiveMap: tex.tex, emissive: 0x8899aa, emFog: 0.7, affine: 0.35 }, { name: 'die_ground' });
  const uv = ground.geometry.attributes.uv, p = ground.geometry.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, p.getX(i) / size + 0.5, -p.getZ(i) / size + 0.5);
  ground.userData.shell = true; g.add(ground);
  // blocks: memory arrays (flat wide), logic (tall), register files (medium, lit tops)
  const topTex = T.draw('dieTop' + seed, 32, 32, (c, w, h) => { c.fillStyle = '#2a3440'; c.fillRect(0, 0, w, h); c.fillStyle = '#3a4a5a'; for (let y = 1; y < h; y += 3) for (let x = 1; x < w; x += 3) c.fillRect(x, y, 2, 2); });
  const sideTex = T.metal('#3a4450', 19, 32, 0.1);
  const list = []; const occ = [];
  for (let i = 0; i < blocks * 4 && list.length < blocks; i++) {
    const w = r.range(0.8, 3.2), d = r.range(0.8, 3.2), x = r.range(-size / 2 + 1.5, size / 2 - 1.5), z = r.range(-size / 2 + 1.5, size / 2 - 1.5);
    if (occ.some((o) => Math.abs(o.x - x) < (o.w + w) / 2 + 0.5 && Math.abs(o.z - z) < (o.d + d) / 2 + 0.5)) continue;
    const kind = r.pick(['mem', 'logic', 'logic', 'reg']); const h = kind === 'mem' ? r.range(0.2, 0.4) : kind === 'logic' ? r.range(0.6, 2.2) : r.range(0.4, 0.9);
    const b = new THREE.Group(); b.name = 'block_' + kind;
    const body = new THREE.Mesh(heightAO(box(w, h, d, { base: true, mpr: 1 }), { y0: 0, y1: h, min: 0.5 }), ps1({ map: sideTex, vcol: true, spec: 0.3 })); b.add(body);
    const cap = mesh(new THREE.PlaneGeometry(w * 0.9, d * 0.9).rotateX(-Math.PI / 2), { map: topTex, uvScale: [w / 1.5, d / 1.5], emissive: kind === 'reg' ? 0x1a4a5a : 0x000000 }, { y: h + 0.004, name: 'block_cap' }); b.add(cap);
    b.position.set(x, 0, z); g.add(b); list.push(b); occ.push({ x, z, w, d });
  }
  g.userData.blocks = list; g.userData.state = state;
  g.userData.update = (t, s = {}) => { Object.assign(state, s); tex.update(t + (state.clock || 0) * 0.001); };
  return g;
}

/** Beige 90s PC tower. Faces +Z. */
export function pcTower({ color = 0xd8d0bc } = {}) {
  const g = new THREE.Group(); g.name = 'pcTower'; const m = { map: T.noise('#d8d0bc', 0.05, 16, 4), color, spec: 0.25 };
  const W = 0.19, H = 0.44, D = 0.44;
  g.add(mesh(heightAO(box(W, H, D, { base: true }), { y0: 0, y1: 0.1, min: 0.7 }), { ...m, vcol: true }, { name: 'tower_body' }));
  for (let i = 0; i < 2; i++) g.add(mesh(box(W * 0.8, 0.045, 0.01), { color: 0xc8c0aa }, { y: H - 0.07 - i * 0.055, z: D / 2 + 0.005, name: 'tower_bay' }));
  g.add(mesh(box(W * 0.8, 0.02, 0.01), { color: 0xc8c0aa }, { y: H - 0.2, z: D / 2 + 0.005, name: 'tower_floppy' }));
  g.add(mesh(box(W * 0.5, 0.003, 0.004), { color: 0x151515 }, { y: H - 0.2, z: D / 2 + 0.011, name: 'tower_floppy_slot' }));
  g.add(mesh(box(0.012, 0.006, 0.004), { color: 0, emissive: 0x30ff40 }, { x: -0.05, y: 0.12, z: D / 2 + 0.003, name: 'tower_led' }));
  g.add(mesh(box(0.012, 0.006, 0.004), { color: 0, emissive: 0xffa020 }, { x: -0.03, y: 0.12, z: D / 2 + 0.003, name: 'tower_hdd' }));
  g.add(mesh(box(0.03, 0.03, 0.01), { color: 0xb8b09a }, { x: 0.05, y: 0.12, z: D / 2 + 0.006, name: 'tower_power' }));
  for (let i = 0; i < 6; i++) g.add(mesh(box(W * 0.6, 0.004, 0.004), { color: 0x9a927e }, { y: 0.04 + i * 0.012, z: D / 2 + 0.002, name: 'tower_vent' }));
  g.add(blobShadow(W * 1.6, D * 1.2, { strength: 0.5 }));
  return g;
}

/** Beige keyboard. Faces +Z (user side). */
export function keyboard() {
  const g = new THREE.Group(); g.name = 'keyboard';
  g.add(mesh(box(0.46, 0.025, 0.17, { base: true }), { color: 0xd4ccb8, spec: 0.2 }, { rx: 0.06, name: 'kb_body' }));
  const keyTex = T.draw('keys', 64, 24, (c, w, h) => { c.fillStyle = '#b8b09c'; c.fillRect(0, 0, w, h); c.fillStyle = '#e6dfcc'; for (let y = 1; y < h - 1; y += 4) for (let x = 1 + (y % 8 ? 1 : 0); x < w - 2; x += 4) c.fillRect(x, y, 3, 3); });
  g.add(mesh(new THREE.PlaneGeometry(0.43, 0.14).rotateX(-Math.PI / 2 + 0.06), { map: keyTex }, { y: 0.027, name: 'kb_keys' }));
  g.add(blobShadow(0.55, 0.24, { strength: 0.45 }));
  return g;
}
