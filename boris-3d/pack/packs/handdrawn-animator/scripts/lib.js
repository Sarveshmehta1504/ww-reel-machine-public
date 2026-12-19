// Hand-drawn rendering toolkit: seeded noise, wobbly "boiling" ink strokes,
// watercolor washes, hatching, handwritten text, stroke-sequenced icons.
const { createCanvas, GlobalFonts } = require('@napi-rs/canvas');

// Handwriting fonts. Defaults are Windows fonts; override with FONT_INK / FONT_PRINT / FONT_PRINTB
// (paths to .ttf). Missing fonts fall back to the system default silently.
const fsx = require('fs'), path = require('path');
const WINF = process.env.WINDIR ? path.join(process.env.WINDIR, 'Fonts') : 'C:/Windows/Fonts';
for (const [fam, env, file] of [['Ink', 'FONT_INK', 'Inkfree.ttf'], ['PrintB', 'FONT_PRINTB', 'segoescb.ttf'], ['Print', 'FONT_PRINT', 'segoesc.ttf']]) {
  const p = process.env[env] || path.join(WINF, file);
  if (fsx.existsSync(p)) GlobalFonts.registerFromPath(p, fam); else console.warn(`[lib] font for ${fam} not found (${p}); set ${env}`);
}

const W = 1920, H = 1080;
const INK = '#231c18';
const PAL = {
  ink: INK, paper: '#f4ecdb',
  coral: '#e2624b', teal: '#2f8f8a', ochre: '#e0a53a', sage: '#86a86b',
  blue: '#4a78b5', plum: '#8a5a8f', rose: '#e79a9a', sky: '#8cc3dd', sand: '#d9c08e',
};

// style: 'sketchbook' (clean ink + watercolor on paper) | 'illustrated' (hatching, shadows, pencil passes)
const S = { boil: 0, frame: 0, ink: INK, dark: false, style: 'illustrated' };
function setFrame(f) { S.frame = f; S.boil = Math.floor(f / 3); }

// ---------- math ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const easeOut = t => { t = clamp(t); return 1 - Math.pow(1 - t, 3); };
const easeBack = t => { t = clamp(t); const c = 1.70158, c3 = c + 1; return 1 + c3 * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const appear = (t, t0, dur = .6) => clamp((t - t0) / dur);
const window01 = (t, a, b, fi = .4, fo = .4) => Math.min(clamp((t - a) / fi), clamp((b - t) / fo));

function hash(i, s = 0, b = S.boil) {
  let h = Math.imul(i | 0, 374761393) ^ Math.imul(s | 0, 668265263) ^ Math.imul(b | 0, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967295 * 2 - 1;
}
function nz(x, s = 0, b = S.boil) {
  const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
  return lerp(hash(i, s, b), hash(i + 1, s, b), u);
}
function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// ---------- geometry ----------
function resample(pts, step = 7, closed = false) {
  const P = closed ? pts.concat([pts[0]]) : pts;
  const out = [P[0]]; let carry = 0;
  for (let i = 1; i < P.length; i++) {
    const [x0, y0] = P[i - 1], [x1, y1] = P[i];
    const d = Math.hypot(x1 - x0, y1 - y0); if (d === 0) continue;
    let s = step - carry;
    while (s <= d) { out.push([x0 + (x1 - x0) * s / d, y0 + (y1 - y0) * s / d]); s += step; }
    carry = d - (s - step);
  }
  const last = P[P.length - 1]; const l = out[out.length - 1];
  if (Math.hypot(last[0] - l[0], last[1] - l[1]) > .5) out.push(last);
  return out;
}
const circlePts = (cx, cy, r, n = 40, a0 = 0, ry = r) => {
  const p = []; for (let i = 0; i <= n; i++) { const a = a0 + i / n * Math.PI * 2; p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * ry]); } return p;
};
const rectPts = (x, y, w, h) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]];
function roundRectPts(x, y, w, h, r) {
  const p = []; const c = (cx, cy, a0) => { for (let i = 0; i <= 6; i++) { const a = a0 + i / 6 * Math.PI / 2; p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } };
  c(x + w - r, y + r, -Math.PI / 2); c(x + w - r, y + h - r, 0); c(x + r, y + h - r, Math.PI / 2); c(x + r, y + r, Math.PI); p.push(p[0]); return p;
}
const polyPts = (cx, cy, r, n, a0 = -Math.PI / 2) => { const p = []; for (let i = 0; i <= n; i++) { const a = a0 + i / n * Math.PI * 2; p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } return p; };
function starPts(cx, cy, r, r2, n = 5, a0 = -Math.PI / 2) { const p = []; for (let i = 0; i <= n * 2; i++) { const a = a0 + i / (n * 2) * Math.PI * 2; const rr = i % 2 ? r2 : r; p.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } return p; }
function arcPts(cx, cy, r, a0, a1, n = 24) { const p = []; for (let i = 0; i <= n; i++) { const a = lerp(a0, a1, i / n); p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } return p; }
function bezPts(p0, p1, p2, n = 24) { const p = []; for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; p.push([u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0], u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]]); } return p; }
function spiralPts(cx, cy, r0, r1, turns, a0 = 0, n = 120) { const p = []; for (let i = 0; i <= n; i++) { const t = i / n, a = a0 + t * turns * Math.PI * 2, r = lerp(r0, r1, t); p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } return p; }
function xform(pts, x, y, s, rot = 0) { const c = Math.cos(rot), sn = Math.sin(rot); return pts.map(([a, b]) => [x + (a * c - b * sn) * s, y + (a * sn + b * c) * s]); }

