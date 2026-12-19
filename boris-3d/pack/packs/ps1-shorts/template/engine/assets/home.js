// Home kit: bed, TV stand, poster, rug, desk, desk lamp, bookshelf, wallpaper/carpet textures.
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { T, paint, toTex } from '../core/tex.js';
import { box, cyl, mesh, blobShadow, decal, heightAO, merge } from '../core/geo.js';
import { RNG, fbm2, noise2 } from '../core/prng.js';

export const HT = {
  carpet: (c = '#4a4a5a', seed = 2) => T.noise(c, 0.18, 64, seed),
  wallpaper: (a = '#6a7288', b = '#5e667c', seed = 1) => T.draw('wp' + a + b, 64, 64, (ctx, w, h) => {
    ctx.fillStyle = a; ctx.fillRect(0, 0, w, h); ctx.fillStyle = b; for (let x = 0; x < w; x += 16) { ctx.fillRect(x, 0, 5, h); ctx.fillRect(x + 8, 0, 1, h); }
    const r = new RNG(seed); ctx.fillStyle = 'rgba(0,0,0,0.08)'; for (let i = 0; i < 40; i++) ctx.fillRect(r.int(0, w), r.int(0, h), 2, 2);
  }),
  duvet: (c = '#3a5a8a') => T.draw('duvet' + c, 32, 32, (ctx, w, h) => { ctx.fillStyle = c; ctx.fillRect(0, 0, w, h); ctx.fillStyle = 'rgba(255,255,255,0.12)'; for (let y = 0; y < h; y += 8) ctx.fillRect(0, y, w, 2); for (let x = 0; x < w; x += 8) ctx.fillRect(x, 0, 2, h); }),
};

/** Single bed against a wall. Head at -Z. */
export function bed({ w = 1.0, l = 2.0, duvet = '#3a5a8a' } = {}) {
  const g = new THREE.Group(); g.name = 'bed';
  const wood = T.wood('#6a4428', '#4a2c18', 3, 64, 51);
  g.add(mesh(heightAO(box(w, 0.3, l, { base: true, mpr: 0.8 }), { y0: 0, y1: 0.3, min: 0.55 }), { map: wood, vcol: true }, { name: 'bed_frame' }));
  g.add(mesh(box(w - 0.04, 0.16, l - 0.06, { base: true }), { color: 0xe6e2da }, { y: 0.3, name: 'bed_mattress' }));
  // duvet: slightly lumpy, drapes over the side
  const dg = new THREE.BoxGeometry(w + 0.04, 0.08, l * 0.72, 6, 1, 10); dg.translate(0, 0.04, 0); const p = dg.attributes.position; const r = new RNG(4);
  for (let i = 0; i < p.count; i++) if (p.getY(i) > 0.05) p.setY(i, p.getY(i) + (noise2(p.getX(i) * 6, p.getZ(i) * 4) - 0.5) * 0.05);
  dg.computeVertexNormals();
  g.add(mesh(dg, { map: HT.duvet(duvet), uvScale: [3, 5] }, { y: 0.44, z: l * 0.14, name: 'bed_duvet' }));
  g.add(mesh(box(w * 0.7, 0.12, 0.35, { base: true }), { color: 0xeeeae2 }, { y: 0.46, z: -l / 2 + 0.28, name: 'bed_pillow' }));
  g.add(mesh(box(w + 0.06, 0.9, 0.06, { base: true, mpr: 0.8 }), { map: wood }, { z: -l / 2, name: 'bed_head' }));
  g.add(blobShadow(w * 1.2, l * 1.1, { strength: 0.6, inner: 0.6 }));
  return g;
}

