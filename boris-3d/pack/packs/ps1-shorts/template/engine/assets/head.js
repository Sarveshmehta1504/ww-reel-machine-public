// Head kit v3: a sculpted low-poly head (jaw, chin, cheekbones, brow ridge, eye sockets) + geometric nose and ears,
// ONE continuous wrap texture (cylindrical UVs, face centred at u = 0.5) with baked shading, and a volumetric hair
// shell with a ragged alpha hairline. Replaces the sphere + planar face projection (F-052: smear at 3/4 angles).
//
// Local frame (child of the head joint): +Y up, +Z = face direction, chin bottom at y = 0, crown at y = HEAD_H.
// Surface parameters: t = y / HEAD_H (0 chin .. 1 crown), theta = angle around the vertical axis (0 = front,
// +PI/2 = character's left = +X, +-PI = back). Texture: WRAP_W x WRAP_H canvas, u = 0.5 + theta / 2PI, v = t.
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { canvas, toTex } from '../core/tex.js';
import { RNG } from '../core/prng.js';

export const HEAD_H = 0.235;
const ZC = -0.01; // head centre offset (the skull sits behind the neck axis, the face in front)
const WRAP_W = 512, WRAP_H = 256;

// ---------------------------------------------------------------- shape profiles (metres, adult 50th pct, slightly stylised)
// half-width, front depth (face surface at centre line), back depth; keyed by t
const WIDTH = [[0, 0.022], [0.06, 0.039], [0.14, 0.054], [0.24, 0.063], [0.36, 0.066], [0.48, 0.07], [0.6, 0.073], [0.72, 0.076], [0.84, 0.073], [0.93, 0.062], [0.98, 0.042], [1, 0]];
const FRONT = [[0, 0.05], [0.05, 0.068], [0.1, 0.077], [0.18, 0.076], [0.26, 0.08], [0.34, 0.083], [0.42, 0.081], [0.5, 0.079], [0.55, 0.078], [0.62, 0.087], [0.72, 0.086], [0.84, 0.078], [0.94, 0.06], [0.98, 0.036], [1, 0]];
const BACK = [[0, 0.012], [0.1, 0.022], [0.2, 0.04], [0.32, 0.062], [0.45, 0.085], [0.58, 0.099], [0.7, 0.103], [0.82, 0.096], [0.92, 0.078], [0.97, 0.054], [1, 0]];
const lerpKeys = (K, t) => { if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t <= K[i][0]) { const [t0, v0] = K[i - 1], [t1, v1] = K[i]; return v0 + (v1 - v0) * (t - t0) / (t1 - t0); } return K[K.length - 1][1]; };
const g = (v, m, s) => Math.exp(-(((v - m) / s) ** 2));
const spow = (v, p) => Math.sign(v) * Math.abs(v) ** p;

/** Point on the skin surface at (theta, t). Details are radial offsets on top of a superellipse cross-section. */
export function headSurface(theta, t) {
  const a = lerpKeys(WIDTH, t), c = Math.cos(theta), s = Math.sin(theta);
  const front = c >= 0, depth = front ? lerpKeys(FRONT, t) : lerpKeys(BACK, t), n = front ? 2.45 : 2.2;
  let x = a * spow(s, 2 / n), z = depth * spow(c, 2 / n);
  const at = Math.abs(theta);
  let d = 0;
  d += 0.004 * g(t, 0.61, 0.035) * g(theta, 0, 0.6); // brow ridge
  d -= 0.007 * g(t, 0.54, 0.04) * g(at, 0.4, 0.17); // eye sockets
  d += 0.004 * g(t, 0.46, 0.06) * g(at, 0.85, 0.25); // cheekbones
  d += 0.003 * g(t, 0.25, 0.07) * g(theta, 0, 0.45); // muzzle (mouth area)
  d += 0.004 * g(t, 0.07, 0.04) * g(theta, 0, 0.32); // chin point
  d += 0.004 * g(t, 0.2, 0.06) * g(at, 1.25, 0.25); // jaw angle
  d -= 0.003 * g(t, 0.62, 0.06) * g(at, 1.2, 0.2); // temples
  const r = Math.hypot(x, z) || 1; x += (x / r) * d; z += (z / r) * d;
  return new THREE.Vector3(x, t * HEAD_H, z + ZC);
}
const uvOf = (theta, t) => [0.5 + theta / (Math.PI * 2), t];

