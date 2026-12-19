// Backrooms kit (v3 Backrooms shorts): an ORIGINAL mono-yellow office maze (our own wallpaper, carpet, ceiling and
// troffer designs, no reproduction of the 2019 photo, no fan-canon entities) + the real-world sets the scripts cut to.
// Grid: wall lines at x,z = 1.2 + 2.4k (cells 2.4 m, centred on multiples of 2.4). The MAIN CORRIDOR is the cell
// column x in [-1.2, 1.2]; the SIDE TURN leaves it at z = -12 (x < -1.2); the HALL is the pillared open area
// x in [3.6, 18], z in [-12, 3.6]. Shots can rely on those three spaces; everything else is seeded random.
import * as THREE from 'three';
import { LOOKS } from '../../engine/core/post.js';
import { liveTex, paint } from '../../engine/core/tex.js';
import { RNG, hash2, fbm2, noise1 } from '../../engine/core/prng.js';

export const BR = { H: 2.7, G: 2.4, fog: 0xbfae62 };

export function brTex(E) {
  const { T, toTex } = E;
  const px = (w, h, fn, o) => toTex(paint(w, h, fn), o);
  return {
    // wallpaper: faded mustard with a thin two-tone stripe and a tiny repeating motif (0.6 m per tile)
    wall: T.draw('br_wall', 64, 64, (c, w, h) => {
      c.fillStyle = '#c2ad5e'; c.fillRect(0, 0, w, h);
      for (let x = 0; x < w; x += 16) { c.fillStyle = '#c9b566'; c.fillRect(x + 4, 0, 7, h); c.fillStyle = '#b4a054'; c.fillRect(x + 12, 0, 1, h); }
      c.fillStyle = '#b09a4a';
      for (let y = 2; y < h; y += 8) for (let x = 0; x < w; x += 16) { const o = ((y - 2) / 8) % 2 ? 8 : 0, X = (x + o + 7) % w; c.fillRect(X, y, 2, 1); c.fillRect(X - 1, y + 1, 1, 1); c.fillRect(X + 2, y + 1, 1, 1); }
      for (let i = 0; i < 90; i++) { const x = (hash2(i, 3) * w) | 0, y = (hash2(i, 7) * h) | 0; c.fillStyle = hash2(i, 9) > 0.5 ? 'rgba(90,70,20,0.25)' : 'rgba(255,245,190,0.25)'; c.fillRect(x, y, 1, 1); }
    }),
    // damp carpet: mottled brown-mustard loop pile (1.2 m per tile)
    carpet: px(64, 64, (x, y) => {
      const n = fbm2(x * 0.18, y * 0.18, 3), f = hash2(x, y), k = 0.82 + n * 0.32 + (f > 0.93 ? -0.12 : f < 0.05 ? 0.08 : 0);
      return [148 * k, 126 * k, 70 * k];
    }),
    // drop ceiling: 2x2 tiles of 0.6 m per texture, fissured, one tile water-stained
    ceiling: px(64, 64, (x, y) => {
      const gx = x % 32, gy = y % 32; if (gx === 0 || gy === 0) return [150, 140, 104];
      const tile = (x >> 5) + (y >> 5) * 2; let k = 0.92 + (hash2(x, y) > 0.8 ? -0.07 : 0) + (fbm2(x * 0.3, y * 0.3, 2) - 0.5) * 0.06;
      if (tile === 3) { const d = Math.hypot(gx - 18, gy - 14); if (d < 11) k *= 0.8 + d / 55; }
      return [222 * k, 212 * k, 170 * k];
    }),
    // water stain: a faint tide-mark drip running down from a leak (subtle; dark blobs read as creatures, not damp)
    stain: px(32, 32, (x, y) => {
      const n = (fbm2(x * 0.3, y * 0.3, 3) - 0.5) * 10, band = Math.abs(x - 16 + Math.sin(y * 0.4) * 2) + n;
      const inside = band < 9 - y * 0.18 && y > 2, rim = inside && band > 6.5 - y * 0.18;
      return inside ? (rim ? [150, 124, 60, 255] : [178, 152, 78, 255]) : [0, 0, 0, 0];
    }),
    wet: px(32, 32, (x, y) => { const d = Math.hypot(x - 16, y - 16) + (fbm2(x * 0.25 + 3, y * 0.25, 3) - 0.5) * 16; return d < 13 ? [112, 94, 52, 255] : [0, 0, 0, 0]; }, { repeat: false }),
    base: T.noise('#6a5a36', 0.12, 16, 4),
    stud: T.wood('#b89a68', '#9a7c4c', 2, 32, 5),
    drywall: T.noise('#b8b4a8', 0.08, 32, 6),
  };
}

