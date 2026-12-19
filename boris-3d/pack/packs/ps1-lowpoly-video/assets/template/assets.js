import { THREE, mat, mesh, grp, box, geo, canvasTex, drawText, textWidth, rng, textSign, setCol, clamp } from './engine.js';

// ---------------------------------------------------------------- textures (cached per build)
let cache = {};
export function resetCache() { cache = {}; }
const cached = (k, f) => cache[k] || (cache[k] = f());

export const tex = {
  carpet: () => cached('carpet', () => canvasTex(64, 64, (x) => {
    const r = rng(5);
    x.fillStyle = '#4a0c18'; x.fillRect(0, 0, 64, 64);
    for (let i = 0; i < 260; i++) { x.fillStyle = r() < 0.5 ? '#560f1e' : '#3e0914'; x.fillRect(r() * 64 | 0, r() * 64 | 0, 1, 1); }
    const dia = (cx, cy, s, c) => { x.fillStyle = c; for (let j = -s; j <= s; j++) { const w = s - Math.abs(j); x.fillRect(cx - w, cy + j, w * 2 + 1, 1); } };
    for (const [cx, cy] of [[16, 16], [48, 48]]) { dia(cx, cy, 9, '#c89a2a'); dia(cx, cy, 7, '#1a4a50'); dia(cx, cy, 4, '#e0b040'); dia(cx, cy, 2, '#8a1020'); }
    for (const [cx, cy] of [[48, 16], [16, 48]]) { dia(cx, cy, 5, '#1f6a6a'); dia(cx, cy, 3, '#c89a2a'); x.fillStyle = '#e8c050'; x.fillRect(cx, cy, 1, 1); }
    x.fillStyle = '#c89a2a'; for (let i = 0; i < 64; i += 4) { x.fillRect(i, 0, 2, 1); x.fillRect(0, i, 1, 2); x.fillRect(i, 32, 2, 1); x.fillRect(32, i, 1, 2); }
  }, { mip: true })),
  felt: () => cached('felt', () => canvasTex(32, 32, (x) => { const r = rng(9); x.fillStyle = '#0d6a35'; x.fillRect(0, 0, 32, 32); for (let i = 0; i < 120; i++) { x.fillStyle = r() < 0.5 ? '#0f7a3c' : '#0b5c2e'; x.fillRect(r() * 32 | 0, r() * 32 | 0, 1, 1); } }, { mip: true })),
  wood: (c1 = '#6a3a1c', c2 = '#5a2e14') => cached('wood' + c1, () => canvasTex(32, 32, (x) => { const r = rng(3); x.fillStyle = c1; x.fillRect(0, 0, 32, 32); for (let i = 0; i < 32; i += 1) { if (r() < 0.35) { x.fillStyle = c2; x.fillRect(0, i, 32, 1); } } for (let i = 0; i < 40; i++) { x.fillStyle = c2; x.fillRect(r() * 32 | 0, r() * 32 | 0, 3, 1); } x.fillStyle = '#00000040'; x.fillRect(0, 0, 1, 32); x.fillRect(16, 0, 1, 32); }, { mip: true })),
  planks: () => cached('planks', () => canvasTex(64, 64, (x) => { const r = rng(4); for (let j = 0; j < 8; j++) { const c = ['#7a4a26', '#6e4020', '#83512a'][j % 3]; x.fillStyle = c; x.fillRect(0, j * 8, 64, 8); x.fillStyle = '#3a2010'; x.fillRect(0, j * 8 + 7, 64, 1); const o = (r() * 64) | 0; x.fillRect(o, j * 8, 1, 7); for (let i = 0; i < 6; i++) { x.fillStyle = '#5a3418'; x.fillRect(r() * 64 | 0, j * 8 + (r() * 6 | 0), 4, 1); } } }, { mip: true })),
  wallpaper: (base = '#3a0a14', stripe = '#5a1420', gold = '#a07a28') => cached('wp' + base, () => canvasTex(32, 64, (x) => {
    x.fillStyle = base; x.fillRect(0, 0, 32, 64); x.fillStyle = stripe; x.fillRect(0, 0, 10, 64); x.fillRect(22, 0, 10, 64);
    x.fillStyle = gold; x.fillRect(10, 0, 1, 64); x.fillRect(21, 0, 1, 64);
    for (let j = 4; j < 64; j += 16) { x.fillRect(15, j, 2, 2); x.fillRect(14, j + 2, 4, 2); x.fillRect(15, j + 4, 2, 2); x.fillRect(4, j + 8, 2, 2); x.fillRect(26, j + 8, 2, 2); }
  }, { mip: true })),
  panel: () => cached('panel', () => canvasTex(32, 32, (x) => { x.fillStyle = '#243a2a'; x.fillRect(0, 0, 32, 32); x.fillStyle = '#1a2a1e'; x.fillRect(2, 2, 28, 28); x.fillStyle = '#2e4a36'; x.fillRect(3, 3, 26, 1); x.fillRect(3, 3, 1, 26); x.fillStyle = '#10180f'; x.fillRect(3, 28, 26, 1); x.fillRect(28, 3, 1, 26); }, { mip: true })),
  tiles: (a = '#d8d0c0', b = '#b8b0a0') => cached('tiles' + a, () => canvasTex(32, 32, (x) => { for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { x.fillStyle = (i + j) % 2 ? a : b; x.fillRect(i * 8, j * 8, 8, 8); } }, { mip: true })),
  reel: () => cached('reel', () => canvasTex(32, 160, (x) => {
    x.fillStyle = '#f4f0e0'; x.fillRect(0, 0, 32, 160);
    const cell = (j, f) => { const y = j * 32; x.fillStyle = '#d8d0b8'; x.fillRect(0, y, 32, 1); f(y); };
    cell(0, (y) => drawText(x, '7', 16, y + 6, 3, '#d01818', 'center'));
    cell(1, (y) => { x.fillStyle = '#c01020'; x.fillRect(8, y + 16, 7, 7); x.fillRect(17, y + 18, 7, 7); x.fillStyle = '#208020'; x.fillRect(14, y + 6, 2, 10); x.fillRect(16, y + 6, 6, 2); x.fillRect(20, y + 8, 2, 10); });
    cell(2, (y) => { x.fillStyle = '#111'; x.fillRect(3, y + 10, 26, 12); drawText(x, 'BAR', 16, y + 12, 1, '#fff', 'center'); });
    cell(3, (y) => { x.fillStyle = '#e0b020'; x.fillRect(11, y + 6, 10, 4); x.fillRect(9, y + 10, 14, 10); x.fillRect(7, y + 20, 18, 4); x.fillStyle = '#a07010'; x.fillRect(14, y + 24, 4, 3); });
    cell(4, (y) => drawText(x, '$', 16, y + 6, 3, '#10901a', 'center'));
  })),
  bill: () => cached('bill', () => canvasTex(64, 32, (x) => {
    x.fillStyle = '#9ac890'; x.fillRect(0, 0, 64, 32); x.fillStyle = '#4a8a48'; x.fillRect(1, 1, 62, 30); x.fillStyle = '#b8dcaa'; x.fillRect(3, 3, 58, 26);
    x.fillStyle = '#6aa864'; x.fillRect(24, 6, 16, 20); x.fillStyle = '#3a6a38'; x.fillRect(28, 9, 8, 8); x.fillRect(26, 17, 12, 7);
    drawText(x, '100', 5, 5, 1, '#2a5a28'); drawText(x, '100', 59, 21, 1, '#2a5a28', 'right'); drawText(x, '$', 9, 15, 1, '#2a5a28');
  })),
  chipFace: (c) => cached('chip' + c, () => canvasTex(32, 32, (x) => {
    x.fillStyle = c; x.beginPath(); x.fillRect(0, 0, 32, 32);
    x.fillStyle = '#ffffff'; for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; x.save(); x.translate(16 + Math.cos(a) * 13, 16 + Math.sin(a) * 13); x.rotate(a); x.fillRect(-2, -3, 4, 6); x.restore(); }
    x.fillStyle = '#ffffff'; for (let i = 0; i < 40; i++) { const a = i / 40 * Math.PI * 2; x.fillRect(16 + Math.cos(a) * 8 | 0, 16 + Math.sin(a) * 8 | 0, 1, 1); }
  })),
  chipSide: (c) => cached('chips' + c, () => canvasTex(32, 4, (x) => { x.fillStyle = c; x.fillRect(0, 0, 32, 4); x.fillStyle = '#fff'; for (let i = 0; i < 32; i += 8) x.fillRect(i, 0, 3, 4); })),
  clock: () => cached('clock', () => canvasTex(64, 64, (x) => {
    x.fillStyle = '#f8f2e0'; x.fillRect(0, 0, 64, 64);
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; const px = 32 + Math.sin(a) * 25, py = 32 - Math.cos(a) * 25; x.fillStyle = '#222'; x.fillRect(px - 1 | 0, py - 1 | 0, i % 3 ? 2 : 3, i % 3 ? 2 : 4); }
    drawText(x, '12', 32, 9, 1, '#222', 'center'); drawText(x, '6', 32, 48, 1, '#222', 'center'); drawText(x, '3', 50, 29, 1, '#222', 'center'); drawText(x, '9', 14, 29, 1, '#222', 'center');
  }, { clamp: true })),
  roulette: () => cached('roul', () => canvasTex(64, 64, (x) => {
    x.fillStyle = '#5a3016'; x.fillRect(0, 0, 64, 64);
    for (let i = 0; i < 37; i++) {
      const a0 = i / 37 * Math.PI * 2, a1 = (i + 1) / 37 * Math.PI * 2; x.fillStyle = i === 0 ? '#10a040' : i % 2 ? '#c81818' : '#151515';
      x.beginPath(); x.moveTo(32 + Math.cos(a0) * 16, 32 + Math.sin(a0) * 16); x.lineTo(32 + Math.cos(a0) * 30, 32 + Math.sin(a0) * 30); x.lineTo(32 + Math.cos(a1) * 30, 32 + Math.sin(a1) * 30); x.lineTo(32 + Math.cos(a1) * 16, 32 + Math.sin(a1) * 16); x.fill();
    }
    x.fillStyle = '#c8a040'; x.beginPath(); x.arc(32, 32, 15, 0, 7); x.fill(); x.fillStyle = '#6a3a18'; x.beginPath(); x.arc(32, 32, 11, 0, 7); x.fill(); x.fillStyle = '#e0c060'; x.fillRect(30, 20, 4, 24); x.fillRect(20, 30, 24, 4);
  }, { clamp: true })),
  cityNight: () => cached('city', () => canvasTex(64, 64, (x) => {
    const r = rng(21); const g = x.createLinearGradient(0, 0, 0, 64); g.addColorStop(0, '#060818'); g.addColorStop(1, '#2a1840'); x.fillStyle = g; x.fillRect(0, 0, 64, 64);
    for (let i = 0; i < 30; i++) { x.fillStyle = '#fff'; x.fillRect(r() * 64 | 0, r() * 25 | 0, 1, 1); }
    let bx = 0; while (bx < 64) { const w = 5 + (r() * 9 | 0), h = 18 + (r() * 36 | 0); x.fillStyle = r() < 0.5 ? '#10121e' : '#181a2a'; x.fillRect(bx, 64 - h, w, h); for (let yy = 64 - h + 2; yy < 62; yy += 3) for (let xx = bx + 1; xx < bx + w - 1; xx += 2) if (r() < 0.4) { x.fillStyle = r() < 0.7 ? '#ffd870' : '#8ad0ff'; x.fillRect(xx, yy, 1, 1); } bx += w + 1; }
  })),
  daySky: () => cached('day', () => canvasTex(32, 32, (x) => { const g = x.createLinearGradient(0, 0, 0, 32); g.addColorStop(0, '#5ab0ff'); g.addColorStop(1, '#c8ecff'); x.fillStyle = g; x.fillRect(0, 0, 32, 32); x.fillStyle = '#fff'; x.fillRect(4, 8, 10, 3); x.fillRect(6, 6, 6, 2); x.fillRect(18, 16, 9, 3); x.fillRect(20, 14, 4, 2); x.fillStyle = '#ffe860'; x.fillRect(24, 3, 5, 5); x.fillStyle = '#6ab050'; x.fillRect(0, 27, 32, 5); x.fillStyle = '#4a9040'; x.fillRect(3, 24, 6, 4); x.fillRect(20, 25, 8, 3); })),
  building: (seed = 1, lit = 0.5, col = '#2a2438') => cached('bld' + seed + col, () => canvasTex(32, 64, (x) => { const r = rng(seed); x.fillStyle = col; x.fillRect(0, 0, 32, 64); for (let j = 2; j < 62; j += 5) for (let i = 2; i < 30; i += 5) { x.fillStyle = r() < lit ? (r() < 0.8 ? '#ffd070' : '#90d0ff') : '#141020'; x.fillRect(i, j, 3, 3); } }, { mip: true })),
  gold: () => cached('gold', () => canvasTex(32, 32, (x) => { const r = rng(8); for (let j = 0; j < 32; j++) { x.fillStyle = `rgb(${200 + (Math.sin(j * 0.6) * 40 | 0)},${150 + (Math.sin(j * 0.6) * 35 | 0)},40)`; x.fillRect(0, j, 32, 1); } for (let i = 0; i < 20; i++) { x.fillStyle = '#fff8c0'; x.fillRect(r() * 32 | 0, r() * 32 | 0, 1, 1); } })),
  paycheck: () => cached('pay', () => canvasTex(96, 48, (x) => {
    x.fillStyle = '#e8f0e0'; x.fillRect(0, 0, 96, 48); x.fillStyle = '#b8d0b0'; for (let i = 0; i < 96; i += 4) x.fillRect(i, 0, 2, 48); x.fillStyle = '#e8f0e0cc'; x.fillRect(3, 3, 90, 42);
    drawText(x, 'PAYCHECK', 5, 5, 1, '#1a3a6a'); drawText(x, '$3,200.00', 91, 20, 1, '#111', 'right'); x.fillStyle = '#111'; x.fillRect(5, 30, 50, 1); x.fillRect(60, 40, 30, 1);
    drawText(x, 'PAY TO: YOU', 5, 20, 1, '#333'); x.fillStyle = '#1a3a6a'; x.fillRect(62, 34, 3, 5); x.fillRect(66, 36, 8, 2); x.fillRect(75, 33, 5, 6);
  })),
  vip: () => cached('vip', () => canvasTex(128, 80, (x) => {
    for (let j = 0; j < 80; j++) { const k = Math.sin(j * 0.09 + 0.5); x.fillStyle = `rgb(${210 + k * 35 | 0},${160 + k * 40 | 0},${40 + k * 25 | 0})`; x.fillRect(0, j, 128, 1); }
    x.fillStyle = '#fff4b0'; for (let i = 0; i < 128; i += 2) x.fillRect(i, (i * 0.5 + 10) % 80 | 0, 2, 1);
    x.fillStyle = '#7a5010'; x.fillRect(0, 0, 128, 3); x.fillRect(0, 77, 128, 3); x.fillRect(0, 0, 3, 80); x.fillRect(125, 0, 3, 80);
    drawText(x, 'VIP', 64, 16, 5, '#5a3408', 'center'); drawText(x, 'VIP', 63, 15, 5, '#fff6d0', 'center');
    drawText(x, 'LOYALTY CARD', 64, 58, 1, '#3a2006', 'center');
    x.fillStyle = '#d8d8d0'; x.fillRect(10, 22, 14, 11); x.fillStyle = '#a8a898'; x.fillRect(10, 27, 14, 1); x.fillRect(16, 22, 1, 11);
    drawText(x, '**** 0777', 64, 68, 1, '#5a3408', 'center');
  })),
  cardBack: () => cached('cardb', () => canvasTex(32, 20, (x) => { x.fillStyle = '#1a1a1a'; x.fillRect(0, 0, 32, 20); x.fillStyle = '#c8a040'; x.fillRect(0, 8, 32, 3); })),
  exit: () => cached('exit', () => canvasTex(48, 16, (x) => { x.fillStyle = '#0a3a14'; x.fillRect(0, 0, 48, 16); drawText(x, 'EXIT', 24, 4, 1, '#60ff80', 'center'); x.fillStyle = '#60ff80'; x.fillRect(38, 7, 6, 1); x.fillRect(42, 5, 1, 5); x.fillRect(43, 6, 1, 3); })),
  stars: () => cached('stars', () => canvasTex(128, 64, (x) => { const r = rng(77); x.fillStyle = '#000'; x.fillRect(0, 0, 128, 64); for (let i = 0; i < 120; i++) { x.fillStyle = r() < 0.8 ? '#ffffff' : '#ffe0a0'; x.fillRect(r() * 128 | 0, r() * 64 | 0, 1, 1); } })),
  note: () => cached('note', () => canvasTex(16, 16, (x) => { x.fillStyle = '#fff'; x.fillRect(4, 10, 5, 4); x.fillRect(8, 2, 1, 10); x.fillRect(9, 2, 4, 2); x.fillRect(12, 4, 1, 2); })),
  note2: () => cached('note2', () => canvasTex(16, 16, (x) => { x.fillStyle = '#fff'; x.fillRect(1, 11, 5, 4); x.fillRect(9, 9, 5, 4); x.fillRect(5, 2, 1, 11); x.fillRect(13, 1, 1, 10); x.fillRect(5, 1, 9, 3); })),
  heart: () => cached('heart', () => canvasTex(16, 16, (x) => { const b = ['..##...##..', '.####.####.', '###########', '###########', '.#########.', '..#######..', '...#####...', '....###....', '.....#.....']; x.fillStyle = '#ff2a5a'; b.forEach((r, j) => r.split('').forEach((c, i) => { if (c === '#') x.fillRect(i + 2, j + 3, 1, 1); })); x.fillStyle = '#ffb0c0'; x.fillRect(4, 5, 2, 1); })),
  sparkle: () => cached('spark', () => canvasTex(16, 16, (x) => { x.fillStyle = '#fff'; x.fillRect(7, 1, 2, 14); x.fillRect(1, 7, 14, 2); x.fillRect(5, 5, 6, 6); x.fillStyle = '#fff8a0'; x.fillRect(6, 6, 4, 4); })),
  qmark: () => cached('qm', () => canvasTex(16, 16, (x) => { drawText(x, '?', 3, 1, 2, '#000'); drawText(x, '?', 2, 0, 2, '#ffe040'); })),
  steak: () => cached('steak', () => canvasTex(32, 32, (x) => { x.fillStyle = '#6a2a14'; x.fillRect(4, 8, 24, 16); x.fillStyle = '#8a3a1c'; for (let i = 4; i < 28; i += 5) x.fillRect(i, 8, 2, 16); x.fillStyle = '#f0e0c0'; x.fillRect(20, 10, 6, 4); x.fillStyle = '#30a030'; x.fillRect(6, 24, 6, 3); })),
};