// ---------------------------------------------------------------- geometry
const COLS_DEG = [-180, -155, -130, -108, -90, -72, -55, -40, -26, -13, 0, 13, 26, 40, 55, 72, 90, 108, 130, 155, 180];
const RINGS = [0, 0.04, 0.09, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.54, 0.58, 0.62, 0.67, 0.73, 0.8, 0.87, 0.93, 0.97];

function headGeometry() {
  const cols = COLS_DEG.map((d) => (d * Math.PI) / 180), pos = [], uv = [], idx = [];
  const nC = cols.length, nR = RINGS.length;
  for (let r = 0; r < nR; r++) for (let c = 0; c < nC; c++) { const p = headSurface(cols[c], RINGS[r]); pos.push(p.x, p.y, p.z); uv.push(...uvOf(cols[c], RINGS[r])); }
  const vi = (r, c) => r * nC + c;
  for (let r = 0; r < nR - 1; r++) for (let c = 0; c < nC - 1; c++) { const a = vi(r, c), b = vi(r, c + 1), d = vi(r + 1, c), e = vi(r + 1, c + 1); idx.push(a, d, b, b, d, e); }
  // crown pole + under-chin cap (one vertex per column so UVs stay sane)
  const top = pos.length / 3; for (let c = 0; c < nC; c++) { pos.push(0, HEAD_H, ZC - 0.012); uv.push(uvOf(cols[c], 1)[0], 1); }
  for (let c = 0; c < nC - 1; c++) idx.push(vi(nR - 1, c), top + c, vi(nR - 1, c + 1));
  const bot = pos.length / 3; for (let c = 0; c < nC; c++) { pos.push(0, 0.004, ZC + 0.012); uv.push(uvOf(cols[c], 0)[0], 0); }
  for (let c = 0; c < nC - 1; c++) idx.push(vi(0, c), vi(0, c + 1), bot + c);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
  fixWinding(geo, new THREE.Vector3(0, HEAD_H * 0.5, ZC)); geo.computeVertexNormals();
  return geo;
}

/** Flip any triangle whose normal points toward `centre` (cheap guard against wrong winding). Works indexed or not. */
function fixWinding(geo, centre) {
  const P = geo.attributes.position, I = geo.index ? geo.index.array : null, n = I ? I.length : P.count;
  const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), N = new THREE.Vector3();
  for (let i = 0; i < n; i += 3) {
    const ia = I ? I[i] : i, ib = I ? I[i + 1] : i + 1, ic = I ? I[i + 2] : i + 2;
    A.fromBufferAttribute(P, ia); B.fromBufferAttribute(P, ib); C.fromBufferAttribute(P, ic);
    N.subVectors(B, A).cross(C.clone().sub(A)); const m = A.clone().add(B).add(C).divideScalar(3).sub(centre);
    if (N.dot(m) < 0) { if (I) { I[i + 1] = ic; I[i + 2] = ib; } else swapVerts(geo, i + 1, i + 2); }
  }
}
function swapVerts(geo, a, b) { for (const at of Object.values(geo.attributes)) { const s = at.itemSize; for (let q = 0; q < s; q++) { const t = at.array[a * s + q]; at.array[a * s + q] = at.array[b * s + q]; at.array[b * s + q] = t; } } }

