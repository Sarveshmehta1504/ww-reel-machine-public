import { THREE, mat, mesh, grp, box, geo, canvasTex, drawText, rng, setCol, lerpColor, clamp, pose, P, textSign, setLights } from './engine.js';
import { makeChar2, makeNPC, P2, blob } from './char2.js';
import { radialTex } from './engine.js';
import { tex as tex1, chip, chipStack, CHIP_COLS, clockMesh } from './assets.js';

let cache = {};
export function resetCache2() { cache = {}; }
const cached = (k, f) => cache[k] || (cache[k] = f());

export const T2 = {
  carpet: () => cached('carpet', () => canvasTex(128, 128, (x) => {
    const r = rng(11); x.fillStyle = '#a83414'; x.fillRect(0, 0, 128, 128);
    for (let i = 0; i < 1600; i++) { x.fillStyle = r() < 0.5 ? '#b43c1a' : '#9a2e10'; x.fillRect(r() * 128 | 0, r() * 128 | 0, 1, 1); }
    const med = (cx, cy, s) => {
      x.fillStyle = '#5a1006'; for (let a = 0; a < 64; a++) { const t = a / 64 * Math.PI * 2; const rr = s * (0.75 + 0.25 * Math.sin(t * 6)); x.fillRect(cx + Math.cos(t) * rr | 0, cy + Math.sin(t) * rr | 0, 2, 2); }
      x.fillStyle = '#e0a030'; for (let a = 0; a < 8; a++) { const t = a / 8 * Math.PI * 2; for (let k = 3; k < s * 0.7; k++) x.fillRect(cx + Math.cos(t) * k | 0, cy + Math.sin(t) * k | 0, 1, 1); }
      x.fillStyle = '#1a4a40'; x.fillRect(cx - 3, cy - 3, 6, 6); x.fillStyle = '#e8b040'; x.fillRect(cx - 1, cy - 1, 2, 2);
    };
    med(32, 32, 20); med(96, 96, 20);
    for (const [cx, cy] of [[96, 32], [32, 96]]) { x.fillStyle = '#6a1408'; for (let a = 0; a < 30; a++) { const t = a / 30 * Math.PI * 1.8; const rr = 3 + a * 0.4; x.fillRect(cx + Math.cos(t) * rr | 0, cy + Math.sin(t) * rr | 0, 2, 2); x.fillRect(cx - Math.cos(t) * rr | 0, cy - Math.sin(t) * rr | 0, 2, 2); } x.fillStyle = '#e0a030'; x.fillRect(cx - 1, cy - 5, 2, 10); x.fillRect(cx - 5, cy - 1, 10, 2); }
    x.fillStyle = '#d88a28'; for (let i = 0; i < 128; i += 4) { x.fillRect(i, 64, 2, 1); x.fillRect(64, i, 1, 2); }
  }, { mip: true })),
  art: (seed) => cached('art' + seed, () => canvasTex(32, 40, (x) => { const r = rng(seed); x.fillStyle = ['#1a2a3a', '#3a1a1a', '#1a3a2a'][seed % 3]; x.fillRect(0, 0, 32, 40); for (let i = 0; i < 9; i++) { x.fillStyle = ['#e0a030', '#c03020', '#f0e0c0', '#3080a0', '#80a040'][(r() * 5) | 0]; const w = 4 + r() * 12; x.fillRect(r() * 28 | 0, r() * 36 | 0, w | 0, (w * (0.5 + r())) | 0); } })),
  marquee: () => cached('mq', () => canvasTex(128, 16, (x) => { x.fillStyle = '#200818'; x.fillRect(0, 0, 128, 16); drawText(x, '* JACKPOT * $1,000,000 *', 2, 4, 1, '#ffe040'); x.fillStyle = '#ff40a0'; x.fillRect(0, 0, 128, 1); x.fillRect(0, 15, 128, 1); })),
  glow: () => cached('glow', () => radialTex(1)),
  pool: () => cached('pool', () => radialTex(0.5)),
  ceil: () => cached('ceil', () => canvasTex(32, 32, (x) => { x.fillStyle = '#2a2a2e'; x.fillRect(0, 0, 32, 32); const r = rng(2); for (let i = 0; i < 90; i++) { x.fillStyle = r() < 0.5 ? '#323236' : '#242428'; x.fillRect(r() * 32 | 0, r() * 32 | 0, 1, 1); } x.fillStyle = '#18181a'; x.fillRect(0, 0, 32, 1); x.fillRect(0, 0, 1, 32); }, { mip: true })),
  panelWood: () => cached('pw', () => canvasTex(32, 64, (x) => { x.fillStyle = '#3a1c10'; x.fillRect(0, 0, 32, 64); x.fillStyle = '#2a1208'; x.fillRect(3, 3, 26, 26); x.fillRect(3, 35, 26, 26); x.fillStyle = '#4a2814'; x.fillRect(4, 4, 24, 1); x.fillRect(4, 36, 24, 1); x.fillStyle = '#b08030'; x.fillRect(0, 31, 32, 2); }, { mip: true })),
  wallDark: () => cached('wd', () => canvasTex(32, 32, (x) => { const r = rng(5); x.fillStyle = '#4a2a28'; x.fillRect(0, 0, 32, 32); for (let i = 0; i < 120; i++) { x.fillStyle = r() < 0.5 ? '#522e2c' : '#422422'; x.fillRect(r() * 32 | 0, r() * 32 | 0, 2, 1); } }, { mip: true })),
  plaster: () => cached('pl', () => canvasTex(32, 32, (x) => { const r = rng(6); x.fillStyle = '#b8b4ac'; x.fillRect(0, 0, 32, 32); for (let i = 0; i < 200; i++) { x.fillStyle = r() < 0.5 ? '#c4c0b8' : '#a8a49c'; x.fillRect(r() * 32 | 0, r() * 32 | 0, 1, 1); } }, { mip: true })),
  layout: () => cached('layout', () => canvasTex(256, 96, (x) => {
    x.fillStyle = '#1a7a3a'; x.fillRect(0, 0, 256, 96);
    const reds = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36];
    x.fillStyle = '#f0f0e8'; x.fillRect(20, 6, 217, 1); x.fillRect(20, 66, 217, 1);
    x.fillStyle = '#10a040'; x.fillRect(4, 6, 16, 60); drawText(x, '0', 12, 32, 1, '#fff', 'center');
    for (let c = 0; c < 12; c++) for (let rr = 0; rr < 3; rr++) {
      const n = c * 3 + (3 - rr); const px = 21 + c * 18, py = 7 + rr * 20;
      x.fillStyle = '#f0f0e8'; x.fillRect(px - 1, py, 1, 20);
      x.fillStyle = reds.includes(n) ? '#c81818' : '#141414'; x.fillRect(px + 3, py + 3, 12, 14);
      drawText(x, String(n), px + 9, py + 7, 1, '#fff', 'center');
    }
    x.fillStyle = '#f0f0e8'; x.fillRect(237, 6, 1, 61);
    ['1ST 12', '2ND 12', '3RD 12'].forEach((s, i) => { x.fillRect(21 + i * 72, 66, 1, 14); drawText(x, s, 57 + i * 72, 70, 1, '#fff', 'center'); });
    x.fillRect(20, 80, 217, 1);
    ['1-18', 'EVEN', '', '', 'ODD', '19-36'].forEach((s, i) => { x.fillRect(21 + i * 36, 80, 1, 14); if (s) drawText(x, s, 39 + i * 36, 84, 1, '#fff', 'center'); });
    x.fillStyle = '#c81818'; x.fillRect(95, 84, 16, 7); x.fillStyle = '#141414'; x.fillRect(131, 84, 16, 7);
  })),
  bjFelt: () => cached('bj', () => canvasTex(128, 64, (x) => { x.fillStyle = '#1a6a3a'; x.fillRect(0, 0, 128, 64); x.strokeStyle = '#e8d8a0'; x.lineWidth = 1; x.beginPath(); x.arc(64, 0, 44, 0, Math.PI); x.stroke(); drawText(x, 'BLACKJACK PAYS 3 TO 2', 64, 22, 1, '#e8d8a0', 'center'); for (let i = 0; i < 5; i++) { const a = 0.35 + i / 4 * (Math.PI - 0.7); x.strokeRect(64 + Math.cos(a) * 52 - 5 | 0, Math.sin(a) * 52 - 4 | 0, 10, 8); } })),
  wheel: () => cached('wheel', () => canvasTex(128, 128, (x) => {
    x.fillStyle = '#4a2410'; x.fillRect(0, 0, 128, 128);
    for (let i = 0; i < 37; i++) { const a0 = i / 37 * Math.PI * 2, a1 = (i + 1) / 37 * Math.PI * 2; x.fillStyle = i === 0 ? '#10a040' : i % 2 ? '#c81818' : '#141414'; x.beginPath(); x.moveTo(64 + Math.cos(a0) * 36, 64 + Math.sin(a0) * 36); x.arc(64, 64, 60, a0, a1); x.lineTo(64 + Math.cos(a1) * 36, 64 + Math.sin(a1) * 36); x.fill(); x.strokeStyle = '#d8b040'; x.beginPath(); x.moveTo(64 + Math.cos(a0) * 36, 64 + Math.sin(a0) * 36); x.lineTo(64 + Math.cos(a0) * 60, 64 + Math.sin(a0) * 60); x.stroke(); }
    x.fillStyle = '#6a3a18'; x.beginPath(); x.arc(64, 64, 36, 0, 7); x.fill(); x.fillStyle = '#8a5a28'; x.beginPath(); x.arc(64, 64, 28, 0, 7); x.fill();
    x.strokeStyle = '#d8b040'; x.lineWidth = 2; x.beginPath(); x.arc(64, 64, 36, 0, 7); x.stroke(); x.beginPath(); x.arc(64, 64, 60, 0, 7); x.stroke();
  }, { clamp: true })),
  slotScreen: (seed) => cached('ss' + seed, () => canvasTex(32, 48, (x) => {
    const r = rng(seed); const g = x.createLinearGradient(0, 0, 0, 48); g.addColorStop(0, '#0a1a6a'); g.addColorStop(1, '#1a60c8'); x.fillStyle = g; x.fillRect(0, 0, 32, 48);
    const cols = ['#ffd040', '#ff4060', '#40ff90', '#60d0ff', '#ff80ff'];
    for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) { x.fillStyle = '#0a0a30'; x.fillRect(2 + i * 10, 12 + j * 10, 8, 8); x.fillStyle = cols[(r() * 5) | 0]; x.fillRect(4 + i * 10, 14 + j * 10, 4, 4); }
    drawText(x, ['WIN', 'BIG', '777', 'MEGA'][seed % 4], 16, 2, 1, '#ffe060', 'center'); x.fillStyle = '#ffe060'; x.fillRect(0, 44, 32, 1);
  })),
  bottles: () => cached('bot', () => canvasTex(64, 32, (x) => { const r = rng(3); x.fillStyle = '#1a0e08'; x.fillRect(0, 0, 64, 32); for (let row = 0; row < 2; row++) { x.fillStyle = '#e8b060'; x.fillRect(0, row * 16 + 15, 64, 1); for (let i = 1; i < 62; i += 4) { const h = 7 + (r() * 5 | 0); x.fillStyle = ['#2a6a2a', '#8a4a14', '#c8c8b0', '#6a1a1a', '#d8a030'][(r() * 5) | 0]; x.fillRect(i, row * 16 + 15 - h, 3, h); x.fillRect(i + 1, row * 16 + 13 - h, 1, 2); } } })),
  tvRoulette: () => cached('tv', () => canvasTex(64, 36, (x) => { x.fillStyle = '#1a7a3a'; x.fillRect(0, 0, 64, 36); for (let i = 0; i < 12; i++) for (let j = 0; j < 3; j++) { x.fillStyle = (i + j) % 2 ? '#c81818' : '#141414'; x.fillRect(10 + i * 4, 8 + j * 5, 3, 4); } const r = rng(4); for (let i = 0; i < 9; i++) { const cx = 10 + r() * 48 | 0, cy = 6 + r() * 20 | 0; for (let k = 0; k < 3; k++) { x.fillStyle = k % 2 ? '#fff' : '#c81818'; x.fillRect(cx, cy - k, 4, 1); } } x.fillStyle = '#f0f0f0'; x.fillRect(8, 24, 50, 1); })),
  vip2: () => cached('vip2', () => canvasTex(160, 100, (x) => {
    const g = x.createLinearGradient(0, 0, 160, 100); g.addColorStop(0, '#f8d870'); g.addColorStop(0.45, '#e0a830'); g.addColorStop(0.55, '#fff0a8'); g.addColorStop(1, '#c08818'); x.fillStyle = g; x.fillRect(0, 0, 160, 100);
    for (let i = 0; i < 3; i++) { const cx = 22 + i * 16; x.fillStyle = '#1a1a1a'; x.beginPath(); x.arc(cx, 52, 11, 0, 7); x.fill(); x.fillStyle = '#e8c050'; for (let k = 0; k < 8; k++) { const a = k / 8 * 6.28; x.fillRect(cx + Math.cos(a) * 8 - 1 | 0, 52 + Math.sin(a) * 8 - 1 | 0, 2, 2); } }
    drawText(x, 'LUCKY STAR CASINO', 80, 10, 1, '#5a3808', 'center');
    drawText(x, 'VIP', 112, 36, 4, '#3a2004', 'center'); drawText(x, 'VIP', 111, 35, 4, '#1a1a1a', 'center');
    drawText(x, 'LOYALTY CARD', 80, 78, 1, '#3a2004', 'center');
    x.fillStyle = '#8a6010'; x.fillRect(0, 0, 160, 2); x.fillRect(0, 98, 160, 2);
  })),
  tablecloth: () => cached('tc', () => canvasTex(32, 32, (x) => { x.fillStyle = '#c01818'; x.fillRect(0, 0, 32, 32); const r = rng(9); for (let i = 0; i < 80; i++) { x.fillStyle = r() < 0.5 ? '#d02020' : '#a81010'; x.fillRect(r() * 32 | 0, r() * 32 | 0, 1, 1); } }, { mip: true })),
  velvet: () => cached('vel', () => canvasTex(32, 32, (x) => { for (let i = 0; i < 32; i++) { const k = Math.sin(i / 32 * Math.PI * 4); x.fillStyle = `rgb(${120 + k * 30 | 0},${20 + k * 6 | 0},${40 + k * 10 | 0})`; x.fillRect(i, 0, 1, 32); } x.fillStyle = '#d8a840'; x.fillRect(0, 30, 32, 2); }, { mip: true })),
  steak: () => cached('stk', () => canvasTex(32, 32, (x) => { x.fillStyle = '#5a2210'; x.fillRect(2, 6, 28, 20); x.fillStyle = '#7a3418'; x.fillRect(4, 8, 24, 16); x.fillStyle = '#2a0e06'; for (let i = 5; i < 28; i += 5) x.fillRect(i, 8, 2, 16); x.fillStyle = '#e8d8b0'; x.fillRect(22, 10, 5, 3); })),
  paycheck: () => tex1.paycheck(),
};