// ---------------------------------------------------------------- props
export function chip(color = '#c01818', r = 0.12, h = 0.028) {
  const side = mat(0xffffff, { map: tex.chipSide(color) });
  const face = mat(0xffffff, { map: tex.chipFace(color) });
  const g = new THREE.CylinderGeometry(r, r, h, 12, 1);
  const m = new THREE.Mesh(g, [side, face, face]);
  return m;
}
export const CHIP_COLS = ['#c01818', '#1840c0', '#18a040', '#151515', '#e0e0e0', '#8a18b0', '#e08010'];
export function chipStack(parent, n, color, x = 0, y = 0, z = 0, r = 0.12, seed = 1) {
  const g = grp(parent, x, y, z); const rr = rng(seed); const h = 0.028;
  for (let i = 0; i < n; i++) { const c = chip(color, r, h); c.position.set((rr() - 0.5) * 0.012, h / 2 + i * h, (rr() - 0.5) * 0.012); c.rotation.y = rr() * 6; g.add(c); }
  return g;
}
export function bill(parent, x = 0, y = 0, z = 0, s = 1) {
  const m = mesh(geo.box(0.32 * s, 0.004, 0.15 * s), [mat(0x7ab070), mat(0x7ab070), mat(0xffffff, { map: tex.bill() }), mat(0xffffff, { map: tex.bill() }), mat(0x7ab070), mat(0x7ab070)], x, y, z, parent);
  // fix UV orientation on top face
  return m;
}
export function cashStack(parent, n, x = 0, y = 0, z = 0) {
  const g = grp(parent, x, y, z);
  const top = mat(0xffffff, { map: tex.bill() }), side = mat(0x88b880);
  const sideTex = canvasTex(8, 8, (c) => { for (let j = 0; j < 8; j++) { c.fillStyle = j % 2 ? '#c8e0c0' : '#6a9a60'; c.fillRect(0, j, 8, 1); } });
  const sm = mat(0xffffff, { map: sideTex });
  const h = n * 0.006;
  const m = mesh(geo.box(0.32, h, 0.15), [sm, sm, top, top, sm, sm], 0, h / 2, 0, g);
  const band = box(g, 0.06, h + 0.004, 0.152, 0xe8d8a0, 0, h / 2, 0);
  return g;
}