/** Nose: a faceted wedge (bridge -> tip -> alae -> columella), UV-projected onto the same wrap texture. */
function noseGeometry() {
  const S = (th, t, out) => { const p = headSurface(th, t); const r = Math.hypot(p.x, p.z - ZC) || 1; p.x += (p.x / r) * out; p.z += ((p.z - ZC) / r) * out; return p; };
  const top = S(0, 0.53, 0.001), bL = S(0.1, 0.475, 0.003), bR = S(-0.1, 0.475, 0.003);
  const tip = S(0, 0.378, 0.017), aL = S(0.21, 0.36, 0.003), aR = S(-0.21, 0.36, 0.003), col = S(0, 0.346, 0.006);
  const tris = [[top, bL, tip], [bL, aL, tip], [top, tip, bR], [bR, tip, aR], [aL, col, tip], [tip, col, aR], [aL, bL, S(0.2, 0.46, -0.002)], [bR, aR, S(-0.2, 0.46, -0.002)]];
  const pos = [], uv = [];
  for (const tri of tris) for (const p of tri) { pos.push(p.x, p.y, p.z); const th = Math.atan2(p.x, p.z - ZC); uv.push(...uvOf(th, p.y / HEAD_H)); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  fixWinding(geo, new THREE.Vector3(0, 0.43 * HEAD_H, ZC + 0.05));
  // normals = the underlying face surface normal (finite differences), tilted 35% toward the true facet normal: the flat
  // facets alone read as a pale paper wedge under a key light (user review of head v3)
  geo.computeVertexNormals(); const N = geo.attributes.normal, P = geo.attributes.position, e = 0.01;
  for (let i = 0; i < P.count; i++) {
    const th = Math.atan2(P.getX(i), P.getZ(i) - ZC), t = P.getY(i) / HEAD_H;
    const du = headSurface(th + e, t).sub(headSurface(th - e, t)), dv = headSurface(th, t + e).sub(headSurface(th, t - e));
    const sn = new THREE.Vector3().crossVectors(du, dv).normalize(); if (sn.z < 0) sn.negate();
    const fn = new THREE.Vector3(N.getX(i), N.getY(i), N.getZ(i)); sn.multiplyScalar(0.65).addScaledVector(fn, 0.35).normalize(); N.setXYZ(i, sn.x, sn.y, sn.z);
  }
  return geo;
}

/** Ear: C-shaped slab on the side of the head, back edge flared out; vertex colours darken the inner bowl. */
function earGeometry(side, skin) {
  const t0 = 0.49, base = headSurface(side * Math.PI / 2, t0); const x0 = base.x - side * 0.003;
  const outline = [[0.011, 0.03], [0.0, 0.037], [-0.012, 0.03], [-0.017, 0.01], [-0.013, -0.013], [-0.005, -0.029], [0.006, -0.025], [0.012, -0.008]];
  const cz = ZC - 0.006, cy = t0 * HEAD_H;
  const inner = outline.map(([dz, dy]) => new THREE.Vector3(x0, cy + dy, cz + dz));
  const outer = outline.map(([dz, dy]) => new THREE.Vector3(x0 + side * (0.006 + Math.max(0, -dz) * 0.45), cy + dy, cz + dz));
  const centre = new THREE.Vector3(x0 + side * 0.006, cy, cz - 0.003);
  const pos = [], col = [];
  const sk = new THREE.Color(skin), rim = sk.clone().multiplyScalar(0.9), bowl = sk.clone().multiplyScalar(0.55), sideC = sk.clone().multiplyScalar(0.72);
  const push = (p, c) => { pos.push(p.x, p.y, p.z); col.push(c.r, c.g, c.b); };
  const n = outline.length;
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; push(centre, bowl); push(outer[i], rim); push(outer[j], rim); }
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; push(inner[i], sideC); push(inner[j], sideC); push(outer[j], rim); push(inner[i], sideC); push(outer[j], rim); push(outer[i], rim); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array((pos.length / 3) * 2), 2));
  fixWinding(geo, new THREE.Vector3(base.x - side * 0.03, cy, cz)); geo.computeVertexNormals();
  return geo;
}

// ---------------------------------------------------------------- hair
// hairline t per |theta| for each style (below the line = skin, above = hair). Keys: [|theta|, t]
const HAIRLINES = {
  short: [[0, 0.78], [0.45, 0.81], [0.85, 0.72], [1.2, 0.64], [1.45, 0.62], [1.75, 0.5], [2.2, 0.32], [Math.PI, 0.24]],
  buzz: [[0, 0.84], [0.45, 0.85], [0.85, 0.77], [1.2, 0.7], [1.45, 0.66], [1.75, 0.55], [2.2, 0.4], [Math.PI, 0.34]],
  bun: [[0, 0.84], [0.45, 0.85], [0.85, 0.76], [1.2, 0.68], [1.45, 0.64], [1.75, 0.55], [2.2, 0.44], [Math.PI, 0.4]],
  long: [[0, 0.8], [0.4, 0.82], [0.75, 0.72], [1.05, 0.45], [1.35, -0.3], [Math.PI, -0.35]],
  cap: [[0, 0.72], [Math.PI, 0.72]],
};
const THICK = { short: 0.013, buzz: 0.004, bun: 0.008, long: 0.012, cap: 0.009 };

function hairStrandTex(key, color, { jag = true } = {}) {
  const W = 64, H = 64, c = canvas(W, H), x = c.getContext('2d'), r = new RNG(key.length * 97 + 7), base = new THREE.Color(color);
  const sh = (k) => `rgb(${Math.min(255, base.r * 255 * k) | 0},${Math.min(255, base.g * 255 * k) | 0},${Math.min(255, base.b * 255 * k) | 0})`;
  x.fillStyle = sh(1); x.fillRect(0, 0, W, H);
  for (let i = 0; i < 90; i++) { const px = r.int(0, W - 1), len = r.int(8, 30), py = r.int(0, H - 1); x.fillStyle = sh(r.chance(0.5) ? 1.28 : 0.72); x.fillRect(px, py, 1, len); }
  x.fillStyle = sh(0.8); x.fillRect(0, H - 6, W, 6); // darker roots at the hairline
  if (jag) for (let px = 0; px < W; px++) { const cut = r.int(0, 4) + (px % 7 === 0 ? 2 : 0); if (cut) x.clearRect(px, H - cut, 1, cut); }
  return toTex(c, { repeat: true, posterize: 0 });
}