// ---------------------------------------------------------------- props
export function pendantLamp(parent, x, y, z, o = {}) {
  const g = grp(parent, x, y, z);
  mesh(geo.cyl(0.008, 0.008, o.rod ?? 1.2, 3), mat(0x1a1a1a), 0, (o.rod ?? 1.2) / 2 + 0.25, 0, g);
  const shade = mesh(geo.cyl(0.12, 0.62, 0.3, 10, true), mat(0x1a5a2a, { side: THREE.DoubleSide }), 0, 0.15, 0, g);
  mesh(geo.cyl(0.62, 0.62, 0.03, 10, true), mat(0xd8b040, { side: THREE.DoubleSide }), 0, 0.0, 0, g);
  const bulbM = mat(0xfff0c0, { unlit: true, fogAmt: 0.4 });
  const ring = mesh(geo.torus(0.35, 0.012, 3, 12), mat(0xd8b040), 0, -0.12, 0, g); ring.rotation.x = Math.PI / 2;
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; mesh(geo.sph(0.035, 4, 3), bulbM, Math.cos(a) * 0.35, -0.07, Math.sin(a) * 0.35, g); mesh(geo.oct(0.025), mat(0xffffff, { unlit: true, opacity: 0.8 }), Math.cos(a) * 0.35, -0.16, Math.sin(a) * 0.35, g).scale.y = 2; }
  mesh(geo.oct(0.06), bulbM, 0, -0.22, 0, g).scale.y = 1.8;
  const under = mesh(new THREE.CircleGeometry(0.58, 10), mat(0xfff0c0, { unlit: true, side: THREE.DoubleSide }), 0, 0.02, 0, g); under.rotation.x = Math.PI / 2;
  return { g, bulbM, under: under.material, pos: new THREE.Vector3(x, y - 0.3, z) };
}
export function ceilPanel(parent, x, y, z, w = 1.6, d = 0.8) {
  const m = mat(0xf4f4ff, { unlit: true, fogAmt: 0.5 });
  const p = mesh(geo.plane(w, d), m, x, y - 0.01, z, parent); p.rotation.x = Math.PI / 2;
  box(parent, w + 0.08, 0.03, d + 0.08, 0xb0b0b0, x, y, z);
  return m;
}
export function rouletteTable2(parent, x, z, ry = 0) {
  const g = grp(parent, x, 0, z); g.rotation.y = ry;
  const wood = mat(0xffffff, { map: tex1.wood('#4a2210', '#3a1808'), rep: [3, 1] });
  box(g, 2.6, 0.72, 1.1, wood, 0.2, 0.36, 0);
  box(g, 2.4, 0.06, 0.9, 0x2a1408, 0.2, 0.05, 0);
  const top = mesh(geo.plane(2.2, 0.9), mat(0xffffff, { map: T2.layout() }), 0.35, 0.785, 0, g); top.rotation.x = -Math.PI / 2;
  const rail = mat(0x3a1a0c);
  box(g, 2.7, 0.08, 0.1, rail, 0.2, 0.8, 0.52); box(g, 2.7, 0.08, 0.1, rail, 0.2, 0.8, -0.52); box(g, 0.1, 0.08, 1.14, rail, 1.52, 0.8, 0);
  // wheel bowl at left end
  const bowl = grp(g, -1.25, 0.78, 0);
  mesh(geo.cyl(0.52, 0.56, 0.16, 16), wood, 0, 0.02, 0, bowl);
  mesh(geo.cyl(0.54, 0.54, 0.02, 16, true), mat(0xd8b040, { side: THREE.DoubleSide }), 0, 0.1, 0, bowl);
  const wheel = grp(bowl, 0, 0.09, 0);
  const wt = mesh(new THREE.CircleGeometry(0.46, 20), mat(0xffffff, { map: T2.wheel() }), 0, 0, 0, wheel); wt.rotation.x = -Math.PI / 2;
  const tur = grp(wheel, 0, 0, 0); mesh(geo.cone(0.07, 0.12, 6), mat(0xd8b040), 0, 0.06, 0, tur);
  for (let i = 0; i < 4; i++) { const arm = box(tur, 0.2, 0.015, 0.015, 0xd8b040, 0, 0.1, 0); arm.rotation.y = i * Math.PI / 4; }
  const ball = mesh(geo.sph(0.018, 5, 4), mat(0xffffff, { emissive: 0x303030 }), 0, 0.12, 0, bowl);
  // chip stacks on layout
  const r = rng(Math.abs(x * 7 + z * 13) | 0);
  for (let i = 0; i < 4; i++) chipStack(g, 2 + (r() * 5 | 0), CHIP_COLS[(r() * 5) | 0], -0.4 + r() * 1.5, 0.79, -0.3 + r() * 0.6, 0.05, i);
  // dealer rack
  box(g, 0.5, 0.05, 0.16, 0x2a1408, -0.4, 0.81, -0.42);
  for (let i = 0; i < 5; i++) chipStack(g, 6, CHIP_COLS[i], -0.6 + i * 0.1, 0.83, -0.42, 0.04, i + 9).rotation.z = Math.PI / 2;
  return { g, wheel, ball, update(t, sp = 1) { wheel.rotation.y = t * 2.2 * sp; const a = -t * 5 * sp; ball.position.set(Math.cos(a) * 0.4, 0.12, Math.sin(a) * 0.4); } };
}
export function bjTable(parent, x, z, ry = 0) {
  const g = grp(parent, x, 0, z); g.rotation.y = ry;
  const top = new THREE.CylinderGeometry(0.95, 0.95, 0.06, 16, 1, false, -Math.PI / 2, Math.PI);
  mesh(top, mat(0xffffff, { map: T2.bjFelt() }), 0, 0.78, 0, g);
  const rail = new THREE.TorusGeometry(0.95, 0.06, 4, 14, Math.PI); const rm = mesh(rail.toNonIndexed(), mat(0x3a1a0c), 0, 0.8, 0, g); rm.rotation.x = Math.PI / 2; rm.rotation.z = Math.PI;
  box(g, 1.9, 0.08, 0.1, 0x3a1a0c, 0, 0.78, 0);
  mesh(geo.cyl(0.4, 0.5, 0.74, 8), mat(0x2a1408), 0, 0.37, 0.25, g);
  const r = rng(x * 3 + z * 5 | 0);
  for (let i = 0; i < 3; i++) { const a = 0.4 + i * 1.1; const c = mesh(geo.box(0.06, 0.004, 0.09), mat(0xffffff), Math.cos(a) * 0.6, 0.815, Math.sin(a) * 0.6, g); c.rotation.y = r(); }
  return { g, update() { } };
}
export function chair2(parent, x, z, ry = 0, col = 0x8a1a1a) {
  const g = grp(parent, x, 0, z); g.rotation.y = ry;
  const lea = mat(col), met = mat(0x2a2a2a);
  box(g, 0.46, 0.1, 0.44, lea, 0, 0.5, 0);
  const back = box(g, 0.46, 0.55, 0.08, lea, 0, 0.82, -0.2); back.rotation.x = -0.12;
  box(g, 0.48, 0.04, 0.1, 0xd8b040, 0, 1.1, -0.23);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) mesh(geo.cyl(0.02, 0.02, 0.46, 4), met, sx * 0.19, 0.23, sz * 0.18, g);
  return g;
}
export function slotCab(parent, x, z, ry = 0, seed = 0) {
  const g = grp(parent, x, 0, z); g.rotation.y = ry;
  const body = mat([0x1a1a28, 0x2a0a1a, 0x0a1a2a][seed % 3]);
  box(g, 0.66, 1.0, 0.6, body, 0, 0.5, 0);
  box(g, 0.66, 0.9, 0.35, body, 0, 1.45, -0.12);
  const scrM = mat(0xffffff, { map: T2.slotScreen(seed), unlit: true, fogAmt: 0.4 }); mesh(geo.plane(0.56, 0.7), scrM, 0, 1.42, 0.056, g);
  const topM = mat(0xffffff, { map: T2.marquee(), unlit: true, fogAmt: 0.4, rep: [0.35, 1] }); const top = mesh(geo.plane(0.56, 0.2), topM, 0, 2.08, -0.02, g); top.rotation.x = -0.25;
  halo(g, 0, 1.42, 0.2, 1.1, 0x10204a);
  box(g, 0.66, 0.4, 0.3, body, 0, 2.05, -0.14);
  const deck = box(g, 0.64, 0.05, 0.28, 0x101014, 0, 1.02, 0.18); deck.rotation.x = 0.2;
  const btnCol = [0xff3040, 0xffd030, 0x40ff80];
  for (let i = 0; i < 3; i++) box(g, 0.1, 0.03, 0.06, mat(btnCol[i], { unlit: true }), -0.18 + i * 0.18, 1.06, 0.22);
  const led = mat(0x40a0ff, { unlit: true });
  box(g, 0.02, 1.6, 0.02, led, -0.33, 1.4, 0.04); box(g, 0.02, 1.6, 0.02, led, 0.33, 1.4, 0.04);
  return { g, led, top: topM, scr: scrM };
}
export function bar(parent, x, z, ry = 0, len = 6) {
  const g = grp(parent, x, 0, z); g.rotation.y = ry;
  const wood = mat(0xffffff, { map: tex1.wood('#3a1a0c', '#2a1006'), rep: [len, 1] });
  box(g, len, 1.05, 0.7, wood, 0, 0.525, 0); box(g, len + 0.1, 0.06, 0.85, 0x1a0e08, 0, 1.08, 0.05);
  box(g, len, 0.05, 0.05, 0xd8b040, 0, 0.2, 0.37);
  const back = mesh(geo.plane(len, 1.6), mat(0xffffff, { map: T2.bottles(), rep: [len / 2, 1], unlit: true, fogAmt: 0.5 }), 0, 1.9, -1.2, g);
  box(g, len, 0.8, 0.4, wood, 0, 0.4, -1.1);
  for (let i = 0; i < len / 0.9; i++) { const s = grp(g, -len / 2 + 0.45 + i * 0.9, 0, 0.75); mesh(geo.cyl(0.03, 0.03, 0.72, 4), mat(0xd8b040), 0, 0.36, 0, s); mesh(geo.cyl(0.19, 0.19, 0.08, 8), mat(0x6a1010), 0, 0.76, 0, s); }
  return g;
}
export function plant2(parent, x, z, s = 1) {
  const g = grp(parent, x, 0, z); g.scale.setScalar(s);
  mesh(geo.cyl(0.26, 0.2, 0.55, 8), mat(0x2a2a2a), 0, 0.275, 0, g);
  mesh(geo.cyl(0.24, 0.24, 0.02, 8), mat(0x3a2410), 0, 0.54, 0, g);
  const lm = [mat(0x2a7a30, { side: THREE.DoubleSide }), mat(0x3a8a3a, { side: THREE.DoubleSide }), mat(0x1f6a28, { side: THREE.DoubleSide })];
  const r = rng(x * 11 + z * 3 | 0);
  for (let i = 0; i < 16; i++) {
    const lg = new THREE.BufferGeometry();
    lg.setAttribute('position', new THREE.Float32BufferAttribute([-0.07, 0, 0, 0.07, 0, 0, 0, 1, 0.15, 0.07, 0, 0, -0.07, 0, 0, 0, 1, 0.15].slice(0, 9), 3));
    lg.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 0, 0, 0, 0], 2)); lg.computeVertexNormals();
    const l = mesh(lg, lm[i % 3], 0, 0.55, 0, g);
    l.rotation.set(-0.3 - r() * 0.7, r() * 6.28, 0); l.scale.setScalar(0.7 + r() * 0.7);
  }
  return g;
}
export function speaker(parent, x, y, z, ry = 0) {
  const g = grp(parent, x, y, z); g.rotation.y = ry;
  box(g, 0.34, 0.5, 0.3, 0x1a1a1c, 0, 0, 0);
  const cones = [];
  for (const [yy, r] of [[-0.08, 0.12], [0.15, 0.05]]) { mesh(geo.cyl(r, r, 0.02, 10), mat(0x303034), 0, yy, 0.16, g).rotation.x = Math.PI / 2; const c = mesh(geo.cyl(r * 0.5, r * 0.5, 0.02, 8), mat(0x0a0a0a), 0, yy, 0.17, g); c.rotation.x = Math.PI / 2; cones.push(c); }
  box(g, 0.34, 0.02, 0.02, 0xd0d0d0, 0, -0.26, 0.15);
  return { g, cones };
}
export function flute(parent, s = 1, fill = 0xf0d060) {
  const g = grp(parent); g.scale.setScalar(s);
  mesh(geo.cyl(0.03, 0.03, 0.005, 8), mat(0xe0f0f8), 0, 0.0025, 0, g);
  mesh(geo.cyl(0.004, 0.004, 0.09, 4), mat(0xe0f0f8), 0, 0.05, 0, g);
  mesh(geo.cyl(0.028, 0.018, 0.14, 8), mat(0xd8eef8, { opacity: 0.45, depthWrite: false }), 0, 0.165, 0, g);
  const liq = mesh(geo.cyl(0.024, 0.016, 0.1, 8), mat(fill, { emissive: new THREE.Color(fill).multiplyScalar(0.2) }), 0, 0.15, 0, g);
  return { g, liq };
}
export function bill2(parent) { const b = mesh(geo.box(0.155, 0.002, 0.066), [mat(0x7ab070), mat(0x7ab070), mat(0xffffff, { map: tex1.bill() }), mat(0xffffff, { map: tex1.bill() }), mat(0x7ab070), mat(0x7ab070)], 0, 0, 0, parent); return b; }
export function vipCard2(parent) {
  const g = grp(parent);
  const front = mat(0xffffff, { map: T2.vip2(), emissive: 0x201000 }), edge = mat(0xb08020), back = mat(0xffffff, { map: tex1.gold() });
  mesh(geo.box(0.086, 0.054, 0.0015), [edge, edge, edge, edge, front, back], 0, 0, 0, g);
  return g;
}
export function ladder(parent, x, z, h = 2.6, ry = 0) {
  const g = grp(parent, x, 0, z); g.rotation.y = ry;
  const m = mat(0x8a2a14);
  for (const s of [-1, 1]) { const r = box(g, 0.05, h, 0.05, m, s * 0.22, h / 2, 0); }
  for (let i = 1; i < h / 0.3; i++) box(g, 0.44, 0.04, 0.04, 0x9a9aa0, 0, i * 0.3, 0);
  g.rotation.x = -0.18;
  return g;
}
export function cardboard(parent, x, y, z, s = 1) {
  const g = grp(parent, x, y, z); g.scale.setScalar(s);
  const cb = mat(0xb08850);
  box(g, 0.5, 0.35, 0.4, cb, 0, 0.175, 0);
  box(g, 0.5, 0.36, 0.41, mat(0x6a4a24), 0, 0.18, 0).scale.set(0.96, 0.99, 0.96);
  for (const s2 of [-1, 1]) { const f = grp(g, 0, 0.35, s2 * 0.2); const fl = box(f, 0.5, 0.01, 0.2, cb, 0, 0, s2 * 0.1); f.rotation.x = s2 * 0.9; }
  box(g, 0.51, 0.05, 0.02, 0xd8c8a0, 0, 0.3, 0.205);
  return g;
}
export function plateDinner(parent) {
  const g = grp(parent);
  mesh(geo.cyl(0.14, 0.12, 0.015, 16), mat(0xf8f8f4), 0, 0.0075, 0, g);
  mesh(geo.cyl(0.1, 0.1, 0.002, 16), mat(0xe8e8e0), 0, 0.016, 0, g);
  const st = mesh(geo.box(0.12, 0.025, 0.08), [mat(0x4a1c0c), mat(0x4a1c0c), mat(0xffffff, { map: T2.steak() }), mat(0x4a1c0c), mat(0x4a1c0c), mat(0x4a1c0c)], 0.02, 0.03, -0.01, g); st.rotation.y = 0.4;
  for (let i = 0; i < 5; i++) { const a = mesh(geo.cyl(0.005, 0.005, 0.1, 4), mat(0x3a8a2a), -0.06 + i * 0.008, 0.024, 0.04, g); a.rotation.set(Math.PI / 2, 0, 1.1); }
  for (let i = 0; i < 3; i++) mesh(geo.ico(0.018, 0), mat(0xd8a040), -0.05 + i * 0.022, 0.03, -0.05, g);
  mesh(geo.cyl(0.02, 0.02, 0.008, 6), mat(0x8a3010), 0.07, 0.022, 0.05, g);
  return g;
}
export function cutlery(parent, x, z) { const g = grp(parent, x, 0, z); box(g, 0.012, 0.004, 0.17, 0xd0d0d8, 0, 0.002, 0); box(g, 0.03, 0.004, 0.04, 0xd0d0d8, 0, 0.002, -0.09); return g; }
export function wineGlass(parent, s = 1) { const g = grp(parent); g.scale.setScalar(s); mesh(geo.cyl(0.035, 0.035, 0.004, 8), mat(0xe0f0f8), 0, 0.002, 0, g); mesh(geo.cyl(0.004, 0.004, 0.08, 4), mat(0xe0f0f8), 0, 0.045, 0, g); mesh(geo.sph(0.042, 8, 5), mat(0xd8eef8, { opacity: 0.4, depthWrite: false }), 0, 0.12, 0, g); mesh(geo.sph(0.034, 8, 4), mat(0x6a0a1a), 0, 0.108, 0, g).scale.y = 0.6; return g; }
export function luxuryBed(parent, x, z) {
  const g = grp(parent, x, 0, z);
  const gold = mat(0xd8a840, { emissive: 0x201000 }), velvet = mat(0xffffff, { map: T2.velvet(), rep: [2, 1] });
  box(g, 2.2, 0.35, 2.3, velvet, 0, 0.3, 0); box(g, 2.1, 0.22, 2.2, 0xf8f0e8, 0, 0.56, 0);
  box(g, 2.16, 0.26, 1.4, 0x8a1020, 0, 0.58, 0.42); box(g, 2.18, 0.05, 0.2, 0xd8a840, 0, 0.72, 1.05);
  const hb = grp(g, 0, 0, -1.15); box(hb, 2.4, 1.6, 0.14, velvet, 0, 0.9, 0);
  box(hb, 2.5, 0.12, 0.18, gold, 0, 1.72, 0); mesh(geo.sph(0.28, 8, 5), gold, 0, 1.8, 0, hb).scale.set(1.6, 0.8, 0.4);
  for (const s of [-1, 1]) { mesh(geo.cyl(0.06, 0.07, 1.9, 6), gold, s * 1.2, 0.95, 0, hb); mesh(geo.sph(0.1, 6, 4), gold, s * 1.2, 1.95, 0, hb); }
  for (let i = 0; i < 4; i++) { const p = box(g, 0.5, 0.18, 0.3, i % 2 ? 0xf0e0d0 : 0xa01828, -0.75 + i * 0.5, 0.78, -0.9); p.rotation.x = -0.35; }
  for (const s of [-1, 1]) { const ns = grp(g, s * 1.55, 0, -0.8); box(ns, 0.5, 0.55, 0.45, 0x5a2a10, 0, 0.275, 0); box(ns, 0.52, 0.03, 0.47, 0xd8a840, 0, 0.56, 0); mesh(geo.cyl(0.05, 0.08, 0.3, 6), gold, 0, 0.72, 0, ns); mesh(geo.cyl(0.1, 0.18, 0.2, 8, true), mat(0xa01020, { side: THREE.DoubleSide, emissive: 0x401008 }), 0, 0.95, 0, ns); }
  return g;
}