export function slotMachine(o = {}) {
  const g = new THREE.Group();
  const body = o.color ?? 0x8a1020, trim = o.trim ?? 0xd8b040;
  const mB = mat(body), mT = mat(trim), mD = mat(0x181018);
  box(g, 0.82, 0.9, 0.62, mB, 0, 0.45, 0);
  box(g, 0.86, 0.04, 0.66, mT, 0, 0.9, 0);
  // console shelf with buttons
  const shelf = box(g, 0.82, 0.08, 0.3, mD, 0, 0.95, 0.24); shelf.rotation.x = 0.25;
  const bcols = [0xff3030, 0xffd020, 0x30ff60, 0x3080ff];
  const buttons = bcols.map((c, i) => box(g, 0.1, 0.04, 0.07, mat(c, { unlit: true }), -0.27 + i * 0.18, 1.0, 0.26));
  // upper cabinet
  box(g, 0.82, 0.8, 0.5, mB, 0, 1.38, -0.04);
  box(g, 0.72, 0.5, 0.02, mD, 0, 1.36, 0.215);
  const reels = [];
  for (let i = 0; i < 3; i++) {
    const m = mat(0xffffff, { map: tex.reel(), rep: [1, 0.6], unlit: true, fogAmt: 0.6 });
    m.uniforms.uUvOff.value.y = 0.6 - ((i * 2 + (o.seed ?? 0)) % 5) * 0.2;
    mesh(geo.plane(0.2, 0.38), m, -0.23 + i * 0.23, 1.36, 0.227, g);
    reels.push(m);
  }
  box(g, 0.74, 0.02, 0.03, mT, 0, 1.12, 0.22); box(g, 0.74, 0.02, 0.03, mT, 0, 1.6, 0.22);
  const pl = box(g, 0.74, 0.012, 0.012, mat(0xff2020, { unlit: true }), 0, 1.36, 0.235);
  // top sign
  const label = o.label ?? '777';
  const signTex = canvasTex(64, 24, (x) => { x.fillStyle = o.signBg ?? '#200818'; x.fillRect(0, 0, 64, 24); x.fillStyle = '#ffd040'; x.fillRect(0, 0, 64, 2); x.fillRect(0, 22, 64, 2); drawText(x, label, 32, 6, label.length > 5 ? 1 : 2, o.signCol ?? '#ffe060', 'center'); }, { clamp: true });
  const signM = mat(0xffffff, { map: signTex, unlit: true, fogAmt: 0.5 });
  box(g, 0.86, 0.36, 0.52, mB, 0, 1.97, -0.04);
  mesh(geo.plane(0.8, 0.3), signM, 0, 1.97, 0.225, g);
  const bulbs = [];
  for (let i = 0; i < 7; i++) { const bm = mat(0xffe080, { unlit: true }); mesh(geo.sph(0.035, 5, 4), bm, -0.36 + i * 0.12, 2.19, 0.18, g); bulbs.push(bm); }
  // lever
  const lever = grp(g, 0.44, 1.2, 0.05);
  box(lever, 0.05, 0.12, 0.12, mT, 0, 0, 0);
  const arm = grp(lever, 0.04, 0, 0);
  mesh(geo.cyl(0.018, 0.018, 0.45, 5), mat(0xc0c0c8), 0, 0.22, 0, arm);
  mesh(geo.sph(0.06, 6, 5), mat(0xe01818), 0, 0.46, 0, arm);
  // coin tray
  box(g, 0.5, 0.08, 0.12, mat(0x909098), 0, 0.3, 0.33);
  return { g, reels, bulbs, arm, signM, buttons, payline: pl, update(t, spin = 0, idle = true) {
    bulbs.forEach((b, i) => setCol(b, ((Math.floor(t * 5) + i) % 3 === 0) ? 0xfff0a0 : 0x906020));
  } };
}
export function setReel(m, sym, spinPhase = 0) { m.uniforms.uUvOff.value.y = 0.6 - sym * 0.2 + spinPhase; }

