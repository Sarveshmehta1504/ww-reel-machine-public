// Full-bleed illustrated backgrounds + construction-line overlays + print grain.
const L = require('./lib');
const { W, H, clamp, lerp, nz, rng, createCanvas } = L;

const KINDS = {
  cream: { base: '#efe3c8', ink: '#221a14', dark: false },
  peach: { base: '#e59a68', ink: '#2a160e', dark: false },
  sky:   { base: '#cfe0e3', ink: '#1b2230', dark: false },
  wood:  { base: '#d9ac72', ink: '#2a1a0e', dark: false },
  tile:  { base: '#eee6d2', ink: '#1d1d2a', dark: false },
  map:   { base: '#e8d6ac', ink: '#2a1f12', dark: false },
  navy:  { base: '#0e1024', ink: '#ece5d2', dark: true },
};

function lines(ctx, segs, col, w, a) { ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = w; ctx.globalAlpha = a; ctx.lineCap = 'round'; ctx.beginPath(); for (const s of segs) { ctx.moveTo(s[0], s[1]); for (let i = 2; i < s.length; i += 2) ctx.lineTo(s[i], s[i + 1]); } ctx.stroke(); ctx.restore(); }

// Static part of each background is cached per kind+seed (it only "boils" via the grain overlay).
const cache = new Map();
function staticBg(kind, seed, SC) {
  const key = kind + seed; if (cache.has(key)) return cache.get(key);
  const c = createCanvas(W * SC, H * SC), g = c.getContext('2d'); g.scale(SC, SC);
  const K = KINDS[kind], r = rng(seed * 97 + 5);
  g.fillStyle = K.base; g.fillRect(0, 0, W, H);
  // large soft tonal blotches (screen-print unevenness)
  for (let i = 0; i < 14; i++) {
    const x = r() * W, y = r() * H, rad = 150 + r() * 400;
    const gr = g.createRadialGradient(x, y, 0, x, y, rad);
    const dk = K.dark ? 'rgba(60,70,140,0.18)' : (r() < .5 ? 'rgba(120,50,30,0.10)' : 'rgba(255,245,220,0.16)');
    gr.addColorStop(0, dk); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  }
  if (kind === 'cream' || kind === 'sky') {
    // diagonal light shafts
    g.save(); g.globalAlpha = kind === 'cream' ? .35 : .3; g.fillStyle = kind === 'cream' ? '#f3cf8e' : '#ffffff';
    for (let i = -4; i < 14; i += 2) { g.beginPath(); const x = i * 190; g.moveTo(x, 0); g.lineTo(x + 120, 0); g.lineTo(x + 120 - H * .8, H); g.lineTo(x - H * .8, H); g.fill(); }
    g.restore();
  }
  if (kind === 'peach') {
    // fruit-skin hatching: curved strokes, heavier in the lower right
    const segs = []; for (let i = 0; i < 2600; i++) { const x = r() * W, y = r() * H, a = -.6 + r() * .3, len = 10 + r() * 30; if (r() < (x + y) / (W + H) * 1.3) segs.push([x, y, x + Math.cos(a) * len, y + Math.sin(a) * len]); }
    lines(g, segs, '#8e2f2a', 1.1, .35);
    const s2 = []; for (let y = -H; y < H * 2; y += 7) s2.push([0, y, W, y + W * .45]); lines(g, s2, '#5a2014', .6, .12);
  }
  if (kind === 'wood') {
    const segs = []; for (let y = 0; y < H; y += 5 + r() * 5) { const s = []; for (let x = -10; x <= W + 10; x += 40) s.push(x, y + Math.sin(x * .004 + y * .05) * 6 + nz(x * .01, y | 0, 0) * 4); segs.push(s); }
    lines(g, segs, '#6e4320', 1, .35);
    for (let k = 0; k < 4; k++) { const cx = r() * W, cy = r() * H; for (let q = 1; q < 7; q++) { const s = []; for (let a = 0; a <= 6.3; a += .2) s.push(cx + Math.cos(a) * q * 9, cy + Math.sin(a) * q * 4); segs.length = 0; lines(g, [s], '#5a3417', 1.2, .5); } }
    for (let x = 0; x < W; x += 240 + r() * 40) lines(g, [[x, 0, x, H]], '#4a2a12', 2.2, .45);
  }
  if (kind === 'tile') {
    const S = 120;
    for (let y = 0; y < H / S + 1; y++) for (let x = 0; x < W / S + 1; x++) {
      if ((x + y) % 2) { g.fillStyle = '#b9d0dc'; g.globalAlpha = .45; g.fillRect(x * S + 2, y * S + 2, S - 4, S - 4); }
      g.globalAlpha = .25; g.strokeStyle = '#4d6f8c'; g.lineWidth = 1.4; const cx = x * S + S / 2, cy = y * S + S / 2;
      for (let k = 0; k < 4; k++) { g.beginPath(); g.ellipse(cx + Math.cos(k * Math.PI / 2) * 14, cy + Math.sin(k * Math.PI / 2) * 14, 13, 6, k * Math.PI / 2, 0, 7); g.stroke(); }
      g.beginPath(); g.arc(cx, cy, 4, 0, 7); g.stroke(); g.globalAlpha = 1;
    }
    const s = []; for (let i = 0; i <= W / S; i++) s.push([i * S, 0, i * S, H]); for (let j = 0; j <= H / S; j++) s.push([0, j * S, W, j * S]); lines(g, s, '#3d4a5a', 1.2, .35);
  }
  if (kind === 'map') {
    // topographic contour lines
    for (let lv = 0; lv < 22; lv++) { const s = []; const cx = W * .5, cy = H * .5; for (let a = 0; a <= 6.3; a += .05) { const rr = 60 + lv * 45 + nz(a * 2 + lv * .3, 3, 0) * 50; s.push(cx + Math.cos(a) * rr * 1.5, cy + Math.sin(a) * rr); } lines(g, [s], '#9b7a45', 1.2, .35); }
    const dots = []; for (let i = 0; i < 1200; i++) { const x = r() * W, y = r() * H; dots.push([x, y, x + 1.5, y + 1]); } lines(g, dots, '#6b4d24', 1.6, .35);
  }
  if (kind === 'navy') {
    // faint blueprint grid + stipple starfield
    const s = []; for (let x = 0; x < W; x += 60) s.push([x, 0, x, H]); for (let y = 0; y < H; y += 60) s.push([0, y, W, y]); lines(g, s, '#3a4180', 1, .18);
    const st = []; for (let i = 0; i < 2500; i++) { const x = r() * W, y = r() * H; st.push([x, y, x + .8, y + .8]); } lines(g, st, '#8f96d8', 1.6, .35);
  }
  // hatched corner shading (engraving vignette)
  const hs = []; for (let d = -H; d < W; d += 6) hs.push([d, H, d + H, 0]);
  g.save(); const vg = g.createRadialGradient(W / 2, H / 2, H * .45, W / 2, H / 2, W * .75); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, K.dark ? 'rgba(120,130,220,0.25)' : 'rgba(60,25,10,0.35)');
  g.strokeStyle = vg; g.lineWidth = 1; g.beginPath(); for (const q of hs) { g.moveTo(q[0], q[1]); g.lineTo(q[2], q[3]); } g.stroke();
  const vg2 = g.createRadialGradient(W / 2, H / 2, H * .5, W / 2, H / 2, W * .8); vg2.addColorStop(0, 'rgba(0,0,0,0)'); vg2.addColorStop(1, K.dark ? 'rgba(0,0,0,0.5)' : 'rgba(70,30,10,0.28)'); g.fillStyle = vg2; g.fillRect(0, 0, W, H);
  g.restore();
  cache.set(key, c); return c;
}

