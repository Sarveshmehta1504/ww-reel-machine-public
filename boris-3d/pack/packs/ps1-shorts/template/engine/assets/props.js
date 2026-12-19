// Small-prop kit: drink cans, ashtray, cigarettes, packs, pool table + balls, microwave, kitchen counter.
// All brands are FICTIONAL (never reproduce real trademarks - docs/STYLE_GUIDE.md §Brands).
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { T, paint, toTex } from '../core/tex.js';
import { box, cyl, mesh, lathe, heightAO, blobShadow, decal, merge, worldUV } from '../core/geo.js';
import { RNG } from '../core/prng.js';

const ENV = () => T.envSoftbox('studio');

/** Drink can (12oz: r=0.033, h=0.122). label: texture wrapped around body. open: pull-tab raised. */
export function can({ label, open = false, dent = 0, seed = 1 } = {}) {
  const g = new THREE.Group(); g.name = 'can';
  const r = 0.033, h = 0.122;
  // body: lathe so the neck taper and bottom dome read at close range
  const prof = [[0, 0.003], [r * 0.8, 0.0], [r, 0.008], [r, h - 0.012], [r * 0.83, h - 0.002], [r * 0.82, h]];
  const bodyGeo = new THREE.LatheGeometry(prof.map(([a, b]) => new THREE.Vector2(a, b)), 16);
  // UV: u around, v by height so the label maps on the straight section only
  const uv = bodyGeo.attributes.uv, p = bodyGeo.attributes.position;
  for (let i = 0; i < uv.count; i++) uv.setY(i, (p.getY(i) - 0.008) / (h - 0.02));
  if (dent) { const rr = new RNG(seed); for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y > 0.03 && y < 0.09) { const k = 1 - dent * Math.max(0, Math.sin(Math.atan2(p.getZ(i), p.getX(i)) * 2 + rr.next())) * 0.15; p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } } bodyGeo.computeVertexNormals(); }
  const body = new THREE.Mesh(bodyGeo, ps1({ map: label, env: ENV(), envStr: 0.55, spec: 0.8, specPow: 30, affine: 0.3 })); body.name = 'can_body'; g.add(body);
  const lid = mesh(cyl(r * 0.82, r * 0.82, 0.002, 16), { color: 0xb8bcc2, env: ENV(), envStr: 0.6, spec: 0.6 }, { y: h - 0.003, name: 'can_lid' }); g.add(lid);
  // drinking hole + tab
  g.add(mesh(new THREE.CircleGeometry(0.009, 8).rotateX(-Math.PI / 2), decal(ps1({ color: open ? 0x0a0a0a : 0x9a9ea4 })), { x: 0, y: h + 0.0005, z: 0.012, name: 'can_hole' }));
  const tab = mesh(box(0.014, 0.0015, 0.024), { color: 0xc9ccd1, env: ENV(), envStr: 0.5 }, { y: h + 0.002, z: -0.004, rx: open ? -0.5 : 0, name: 'can_tab' }); g.add(tab);
  g.add(blobShadow(0.09, 0.09, { strength: 0.5, inner: 0.35 }));
  return g;
}

/** Fictional can labels. */
export const LABELS = {
  cola: () => T.draw('lab_cola', 64, 32, (c, W, H) => {
    c.fillStyle = '#1b2f8a'; c.fillRect(0, 0, W, H);
    c.fillStyle = '#e8e8f0'; c.beginPath(); c.arc(W * 0.72, H * 0.52, 8, 0, Math.PI * 2); c.fill();
    c.fillStyle = '#c8202a'; c.beginPath(); c.arc(W * 0.72, H * 0.52, 8, Math.PI * 0.95, Math.PI * 1.95); c.fill();
    c.fillStyle = '#e8e8f0'; c.font = 'bold 11px sans-serif'; c.fillText('PULSE', 3, 20);
    c.fillStyle = '#c8202a'; c.fillRect(0, H - 4, W, 2);
  }),
  lager: () => T.draw('lab_lager', 64, 32, (c, W, H) => {
    c.fillStyle = '#e4e2dc'; c.fillRect(0, 0, W, H);
    c.fillStyle = '#1d3f7a'; c.font = 'italic bold 12px serif'; c.fillText('Meridia', 2, 17);
    c.fillStyle = '#b8942e'; c.fillRect(0, 2, W, 2); c.fillRect(0, H - 4, W, 2);
    c.fillStyle = '#9a2020'; c.beginPath(); c.arc(W * 0.8, H * 0.72, 4, 0, Math.PI * 2); c.fill();
    c.fillStyle = '#6a6a70'; c.font = '5px sans-serif'; c.fillText('ESPECIAL', 4, 26);
  }),
  lemon: () => T.draw('lab_lemon', 64, 32, (c, W, H) => {
    c.fillStyle = '#2f9a3a'; c.fillRect(0, 0, W, H); c.fillStyle = '#f2e23a'; c.font = 'bold 10px sans-serif'; c.fillText('ZEST', 4, 19);
    c.fillStyle = '#f2e23a'; c.beginPath(); c.ellipse(W * 0.75, H * 0.5, 7, 5, 0.3, 0, Math.PI * 2); c.fill();
  }),
};