/** Hair shell: surface points pushed out by the style's thickness, from the hairline (bottom, v=0) to the crown. */
function hairGeometry(style) {
  const line = HAIRLINES[style]; if (!line) return null;
  const cols = COLS_DEG.map((d) => (d * Math.PI) / 180), T = THICK[style], nR = 8, pos = [], uv = [], idx = [];
  for (let r = 0; r <= nR; r++) for (let c = 0; c < cols.length; c++) {
    const th = cols[c], tH = lerpKeys(line, Math.abs(th)), k = r / nR, t = tH + (0.975 - tH) * (1 - (1 - k) ** 1.6);
    // below the chin (long hair) keep the curtain at the width it has at t = 0.18
    const tS = Math.max(t, 0.18), p = headSurface(th, tS); p.y = t * HEAD_H;
    const rr = Math.hypot(p.x, p.z - ZC) || 1, thick = r === 0 ? 0.002 : T * (0.3 + 0.95 * k) * (Math.abs(th) > 0.7 ? 0.8 : 1) + (t < 0.18 ? 0.012 : 0);
    p.x += (p.x / rr) * thick; p.z += ((p.z - ZC) / rr) * thick;
    if (style !== 'cap' && Math.abs(th) < 0.6 && r === 0) p.y -= 0.004; // fringe tips hang a little
    pos.push(p.x, p.y, p.z); uv.push((c / (cols.length - 1)) * 6, k * 0.94); // v kept < 1: with RepeatWrapping v=1 samples the jagged bottom rows (crown hole)
  }
  const nC = cols.length, vi = (r, c) => r * nC + c;
  for (let r = 0; r < nR; r++) for (let c = 0; c < nC - 1; c++) { const a = vi(r, c), b = vi(r, c + 1), d = vi(r + 1, c), e = vi(r + 1, c + 1); idx.push(a, d, b, b, d, e); }
  const topI = pos.length / 3; pos.push(0, HEAD_H + T * 0.45, ZC - 0.014); uv.push(3, 0.94);
  for (let c = 0; c < nC - 1; c++) idx.push(vi(nR, c), topI, vi(nR, c + 1));
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
  fixWinding(geo, new THREE.Vector3(0, HEAD_H * 0.55, ZC)); geo.computeVertexNormals();
  return geo;
}

// ---------------------------------------------------------------- face / wrap texture
const X = (th) => (0.5 + th / (Math.PI * 2)) * WRAP_W, Y = (t) => (1 - t) * WRAP_H;
const rgb = (c, k = 1, a = 1) => `rgba(${Math.min(255, c.r * 255 * k) | 0},${Math.min(255, c.g * 255 * k) | 0},${Math.min(255, c.b * 255 * k) | 0},${a})`;
function blob(x, cx, cy, rx, ry, color, a) { const gr = x.createRadialGradient(cx, cy, 0, cx, cy, 1); gr.addColorStop(0, color.replace(/[\d.]+\)$/, `${a})`)); gr.addColorStop(1, color.replace(/[\d.]+\)$/, '0)')); x.save(); x.translate(cx, cy); x.scale(rx, ry); x.translate(-cx, -cy); x.fillStyle = gr; x.beginPath(); x.arc(cx, cy, 1, 0, 7); x.fill(); x.restore(); }