export function stool(parent, x, z, color = 0x8a1020) {
  const g = grp(parent, x, 0, z);
  mesh(geo.cyl(0.035, 0.035, 0.62, 5), mat(0x707078), 0, 0.31, 0, g);
  mesh(geo.cyl(0.2, 0.22, 0.03, 6), mat(0x404048), 0, 0.02, 0, g);
  mesh(geo.cyl(0.22, 0.2, 0.1, 8), mat(color), 0, 0.66, 0, g);
  mesh(geo.torus(0.16, 0.012, 3, 8), mat(0x909098), 0, 0.3, 0, g).rotation.x = Math.PI / 2;
  return g;
}

export function clockMesh(parent, x, y, z, r = 0.35) {
  const g = grp(parent, x, y, z);
  const rim = mesh(geo.cyl(r + 0.04, r + 0.04, 0.08, 12), mat(0x3a2414), 0, 0, 0, g); rim.rotation.x = Math.PI / 2;
  const face = mesh(new THREE.CircleGeometry(r, 12), mat(0xffffff, { map: tex.clock() }), 0, 0, 0.045, g);
  const hh = grp(g, 0, 0, 0.05), mh = grp(g, 0, 0, 0.055);
  box(hh, 0.035, r * 0.5, 0.01, 0x111111, 0, r * 0.22, 0);
  box(mh, 0.025, r * 0.8, 0.01, 0x111111, 0, r * 0.37, 0);
  box(g, 0.05, 0.05, 0.02, 0xc02020, 0, 0, 0.065);
  return { g, hh, mh, set(hours) { hh.rotation.z = -hours / 12 * Math.PI * 2; mh.rotation.z = -hours * Math.PI * 2; } };
}