/** Fluorescent flicker 0..1: mostly steady, with seeded dropouts and stutters. */
export function flicker(t, seed = 1, rate = 1) {
  const n = noise1(t * 7 * rate + seed * 17.3), m = noise1(t * 31 * rate + seed * 5.1);
  if (n < 0.28) return m > 0.5 ? 0.15 : 0.55;
  return 0.92 + 0.08 * m;
}

/**
 * The level. opts: seed, bounds [x0,z0,x1,z1], pWall, name, unfinished (studs, missing tiles, void above), fog [near,far]
 * returns { S, walls, lights, flick[], wet[], hall, corridorZ:[z0,z1], wallAt(x,z)->bool, tx }
 */
export function backroomsLevel(E, name, o = {}) {
  const { geo, ps1 } = E; const tx = brTex(E);
  const { seed = 7, pWall = 0.34, unfinished = false } = o; const [x0, z0, x1, z1] = o.bounds || [-22.8, -40.8, 22.8, 10.8];
  const H = BR.H, G = BR.G, rng = new RNG(seed);
  const S = E.set(name, { fog: { color: BR.fog, near: o.fog?.[0] ?? 4, far: o.fog?.[1] ?? 21 }, background: BR.fog, ambient: 0x4e4830, hemi: { sky: 0xb4a87e, ground: 0x4a4028 },
    post: { ...LOOKS.interior, saturation: 0.9, contrast: 1.08, vignette: 0.3, bloom: 0.26, gain: [1.0, 0.99, 0.9] }, near: 0.03 });
  S.groundY = 0; S.wrap = 0.55;
  const floor = geo.mesh(geo.plane(x1 - x0, z1 - z0, { mpr: 1.2, maxEdge: 1.2 }), { map: tx.carpet, affine: 0.35 }, { x: (x0 + x1) / 2, z: (z0 + z1) / 2, name: 'carpet' });
  floor.userData.shell = true; S.add(floor);
  // ---- wall layout on grid edges
  const lines = (a, b) => { const r = []; for (let v = Math.ceil((a - 1.2) / G) * G + 1.2; v <= b; v += G) r.push(+v.toFixed(3)); return r; };
  const XS = lines(x0 + 0.1, x1 - 0.1), ZS = lines(z0 + 0.1, z1 - 0.1);
  const HALL = [3.6, -12, 18, 3.6], SIDE = [-14.4, -14.4, -1.2, -12], CORR = [-1.2, -32, 1.2, 8.4];
  const inside = (x, z, [ax, az, bx, bz]) => x > ax + 0.01 && x < bx - 0.01 && z > az + 0.01 && z < bz - 0.01;
  const keep = (x, z) => inside(x, z, CORR) || inside(x, z, HALL) || inside(x, z, SIDE) || (o.keepOut || []).some((k) => inside(x, z, k));
  const segs = []; // [x, z, len, vertical]
  if (o.segments) segs.push(...o.segments); // hand-authored layout (e.g. the photo room): no corridor / random walls
  else {
  // corridor sides: continuous with a few doorways; the side turn opens the left wall at z = -13.2
  const doorsL = new Set([-3.6, -13.2, -22.8]), doorsR = new Set([2.4, -8.4, -18]);
  for (let zc = Math.ceil(CORR[1] / G) * G; zc <= CORR[3] - G / 2; zc += G) {
    const z = +zc.toFixed(3);
    if (![...doorsL].some((d) => Math.abs(d - z) < 0.01)) segs.push([-1.2, z, G, true]);
    if (![...doorsR].some((d) => Math.abs(d - z) < 0.01)) segs.push([1.2, z, G, true]);
  }
  for (const x of lines(SIDE[0], SIDE[2] - 0.1)) { const xc = x + G / 2; if (xc < SIDE[2]) { segs.push([xc, -12, G, false]); segs.push([xc, -14.4, G, false]); } }
  // random partitions elsewhere
  for (const x of XS) for (let zc = Math.ceil((z0 + G / 2) / G) * G; zc <= z1 - G / 2; zc += G) {
    const z = +zc.toFixed(3); if (Math.abs(Math.abs(x) - 1.2) < 0.01 && z >= CORR[1] && z <= CORR[3]) continue;
    if (!keep(x, z) && rng.chance(pWall)) segs.push([x, z, G, true]);
  }
  for (const z of ZS) for (let xc = Math.ceil((x0 + G / 2) / G) * G; xc <= x1 - G / 2; xc += G) {
    const x = +xc.toFixed(3); if ((z === -12 || z === -14.4) && x < SIDE[2] && x > SIDE[0]) continue;
    if (!keep(x, z) && rng.chance(pWall)) segs.push([x, z, G, false]);
  }
  }
  const real = segs.filter((s) => s[2] > 0);
  // ---- geometry: merged wallpapered boxes + baseboards (world UVs after translate = continuous pattern)
  const T2 = 0.12, wallG = [], baseG = [], studs = [];
  for (const [x, z, len, vert] of real) {
    const half = unfinished && rng.chance(0.3);
    const wg = new THREE.BoxGeometry(vert ? T2 : len, H, vert ? len : T2, vert ? 1 : Math.ceil(len / 0.5), 6, vert ? Math.ceil(len / 0.5) : 1);
    wg.translate(x, H / 2, z);
    if (!half) { wallG.push(geo.heightAO(geo.worldUV(wg, 0.6), { y0: 0, y1: 0.5, min: 0.72 })); }
    else studs.push([x, z, len, vert]);
    const bg = new THREE.BoxGeometry(vert ? T2 + 0.03 : len, 0.09, vert ? len : T2 + 0.03); bg.translate(x, 0.045, z); if (!half) baseG.push(geo.worldUV(bg, 0.5));
  }
  const walls = geo.mesh(geo.merge(wallG), ps1({ map: tx.wall, vcol: true, affine: 0.4 }), { name: 'br_walls' }); walls.userData.shell = true; S.add(walls);
  if (baseG.length) { const b = geo.mesh(geo.merge(baseG), { map: tx.base, color: 0x9a8a60 }, { name: 'br_baseboard' }); b.userData.shell = true; S.add(b); }
  // unfinished: bare stud frames where a wall "was never finished"
  if (studs.length) {
    const sg = [];
    for (const [x, z, len, vert] of studs) {
      for (let k = 0; k <= len + 0.01; k += 0.4) { const g = new THREE.BoxGeometry(0.05, H, 0.09); if (vert) g.rotateY(Math.PI / 2); g.translate(vert ? x : x - len / 2 + k, H / 2, vert ? z - len / 2 + k : z); sg.push(geo.worldUV(g, 0.5)); }
      for (const y of [0.025, H - 0.025]) { const g = new THREE.BoxGeometry(vert ? 0.09 : len, 0.05, vert ? len : 0.09); g.translate(x, y, z); sg.push(geo.worldUV(g, 0.5)); }
    }
    const st = geo.mesh(geo.merge(sg), { map: tx.stud }, { name: 'br_studs' }); st.userData.shell = true; S.add(st);
  }
  // hall pillars
  const pil = [], PIL = o.pillars || [];
  if (!o.segments) for (let x = 4.8; x < HALL[2] - 0.5; x += 4.8) for (let z = -9.6; z < HALL[3] - 0.5; z += 4.8) PIL.push([x, z]);
  for (const [x, z] of PIL) { const g = new THREE.BoxGeometry(0.5, H, 0.5, 1, 6, 1); g.translate(x, H / 2, z); pil.push(geo.heightAO(geo.worldUV(g, 0.6), { y0: 0, y1: 0.5, min: 0.72 })); }
  if (pil.length) { const p = geo.mesh(geo.merge(pil), ps1({ map: tx.wall, vcol: true, affine: 0.4 }), { name: 'br_pillars' }); p.userData.shell = true; S.add(p); }
  // ---- ceiling (with missing tiles in the unfinished variant) + troffers on every cell centre
  const ceil = geo.mesh(geo.plane(x1 - x0, z1 - z0, { mpr: 1.2, maxEdge: 1.2 }), { map: tx.ceiling, affine: 0.35 }, { x: (x0 + x1) / 2, y: H, z: (z0 + z1) / 2, rx: Math.PI, name: 'ceiling' });
  ceil.userData.shell = true; S.add(ceil);
  const frameG = new THREE.BoxGeometry(1.26, 0.03, 0.66), diffG = new THREE.BoxGeometry(1.2, 0.02, 0.6);
  const frameM = ps1({ color: 0x8a8670 }), onM = ps1({ color: 0, emissive: 0xfff4cc, lit: false, emFog: 0.8 }), offM = ps1({ color: 0x6a6650, spec: 0.2 });
  const cells = []; for (let x = Math.ceil((x0 + 0.9) / G) * G; x <= x1 - 0.9; x += G) for (let z = Math.ceil((z0 + 0.9) / G) * G; z <= z1 - 0.9; z += G) cells.push([+x.toFixed(2), +z.toFixed(2)]);
  const lights = [], flick = [], offCells = [];
  const fr = new THREE.InstancedMesh(frameG, frameM, cells.length); fr.name = 'troffer_frames';
  // flickering tubes get their own meshes (emissive pulses) and are left OUT of the instanced batch (no double tube)
  const FLICK = o.flick ? o.flick.slice() : [[0, -4.8], [0, -14.4], [7.2, -4.8], [-4.8, -12]];
  const isFlick = (x, z) => FLICK.some(([a, b]) => Math.abs(a - x) < 0.1 && Math.abs(b - z) < 0.1);
  const allOn = cells.filter(([x, z]) => { const off = !isFlick(x, z) && !(Math.abs(x) < 0.1 && z > -6 && z < 4) && rng.chance(0.07); if (off) offCells.push([x, z]); return !off; });
  for (let i = 0; i < (o.flickRandom ?? 6); i++) { const c = rng.pick(allOn); if (!isFlick(...c)) FLICK.push(c); }
  const onCells = allOn.filter(([x, z]) => !isFlick(x, z));
  const on = new THREE.InstancedMesh(diffG, onM, onCells.length); on.name = 'troffer_on';
  const off = new THREE.InstancedMesh(diffG, offM, Math.max(1, offCells.length)); off.name = 'troffer_off'; off.count = offCells.length;
  const m4 = new THREE.Matrix4();
  cells.forEach(([x, z], i) => { m4.makeTranslation(x, H - 0.015, z); fr.setMatrixAt(i, m4); });
  onCells.forEach(([x, z], i) => { m4.makeTranslation(x, H - 0.035, z); on.setMatrixAt(i, m4); const p = S.point([x, H - 0.35, z], 0xfff0d0, 0.62, 4.6); p.userData.cell = [x, z]; lights.push(p); });
  offCells.forEach(([x, z], i) => { m4.makeTranslation(x, H - 0.035, z); off.setMatrixAt(i, m4); });
  for (const im of [fr, on, off]) { im.userData.noCollide = true; im.frustumCulled = false; S.add(im); }
  // a few flickering tubes (own meshes so their emissive can pulse) incl. two in the corridor where shots look up
  FLICK.forEach(([x, z], i) => {
    const m = geo.mesh(diffG.clone(), ps1({ color: 0, emissive: 0xfff4cc, lit: false, emFog: 0.8 }), { x, y: H - 0.035, z, name: 'troffer_flicker' }); m.userData.noCollide = true; S.add(m);
    const L = S.point([x, H - 0.35, z], 0xfff0d0, 0.62, 4.6); L.userData.cell = [x, z]; lights.push(L);
    flick.push({ m, L, seed: i + 1, cell: [x, z] });
  });
  if (unfinished) { // missing ceiling tiles: black openings into the void above
    const holeM = ps1({ color: 0x050505, lit: false, fog: false });
    for (let i = 0; i < 60; i++) { const [cx, cz] = rng.pick(cells); const m = geo.mesh(new THREE.PlaneGeometry(0.6, 0.6).rotateX(Math.PI / 2), holeM, { x: cx + rng.pick([-0.9, 0.9, 0.3, -0.3]), y: H - 0.003, z: cz + rng.pick([-0.9, 0.9]), name: 'ceiling_hole' }); m.userData.noCollide = true; S.add(m); }
  }
  S.onUpdate((t) => { for (const f of flick) { const k = f.force ?? flicker(t, f.seed, f.rate || 1); f.m.material.uniforms.uEmissive.value.setRGB(1 * k, 0.957 * k, 0.8 * k); if (f.L) f.L.userData.intensity = 0.62 * k; } });
  // ---- damp: wet carpet patches (glossy) + water stains low on walls
  const wet = [];
  const wetMat = ps1({ map: tx.wet, spec: 0.9, specPow: 36, affine: 0.3, alphaTest: 0.5 });
  const addWet = (x, z, s = 1.2, r = 0) => { const m = geo.mesh(new THREE.PlaneGeometry(s, s * 0.8).rotateX(-Math.PI / 2), wetMat, { x, y: 0.004, z, ry: r, name: 'wet_patch' }); m.userData.noCollide = true; S.add(m); wet.push(m); return m; };
  for (const [x, z, s] of (o.wetSpots || [[0.2, -2.6, 1.3], [-0.3, -9.5, 1.6], [0.35, -16.5, 1.1], [7.5, -3.5, 2.2], [11.5, -7.5, 1.6], [-6.8, -13.1, 1.2]])) addWet(x, z, s, rng.range(0, 3));
  for (let i = 0; i < (o.wetN ?? 16); i++) addWet(rng.range(x0 + 2, x1 - 2), rng.range(z0 + 2, z1 - 2), rng.range(0.8, 2), rng.range(0, 3));
  const stainMat = geo.decal(ps1({ map: tx.stain, affine: 0.3, alphaTest: 0.5 }));
  for (let i = 0; i < (o.stains ?? 26); i++) {
    const [x, z, len, vert] = rng.pick(real); const side = rng.sign(), along = rng.range(-len / 2 + 0.3, len / 2 - 0.3), s = rng.range(0.4, 0.9);
    const m = geo.mesh(new THREE.PlaneGeometry(s * 0.7, s * 2.4), stainMat, { x: vert ? x + side * (T2 / 2 + 0.004) : x + along, y: H - s * 1.2 - 0.02, z: vert ? z + along : z + side * (T2 / 2 + 0.004), ry: vert ? side * Math.PI / 2 : side > 0 ? 0 : Math.PI, name: 'water_stain' });
    m.userData.noCollide = true; S.add(m);
  }
  const wallAt = (x, z, r = 0.3) => real.some(([sx, sz, len, vert]) => (vert ? Math.abs(x - sx) < T2 / 2 + r && Math.abs(z - sz) < len / 2 + r : Math.abs(z - sz) < T2 / 2 + r && Math.abs(x - sx) < len / 2 + r));
  // everything that hangs at ceiling height: hidden when a camera rises above the ceiling (seen from above the troffer frames float like slabs)
  const ceilingBits = S.scene.children.filter((o) => /^troffer|^ceiling_hole/.test(o.name));
  return { S, walls, lights, flick, wet, real, tx, hall: HALL, side: SIDE, corr: CORR, wallAt, onCells, ceilingBits };
}