/** Static layer: skin, baked shading, nose/cheek/jaw modelling, beard, hair region. Drawn once per character. */
function paintBase(x, o) {
  const sk = new THREE.Color(o.skin), r = new RNG(o.seed || 11);
  x.fillStyle = rgb(sk); x.fillRect(0, 0, WRAP_W, WRAP_H);
  for (let i = 0; i < 2600; i++) { const k = 0.95 + r.next() * 0.09; x.fillStyle = rgb(sk, k); x.fillRect(r.int(0, WRAP_W), r.int(0, WRAP_H), 2, 1); }
  // side falloff (Gouraud does most; this keeps the texture reading as round at low light)
  for (let px = 0; px < WRAP_W; px++) { const th = (px / WRAP_W - 0.5) * Math.PI * 2, k = Math.min(1, Math.max(0, (Math.abs(th) - 0.9) / 1.6)); if (k > 0) { x.fillStyle = rgb(sk, 0.78, k * 0.5); x.fillRect(px, 0, 1, WRAP_H); } }
  const warm = 'rgba(200,70,60,1)', dark = rgb(sk, 0.55, 1), deep = rgb(sk, 0.4, 1), lite = rgb(sk, 1.18, 1);
  { const gr = x.createLinearGradient(0, Y(0.35), 0, Y(0)); gr.addColorStop(0, rgb(sk, 0.86, 0)); gr.addColorStop(1, rgb(sk, 0.86, 1)); x.fillStyle = gr; x.fillRect(0, Y(0.35), X(-1.3), Y(0) - Y(0.35)); x.fillRect(X(1.3), Y(0.35), WRAP_W - X(1.3), Y(0) - Y(0.35)); } // nape -> neck tone
  for (const s of [-1, 1]) {
    blob(x, X(s * 0.4), Y(0.55), 28, 15, dark, 0.5); // eye socket
    blob(x, X(s * 0.72), Y(0.42), 22, 16, warm, o.female ? 0.16 : 0.08); // cheek warmth
    blob(x, X(s * 0.95), Y(0.37), 22, 26, dark, 0.26); // under-cheekbone hollow
    blob(x, X(s * 1.05), Y(0.13), 28, 18, dark, 0.4); // jaw underside
    x.strokeStyle = rgb(sk, 0.7, 0.35); x.lineWidth = 2; x.beginPath(); x.moveTo(X(s * 0.2), Y(0.358)); x.quadraticCurveTo(X(s * 0.3), Y(0.31), X(s * 0.33), Y(0.245)); x.stroke(); // nasolabial fold
  }
  blob(x, X(0), Y(0.335), 20, 6, deep, 0.5); // shadow under the nose
  blob(x, X(0), Y(0.475), 6, 20, lite, 0.12); // nose bridge highlight (kept subtle: the flat-shaded nose already catches light)
  blob(x, X(0), Y(0.18), 20, 5, dark, 0.25); // under-lip shadow
  blob(x, X(0), Y(0.03), 50, 14, deep, 0.65); // under-chin
  blob(x, X(0), Y(0.72), 44, 12, lite, 0.18); // forehead sheen
  for (const s of [-1, 1]) { x.fillStyle = rgb(sk, 0.42); x.fillRect(X(s * 0.1) - 3, Y(0.357) - 1, 6, 3); } // nostrils
  for (const s of [-1, 1]) blob(x, X(s * 0.13), Y(0.43), 5, 16, dark, 0.3); // nose sides
  if (o.wrinkles) { x.strokeStyle = rgb(sk, 0.72, 0.6); x.lineWidth = 1; for (const t of [0.7, 0.74]) { x.beginPath(); x.moveTo(X(-0.4), Y(t)); x.quadraticCurveTo(X(0), Y(t + 0.012), X(0.4), Y(t)); x.stroke(); } for (const s of [-1, 1]) for (const d of [-0.02, 0.01]) { x.beginPath(); x.moveTo(X(s * 0.62), Y(0.55 + d)); x.lineTo(X(s * 0.72), Y(0.56 + d * 1.6)); x.stroke(); } }
  if (o.beard) { const bc = new THREE.Color(o.beard); x.save(); x.beginPath(); for (let th = -1.5; th <= 1.5; th += 0.05) { const t = 0.32 - 0.06 * Math.cos(th * 1.2) + 0.12 * (Math.abs(th) / 1.5) ** 2; x.lineTo(X(th), Y(t)); } x.lineTo(X(1.5), Y(0)); x.lineTo(X(-1.5), Y(0)); x.closePath(); x.clip(); x.fillStyle = rgb(bc, 1, 0.8); x.fillRect(0, 0, WRAP_W, WRAP_H); for (let i = 0; i < 1400; i++) { x.fillStyle = rgb(bc, r.chance(0.5) ? 1.25 : 0.75, 0.9); x.fillRect(r.int(X(-1.6), X(1.6)), r.int(Y(0.36), WRAP_H), 1, 2); } x.restore(); }
  // hair region painted under the hair shell (ragged edge), so gaps never show skin
  const line = HAIRLINES[o.hair];
  if (line && o.hair !== 'cap') {
    const hc = new THREE.Color(o.hairColor); x.fillStyle = rgb(hc, 0.9);
    for (let px = 0; px < WRAP_W; px++) { const th = (px / WRAP_W - 0.5) * Math.PI * 2, t = lerpKeys(line, Math.abs(th)) - 0.012 - r.next() * 0.02; x.fillRect(px, 0, 1, Math.max(0, Y(Math.max(t, 0)))); }
    if (o.hair === 'short' || o.hair === 'long') for (const s of [-1, 1]) { x.fillStyle = rgb(hc, 0.85); x.fillRect(X(s * 1.36) - 5, Y(0.64), 10, Y(0.52) - Y(0.64)); } // sideburns
  }
  if (o.hair === 'cap') { const hc = new THREE.Color(o.hairColor); x.fillStyle = rgb(hc, 0.9); x.fillRect(0, Y(0.72), X(-1.4), Y(0.5) - Y(0.72)); x.fillRect(X(1.4), Y(0.72), WRAP_W - X(1.4), Y(0.5) - Y(0.72)); }
}