export function cocktail(parent, x = 0, y = 0, z = 0, s = 1, col = 0x40c8ff) {
  const g = grp(parent, x, y, z); g.scale.setScalar(s);
  mesh(geo.cyl(0.045, 0.045, 0.01, 8), mat(0xd0e8f0), 0, 0.005, 0, g);
  mesh(geo.cyl(0.008, 0.008, 0.1, 4), mat(0xd0e8f0), 0, 0.06, 0, g);
  mesh(geo.cone(0.08, 0.09, 8), mat(0xc8e8ff, { opacity: 0.55 }), 0, 0.15, 0, g).rotation.x = Math.PI;
  mesh(geo.cone(0.068, 0.075, 8), mat(col, { emissive: new THREE.Color(col).multiplyScalar(0.25) }), 0, 0.158, 0, g).rotation.x = Math.PI;
  mesh(geo.sph(0.02, 5, 4), mat(0x60c020), 0.03, 0.2, 0, g);
  const umb = mesh(geo.cone(0.07, 0.03, 6), mat(0xff40a0), -0.03, 0.26, 0, g); umb.rotation.z = 0.4;
  mesh(geo.cyl(0.004, 0.004, 0.12, 3), mat(0xffffff), -0.01, 0.22, 0, g).rotation.z = 0.4;
  return g;
}