// Animated construction lines: pastel concentric rings, tick rulers, drifting slowly.
function construct(ctx, kind, seed, t) {
  const r = rng(seed * 31 + 7), dark = KINDS[kind].dark;
  const pal = dark ? ['#7b7fe0', '#d05aa8', '#58c4a8', '#e6c46a'] : ['#6f7fd0', '#d0609a', '#e0a53a', '#4aa39a'];
  ctx.save(); ctx.lineWidth = 1.2;
  for (let k = 0; k < 2; k++) {
    const cx = 200 + r() * 1520, cy = 150 + r() * 780; const col = pal[k % 4];
    ctx.strokeStyle = col; ctx.globalAlpha = dark ? .35 : .28;
    for (let q = 0; q < 5; q++) { ctx.beginPath(); ctx.arc(cx, cy, 90 + q * 70 + Math.sin(t * .7 + q) * 8, 0, Math.PI * 2); ctx.stroke(); }
    // rotating tick ring
    const a0 = t * .15 * (k ? -1 : 1); ctx.beginPath();
    for (let i = 0; i < 72; i++) { const a = a0 + i / 72 * Math.PI * 2, R1 = 400, R2 = R1 + (i % 6 ? 8 : 18); ctx.moveTo(cx + Math.cos(a) * R1, cy + Math.sin(a) * R1); ctx.lineTo(cx + Math.cos(a) * R2, cy + Math.sin(a) * R2); }
    ctx.stroke();
  }
  // long ruler guide lines with ticks
  for (let k = 0; k < 2; k++) {
    const x0 = r() * W, y0 = r() * H, an = -1.1 + r() * .4 + k * .2, len = 1500;
    const dx = Math.cos(an), dy = Math.sin(an); ctx.strokeStyle = pal[(k + 2) % 4]; ctx.globalAlpha = dark ? .4 : .3;
    ctx.beginPath(); ctx.moveTo(x0 - dx * len / 2, y0 - dy * len / 2); ctx.lineTo(x0 + dx * len / 2, y0 + dy * len / 2);
    for (let i = -20; i <= 20; i++) { const px = x0 + dx * i * 36, py = y0 + dy * i * 36, tl = i % 5 ? 7 : 16; ctx.moveTo(px - dy * tl, py + dx * tl); ctx.lineTo(px + dy * tl, py - dx * tl); }
    ctx.stroke();
  }
  ctx.restore();
}

// Print grain: speckle texture reused with a jittered offset every boil step.
let grain = null;
function grainOverlay(ctx, SC, boil) {
  if (!grain) {
    const c = createCanvas(W * SC + 64, H * SC + 64), g = c.getContext('2d');
    const id = g.createImageData(c.width, c.height), d = id.data, r = rng(3);
    for (let i = 0; i < d.length; i += 4) { const v = r(); if (v < .06) { d[i] = d[i + 1] = d[i + 2] = 20; d[i + 3] = 60 + r() * 60; } else if (v > .95) { d[i] = 255; d[i + 1] = 248; d[i + 2] = 230; d[i + 3] = 50 + r() * 50; } }
    g.putImageData(id, 0, 0); grain = c;
  }
  const ox = (L.hash(1, 9, boil) * .5 + .5) * 60, oy = (L.hash(2, 9, boil) * .5 + .5) * 60;
  ctx.drawImage(grain, -ox, -oy);
}

module.exports = { KINDS, staticBg, construct, grainOverlay };