const EXPR = {
  neutral: { brow: 0, tilt: 0, mouth: 'line', eyes: 1 }, smile: { brow: 0.5, tilt: 0, mouth: 'smile', eyes: 0.9 }, grin: { brow: 1, tilt: 0, mouth: 'grin', eyes: 0.8 },
  shock: { brow: 2.5, tilt: 0, mouth: 'o', eyes: 1.3 }, scared: { brow: 2, tilt: 1.5, mouth: 'grimace', eyes: 1.3 }, sad: { brow: 1, tilt: 2, mouth: 'frown', eyes: 0.85 },
  angry: { brow: -1, tilt: -2.5, mouth: 'frown', eyes: 0.9 }, pain: { brow: 0.5, tilt: 2, mouth: 'grimace', eyes: 0.35 }, sleep: { brow: 0, tilt: 0, mouth: 'line', eyes: 0 },
  scream: { brow: 2.5, tilt: 1, mouth: 'scream', eyes: 1.35 }, smug: { brow: 0.3, tilt: -1, mouth: 'smirk', eyes: 0.65 }, confused: { brow: 1, tilt: 1.5, mouth: 'smirk', eyes: 1 },
};
export const HEAD_EXPRESSIONS = Object.keys(EXPR);

/** Dynamic layer: eyes, brows, mouth (redrawn on expression / blink / look changes). */
function paintFeatures(x, o, st) {
  const E = EXPR[st.expr] || EXPR.neutral, sk = new THREE.Color(o.skin), eyeC = new THREE.Color(o.eye || '#4a3018');
  const open = Math.max(0, E.eyes * (1 - st.blink)), [lx, ly] = st.look;
  for (const s of [-1, 1]) {
    const cx = X(s * 0.4), cy = Y(0.54), w = 15, h = 6.2 * Math.min(open, 1.35);
    if (open < 0.15) { x.strokeStyle = 'rgba(40,22,14,1)'; x.lineWidth = 2; x.beginPath(); x.moveTo(cx - w, cy); x.quadraticCurveTo(cx, cy + 4, cx + w, cy); x.stroke(); }
    else {
      x.save(); x.beginPath(); x.moveTo(cx - w, cy); x.quadraticCurveTo(cx, cy - h * 1.7, cx + w, cy); x.quadraticCurveTo(cx, cy + h * 1.15, cx - w, cy); x.closePath();
      x.fillStyle = '#efe9df'; x.fill(); x.clip();
      const ix = cx + lx * 6, iy = cy + ly * 2.5; // look: +x = toward the character's left (+theta), +y = down (old API)
      x.fillStyle = rgb(eyeC, 0.7); x.beginPath(); x.arc(ix, iy, 6.2, 0, 7); x.fill();
      x.fillStyle = rgb(eyeC, 1.15); x.beginPath(); x.arc(ix, iy + 1, 4.6, 0, 7); x.fill();
      x.fillStyle = '#0b0806'; x.beginPath(); x.arc(ix, iy, 2.6, 0, 7); x.fill();
      x.fillStyle = '#ffffff'; x.fillRect(ix - 3, iy - 3, 2, 2);
      x.fillStyle = 'rgba(60,35,25,0.3)'; x.fillRect(cx - w, cy - h * 2, w * 2, h * 1.1); // upper-lid shadow on the eyeball
      if (E.eyes <= 1.05) { x.fillStyle = rgb(sk, 0.82); x.beginPath(); x.moveTo(cx - w - 1, cy - 1); x.quadraticCurveTo(cx, cy - h * 1.75, cx + w + 1, cy - 1); x.quadraticCurveTo(cx, cy - h * 1.05, cx - w - 1, cy - 1); x.fill(); } // upper lid covers the top of the iris (relaxed eyes)
      x.restore();
      const lidY = E.eyes <= 1.05 ? 1.2 : 1.7; x.strokeStyle = 'rgba(30,16,10,1)'; x.lineWidth = o.female ? 2.6 : 2; x.beginPath(); x.moveTo(cx - w, cy); x.quadraticCurveTo(cx, cy - h * lidY, cx + w + 1, cy - 0.5); x.stroke(); // upper lid + lashes
      if (o.female) { x.beginPath(); x.moveTo(cx + s * w, cy - 1); x.lineTo(cx + s * (w + 4), cy - 4); x.stroke(); }
      x.strokeStyle = rgb(sk, 0.6, 0.6); x.lineWidth = 1; x.beginPath(); x.moveTo(cx - w + 2, cy + 1); x.quadraticCurveTo(cx, cy + h * 1.15 + 1, cx + w - 2, cy + 1); x.stroke(); // lower lid
    }
    // brow: tapered, hairy strokes; raised/tilted by expression
    const by = Y(0.612 + E.brow * 0.011), bc = new THREE.Color(o.brows || o.hairColor || '#2a1c12');
    x.save(); x.translate(cx, by); x.rotate(E.tilt * 0.12 * s); x.fillStyle = rgb(bc);
    x.beginPath(); x.moveTo(-s * 17, 2); x.quadraticCurveTo(0, -5, s * 17, 1); x.lineTo(s * 16, 4); x.quadraticCurveTo(0, o.female ? -1 : 1, -s * 17, 6); x.closePath(); x.fill();
    x.fillStyle = rgb(bc, 1.4, 0.5); for (let i = -14; i < 15; i += 3) x.fillRect(i, -1 + Math.abs(i) * 0.1, 1, 3);
    x.restore();
  }
  // mouth
  const lip = new THREE.Color(o.lip || (o.female ? '#b0544e' : '#a8625a')), mx = X(0), my = Y(0.245), mw = 22;
  const lipU = rgb(lip, 0.82), lipL = rgb(lip, 1.05), dark = '#3a0d0a', teeth = '#efeae0';
  x.lineJoin = 'round';
  const lips = (curve) => { x.fillStyle = lipU; x.beginPath(); x.moveTo(mx - mw, my + curve); x.quadraticCurveTo(mx - 6, my - 4, mx, my - 2.5); x.quadraticCurveTo(mx + 6, my - 4, mx + mw, my + curve); x.quadraticCurveTo(mx, my + 0.5, mx - mw, my + curve); x.fill(); x.fillStyle = lipL; x.beginPath(); x.moveTo(mx - mw + 2, my + curve); x.quadraticCurveTo(mx, my + 7, mx + mw - 2, my + curve); x.quadraticCurveTo(mx, my + 1, mx - mw + 2, my + curve); x.fill(); x.fillStyle = 'rgba(255,255,255,0.18)'; x.fillRect(mx - 5, my + 3, 10, 1); };
  const line = (curve, w = 2) => { x.strokeStyle = dark; x.lineWidth = w; x.beginPath(); x.moveTo(mx - mw, my + curve); x.quadraticCurveTo(mx, my + 1 - curve * 0.6, mx + mw, my + curve); x.stroke(); };
  const openM = (hw, hh, teethTop) => { x.fillStyle = lipU; x.beginPath(); x.ellipse(mx, my + hh * 0.4, hw + 3, hh + 3, 0, 0, 7); x.fill(); x.fillStyle = dark; x.beginPath(); x.ellipse(mx, my + hh * 0.4, hw, hh, 0, 0, 7); x.fill(); if (teethTop) { x.fillStyle = teeth; x.fillRect(mx - hw * 0.75, my + hh * 0.4 - hh + 1, hw * 1.5, Math.max(2, hh * 0.35)); } x.fillStyle = '#b04848'; x.beginPath(); x.ellipse(mx, my + hh * 1.1, hw * 0.55, hh * 0.3, 0, 0, 7); x.fill(); };
  switch ((EXPR[st.expr] || EXPR.neutral).mouth) {
    case 'smile': lips(-3); line(-3); break;
    case 'grin': x.fillStyle = dark; x.beginPath(); x.moveTo(mx - mw, my - 3); x.quadraticCurveTo(mx, my + 12, mx + mw, my - 3); x.quadraticCurveTo(mx, my - 1, mx - mw, my - 3); x.fill(); x.fillStyle = teeth; x.fillRect(mx - mw + 5, my - 1, (mw - 5) * 2, 4); break;
    case 'o': openM(7, 8, true); break;
    case 'scream': openM(12, 13, true); break;
    case 'frown': lips(3); line(3); break;
    case 'grimace': x.fillStyle = teeth; x.fillRect(mx - mw + 2, my - 3, (mw - 2) * 2, 7); x.strokeStyle = dark; x.lineWidth = 1; for (let i = -mw + 6; i < mw - 2; i += 5) { x.beginPath(); x.moveTo(mx + i, my - 3); x.lineTo(mx + i, my + 4); x.stroke(); } x.lineWidth = 2; x.strokeRect(mx - mw + 2, my - 3, (mw - 2) * 2, 7); break;
    case 'smirk': lips(0); x.strokeStyle = dark; x.lineWidth = 2; x.beginPath(); x.moveTo(mx - mw, my + 1); x.quadraticCurveTo(mx + 4, my + 2, mx + mw + 1, my - 4); x.stroke(); break;
    default: lips(0.5); line(0.5);
  }
}