export function table(parent, x, z, w = 2.2, d = 1.2, feltCol) {
  const g = grp(parent, x, 0, z);
  const felt = mat(0xffffff, { map: tex.felt(), rep: [3, 2] });
  box(g, w, 0.08, d, felt, 0, 0.9, 0);
  const rim = mat(0x4a2410);
  box(g, w + 0.16, 0.1, 0.1, rim, 0, 0.92, d / 2 + 0.05); box(g, w + 0.16, 0.1, 0.1, rim, 0, 0.92, -d / 2 - 0.05);
  box(g, 0.1, 0.1, d, rim, w / 2 + 0.05, 0.92, 0); box(g, 0.1, 0.1, d, rim, -w / 2 - 0.05, 0.92, 0);
  box(g, w * 0.6, 0.86, d * 0.5, mat(0x2a1408), 0, 0.43, 0);
  return g;
}

export function rouletteWheel(parent, x, y, z, r = 0.5) {
  const g = grp(parent, x, y, z);
  mesh(geo.cyl(r + 0.08, r + 0.12, 0.14, 12), mat(0x4a2410), 0, 0.02, 0, g);
  const wheel = grp(g, 0, 0.1, 0);
  const top = mesh(new THREE.CircleGeometry(r, 18), mat(0xffffff, { map: tex.roulette() }), 0, 0, 0, wheel); top.rotation.x = -Math.PI / 2;
  mesh(geo.cone(0.08, 0.12, 4), mat(0xe0c060), 0, 0.06, 0, wheel);
  const ball = mesh(geo.sph(0.03, 5, 4), mat(0xffffff), 0, 0.03, 0, g);
  return { g, wheel, ball, update(t, spin = 1) { wheel.rotation.y = t * 3 * spin; const a = -t * 6 * spin; const rr = r * 0.85; ball.position.set(Math.cos(a) * rr, 0.13, Math.sin(a) * rr); } };
}

export function door(parent, x, y, z, o = {}) {
  const g = grp(parent, x, y, z);
  box(g, 1.6, 2.4, 0.1, 0x2a1a10, 0, 1.2, 0);
  const d1 = box(g, 0.7, 2.2, 0.06, o.col ?? 0x8a6a30, -0.36, 1.1, 0.05), d2 = box(g, 0.7, 2.2, 0.06, o.col ?? 0x8a6a30, 0.36, 1.1, 0.05);
  box(g, 0.25, 0.5, 0.02, 0xffe8b0, -0.36, 1.5, 0.09, { unlit: true }); box(g, 0.25, 0.5, 0.02, 0xffe8b0, 0.36, 1.5, 0.09, { unlit: true });
  box(g, 0.04, 0.3, 0.06, 0xd0b060, -0.08, 1.1, 0.1); box(g, 0.04, 0.3, 0.06, 0xd0b060, 0.08, 1.1, 0.1);
  const sign = mesh(geo.plane(0.9, 0.3), mat(0xffffff, { map: tex.exit(), unlit: true, fogAmt: 0 }), 0, 2.7, 0.06, g);
  return { g, d1, d2, sign };
}