// ---------- strokes ----------
// Draws a wobbly ink line. prog in [0,1] trims along length (the "draw-on").
function stroke(ctx, pts, o = {}) {
  const { w = 3.2, col = S.ink, prog = 1, amp = 1.5, seed = 7, passes = 2, closed = false, alpha = 1, freq = .09 } = o;
  if (prog <= 0 || pts.length < 2) return;
  const R = resample(pts, 6, closed);
  if (R.length < 2) return; const n = Math.min(R.length, Math.max(2, Math.ceil(R.length * clamp(prog))));
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = col;
  const PENC = ['#6f7fd0', '#d0609a', '#e0a53a', '#4aa39a'];
  const ill = S.style === 'illustrated';
  for (let p = 0; p < passes + (passes > 1 && ill ? 1 : 0); p++) {
    const pencil = p === passes; ctx.strokeStyle = pencil ? PENC[Math.abs(seed) % 4] : col;
    ctx.globalAlpha = alpha * (p === 0 ? .92 : pencil ? .45 : .45);
    ctx.lineWidth = p === 0 ? w * (ill ? 1.15 : 1) : pencil ? Math.max(1, w * .35) : w * .45;
    ctx.beginPath();
    const sd = seed * 13 + p * 101; const ampP = amp * (p === passes ? 2.6 : 1);
    for (let i = 0; i < n; i++) {
      const [x, y] = R[i];
      const ox = nz(i * freq, sd) * ampP + nz(i * .5, sd + 3) * amp * .25;
      const oy = nz(i * freq, sd + 51) * ampP + nz(i * .5, sd + 9) * amp * .25;
      if (i === 0) ctx.moveTo(x + ox, y + oy); else ctx.lineTo(x + ox, y + oy);
    }
    ctx.stroke();
  }
  ctx.restore();
}
// Watercolor wash: layered translucent jittered blobs.
function wash(ctx, pts, col, o = {}) {
  const { alpha = .55, seed = 3, amp = 4, layers = 3 } = o;
  if (alpha <= 0) return;
  const R = resample(pts, 14, true);
  ctx.save(); ctx.fillStyle = col; if (S.style === 'illustrated') ctx.translate(2.5, 2);
  for (let l = 0; l < layers; l++) {
    ctx.globalAlpha = alpha / layers * 1.4;
    ctx.beginPath();
    R.forEach(([x, y], i) => {
      const ox = nz(i * .21, seed * 7 + l * 31, 0) * amp + nz(i * .6, seed + l, S.boil) * 1.2;
      const oy = nz(i * .21, seed * 7 + l * 31 + 5, 0) * amp + nz(i * .6, seed + l + 9, S.boil) * 1.2;
      i ? ctx.lineTo(x + ox, y + oy) : ctx.moveTo(x + ox, y + oy);
    });
    ctx.closePath(); ctx.fill();
  }
  ctx.restore();
  if (o.tex !== false && S.style === 'illustrated') texture(ctx, R, alpha, seed);
}
// Hatched cast shadow offset down-right of a shape.
function shadow(ctx, pts, a = 1) {
  if (S.style !== 'illustrated') return;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of pts) { if (x < x0) x0 = x; if (y < y0) y0 = y; if (x > x1) x1 = x; if (y > y1) y1 = y; }
  const sz = Math.max(x1 - x0, y1 - y0); if (sz < 16) return; const dx = Math.min(14, sz * .07), dy = Math.min(16, sz * .09);
  ctx.save(); ctx.translate(dx, dy); ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); ctx.clip();
  ctx.globalAlpha = .5 * a; ctx.strokeStyle = S.dark ? '#000' : '#3a1a0c'; ctx.lineWidth = 1.3; ctx.beginPath();
  for (let d = -(y1 - y0); d < x1 - x0; d += 4) { ctx.moveTo(x0 + d, y1); ctx.lineTo(x0 + d + (y1 - y0), y0); }
  ctx.stroke(); ctx.globalAlpha = .12 * a; ctx.fillStyle = S.dark ? '#000' : '#3a1a0c'; ctx.fill(); ctx.restore();
}
// Engraving-style shading inside a shape: gradient cross-hatch toward the lower right + stipple.
function texture(ctx, R, alpha, seed) {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const [x, y] of R) { if (x < x0) x0 = x; if (y < y0) y0 = y; if (x > x1) x1 = x; if (y > y1) y1 = y; }
  const w = x1 - x0, h = y1 - y0; if (w < 14 || h < 14) return;
  ctx.save(); ctx.beginPath(); R.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); ctx.clip();
  const g = ctx.createLinearGradient(x0, y0, x1, y1); const sh = S.dark ? '10,10,30' : '50,20,10';
  g.addColorStop(0, `rgba(${sh},0)`); g.addColorStop(.45, `rgba(${sh},0)`); g.addColorStop(1, `rgba(${sh},${.55 * Math.min(1, alpha * 1.4)})`);
  ctx.strokeStyle = g; ctx.lineWidth = 1; ctx.beginPath();
  const gap = Math.max(3.5, Math.min(7, w / 14));
  for (let d = -h; d < w; d += gap) { ctx.moveTo(x0 + d, y1); ctx.lineTo(x0 + d + h, y0); }
  if (w > 60) for (let d = 0; d < w + h; d += gap * 1.6) { ctx.moveTo(x0 + d, y0); ctx.lineTo(x0 + d - h * .7, y1); }
  ctx.stroke();
  // stipple
  const n = Math.min(260, (w * h) / 260 | 0); ctx.fillStyle = S.dark ? 'rgba(255,250,235,0.35)' : 'rgba(40,15,5,0.28)'; ctx.globalAlpha = Math.min(1, alpha * 1.3);
  for (let i = 0; i < n; i++) { const px = x0 + (hash(i, seed, 0) * .5 + .5) * w, py = y0 + (hash(i, seed + 7, 0) * .5 + .5) * h; ctx.fillRect(px, py, 1.3, 1.3); }
  ctx.restore();
}
// Pencil-ish hatching clipped to shape.
function hatch(ctx, pts, o = {}) {
  const { gap = 11, ang = -.8, col = S.ink, w = 1.4, alpha = .5, prog = 1, seed = 1 } = o;
  if (prog <= 0) return;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  pts.forEach(([x, y]) => { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); });
  ctx.save(); ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); ctx.clip();
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, r = Math.hypot(x1 - x0, y1 - y0) / 2 + 10;
  const c = Math.cos(ang), s = Math.sin(ang); const n = Math.floor(2 * r / gap);
  const lim = Math.ceil(n * clamp(prog));
  for (let i = 0; i < lim; i++) {
    const d = -r + i * gap; const px = cx - s * d, py = cy + c * d;
    stroke(ctx, [[px - c * r, py - s * r], [px + c * r, py + s * r]], { w, col, alpha, passes: 1, amp: 1.2, seed: seed + i });
  }
  ctx.restore();
}
function arrow(ctx, a, b, o = {}) {
  const { prog = 1, bow = .15, head = 18 } = o;
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = b[0] - a[0], dy = b[1] - a[1];
  const c = [mx - dy * bow, my + dx * bow];
  const P = bezPts(a, c, b, 30);
  stroke(ctx, P, { ...o, prog: clamp(prog * 1.15) });
  if (prog > .85) {
    const k = clamp((prog - .85) / .15); const e = P[P.length - 1], q = P[P.length - 4];
    const an = Math.atan2(e[1] - q[1], e[0] - q[0]);
    const h1 = [e[0] - Math.cos(an - .45) * head, e[1] - Math.sin(an - .45) * head];
    const h2 = [e[0] - Math.cos(an + .45) * head, e[1] - Math.sin(an + .45) * head];
    stroke(ctx, [h1, e, h2], { ...o, prog: k, seed: (o.seed || 1) + 9 });
  }
}
function dots(ctx, x, y, r, col = S.ink, alpha = 1) { ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x + nz(1, x | 0) * .6, y + nz(2, y | 0) * .6, r, 0, 7); ctx.fill(); ctx.restore(); }