/** Low wooden TV cabinet. Top at h. */
export function tvStand({ w = 1.1, h = 0.45, d = 0.45 } = {}) {
  const g = new THREE.Group(); g.name = 'tvStand';
  const wood = T.wood('#3a2616', '#28180c', 4, 64, 61);
  g.add(mesh(heightAO(box(w, h, d, { base: true, mpr: 0.8 }), { y0: 0, y1: h, min: 0.5 }), { map: wood, vcol: true, spec: 0.15 }, { name: 'stand_body' }));
  // two panelled doors with a dark reveal between them + brass pulls (a flat black cavity read as a hole - F-022)
  const doorW = (w - 0.07) / 2, doorH = h - 0.1;
  for (const s of [-1, 1]) {
    g.add(mesh(box(doorW, doorH, 0.018, { base: true, mpr: 0.6 }), { map: T.wood('#4a3020', '#301c10', 3, 64, 62), spec: 0.2 }, { x: s * (doorW / 2 + 0.008), y: 0.05, z: d / 2 + 0.004, name: 'stand_door' }));
    g.add(mesh(box(doorW - 0.06, doorH - 0.06, 0.006, { base: true }), { color: 0x2a1a10 }, { x: s * (doorW / 2 + 0.008), y: 0.08, z: d / 2 + 0.014, name: 'stand_panel' }));
    g.add(mesh(cyl(0.008, 0.008, 0.015, 8).rotateX(Math.PI / 2), { color: 0xb89a50, spec: 0.8, env: T.envSoftbox('studio'), envStr: 0.4 }, { x: s * 0.04, y: h * 0.55, z: d / 2 + 0.02, name: 'stand_pull' }));
  }
  g.add(blobShadow(w * 1.2, d * 1.5, { strength: 0.6, inner: 0.55 }));
  g.userData.topY = h; return g;
}

/** Wall poster (decal). art: texture. Faces +Z; place against a wall. */
export function poster({ art, w = 0.6, h = 0.85, tilt = 0 } = {}) {
  const m = mesh(new THREE.PlaneGeometry(w, h), decal(ps1({ map: art, spec: 0.1 })), { rz: tilt, name: 'poster' });
  m.userData.noCollide = true; return m;
}

/** Procedural poster art in a 90s sci-fi / band style. */
export function posterArt(seed = 1, title = 'ORBITAL', c1 = '#1a1040', c2 = '#e04a8a') {
  return T.draw('poster' + seed + title, 48, 64, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, c1); g.addColorStop(1, c2); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#ffd24a'; ctx.beginPath(); ctx.arc(w / 2, h * 0.42, 12, 0, 7); ctx.fill();
    ctx.fillStyle = '#10081c'; for (let x = 0; x < w; x += 6) ctx.fillRect(x, h * 0.55 - (x * 7 % 13), 5, h);
    ctx.fillStyle = '#fff'; ctx.font = 'bold 9px sans-serif'; ctx.textAlign = 'center'; ctx.fillText(title, w / 2, 11);
  }, { repeat: false });
}

/** Rug (flat decal-like slab). */
export function rug({ w = 1.6, d = 1.1, c1 = '#7a2a2a', c2 = '#c8a060' } = {}) {
  const tex = T.draw('rug' + c1 + c2, 64, 44, (ctx, W, H) => { ctx.fillStyle = c1; ctx.fillRect(0, 0, W, H); ctx.strokeStyle = c2; ctx.lineWidth = 2; ctx.strokeRect(4, 4, W - 8, H - 8); ctx.strokeRect(9, 9, W - 18, H - 18); ctx.fillStyle = c2; for (let i = 0; i < 5; i++) { ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(i * Math.PI / 5); ctx.fillRect(-12, -1, 24, 2); ctx.restore(); } }, { repeat: false });
  const m = mesh(box(w, 0.012, d, { base: true, mpr: 10 }), decal(ps1({ map: tex, affine: 0.3 })), { name: 'rug' });
  // box UVs are world-projected; reset top face to 0..1 so the pattern fits
  const uv = m.geometry.attributes.uv, p = m.geometry.attributes.position, n = m.geometry.attributes.normal;
  for (let i = 0; i < uv.count; i++) if (n.getY(i) > 0.5) uv.setXY(i, p.getX(i) / w + 0.5, -p.getZ(i) / d + 0.5);
  m.userData.noCollide = true; return m;
}