export function lamp(parent, x, y, z, col = 0xffc070) {
  const g = grp(parent, x, y, z);
  mesh(geo.cyl(0.01, 0.01, 1, 3), mat(0x222222), 0, 0.5, 0, g);
  const shade = mesh(geo.cyl(0.12, 0.35, 0.25, 8, true), mat(0x8a1a10, { side: THREE.DoubleSide }), 0, 0, 0, g);
  const bulb = mat(col, { unlit: true });
  mesh(geo.sph(0.08, 5, 4), bulb, 0, -0.1, 0, g);
  return { g, bulb };
}

// ---------------------------------------------------------------- sets
export function carpetFloor(parent, w, d, x = 0, z = 0) {
  const f = mesh(geo.plane(w, d, Math.ceil(w / 2), Math.ceil(d / 2)), mat(0xffffff, { map: tex.carpet(), rep: [w / 2, d / 2] }), x, 0, z, parent);
  f.rotation.x = -Math.PI / 2; return f;
}
export function wall(parent, w, h, x, y, z, ry = 0, texture, rep) {
  const m = mesh(geo.plane(w, h, Math.ceil(w / 2), Math.ceil(h / 2)), mat(0xffffff, { map: texture ?? tex.wallpaper(), rep: rep ?? [w / 1.2, h / 2.4] }), x, y, z, parent);
  m.rotation.y = ry; return m;
}
export function ceiling(parent, w, d, y, col = 0x1a0a0e) {
  const m = mesh(geo.plane(w, d), mat(col), 0, y, 0, parent); m.rotation.x = Math.PI / 2; return m;
}
export function ceilingLights(parent, xs, zs, y, col = 0xffe0a0) {
  const ms = [];
  for (const x of xs) for (const z of zs) { const m = mat(col, { unlit: true }); box(parent, 0.8, 0.04, 0.8, m, x, y, z); box(parent, 1, 0.06, 1, 0x3a2a10, x, y + 0.03, z); ms.push(m); }
  return ms;
}

export const SLOT_STYLES = [
  { color: 0x8a1020, trim: 0xd8b040, label: '777' },
  { color: 0x1a3a8a, trim: 0xc0c0d0, label: 'LUCKY', signCol: '#60e0ff' },
  { color: 0x6a1a8a, trim: 0xe0b040, label: 'JACKPOT', signCol: '#ff80ff' },
  { color: 0x1a6a3a, trim: 0xe0d060, label: '$$$', signCol: '#80ff80' },
  { color: 0xa05010, trim: 0xf0e0a0, label: 'BIG WIN', signCol: '#ffd040' },
];
export function slotRow(parent, n, x, z, ry = 0, spacing = 0.9, seed = 0) {
  const machines = [];
  const g = grp(parent, x, 0, z); g.rotation.y = ry;
  for (let i = 0; i < n; i++) {
    const s = slotMachine({ ...SLOT_STYLES[(i + seed) % SLOT_STYLES.length], seed: i + seed });
    s.g.position.x = (i - (n - 1) / 2) * spacing; g.add(s.g); machines.push(s);
  }
  return { g, machines };
}