// ---------- text ----------
function hand(ctx, str, x, y, size, o = {}) {
  const { col = S.ink, align = 'center', prog = 1, font = 'Ink', rot = 0, alpha = 1, bold = false, wobble = 1 } = o;
  if (prog <= 0 || alpha <= 0) return 0;
  ctx.save();
  ctx.font = `${bold ? 'bold ' : ''}${size}px ${font}`;
  const wd = ctx.measureText(str).width;
  let sx = align === 'center' ? x - wd / 2 : align === 'right' ? x - wd : x;
  ctx.translate(sx, y); ctx.rotate(rot + nz(.5, (x * 3 + y) | 0) * .006 * wobble);
  ctx.globalAlpha = alpha; ctx.fillStyle = col; ctx.textBaseline = 'middle';
  // Write-on: characters appear in order, the leading one fades/scales in.
  const chars = [...str]; const nv = chars.length * clamp(prog);
  let cx = 0;
  for (let i = 0; i < chars.length; i++) {
    const ch = chars[i], cw = ctx.measureText(ch).width;
    const a = clamp(nv - i);
    if (a <= 0) break;
    ctx.globalAlpha = alpha * a;
    const jy = nz(i * .7, 77 + (y | 0)) * size * .018 * wobble, jr = nz(i * .9, 33 + (x | 0)) * .03 * wobble;
    ctx.save(); ctx.translate(cx + cw / 2, jy); ctx.rotate(jr); ctx.fillText(ch, -cw / 2, 0); ctx.restore();
    cx += cw;
  }
  ctx.restore();
  return wd;
}
function measure(ctx, str, size, font = 'Ink') { ctx.save(); ctx.font = `${size}px ${font}`; const w = ctx.measureText(str).width; ctx.restore(); return w; }
// Underline squiggle
function underline(ctx, x0, x1, y, o = {}) {
  const p = []; for (let x = x0; x <= x1; x += 8) p.push([x, y + Math.sin(x * .05) * 2]);
  stroke(ctx, p, { w: 4, ...o });
}
function scribbleOut(ctx, x0, y0, x1, y1, o = {}) {
  const p = []; const n = 9; for (let i = 0; i <= n; i++) { const t = i / n; p.push([lerp(x0, x1, t) + (i % 2 ? 12 : -12), i % 2 ? y0 : y1]); }
  stroke(ctx, p, { w: 3.5, col: PAL.coral, ...o });
}