/** Octagonal glass/ceramic ashtray with rest notches. */
export function ashtray({ color = 0xd8d8e0 } = {}) {
  const g = new THREE.Group(); g.name = 'ashtray';
  const outer = new THREE.CylinderGeometry(0.075, 0.07, 0.03, 8, 1, false); outer.translate(0, 0.015, 0);
  g.add(mesh(outer, { color, spec: 0.7, specPow: 20, env: ENV(), envStr: 0.25 }, { name: 'ashtray_body' }));
  g.add(mesh(new THREE.CylinderGeometry(0.052, 0.045, 0.005, 8).translate(0, 0.0275, 0), { color: 0x9a9aa4 }, { name: 'ashtray_well' }));
  for (let i = 0; i < 4; i++) { const a = (i / 4) * Math.PI * 2 + Math.PI / 8; g.add(mesh(box(0.014, 0.008, 0.03), { color: 0x7a7a84 }, { x: Math.sin(a) * 0.066, y: 0.028, z: Math.cos(a) * 0.066, ry: a, name: 'ashtray_notch' })); }
  g.add(blobShadow(0.2, 0.2, { strength: 0.45 }));
  return g;
}

/** Cigarette: filter + paper. lit adds an ember + optional smoke wisp (animated via userData.update). */
export function cigarette({ length = 0.084, lit = false, burnt = 0 } = {}) {
  const g = new THREE.Group(); g.name = 'cigarette';
  const r = 0.004, fl = 0.022, pl = (length - fl) * (1 - burnt);
  const f = mesh(cyl(r, r, fl, 8).rotateZ(Math.PI / 2), { color: 0xd49a4a }, { name: 'cig_filter' }); f.position.x = fl / 2; g.add(f);
  const p = mesh(cyl(r, r, pl, 8).rotateZ(Math.PI / 2), { color: 0xeeeeea }, { name: 'cig_paper' }); p.position.x = fl + pl / 2; g.add(p);
  const tipC = lit ? 0xff5a1a : 0x3a3530;
  g.add(mesh(cyl(r * 1.02, r * 0.9, 0.004, 8).rotateZ(-Math.PI / 2), { color: 0x555048, emissive: lit ? 0xff4a10 : 0x000000 }, { x: fl + pl + 0.002, name: 'cig_tip' }));
  // lay flat: group origin at the filter end, resting on its side
  g.children.forEach((c) => (c.position.y += r));
  return g;
}

/** Cigarette pack (fictional brand). Faces +Z. */
export function cigPack({ brand = 'Harbor', color = '#c21f1f' } = {}) {
  const tex = T.draw('pack' + brand + color, 32, 48, (c, W, H) => {
    c.fillStyle = '#f4f2ee'; c.fillRect(0, 0, W, H);
    c.fillStyle = color; c.beginPath(); c.moveTo(0, 0); c.lineTo(W, 0); c.lineTo(W, H * 0.3); c.lineTo(W / 2, H * 0.42); c.lineTo(0, H * 0.3); c.fill();
    c.fillStyle = '#111'; c.font = 'bold 8px serif'; c.textAlign = 'center'; c.fillText(brand, W / 2, H * 0.62);
    c.fillStyle = color; c.fillRect(4, H * 0.8, W - 8, 1);
  }, { repeat: false });
  const g = new THREE.Group(); g.name = 'cigPack';
  const w = 0.056, h = 0.087, d = 0.022;
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [ps1({ color: 0xe8e6e2 }), ps1({ color: 0xe8e6e2 }), ps1({ color: 0xe8e6e2 }), ps1({ color: 0xe8e6e2 }), ps1({ map: tex, spec: 0.2 }), ps1({ map: tex, spec: 0.2 })]);
  body.name = 'pack_body'; body.position.y = h / 2; g.add(body);
  g.add(blobShadow(0.1, 0.06, { strength: 0.4 }));
  return g;
}