/** Desk with 4 legs. Top at h. */
export function desk({ w = 1.2, d = 0.6, h = 0.74 } = {}) {
  const g = new THREE.Group(); g.name = 'desk';
  const wood = T.wood('#8a6a48', '#6a4a30', 3, 64, 71);
  g.add(mesh(box(w, 0.035, d, { mpr: 0.8 }), { map: wood, spec: 0.2 }, { y: h - 0.0175, name: 'desk_top' }));
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(mesh(box(0.04, h - 0.035, 0.04, { base: true }), { color: 0x3a2a1c }, { x: sx * (w / 2 - 0.04), z: sz * (d / 2 - 0.04), name: 'desk_leg' }));
  g.add(blobShadow(w * 1.15, d * 1.3, { strength: 0.55, inner: 0.55 }));
  g.userData.topY = h; return g;
}

/** Articulated desk lamp; on=true makes the shade emissive. Returns userData.bulb world-local position. */
export function deskLamp({ color = 0x2a4a6a, on = true } = {}) {
  const g = new THREE.Group(); g.name = 'deskLamp'; const m = { color, spec: 0.5 };
  g.add(mesh(cyl(0.07, 0.08, 0.02, 12), m, { name: 'lamp_base' }));
  g.add(mesh(cyl(0.008, 0.008, 0.32, 6), m, { y: 0.02, rz: 0.35, x: -0.05, name: 'lamp_arm' }));
  const head = new THREE.Group(); head.position.set(-0.1, 0.32, 0); head.rotation.z = -0.9;
  head.add(mesh(cyl(0.03, 0.08, 0.1, 10, { capped: false }), { ...m, side: THREE.DoubleSide }, { y: -0.1, name: 'lamp_shade' }));
  head.add(mesh(new THREE.SphereGeometry(0.025, 8, 6), { color: 0, emissive: on ? 0xfff0c0 : 0x202020, lit: false }, { y: -0.08, name: 'lamp_bulb' }));
  g.add(head); g.add(blobShadow(0.22, 0.22, { strength: 0.5 }));
  g.userData.bulb = new THREE.Vector3(-0.1 + Math.sin(0.9) * 0.1, 0.32 - Math.cos(0.9) * 0.1, 0);
  return g;
}

/** Bookshelf filled with deterministic book spines. Faces +Z. */
export function bookshelf({ w = 0.8, h = 1.6, d = 0.3, seed = 5 } = {}) {
  const g = new THREE.Group(); g.name = 'bookshelf'; const r = new RNG(seed);
  const wood = T.wood('#5a3a22', '#3a2412', 2, 64, 81); const shelves = 4;
  g.add(mesh(box(w, h, 0.02, { base: true }), { map: wood }, { z: -d / 2 + 0.01, name: 'shelf_back' }));
  for (const s of [-1, 1]) g.add(mesh(box(0.02, h, d, { base: true, mpr: 0.8 }), { map: wood }, { x: s * (w / 2 - 0.01), name: 'shelf_side' }));
  const cols = [0x8a2a2a, 0x2a4a7a, 0x2a6a3a, 0xc8a040, 0x5a2a6a, 0xd8d0c0, 0x1a1a1a, 0x7a5a3a];
  for (let i = 0; i <= shelves; i++) {
    const y = (h - 0.02) * i / shelves; g.add(mesh(box(w, 0.02, d, { base: true, mpr: 0.8 }), { map: wood }, { y, name: 'shelf_board' }));
    if (i === shelves) break;
    let x = -w / 2 + 0.03; const top = (h - 0.02) / shelves - 0.04;
    while (x < w / 2 - 0.06) { const bw = r.range(0.02, 0.045), bh = r.range(top * 0.65, top * 0.95); if (r.chance(0.08)) { x += bw; continue; }
      g.add(mesh(box(bw, bh, d * 0.75, { base: true }), { color: r.pick(cols), spec: 0.1 }, { x: x + bw / 2, y: y + 0.02, z: 0.02, rz: r.chance(0.1) ? 0.08 : 0, name: 'book' })); x += bw + 0.002; }
  }
  g.add(blobShadow(w * 1.2, d * 1.6, { strength: 0.5, inner: 0.5 }));
  return g;
}