/**
 * "The photo room": a hand-authored yellow room (our own layout) used as THE photo in the origin short and as the
 * furniture-store-turned-hobby-shop at the end. Main room z in [-4.8, 7.2] with a left alcove partition; doorway
 * (x 1.8..3.0) in the back wall into a second lit room; wall stub on the right for depth.
 */
export function photoRoom(E, name, o = {}) {
  const segs = [
    [-7.2, -2.4, 19.2, true], [7.2, -2.4, 19.2, true], [0, -12, 14.4, false], [0, 7.2, 14.4, false], // shell
    [-2.7, -4.8, 9.0, false], [5.1, -4.8, 4.2, false],                                                   // back wall + doorway
    [-2.4, -2.7, 4.2, true],                                                                               // alcove partition
    [5.4, 1.8, 3.6, false],                                                                                // right stub
    [0, -10.2, 3.6, true], [-4.2, -8.4, 3.6, false],                                                      // back-room depth
  ];
  return backroomsLevel(E, name, { segments: segs, bounds: [-7.3, -12.1, 7.3, 7.3], fog: [7, 26], flick: [[2.4, -7.2]], flickRandom: 1, wetSpots: [[-4.2, 2.2, 1.4], [3.4, -2.6, 1.1]], wetN: 2, stains: 12, seed: 11, ...o });
}