// ---------- icon system ----------
// An icon is a list of strokes {p, closed, fill, w, col, fa}; sequencing gives stroke-by-stroke draw-on.
function drawStrokes(ctx, strokes, prog = 1, o = {}) {
  const n = strokes.length; const seed0 = o.seed || 1;
  // fills first (under ink), fading in after their stroke completes
  strokes.forEach((s, i) => { const p = clamp(prog * n - i); if (s.fill && p > .3 && o.shadow !== false && S.style === 'illustrated') shadow(ctx, s.p, (o.alpha ?? 1) * clamp((p - .3) / .7)); });
  strokes.forEach((s, i) => {
    const p = clamp(prog * n - i);
    if (s.fill && p > 0) wash(ctx, s.p, s.fill, { alpha: (s.fa ?? .6) * clamp((p - .4) / .6) * (o.alpha ?? 1), seed: seed0 + i });
    if (s.hatch && p > .6) hatch(ctx, s.p, { ...s.hatch, prog: clamp((p - .6) / .4), seed: seed0 + i });
  });
  strokes.forEach((s, i) => {
    const p = clamp(prog * n - i);
    if (p > 0 && !s.noStroke) stroke(ctx, s.p, { w: s.w ?? o.w ?? 3.2, col: s.col === INK || !s.col ? S.ink : s.col, prog: p, seed: seed0 + i * 3, closed: s.closed, alpha: o.alpha ?? 1, amp: o.amp ?? 1.5 });
  });
}
const I = {}; // icon builders: (x,y,s) -> strokes; s = half-size in px
I.star = (x, y, s) => [{ p: starPts(x, y, s, s * .45), fill: PAL.ochre, fa: .8 }];
I.snowflake = (x, y, s) => {
  const out = [];
  for (let k = 0; k < 6; k++) {
    const a = k * Math.PI / 3, c = Math.cos(a), sn = Math.sin(a);
    const P = (d, o) => [x + c * d - sn * o, y + sn * d + c * o];
    out.push({ p: [P(0, 0), P(s, 0)], w: 3 });
    for (const d of [.45, .72]) { const L = s * (d === .45 ? .32 : .22); out.push({ p: [P(s * d + L * .6, -L), P(s * d, 0), P(s * d + L * .6, L)], w: 2.4, col: PAL.blue }); }
  }
  out.push({ p: polyPts(x, y, s * .16, 6), w: 2, fill: PAL.sky }); return out;
};
I.planet = (x, y, s) => [
  { p: circlePts(x, y, s * .62), fill: PAL.coral, fa: .6 },
  { p: [[x - s * .5, y - s * .12], [x + s * .5, y - s * .2]], w: 1.6 },
  { p: [[x - s * .55, y + s * .15], [x + s * .5, y + s * .1]], w: 1.6 },
  { p: circlePts(x, y, s, 40, -.1, s * .26).slice(0, 34), w: 3 },
];
I.person = (x, y, s) => [
  { p: circlePts(x, y - s * .62, s * .26), fill: PAL.rose },
  { p: [[x, y - s * .36], [x, y + s * .3]] },
  { p: [[x - s * .45, y - s * .05], [x, y - s * .2], [x + s * .45, y - s * .05]] },
  { p: [[x - s * .35, y + s * .95], [x, y + s * .3], [x + s * .35, y + s * .95]] },
];
I.galaxy = (x, y, s) => [
  { p: circlePts(x, y, s * .22), fill: PAL.ochre, fa: .7, w: 2 },
  { p: spiralPts(x, y, s * .18, s, 1.25, 0), w: 3, col: PAL.plum },
  { p: spiralPts(x, y, s * .18, s, 1.25, Math.PI), w: 3, col: PAL.plum },
  { p: circlePts(x, y, s * .9, 40, 0, s * .7), noStroke: true, fill: PAL.plum, fa: .25 },
];
I.hotdog = (x, y, s) => [
  { p: roundRectPts(x - s, y - s * .18, s * 2, s * .5, s * .25), fill: PAL.ochre, fa: .7 },
  { p: roundRectPts(x - s * 1.12, y - s * .38, s * 2.24, s * .36, s * .18), fill: PAL.coral, fa: .75 },
  { p: (() => { const p = []; for (let i = 0; i <= 30; i++) { const t = i / 30; p.push([x - s * .85 + t * s * 1.7, y - s * .2 + Math.sin(t * 18) * s * .07]); } return p; })(), col: PAL.ochre, w: 5 },
];
I.lego = (x, y, s, col = PAL.coral) => [
  { p: rectPts(x - s, y - s * .35, s * 2, s * .8), fill: col, fa: .75 },
  ...[-.62, -.2, .22, .64].map(k => ({ p: rectPts(x + k * s - s * .15, y - s * .55, s * .3, s * .2), fill: col, fa: .75, w: 2.2 })),
];
I.brickwork = (x, y, s) => { const out = []; for (let r = 0; r < 3; r++) for (let c = 0; c < 3 - (r % 2 ? 1 : 0); c++) { const w = s * .64, h = s * .36; const ox = x - s + c * w + (r % 2 ? w / 2 : 0); out.push({ p: rectPts(ox + 2, y - s * .6 + r * h, w - 4, h - 4), fill: '#c0643f', fa: .55, w: 2.2 }); } return out; };
I.ball = (x, y, s, col = PAL.teal, label = '') => {
  const out = [{ p: circlePts(x, y, s), fill: col, fa: .7 }];
  if (label) out.push({ p: circlePts(x, y, s * .42), fill: '#fff8ea', fa: .9, w: 1.8 });
  out.push({ p: arcPts(x - s * .25, y - s * .25, s * .45, Math.PI * 1.05, Math.PI * 1.45, 6), w: 2, col: '#fff8ea' });
  return out;
};
I.atom = (x, y, s) => [
  { p: circlePts(x, y, s * .16), fill: PAL.coral, fa: .9 },
  ...[0, Math.PI / 3, -Math.PI / 3].map(r => ({ p: xform(circlePts(0, 0, 1, 40, 0, .34), x, y, s, r), w: 2.4, col: PAL.blue })),
];
I.ant = (x, y, s, rot = 0) => {
  const B = (px, py) => { const c = Math.cos(rot), sn = Math.sin(rot); return [x + (px * c - py * sn) * s, y + (px * sn + py * c) * s]; };
  const blob = (cx, r, ry) => { const p = []; for (let i = 0; i <= 16; i++) { const a = i / 16 * Math.PI * 2; p.push(B(cx + Math.cos(a) * r, Math.sin(a) * ry)); } return p; };
  const legs = []; for (const k of [-1, 1]) for (const lx of [-.2, 0, .2]) legs.push({ p: [B(lx, 0), B(lx + .12, k * .3), B(lx - .05, k * .55)], w: 1.6 });
  return [{ p: blob(-.55, .3, .22), fill: INK, fa: .75, w: 2 }, { p: blob(0, .2, .15), fill: INK, fa: .75, w: 2 }, { p: blob(.4, .18, .16), fill: INK, fa: .75, w: 2 }, ...legs, { p: [B(.55, -.05), B(.8, -.28), B(.95, -.2)], w: 1.4 }, { p: [B(.55, .05), B(.8, .28), B(.95, .2)], w: 1.4 }];
};
I.neuron = (x, y, s) => {
  const out = [{ p: circlePts(x, y, s * .22), fill: PAL.rose, fa: .8 }];
  for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2 + .3; const e = [x + Math.cos(a) * s, y + Math.sin(a) * s]; out.push({ p: bezPts([x + Math.cos(a) * s * .2, y + Math.sin(a) * s * .2], [x + Math.cos(a + .4) * s * .6, y + Math.sin(a + .4) * s * .6], e, 10), w: 2.2 }); out.push({ p: [e, [e[0] + Math.cos(a - .6) * s * .2, e[1] + Math.sin(a - .6) * s * .2]], w: 1.6 }); }
  return out;
};
I.brain = (x, y, s) => {
  const out = [{ p: (() => { const p = []; for (let i = 0; i <= 50; i++) { const a = i / 50 * Math.PI * 2; const r = s * (1 + .09 * Math.sin(a * 9)); p.push([x + Math.cos(a) * r, y + Math.sin(a) * r * .72]); } return p; })(), fill: PAL.rose, fa: .6 }];
  out.push({ p: bezPts([x, y - s * .7], [x - s * .15, y], [x, y + s * .65]), w: 2.2 });
  for (const k of [-1, 1]) { out.push({ p: bezPts([x + k * s * .2, y - s * .35], [x + k * s * .7, y - s * .45], [x + k * s * .55, y + s * .05]), w: 2 }); out.push({ p: bezPts([x + k * s * .15, y + s * .2], [x + k * s * .5, y + s * .1], [x + k * s * .7, y + s * .35]), w: 2 }); }
  return out;
};
I.bulb = (x, y, s) => [
  { p: [...arcPts(x, y - s * .2, s * .6, Math.PI * .8, Math.PI * 2.2, 30), [x + s * .25, y + s * .55], [x - s * .25, y + s * .55], [x - s * .6 * Math.cos(Math.PI * .2), y - s * .2 + s * .6 * Math.sin(Math.PI * .2)]], fill: PAL.ochre, fa: .7 },
  { p: [[x - s * .22, y + s * .7], [x + s * .22, y + s * .7]] }, { p: [[x - s * .18, y + s * .83], [x + s * .18, y + s * .83]] },
  { p: [[x - s * .12, y + s * .5], [x - s * .12, y], [x, y - s * .15], [x + s * .12, y], [x + s * .12, y + s * .5]], w: 2, col: PAL.coral },
  ...[0, 1, 2, 3, 4].map(k => { const a = -Math.PI / 2 + (k - 2) * .55; return { p: [[x + Math.cos(a) * s * .85, y - s * .2 + Math.sin(a) * s * .85], [x + Math.cos(a) * s * 1.1, y - s * .2 + Math.sin(a) * s * 1.1]], w: 2.5 }; }),
];
I.gear = (x, y, s, rot = 0, teeth = 9, col = PAL.sand) => {
  const p = []; const n = teeth * 4;
  for (let i = 0; i <= n; i++) { const a = rot + i / n * Math.PI * 2; const r = (i % 4 < 2) ? s : s * .8; p.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); }
  return [{ p, fill: col, fa: .6 }, { p: circlePts(x, y, s * .28), w: 2.4 }];
};
I.magnifier = (x, y, s) => [{ p: circlePts(x - s * .2, y - s * .2, s * .55), fill: PAL.sky, fa: .35, w: 4 }, { p: [[x + s * .2, y + s * .2], [x + s * .8, y + s * .8]], w: 9 }];
I.can = (x, y, s) => [
  { p: [[x - s * .6, y - s * .3], [x + s * .4, y - s * .3], [x + s * .5, y + s * .6], [x - s * .5, y + s * .6], [x - s * .6, y - s * .3]], fill: PAL.teal, fa: .6 },
  { p: [[x + s * .45, y + s * .1], [x + s * 1.1, y - s * .5]], w: 5 }, { p: [[x + s, y - s * .62], [x + s * 1.25, y - s * .38]], w: 4 },
  { p: arcPts(x - s * .1, y - s * .3, s * .38, Math.PI, Math.PI * 2, 14), w: 4 },
];
I.laptop = (x, y, s) => [
  { p: rectPts(x - s, y - s * .75, s * 2, s * 1.2), fill: '#e8e1cf', fa: .5 },
  { p: [[x - s * 1.25, y + s * .45], [x + s * 1.25, y + s * .45], [x + s * 1.1, y + s * .62], [x - s * 1.1, y + s * .62], [x - s * 1.25, y + s * .45]], fill: PAL.sand, fa: .6 },
];
I.book = (x, y, s, col = PAL.teal) => [
  { p: [[x, y - s * .6], [x - s, y - s * .7], [x - s, y + s * .6], [x, y + s * .7], [x, y - s * .6]], fill: col, fa: .45 },
  { p: [[x, y - s * .6], [x + s, y - s * .7], [x + s, y + s * .6], [x, y + s * .7]], fill: col, fa: .45 },
  ...[-.3, 0, .3].map(k => ({ p: [[x - s * .8, y + k * s], [x - s * .2, y + k * s + 4]], w: 1.6 })),
  ...[-.3, 0, .3].map(k => ({ p: [[x + s * .2, y + k * s + 4], [x + s * .8, y + k * s]], w: 1.6 })),
];
I.drop = (x, y, s) => [{ p: [...bezPts([x, y - s], [x + s * .9, y + s * .1], [x + s * .55, y + s * .55], 14), ...arcPts(x, y + s * .35, s * .58, .35, Math.PI - .35, 16), ...bezPts([x - s * .55, y + s * .55], [x - s * .9, y + s * .1], [x, y - s], 14)], fill: PAL.sky, fa: .7 }, { p: arcPts(x - s * .1, y + s * .3, s * .3, Math.PI * .6, Math.PI * .95, 6), w: 2, col: '#fff' }];
I.flask = (x, y, s) => [
  { p: [[x - s * .2, y - s], [x - s * .2, y - s * .3], [x - s * .75, y + s * .8], [x + s * .75, y + s * .8], [x + s * .2, y - s * .3], [x + s * .2, y - s]], fill: PAL.sage, fa: .45 },
  { p: [[x - s * .3, y - s], [x + s * .3, y - s]] },
  { p: circlePts(x - s * .15, y + s * .45, s * .09), w: 1.6 }, { p: circlePts(x + s * .2, y + s * .3, s * .06), w: 1.6 },
];
I.ruler = (x, y, s) => { const out = [{ p: rectPts(x - s, y - s * .18, s * 2, s * .36), fill: PAL.ochre, fa: .6 }]; for (let i = 1; i < 10; i++) out.push({ p: [[x - s + i * s * .2, y - s * .18], [x - s + i * s * .2, y - s * .18 + (i % 2 ? s * .12 : s * .2)]], w: 1.6 }); return out; };
I.eye = (x, y, s, open = 1, look = [0, 0]) => {
  const o = Math.max(.05, open);
  const top = [], bot = [];
  for (let i = 0; i <= 24; i++) { const t = i / 24, px = x - s + t * 2 * s, k = Math.sin(t * Math.PI); top.push([px, y - k * s * .55 * o]); bot.push([px, y + k * s * .5 * o]); }
  const out = [{ p: [...top, ...bot.slice().reverse()], fill: '#fffaf0', fa: .6, noStroke: true }, { p: top, w: 4 }, { p: bot, w: 3.4 }];
  if (o > .3) out.push({ p: circlePts(x + look[0] * s * .3, y + look[1] * s * .15, s * .28 * Math.min(1, o * 1.3)), fill: PAL.teal, fa: .8, w: 2.4 });
  return out;
};
I.sprout = (x, y, s, g = 1) => [
  { p: bezPts([x, y], [x - s * .1, y - s * .5 * g], [x, y - s * g]), w: 3.5, col: '#4c6e3a' },
  { p: [[x, y - s * .7 * g], ...bezPts([x, y - s * .7 * g], [x - s * .6 * g, y - s * 1.2 * g], [x - s * .7 * g, y - s * .7 * g], 10), ...bezPts([x - s * .7 * g, y - s * .7 * g], [x - s * .3 * g, y - s * .5 * g], [x, y - s * .7 * g], 10)], fill: PAL.sage, fa: .8, w: 2.2 },
  { p: [[x, y - s * .8 * g], ...bezPts([x, y - s * .8 * g], [x + s * .6 * g, y - s * 1.35 * g], [x + s * .75 * g, y - s * .85 * g], 10), ...bezPts([x + s * .75 * g, y - s * .85 * g], [x + s * .3 * g, y - s * .6 * g], [x, y - s * .8 * g], 10)], fill: PAL.sage, fa: .8, w: 2.2 },
];
I.flag = (x, y, s, col = PAL.coral) => [{ p: [[x, y + s], [x, y - s]], w: 3.4 }, { p: [[x, y - s], [x + s * .9, y - s * .7], [x, y - s * .35]], fill: col, fa: .8 }];
I.shovel = (x, y, s) => [{ p: [[x - s * .9, y - s * .9], [x + s * .15, y + s * .15]], w: 6, col: '#7a5230' }, { p: [[x + s * .05, y + s * .35], [x + s * .35, y + s * .05], [x + s * .9, y + s * .5], [x + s, y + s], [x + s * .5, y + s * .9], [x + s * .05, y + s * .35]], fill: '#9aa0a6', fa: .7 }];
I.heart = (x, y, s, col = PAL.coral) => [{ p: [...bezPts([x, y + s * .8], [x - s * 1.3, y - s * .1], [x - s * .5, y - s * .7], 14), ...bezPts([x - s * .5, y - s * .7], [x, y - s * .75], [x, y - s * .25], 8), ...bezPts([x, y - s * .25], [x, y - s * .75], [x + s * .5, y - s * .7], 8), ...bezPts([x + s * .5, y - s * .7], [x + s * 1.3, y - s * .1], [x, y + s * .8], 14)], fill: col, fa: .75 }];
I.cloud = (x, y, s) => { const p = []; const bumps = [[-.7, .1, .38], [-.35, -.3, .45], [.15, -.4, .5], [.6, -.1, .4], [.45, .3, .35], [-.05, .35, .4], [-.5, .35, .33]]; for (let k = 0; k < bumps.length; k++) { const [bx, by, br] = bumps[k]; const a0 = Math.atan2(by, bx) - 1.5, a1 = a0 + 3; p.push(...arcPts(x + bx * s, y + by * s * .8, br * s, a0, a1, 10)); } p.push(p[0]); return [{ p, fill: '#fffaf0', fa: .7 }]; };
I.hammer = (x, y, s) => [{ p: [[x - s * .8, y + s * .8], [x + s * .2, y - s * .2]], w: 7, col: '#7a5230' }, { p: [[x - s * .1, y - s * .7], [x + s * .7, y + s * .1], [x + s * .9, y - s * .1], [x + s * .1, y - s * .9], [x - s * .1, y - s * .7]], fill: '#8d9399', fa: .75 }];
I.scroll = (x, y, s) => [{ p: rectPts(x - s * .75, y - s, s * 1.5, s * 2), fill: '#fbf3e0', fa: .8 }, { p: circlePts(x - s * .75, y - s, s * .12), w: 2 }, { p: circlePts(x + s * .75, y + s, s * .12), w: 2 }, ...[-.6, -.3, 0, .3, .6].map((k, i) => ({ p: [[x - s * .5, y + k * s], [x + s * (i % 2 ? .25 : .5), y + k * s]], w: 1.8 }))];