export function halo(parent, x, y, z, size, col) { const m = mesh(geo.plane(size, size), mat(col, { map: T2.glow(), additive: true, unlit: true, fogAmt: 0.3, snap: false }), x, y, z, parent); m.userData.bb = true; return m; }
export function pool(parent, x, y, z, r, col) { const m = mesh(geo.plane(r * 2, r * 2), mat(col, { map: T2.pool(), additive: true, unlit: true, fogAmt: 0.5, decal: true }), x, y, z, parent); m.rotation.x = -Math.PI / 2; return m; }
export function sconce(parent, x, y, z, ry) {
  const g = grp(parent, x, y, z); g.rotation.y = ry;
  box(g, 0.14, 0.26, 0.03, 0xc89a30, 0, 0, 0.015);
  const bm = mat(0xffe0a0, { unlit: true });
  for (const s of [-1, 1]) { box(g, 0.012, 0.012, 0.14, 0xc89a30, s * 0.1, 0, 0.08); mesh(geo.cyl(0.035, 0.06, 0.09, 6, true), mat(0xf0d8a8, { side: THREE.DoubleSide, emissive: 0x806040 }), s * 0.1, 0.06, 0.15, g); mesh(geo.sph(0.02, 4, 3), bm, s * 0.1, 0.04, 0.15, g); }
  const h = halo(g, 0, 0.04, 0.2, 0.9, 0x805020);
  return { g, h, bm };
}
// ---------------------------------------------------------------- the main casino hall
export function hallSet(scene, o = {}) {
  const g = grp(scene);
  const W = o.w ?? 26, D = o.d ?? 22, H = 4.2;
  const fl = mesh(geo.plane(W, D, 52, 44), mat(0xffffff, { map: T2.carpet(), rep: [W / 4, D / 4] }), 0, 0, 0, g); fl.rotation.x = -Math.PI / 2;
  const ce = mesh(geo.plane(W, D), mat(0xffffff, { map: T2.ceil(), rep: [W, D] }), 0, H, 0, g); ce.rotation.x = Math.PI / 2;
  const wallM = (w) => mat(0xffffff, { map: T2.panelWood(), rep: [w / 1.0, 1.8] });
  const walls = [];
  const wl = (w, x, z, ry) => { const m = mesh(geo.plane(w, H, Math.ceil(w), 4), wallM(w), x, H / 2, z, g); m.rotation.y = ry; walls.push(m); return m; };
  wl(W, 0, -D / 2, 0); wl(D, -W / 2, 0, Math.PI / 2); wl(D, W / 2, 0, -Math.PI / 2); wl(W, 0, D / 2, Math.PI);
  box(g, W, 0.12, 0.08, 0xc89a30, 0, H - 0.3, -D / 2 + 0.04);
  // windows on right wall (x = W/2)
  const windows = [];
  if (o.windows !== false) {
    for (const zz of [-6, -2, 2, 6]) {
      const w = grp(g, W / 2 - 0.02, 2.1, zz); w.rotation.y = -Math.PI / 2;
      mesh(geo.plane(2.6, 1.8), mat(0xffffff, { map: tex1.daySky(), unlit: true, fogAmt: 0 }), 0, 0, 0, w);
      for (const xx of [-1.3, 0, 1.3]) box(w, 0.08, 1.9, 0.1, 0xe0e0e0, xx, 0, 0.03);
      for (const yy of [-0.92, 0.92]) box(w, 2.7, 0.08, 0.1, 0xe0e0e0, 0, yy, 0.03);
      const cover = box(w, 2.8, 2.0, 0.06, 0x101012, 0, 0, 0.1); cover.visible = false;
      windows.push({ w, cover });
    }
  }
  // ceiling panels
  const panels = [];
  for (let x = -9; x <= 9; x += 6) for (let z = -8; z <= 8; z += 5.3) panels.push(ceilPanel(g, x + 3, H - 0.02, z));
  // slot bank along back wall
  const slots = [];
  for (let i = 0; i < 18; i++) slots.push(slotCab(g, -W / 2 + 1.5 + i * 0.72, -D / 2 + 0.6, 0, i));
  blob(g, 7, 0.7, 0.6).position.set(-W / 2 + 1.5 + 17 * 0.36, 0.012, -D / 2 + 0.7);
  const sconces = [];
  for (let x = -10; x <= 10; x += 4) { sconces.push(sconce(g, x, 3.25, -D / 2 + 0.02, 0)); sconces.push(sconce(g, x + 2, 2.4, D / 2 - 0.02, Math.PI)); }
  for (let x = -8; x <= 8; x += 4) { const f = grp(g, x, 2.2, D / 2 - 0.03); f.rotation.y = Math.PI; box(f, 1.0, 1.25, 0.05, 0xc89a30, 0, 0, 0); mesh(geo.plane(0.85, 1.1), mat(0xffffff, { map: T2.art(Math.abs(x) + 3) }), 0, 0, 0.03, f); }
  // bar on left wall
  bar(g, -W / 2 + 1.3, 1, Math.PI / 2, 8);
  // tables + lamps + chairs
  const tables = [], lamps = [], seats = [];
  const layout = o.layout ?? [[-5, -4.5, 'r'], [0.5, -4.5, 'b'], [6, -4.5, 'r'], [-5, 0.5, 'b'], [0.5, 0.5, 'r'], [6, 0.5, 'b'], [-5, 5.5, 'r'], [0.5, 5.5, 'b'], [6, 5.5, 'r']];
  layout.forEach(([x, z, k], i) => {
    const t = k === 'r' ? rouletteTable2(g, x, z) : bjTable(g, x, z);
    tables.push({ t, x, z, k });
    const L = pendantLamp(g, x + (k === 'r' ? 0.2 : 0), H - 1.35, z, { rod: 1.1 });
    L.halo = halo(g, L.pos.x, H - 1.45, z, 1.6, 0x604020);
    L.tpool = pool(g, L.pos.x, k === 'r' ? 0.792 : 0.815, z, 1.2, 0x302010);
    L.fpool = pool(g, L.pos.x, 0.018, z, 2.6, 0x201008);
    lamps.push(L);
    blob(g, k === 'r' ? 1.6 : 1.15, 0.8, 0.6).position.set(x + (k === 'r' ? 0.2 : 0), 0.012, z + (k === 'r' ? 0 : 0.3));
    if (k === 'r') for (let s = 0; s < 4; s++) { const sx = x - 0.5 + s * 0.55; seats.push({ x: sx, z: z + 0.95, ry: Math.PI, c: chair2(g, sx, z + 0.95, Math.PI) }); blob(g, 0.3, 0.3, 0.45).position.set(sx, 0.013, z + 0.95); }
    else for (let s = 0; s < 4; s++) { const a = 0.45 + s * 0.75; const sx = x + Math.cos(a) * 1.3, sz = z + Math.sin(a) * 1.3; seats.push({ x: sx, z: sz, ry: Math.atan2(x - sx, z - sz) + Math.PI, c: chair2(g, sx, sz, Math.atan2(x - sx, z - sz) + Math.PI) }); }
  });
  // plants & pillars
  for (const [px, pz] of [[-W / 2 + 0.7, -D / 2 + 0.8], [W / 2 - 0.8, -D / 2 + 0.8], [W / 2 - 0.8, D / 2 - 0.8], [-3, 3], [3.4, -2]]) plant2(g, px, pz, 1.3);
  for (const [px, pz] of [[-2.3, -2], [-2.3, 8], [9, -2]]) { box(g, 0.5, H, 0.5, wallM(1), px, H / 2, pz); box(g, 0.62, 0.15, 0.62, 0xc89a30, px, H - 0.2, pz); box(g, 0.62, 0.15, 0.62, 0xc89a30, px, 0.08, pz); }
  // NPC patrons
  const npcs = [];
  const r = rng(o.seed ?? 3);
  const skip = new Set(o.freeSeats ?? []);
  seats.forEach((s, i) => {
    if (skip.has(i) || r() > (o.crowd ?? 0.45)) return;
    const c = makeNPC(i + (o.seed ?? 3) * 50);
    const facing = s.ry;
    c.root.position.set(s.x - Math.sin(facing) * 0.05, 0.02, s.z - Math.cos(facing) * 0.05);
    c.root.rotation.y = facing;
    g.add(c.root); npcs.push({ c, ph: r() * 10, i });
  });
  // walkers in aisles (pure function of time)
  const walkers = [];
  const paths = o.paths ?? [['x', -2.0, -10, 10], ['x', 8.6, 10, -10], ['z', 9.6, -9, 9], ['x', -8.4, -9, 9]];
  for (let i = 0; i < (o.walkers ?? 4); i++) {
    const waitress = i === 1;
    const c = waitress ? makeChar2({ female: true, top: 0xf0f0f0, vest: 0xb01820, jacket: true, bowtie: 0x101010, pants: 0x101010, heels: true, hairStyle: 'updo', hair: 0x3a2010, skin: 0xe8b894, seed: 90 }) : makeNPC(200 + i * 7 + (o.seed ?? 0));
    g.add(c.root);
    let tray = null;
    if (waitress) { tray = grp(g); mesh(geo.cyl(0.18, 0.18, 0.012, 12), mat(0xc0c0c8), 0, 0, 0, tray); for (let k = 0; k < 3; k++) { const f = grp(tray, Math.cos(k * 2.1) * 0.08, 0.006, Math.sin(k * 2.1) * 0.08); mesh(geo.cyl(0.004, 0.004, 0.09, 4), mat(0xe0f0f8), 0, 0.045, 0, f); mesh(geo.cyl(0.026, 0.017, 0.12, 6), mat(0xf0d060, { emissive: 0x302000 }), 0, 0.15, 0, f); } }
    walkers.push({ c, p: paths[i % paths.length], sp: 0.9 + r() * 0.35, ph: r(), tray });
  }
  // dealers
  const dealers = [];
  const hideHero = o.hideHeroDealer;
  tables.forEach((t, i) => { if (i % 2 && !o.noDealers) return; const d = makeChar2({ top: 0xf0f0f0, vest: 0x101010, jacket: true, bowtie: 0x8a0a0a, pants: 0x101010, hairStyle: r() < 0.5 ? 'short' : 'updo', female: r() < 0.4, hair: 0x2a1a10, skin: [0xe0a882, 0xf2c8a8, 0xb07850][i % 3], seed: 60 + i }); d.root.position.set(t.x + (t.k === 'r' ? 0.3 : 0), 0, t.z - (t.k === 'r' ? 0.95 : 0.35)); if (hideHero && i === 4) return; g.add(d.root); dealers.push(d); });
  const hall = {
    g, W, D, H, tables, lamps, panels, slots, windows, npcs, dealers, seats, walkers, sconces,
    light(focus, o2 = {}) {
      const warm = o2.warm ?? 0, win = o2.win ?? 0, panelOn = o2.panels ?? (1 - warm);
      const lampCol = lerpColor(0xd8e0ff, 0xffa050, warm).multiplyScalar(o2.lampK ?? 1);
      const sorted = [...lamps].sort((a, b) => a.pos.distanceToSquared(focus) - b.pos.distanceToSquared(focus)).slice(0, o2.nLamps ?? 5);
      const pts = sorted.map(l => ({ pos: l.pos.toArray(), col: lampCol, range: 4.2 + warm * 1.5 }));
      if (o2.extra) pts.push(o2.extra);
      lamps.forEach(l => { setCol(l.bulbM, lerpColor(0xe8f0ff, 0xffd080, warm)); setCol(l.under, lerpColor(0xd8e0ff, 0xffc070, warm));
        setCol(l.halo.material, lerpColor(0x404858, 0x905020, warm)); setCol(l.tpool.material, lerpColor(0x283038, 0x503018, warm)); setCol(l.fpool.material, lerpColor(0x141820, 0x3a1c0c, warm)); });
      sconces.forEach(sc => { setCol(sc.h.material, lerpColor(0x302010, 0x805020, warm)); });
      panels.forEach(m => setCol(m, lerpColor(0x202024, 0xf4f4ff, panelOn)));
      windows.forEach(w => { w.cover.visible = w.closed ?? !o.windowsOpen; });
      setLights({
        amb: lerpColor(lerpColor(0x282c38, 0x5a3420, warm), 0x8a8a90, win * 0.6),
        sky: lerpColor(lerpColor(0x404858, 0x3a2418, warm), 0xa0b0c8, win * 0.6).multiplyScalar(0.5 + panelOn * 0.5),
        ground: lerpColor(0x1a0a06, 0x4a2010, warm),
        dirs: [{ dir: [0, -1, 0.2], col: lerpColor(0x000000, 0x6a6a78, panelOn * (1 - warm)) }, { dir: [-1, -0.4, 0], col: lerpColor(0x000000, 0xfff0d0, win) }],
        pts, fog: lerpColor(lerpColor(0x0c0c12, 0x140804, warm), 0x8090a0, win * 0.5), fogNear: o2.fogNear ?? 8, fogFar: o2.fogFar ?? 24,
      });
    },
    update(t) {
      tables.forEach((tt, i) => tt.t.update(t + i));
      npcs.forEach(({ c, ph }) => { pose(c, { ...P2.sit(), lsx: -0.9, rsx: -0.9 - Math.max(0, Math.sin(t * 1.3 + ph)) * 0.3, lex: -0.9, rex: -0.9, nx: 0.2 + Math.sin(t * 0.7 + ph) * 0.05, ny: Math.sin(t * 0.4 + ph) * 0.3 }); c.setFace(['neutral', 'smile', 'happy', 'neutral'][Math.floor(ph) % 4], t); });
      dealers.forEach((d, i) => { pose(d, { ...P.idle(t + i), lsx: -0.8, rsx: -0.8, lex: -0.9, rex: -0.9 }); d.setFace('smile', t); });
      slots.forEach((s, i) => { setCol(s.led, ((Math.floor(t * 3) + i) % 4) ? 0x40a0ff : 0xff40c0); s.top.uniforms.uUvOff.value.x = t * 0.15 + i * 0.3; const k = 0.85 + 0.15 * Math.sin(t * 4 + i); setCol(s.scr, new THREE.Color(k, k, k)); });
      walkers.forEach((w) => {
        const [ax, fixed, a0, a1] = w.p; const L = Math.abs(a1 - a0); const d = ((t * w.sp + w.ph * 2 * L) % (2 * L) + 2 * L) % (2 * L);
        const fwd = d < L; const pos = a0 + Math.sign(a1 - a0) * (fwd ? d : 2 * L - d); const dir = Math.sign(a1 - a0) * (fwd ? 1 : -1);
        if (ax === 'x') { w.c.root.position.set(pos, 0, fixed); w.c.root.rotation.y = dir > 0 ? Math.PI / 2 : -Math.PI / 2; }
        else { w.c.root.position.set(fixed, 0, pos); w.c.root.rotation.y = dir > 0 ? 0 : Math.PI; }
        const wk = P.walk(t * w.sp * 0.95 + w.ph * 10, 1.0, 0.85);
        pose(w.c, w.tray ? { ...wk, lsx: -1.35, lex: -0.35, lsz: 0.1 } : wk);
        w.c.setFace(w.tray ? 'smile' : 'neutral', t);
        if (w.tray) { w.c.arms[0].hand.updateWorldMatrix(true, false); const hp = new THREE.Vector3().setFromMatrixPosition(w.c.arms[0].hand.matrixWorld); w.tray.position.set(hp.x, hp.y + 0.05, hp.z); }
      });
    },
  };
  return hall;
}