/** Screen-space-free UI painters for in-world monitors (all original designs, no real site branding). */
export const UI = {
  /** 2019-style anonymous image thread: post with an image slot (photo drawn separately as a 3D quad) + replies. */
  thread(c, w, h, { t = 0, replies = [], typing = null, stamp = '05/12/19', compact = false } = {}) {
    c.fillStyle = '#e9e4d6'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#6a7a8a'; c.fillRect(0, 0, w, 14); c.fillStyle = '#fff'; c.font = 'bold 9px sans-serif'; c.fillText('/weird/ - unexplained', 6, 10);
    const ph = compact ? 30 : h * 0.72, X = compact ? 8 : w * 0.54; // full: photo quad covers x 4-50%, y 17-75% (drawn in 3D)
    c.fillStyle = '#d6dae6'; c.fillRect(4, 17, w - 8, ph);
    c.fillStyle = '#2a4a8a'; c.font = 'bold 8px sans-serif'; c.fillText('user_0412', X, 27); c.fillStyle = '#666'; c.font = '7px sans-serif'; c.fillText(stamp + ' No.10217', X, 36);
    c.fillStyle = '#222'; c.font = '8px sans-serif';
    if (compact) c.fillText('[img] post images that just feel off', X, 44);
    else { c.fillText('post images', X, 52); c.fillText('that just', X, 62); c.fillText('feel off', X, 72); }
    let y = 17 + ph + 16;
    for (const r of replies) { c.fillStyle = '#dde0ea'; c.fillRect(8, y - 10, w - 16, 27); c.fillStyle = '#2a4a8a'; c.font = 'bold 7px sans-serif'; c.fillText(r.who, 12, y - 1); c.fillStyle = '#111'; c.font = '8px sans-serif'; c.fillText(r.text, 12, y + 11); y += 31; }
    if (typing != null) {
      c.fillStyle = '#fff'; c.fillRect(8, y - 10, w - 16, 40); c.strokeStyle = '#6a7a8a'; c.strokeRect(8.5, y - 9.5, w - 17, 39); c.fillStyle = '#2a4a8a'; c.font = 'bold 7px sans-serif'; c.fillText('Anonymous reply', 12, y - 1); c.fillStyle = '#111'; c.font = '9px sans-serif';
      const words = typing.split(' '); let line = '', ly = y + 11;
      for (const wd of words) { if (c.measureText(line + wd).width > w - 28) { c.fillText(line, 12, ly); line = ''; ly += 11; } line += wd + ' '; }
      c.fillText(line + (Math.floor(t * 3) % 2 ? '|' : ''), 12, ly);
    }
  },
  /** generic web-archive browser: calendar of capture dots, then an old page */
  archive(c, w, h, { t = 0, year = 2003, hit = -1 } = {}) {
    c.fillStyle = '#f2f0ea'; c.fillRect(0, 0, w, h); c.fillStyle = '#2a2a30'; c.fillRect(0, 0, w, 16); c.fillStyle = '#e8c040'; c.font = 'bold 9px sans-serif'; c.fillText('WEB ARCHIVE', 6, 11);
    c.fillStyle = '#fff'; c.fillRect(70, 3, w - 76, 10); c.fillStyle = '#555'; c.font = '7px monospace'; c.fillText('search: yellow office renovation', 73, 11);
    for (let yi = 0; yi < 6; yi++) { const yy = 2001 + yi, row = 28 + yi * 16; c.fillStyle = yy === year ? '#c0302a' : '#555'; c.font = 'bold 8px sans-serif'; c.fillText(String(yy), 6, row + 8);
      for (let m = 0; m < 12; m++) { const dot = hash2(yi, m) > 0.45; c.fillStyle = '#ddd'; c.fillRect(36 + m * ((w - 44) / 12), row, (w - 44) / 12 - 2, 11); if (dot) { c.fillStyle = yy === year && m === 3 && hit >= 0 ? '#c0302a' : '#3a7ac0'; c.beginPath(); c.arc(36 + m * ((w - 44) / 12) + 5, row + 5.5, yy === year && m === 3 && hit >= 0 ? 4 : 2.5, 0, 7); c.fill(); } } }
    const sc = (t * 40) % 20; c.fillStyle = 'rgba(0,0,0,0.06)'; c.fillRect(0, 124 + sc, w, 2);
  },
  /** 2003 small-business renovation blog (original layout, fictional shop name) with an image slot */
  blog(c, w, h, { t = 0 } = {}) {
    c.fillStyle = '#fdf8e8'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#1a3a6a'; c.fillRect(0, 0, w, 22); c.fillStyle = '#ffd84a'; c.font = 'bold 11px serif'; c.fillText("Hal's Hobbies - NEW STORE!", 6, 15);
    c.fillStyle = '#c02a2a'; c.font = 'bold 8px serif'; c.fillText('Renovation update - April 2003', 8, 34);
    c.fillStyle = '#333'; c.font = '8px serif'; c.fillText('Walls are up! Carpet is in.', 8, h * 0.78); c.fillText('Opening soon - thanks for waiting!', 8, h * 0.78 + 11);
    if (Math.floor(t * 2) % 2) { c.fillStyle = '#e8a020'; c.font = 'bold 7px sans-serif'; c.fillText('UNDER CONSTRUCTION', w - 84, h - 6); }
    c.fillStyle = '#9a9a9a'; c.font = '7px serif'; c.fillText('visitors: 000417', 8, h - 6);
  },
};