function icon(ctx, name, x, y, s, prog = 1, o = {}, ...args) {
  if (prog <= 0) return;
  const pop = o.pop === false ? 1 : easeBack(clamp(prog * 1.6));
  const sc = s * lerp(.6, 1, pop);
  drawStrokes(ctx, I[name](x, y, sc, ...args), prog, o);
}

// ---------- paper ----------
function makePaper(SC) {
  const c = createCanvas(W * SC, H * SC), g = c.getContext('2d');
  g.fillStyle = PAL.paper; g.fillRect(0, 0, c.width, c.height);
  const id = g.getImageData(0, 0, c.width, c.height), d = id.data, r = rng(42);
  // low-frequency mottling + fine grain
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) {
    const i = (y * c.width + x) * 4;
    const m = nz(x / (180 * SC), 3, 0) * nz(y / (180 * SC), 8, 0) * 10 + nz((x + y) / (60 * SC), 11, 0) * 3;
    const g0 = (r() - .5) * 14 + m;
    d[i] += g0; d[i + 1] += g0; d[i + 2] += g0 * .9;
  }
  g.putImageData(id, 0, 0);
  // fibers
  g.lineCap = 'round';
  for (let k = 0; k < 900; k++) {
    const x = r() * c.width, y = r() * c.height, a = r() * 7, L = (8 + r() * 30) * SC;
    g.strokeStyle = r() < .5 ? 'rgba(120,95,60,0.07)' : 'rgba(255,255,255,0.18)'; g.lineWidth = SC * (.5 + r());
    g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + 1) * L * .5, y + Math.sin(a + 1) * L * .5, x + Math.cos(a) * L, y + Math.sin(a) * L); g.stroke();
  }
  // vignette
  const gr = g.createRadialGradient(c.width / 2, c.height / 2, c.height * .35, c.width / 2, c.height / 2, c.width * .7);
  gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(90,60,30,0.22)');
  g.fillStyle = gr; g.fillRect(0, 0, c.width, c.height);
  return c;
}

module.exports = { shadow, W, H, INK, PAL, S, setFrame, clamp, lerp, ease, easeOut, easeBack, appear, window01, hash, nz, rng, resample, circlePts, rectPts, roundRectPts, polyPts, starPts, arcPts, bezPts, spiralPts, xform, stroke, wash, hatch, arrow, dots, hand, measure, underline, scribbleOut, drawStrokes, I, icon, makePaper, createCanvas };