/** Pool/billiard ball. n: 1-15 (stripes 9-15), 0 = cue ball. */
const BALL_COL = ['#f0ede4', '#f2c417', '#1d44b8', '#d0261c', '#5a2a8a', '#f07a17', '#1a7a3a', '#7a1f1f', '#151515'];
export function poolBall(n = 0, r = 0.028) {
  const base = n === 0 ? BALL_COL[0] : BALL_COL[((n - 1) % 8) + 1]; const stripe = n > 8;
  const tex = T.draw('ball' + n, 32, 16, (c, W, H) => {
    c.fillStyle = stripe ? '#f0ede4' : base; c.fillRect(0, 0, W, H);
    if (stripe) { c.fillStyle = base; c.fillRect(0, H * 0.28, W, H * 0.44); }
    if (n > 0) { c.fillStyle = '#f0ede4'; c.beginPath(); c.arc(W * 0.25, H / 2, 3.2, 0, Math.PI * 2); c.fill(); c.fillStyle = '#111'; c.font = '5px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(n), W * 0.25, H / 2 + 0.5); }
  }, { repeat: false });
  const m = mesh(new THREE.SphereGeometry(r, 12, 8), { map: tex, spec: 0.9, specPow: 40, env: ENV(), envStr: 0.25, affine: 0.5 }, { y: r, name: 'ball' + n });
  const g = new THREE.Group(); g.name = 'poolBall' + n; g.add(m); g.add(blobShadow(r * 3, r * 3, { strength: 0.5, inner: 0.2 })); return g;
}

/** Pool table: felt bed, cushions, wooden rails, legs. Bed surface at h. */
export function poolTable({ w = 2.3, d = 1.3, h = 0.8, felt = '#1d6a3a', wood = null } = {}) {
  const g = new THREE.Group(); g.name = 'poolTable';
  const woodTex = wood || T.wood('#5a3018', '#3a1c0c', 3, 64, 31);
  g.add(mesh(box(w, 0.02, d, { mpr: 0.5 }), { map: T.noise(felt, 0.08, 32, 4), affine: 0.4 }, { y: h - 0.01, name: 'pool_felt' }));
  const rail = 0.12, rh = 0.05;
  for (const s of [-1, 1]) {
    g.add(mesh(box(w + rail * 2, rh, rail, { mpr: 0.6 }), { map: woodTex, spec: 0.3 }, { y: h + rh / 2 - 0.01, z: s * (d / 2 + rail / 2), name: 'pool_rail' }));
    g.add(mesh(box(rail, rh, d, { mpr: 0.6 }), { map: woodTex, spec: 0.3 }, { x: s * (w / 2 + rail / 2), y: h + rh / 2 - 0.01, name: 'pool_rail' }));
    g.add(mesh(box(w, 0.03, 0.03), { color: felt }, { y: h + 0.015, z: s * (d / 2 - 0.015), name: 'pool_cushion' }));
    g.add(mesh(box(0.03, 0.03, d), { color: felt }, { x: s * (w / 2 - 0.015), y: h + 0.015, name: 'pool_cushion' }));
  }
  g.add(mesh(heightAO(box(w + 0.1, 0.22, d + 0.1, { base: true, mpr: 0.6 }), { y0: 0, y1: 0.22, min: 0.6 }), { map: woodTex, vcol: true }, { y: h - 0.24, name: 'pool_apron' }));
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(mesh(cyl(0.07, 0.09, h - 0.24, 8, { mpr: 0.4 }), { map: woodTex }, { x: sx * (w / 2 - 0.1), z: sz * (d / 2 - 0.1), name: 'pool_leg' }));
  for (const [x, z] of [[-1, -1], [0, -1], [1, -1], [-1, 1], [0, 1], [1, 1]]) g.add(mesh(new THREE.CircleGeometry(0.05, 8).rotateX(-Math.PI / 2), decal(ps1({ color: 0x050505 })), { x: x * (w / 2 - 0.03), y: h + 0.001, z: z * (d / 2 - 0.03), name: 'pool_pocket' }));
  g.add(blobShadow(w * 1.2, d * 1.3, { strength: 0.6, inner: 0.55 }));
  g.userData.bedY = h;
  return g;
}

/** Microwave oven. Faces +Z. opts: on (interior light + turntable rotates via userData.update), door texture. */
export function microwave({ on = true } = {}) {
  const g = new THREE.Group(); g.name = 'microwave';
  const W = 0.5, H = 0.29, D = 0.38;
  const shell = { map: T.metal('#3c3c40', 12, 32, 0.05), spec: 0.4, specPow: 18 };
  // shell as 5 slabs so the cavity is actually hollow
  g.add(mesh(box(W, 0.02, D, { base: true }), shell, { name: 'mw_bottom' }), mesh(box(W, 0.02, D, { base: true }), shell, { y: H - 0.02, name: 'mw_top' }));
  g.add(mesh(box(0.02, H, D, { base: true }), shell, { x: -W / 2 + 0.01, name: 'mw_side' }), mesh(box(0.02, H, D, { base: true }), shell, { x: W / 2 - 0.01, name: 'mw_side' }));
  g.add(mesh(box(W, H, 0.02, { base: true }), shell, { z: -D / 2 + 0.01, name: 'mw_back' }));
  // interior: bright reflective cavity with a speckled pattern
  const cavTex = T.draw('mwcav', 32, 32, (c, w, h) => { c.fillStyle = '#b8b2a4'; c.fillRect(0, 0, w, h); const r = new RNG(9); for (let i = 0; i < 90; i++) { c.fillStyle = r.chance(0.5) ? '#d8d2c4' : '#8a8478'; c.fillRect(r.int(0, w), r.int(0, h), 1, 1); } });
  const cw = 0.33, ch = H - 0.05, cx = -W / 2 + 0.02 + cw / 2 + 0.01;
  const cav = { map: cavTex, color: on ? 0xfff0c8 : 0x6a6660, lit: !on, emFog: 1 };
  g.add(mesh(new THREE.PlaneGeometry(cw, ch), cav, { x: cx, y: 0.025 + ch / 2, z: -D / 2 + 0.03, name: 'mw_cav_back' }));
  g.add(mesh(new THREE.PlaneGeometry(D - 0.06, ch), cav, { x: cx - cw / 2, y: 0.025 + ch / 2, z: 0, ry: Math.PI / 2, name: 'mw_cav_l' }));
  g.add(mesh(new THREE.PlaneGeometry(D - 0.06, ch), cav, { x: cx + cw / 2, y: 0.025 + ch / 2, z: 0, ry: -Math.PI / 2, name: 'mw_cav_r' }));
  g.add(mesh(new THREE.PlaneGeometry(cw, D - 0.06).rotateX(Math.PI / 2), cav, { x: cx, y: 0.025 + ch, z: 0, name: 'mw_cav_top' }));
  g.add(mesh(new THREE.PlaneGeometry(cw, D - 0.06).rotateX(-Math.PI / 2), cav, { x: cx, y: 0.022, z: 0, name: 'mw_cav_floor' }));
  const plate = new THREE.Group(); plate.name = 'mw_plate'; plate.position.set(cx, 0.03, 0);
  plate.add(mesh(cyl(0.13, 0.12, 0.008, 16), { color: 0xe8e8e0, spec: 0.8, env: T.envSoftbox('studio'), envStr: 0.3, lit: true }, { name: 'mw_glass_plate' }));
  g.add(plate); g.userData.plate = plate;
  // door: frame + mesh-screen window (alpha-dotted) so interior is visible
  const doorMat = { map: T.metal('#2a2a2e', 13, 32, 0.03), spec: 0.3 };
  const dz = D / 2;
  g.add(mesh(box(0.37, 0.03, 0.02), doorMat, { x: cx, y: 0.02, z: dz, name: 'mw_door' }), mesh(box(0.37, 0.03, 0.02), doorMat, { x: cx, y: H - 0.02, z: dz, name: 'mw_door' }));
  g.add(mesh(box(0.03, H, 0.02, { base: true }), doorMat, { x: cx - 0.17, z: dz, name: 'mw_door' }), mesh(box(0.03, H, 0.02, { base: true }), doorMat, { x: cx + 0.17, z: dz, name: 'mw_door' }));
  const screen = T.draw('mwscreen', 32, 32, (c, w, h) => { c.clearRect(0, 0, w, h); c.fillStyle = '#101010'; for (let y = 0; y < h; y += 2) for (let x = (y / 2) % 2; x < w; x += 2) c.fillRect(x, y, 1, 1); });
  g.add(mesh(new THREE.PlaneGeometry(0.31, H - 0.06), { map: screen, alphaTest: 0.5, lit: false, uvScale: [5, 5] }, { x: cx, y: H / 2, z: dz + 0.002, name: 'mw_screen' }));
  // control panel
  const px = W / 2 - 0.08;
  g.add(mesh(box(0.13, H - 0.02, 0.02, { base: true }), { color: 0x2a2a2e, spec: 0.3 }, { x: px, y: 0.01, z: dz, name: 'mw_panel' }));
  const lcd = T.draw('mwlcd', 32, 16, (c, w, h) => { c.fillStyle = '#081018'; c.fillRect(0, 0, w, h); c.fillStyle = '#4ad0ff'; c.font = 'bold 9px monospace'; c.fillText('0:42', 3, 12); });
  g.add(mesh(new THREE.PlaneGeometry(0.08, 0.035), { map: lcd, lit: false, emissive: 0x0a1a24 }, { x: px, y: H - 0.05, z: dz + 0.011, name: 'mw_lcd' }));
  for (let i = 0; i < 6; i++) g.add(mesh(box(0.06, 0.012, 0.006), { color: [0x777777, 0x777777, 0x777777, 0x2a8a8a, 0x2a8a3a, 0xc2601a][i] }, { x: px, y: H - 0.1 - i * 0.022, z: dz + 0.012, name: 'mw_button' }));
  g.add(blobShadow(0.65, 0.5, { strength: 0.6, inner: 0.5 }));
  if (on) { g.userData.lightPos = new THREE.Vector3(cx, 0.15, 0.05); }
  g.userData.update = (t) => { plate.rotation.y = t * 0.6; };
  return g;
}

/** Kitchen counter run: cabinets with doors + tiled top. Faces +Z. Top at h. */
export function kitchenCounter({ w = 2, h = 0.9, d = 0.62, tile = null, wood = null } = {}) {
  const g = new THREE.Group(); g.name = 'kitchenCounter';
  const woodTex = wood || T.wood('#7a4a26', '#5a3218', 2, 64, 41);
  g.add(mesh(heightAO(box(w, h - 0.04, d - 0.04, { base: true, mpr: 0.8 }), { y0: 0, y1: 0.3, min: 0.5 }), { map: woodTex, vcol: true }, { name: 'kc_body' }));
  const tileTex = tile || T.tiles('#e6e0d2', '#dcd6c8', '#8a8478', 4, 64, 12, 0.12);
  g.add(mesh(box(w + 0.02, 0.04, d, { base: true, mpr: 0.6 }), { map: tileTex, spec: 0.35 }, { y: h - 0.04, z: 0.01, name: 'kc_top' }));
  const nd = Math.max(1, Math.round(w / 0.5)); const dw = w / nd;
  for (let i = 0; i < nd; i++) {
    const x = -w / 2 + dw * (i + 0.5);
    g.add(mesh(box(dw - 0.02, h - 0.16, 0.02, { base: true, mpr: 0.8 }), { map: woodTex, spec: 0.15 }, { x, y: 0.1, z: d / 2 - 0.01, name: 'kc_door' }));
    g.add(mesh(box(0.012, 0.09, 0.02), { color: 0xa8a8b0, spec: 0.8, env: T.envSoftbox('studio'), envStr: 0.4 }, { x: x + (i % 2 ? -1 : 1) * (dw / 2 - 0.06), y: h - 0.2, z: d / 2 + 0.01, name: 'kc_handle' }));
  }
  g.add(mesh(box(w, 0.1, 0.02, { base: true }), { color: 0x151210 }, { z: d / 2 - 0.06, name: 'kc_kick' }));
  g.userData.topY = h;
  return g;
}