/** Flat-panel monitor (2019). Screen = liveTex canvas; photo slot = extra quad over the screen (rtt texture). */
export function monitor(E, { w = 0.6, h = 0.36, screen, photo = null, photoRect = [0.04, 0.17, 0.46, 0.58] } = {}) {
  const { geo } = E; const g = new THREE.Group(); g.name = 'monitor';
  g.add(geo.mesh(geo.box(0.22, 0.015, 0.16, { base: true }), { color: 0x1a1a1c, spec: 0.3 }, { name: 'monitor_foot' }));
  g.add(geo.mesh(geo.box(0.05, 0.16, 0.03, { base: true }), { color: 0x1a1a1c }, { y: 0.015, z: -0.03, name: 'monitor_neck' }));
  const bez = geo.mesh(geo.box(w + 0.03, h + 0.03, 0.03), { color: 0x141416, spec: 0.4 }, { y: 0.17 + h / 2, name: 'monitor_bezel' }); g.add(bez);
  const scr = geo.mesh(new THREE.PlaneGeometry(w, h), { map: screen, lit: false, emFog: 0.9, affine: 0, color: 0xc4c4c4 }, { y: 0.17 + h / 2, z: 0.0155, name: 'monitor_screen' }); scr.userData.noCollide = true; g.add(scr);
  let ph = null;
  if (photo) { const [px0, py0, pw, phh] = photoRect; ph = geo.mesh(new THREE.PlaneGeometry(w * pw, h * phh), E.ps1({ map: photo, lit: false, emFog: 0.9, affine: 0, color: 0xdddddd }), { x: -w / 2 + w * (px0 + pw / 2), y: 0.17 + h - h * (py0 + phh / 2), z: 0.017, name: 'monitor_photo' }); ph.userData.noCollide = true; g.add(ph); }
  g.userData.screen = scr; g.userData.photo = ph; g.userData.screenCenter = new THREE.Vector3(0, 0.17 + h / 2, 0.02);
  return g;
}