/**
 * buildHead(o) -> { group, set({expr, blink, look}), eyesLocal, headLocal }
 * o: { skin, eye, hair ('short'|'long'|'bald'|'bun'|'cap'|'buzz'), hairColor, brows, beard, female, lip, wrinkles, capColor, seed }
 */
export function buildHead(o) {
  const group = new THREE.Group(); group.name = 'head3';
  const baseCv = canvas(WRAP_W, WRAP_H); paintBase(baseCv.getContext('2d'), o);
  const cv = canvas(WRAP_W, WRAP_H), ctx = cv.getContext('2d'); const tex = toTex(cv, { repeat: false, posterize: 0 });
  const st = { expr: 'neutral', blink: 0, look: [0, 0] }; let key = '';
  const redraw = () => { const k = `${st.expr}|${st.blink}|${st.look[0].toFixed(2)},${st.look[1].toFixed(2)}`; if (k === key) return; key = k; ctx.drawImage(baseCv, 0, 0); paintFeatures(ctx, o, st); tex.needsUpdate = true; };
  redraw();
  const skinMat = ps1({ map: tex, spec: 0.1, specPow: 12, affine: 0.25 });
  const head = new THREE.Mesh(headGeometry(), skinMat); head.name = 'head_mesh'; group.add(head);
  // nose: same texture, 12% darker so its light-facing flat facets don't read as a pale mask on the face
  const nose = new THREE.Mesh(noseGeometry(), ps1({ map: tex, color: 0xe0e0e0, spec: 0.1, specPow: 12, affine: 0.25 })); nose.name = 'nose'; group.add(nose);
  const earMat = ps1({ vcol: true, spec: 0.05 });
  for (const s of [-1, 1]) { const e = new THREE.Mesh(earGeometry(s, o.skin), earMat); e.name = 'ear'; group.add(e); }
  if (o.hair && o.hair !== 'bald') {
    const hg = hairGeometry(o.hair);
    const hairCol = o.hair === 'cap' ? (o.capColor || '#c82a2a') : o.hairColor;
    const hm = new THREE.Mesh(hg, ps1({ map: hairStrandTex('h' + o.hair + hairCol, hairCol, { jag: o.hair !== 'cap' }), spec: o.hair === 'cap' ? 0.2 : 0.3, specPow: 18, affine: 0.3 })); hm.name = o.hair === 'cap' ? 'cap_dome' : 'hair_shell'; group.add(hm);
    if (o.hair === 'bun') { const bun = new THREE.Mesh(new THREE.IcosahedronGeometry(0.042, 1), hm.material); bun.position.set(0, HEAD_H * 0.9, ZC - 0.085); bun.name = 'hair_bun'; group.add(bun); }
    if (o.hair === 'cap') { const brim = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.012, 0.085), ps1({ color: o.capColor || '#c82a2a', spec: 0.2 })); const fp = headSurface(0, 0.73); brim.position.set(0, fp.y, fp.z + 0.035); brim.rotation.x = 0.12; brim.name = 'cap_brim'; group.add(brim); }
  }
  const eyes = headSurface(0, 0.54);
  return {
    group,
    set: ({ expr, blink, look } = {}) => { if (expr !== undefined) st.expr = expr; if (blink !== undefined) st.blink = blink > 0.5 ? 1 : 0; if (look !== undefined) st.look = look; redraw(); },
    eyesLocal: new THREE.Vector3(0, eyes.y, eyes.z), headLocal: new THREE.Vector3(0, HEAD_H * 0.52, ZC + 0.04),
  };
}