export function officeSet(scene) {
  const g = grp(scene);
  const fl = mesh(geo.plane(12, 12, 6, 6), mat(0xffffff, { map: tex.planks(), rep: [4, 4] }), 0, 0, 0, g); fl.rotation.x = -Math.PI / 2;
  const rug = mesh(geo.plane(4, 3), mat(0xffffff, { map: tex.carpet(), rep: [2, 1.5] }), 0, 0.005, 0.3, g); rug.rotation.x = -Math.PI / 2;
  wall(g, 12, 4, 0, 2, -3, 0, tex.panel(), [12, 4]);
  wall(g, 12, 4, -4.5, 2, 0, Math.PI / 2, tex.panel(), [12, 4]);
  wall(g, 12, 4, 4.5, 2, 0, -Math.PI / 2, tex.panel(), [12, 4]);
  ceiling(g, 12, 12, 4, 0x1a120c);
  // big window with city
  const win = grp(g, 1.6, 2.1, -2.97);
  mesh(geo.plane(2.8, 1.8), mat(0xffffff, { map: tex.cityNight(), unlit: true, fogAmt: 0 }), 0, 0, 0, win);
  for (const xx of [-1.42, 0, 1.42]) box(win, 0.08, 1.9, 0.08, 0x2a1a10, xx, 0, 0.03);
  for (const yy of [-0.94, 0.94]) box(win, 2.95, 0.08, 0.1, 0x2a1a10, 0, yy, 0.03);
  // painting with $
  const pt = textSign('$', { px: 4, bg: '#1a3a18', color: '#ffd040', h: 0.9, unlit: false, pad: 3 });
  pt.position.set(-1.8, 2.2, -2.95); g.add(pt);
  box(g, 0.95 * pt.userData.w / 0.9 + 0.1, 1.0, 0.04, 0xc8a040, -1.8, 2.2, -2.98);
  // safe
  const safe = grp(g, -3.4, 0, -2.4);
  box(safe, 0.9, 1.1, 0.8, 0x3a3a44, 0, 0.55, 0); mesh(geo.cyl(0.14, 0.14, 0.05, 8), mat(0xc0c0c8), 0, 0.65, 0.42, safe).rotation.x = Math.PI / 2; box(safe, 0.05, 0.25, 0.05, 0xc0c0c8, 0.3, 0.55, 0.42);
  // desk
  const desk = grp(g, 0, 0, 0);
  const dw = mat(0xffffff, { map: tex.wood('#5a2a10', '#4a200a'), rep: [3, 1] });
  box(desk, 2.6, 0.1, 1.2, dw, 0, 0.95, 0);
  box(desk, 2.5, 0.85, 0.08, dw, 0, 0.47, 0.5);
  box(desk, 0.08, 0.85, 1.1, dw, -1.2, 0.47, 0); box(desk, 0.08, 0.85, 1.1, dw, 1.2, 0.47, 0);
  box(desk, 2.62, 0.03, 1.22, 0xc8a040, 0, 1.01, 0);
  // desk stuff
  const lampG = grp(desk, -0.95, 1.0, -0.15);
  mesh(geo.cyl(0.1, 0.12, 0.04, 6), mat(0xc8a040), 0, 0.02, 0, lampG); mesh(geo.cyl(0.015, 0.015, 0.4, 4), mat(0xc8a040), 0, 0.22, 0, lampG);
  mesh(geo.cyl(0.07, 0.18, 0.14, 6, true), mat(0x106a30, { side: THREE.DoubleSide }), 0, 0.44, 0, lampG);
  cashStack(desk, 12, 0.7, 1.02, 0.1).rotation.y = 0.3;
  cashStack(desk, 8, 0.85, 1.02, -0.15).rotation.y = -0.2;
  chipStack(desk, 8, '#c01818', 0.35, 1.02, 0.25);
  chipStack(desk, 5, '#151515', 0.45, 1.02, 0.05, 0.12, 4);
  // nameplate
  const np = textSign('THE BOSS', { px: 1, bg: '#c8a040', color: '#3a2008', h: 0.1, unlit: false });
  np.position.set(0, 1.08, 0.5); np.rotation.x = -0.4; desk.add(np);
  // chair behind
  const chair = grp(g, 0, 0, -0.9);
  const lea = mat(0x5a1010);
  box(chair, 0.9, 0.18, 0.8, lea, 0, 0.55, 0); box(chair, 0.95, 1.5, 0.2, lea, 0, 1.2, -0.4);
  box(chair, 0.15, 0.3, 0.7, lea, -0.48, 0.75, 0); box(chair, 0.15, 0.3, 0.7, lea, 0.48, 0.75, 0);
  // plant
  const pl = grp(g, 3.5, 0, -2.3);
  mesh(geo.cyl(0.25, 0.2, 0.5, 6), mat(0x8a4a20), 0, 0.25, 0, pl);
  for (let i = 0; i < 6; i++) { const l = mesh(geo.cone(0.12, 0.9, 4), mat(0x2a7a30), Math.sin(i) * 0.12, 0.8, Math.cos(i) * 0.12, pl); l.rotation.set(Math.sin(i * 2) * 0.4, i, Math.cos(i * 2) * 0.4); }
  return { g, desk, chair, win };
}

// generic casino floor: returns slot list for animating bulbs
export function casinoSet(scene, o = {}) {
  const g = grp(scene);
  const W = o.w ?? 30, D = o.d ?? 30;
  carpetFloor(g, W, D);
  if (o.walls !== false) {
    wall(g, W, 6, 0, 3, -D / 2); wall(g, D, 6, -W / 2, 3, 0, Math.PI / 2); wall(g, D, 6, W / 2, 3, 0, -Math.PI / 2); wall(g, W, 6, 0, 3, D / 2, Math.PI);
  }
  ceiling(g, W, D, o.ceilH ?? 5);
  const lights = ceilingLights(g, o.lx ?? [-8, -4, 0, 4, 8], o.lz ?? [-8, -4, 0, 4, 8], (o.ceilH ?? 5) - 0.05, o.lightCol ?? 0xffe0a0);
  const slots = [];
  for (const r of o.rows ?? []) { const row = slotRow(g, r[0], r[1], r[2], r[3] ?? 0, 0.9, r[4] ?? 0); slots.push(...row.machines); }
  return { g, slots, lights, update(t) { for (const s of slots) s.update(t); } };
}

// particle helper: pure function of time
export function spritePool(parent, n, texture, size = 0.2, o = {}) {
  const items = [];
  for (let i = 0; i < n; i++) {
    const m = mesh(geo.plane(size, size), mat(o.color ?? 0xffffff, { map: texture, unlit: true, side: THREE.DoubleSide, fogAmt: 0.3 }), 0, -100, 0, parent);
    items.push(m);
  }
  return items;
}
