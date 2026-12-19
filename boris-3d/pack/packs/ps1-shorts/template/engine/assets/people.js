// People kit: original low-poly humans with a jointed rig, expressive procedural faces, clothing,
// hair, a pose library with blending, a procedural walk cycle, prop holding and first-person POV arms.
// Anthropometry (adult 50th percentile, see docs/MEASUREMENTS.md): stature 1.75 m, hip joint 0.92 m,
// shoulder height 1.44 m, shoulder breadth 0.42 m, head height 0.23 m, upper arm 0.30, forearm 0.26, hand 0.19.
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { canvas, toTex } from '../core/tex.js';
import { RNG } from '../core/prng.js';
import { blobShadow } from '../core/geo.js';
import { buildHead } from './head.js';
import { chestFront, bellyFront, torsoSide, pelvisFront, sleeve, trouser, handTex, shoeTop } from './clothes.js';

const C = (c) => new THREE.Color(c);

// ------------------------------------------------------------------ faces
const EXPR = {
  neutral: { brow: 0, browTilt: 0, mouth: 'line', eyes: 1 },
  smile: { brow: 0.5, browTilt: 0, mouth: 'smile', eyes: 1 },
  grin: { brow: 1, browTilt: 0, mouth: 'grin', eyes: 0.85 },
  shock: { brow: 2.5, browTilt: 0, mouth: 'o', eyes: 1.35 },
  scared: { brow: 2, browTilt: 1.5, mouth: 'grimace', eyes: 1.3 },
  sad: { brow: 1, browTilt: 2, mouth: 'frown', eyes: 0.9 },
  angry: { brow: -1, browTilt: -2.5, mouth: 'frown', eyes: 0.9 },
  pain: { brow: 0.5, browTilt: 2, mouth: 'grimace', eyes: 0.35 },
  sleep: { brow: 0, browTilt: 0, mouth: 'line', eyes: 0 },
  scream: { brow: 2.5, browTilt: 1, mouth: 'scream', eyes: 1.4 },
  smug: { brow: 0.3, browTilt: -1, mouth: 'smirk', eyes: 0.7 },
  confused: { brow: 1, browTilt: 1.5, mouth: 'smirk', eyes: 1 },
};
export const EXPRESSIONS = Object.keys(EXPR);

/** Face texture 64x64: the front of the head. Drawn crisply (posterised) in PS1 style. */
// Texture layout (64x64, planar-projected on the head front): rows 0-15 hairline, brows ~22, eyes ~30,
// nose 32-42, mouth ~50. Pixel (2,2) is the "back of head" colour (hair, or skin when bald) - see head UVs.
function drawFace(ctx, { skin, eye = '#3a2a1a', lip = '#a0584a', expr = 'neutral', blink = 0, look = [0, 0], beard = null, female = false, brows = '#2a1c12', hair = null, hairStyle = 'short' }) {
  const E = EXPR[expr] || EXPR.neutral, W = 64;
  ctx.fillStyle = skin; ctx.fillRect(0, 0, W, W);
  const sk = C(skin); const shade = `rgb(${sk.r * 205 | 0},${sk.g * 180 | 0},${sk.b * 170 | 0})`, deep = `rgb(${sk.r * 150 | 0},${sk.g * 120 | 0},${sk.b * 110 | 0})`, lite = `rgb(${Math.min(255, sk.r * 290) | 0},${Math.min(255, sk.g * 280) | 0},${Math.min(255, sk.b * 272) | 0})`;
  // side shading (rounds the planar projection) + temples
  // kept narrow and soft: Gouraud already darkens the sides, and wide hard-edged bands read as dirt at 3/4 angles (F-052)
  const soft = `rgb(${sk.r * 232 | 0},${sk.g * 215 | 0},${sk.b * 208 | 0})`;
  ctx.fillStyle = soft; ctx.fillRect(0, 0, 4, W); ctx.fillRect(60, 0, 4, W); ctx.fillRect(4, 44, 3, 12); ctx.fillRect(57, 44, 3, 12);
  // hairline painted into the texture so the fringe always meets the cap (F-043)
  if (hair && hairStyle !== 'bald' && hairStyle !== 'cap') {
    ctx.fillStyle = hair; ctx.fillRect(0, 0, W, hairStyle === 'buzz' ? 11 : 14);
    if (hairStyle === 'short' || hairStyle === 'long' || hairStyle === 'bun') { ctx.fillRect(0, 0, 7, 28); ctx.fillRect(57, 0, 7, 28); for (let x = 9; x < 55; x += 6) ctx.fillRect(x, 13, 4, 3 + ((x * 7) % 3)); }
    if (hairStyle === 'long') { ctx.fillRect(0, 0, 7, W); ctx.fillRect(57, 0, 7, W); }
  }
  // nose: bridge highlight + nostril shadow; under-lip + chin shadow
  ctx.fillStyle = shade; ctx.fillRect(28, 31, 8, 11); ctx.fillStyle = lite; ctx.fillRect(30, 30, 3, 10); ctx.fillStyle = deep; ctx.fillRect(27, 41, 3, 2); ctx.fillRect(34, 41, 3, 2);
  ctx.fillStyle = shade; ctx.fillRect(25, 55, 14, 3);
  if (beard) { ctx.fillStyle = beard; ctx.fillRect(9, 44, 46, 20); ctx.fillRect(21, 43, 22, 3); ctx.fillStyle = skin; ctx.fillRect(24, 47, 16, 6); }
  // eyes: dark lid line, white, big iris, pupil, catch-light
  const open = Math.max(0, E.eyes * (1 - blink));
  for (const [ex, side] of [[19, -1], [45, 1]]) {
    const eh = Math.max(1, Math.round(7 * open)), ey = 30;
    ctx.fillStyle = shade; ctx.fillRect(ex - 8, ey - 6, 16, 3); // eye socket shadow
    if (open < 0.2) { ctx.fillStyle = '#1a100a'; ctx.fillRect(ex - 7, ey, 14, 2); }
    else {
      ctx.fillStyle = '#f6f2ea'; ctx.fillRect(ex - 7, ey - eh / 2, 14, eh);
      const ix = ex - 3 + look[0] * 3, iy = ey - Math.min(eh, 6) / 2 + look[1] * 1.5;
      ctx.fillStyle = eye; ctx.fillRect(ix, iy, 6, Math.min(eh, 6)); ctx.fillStyle = '#060606'; ctx.fillRect(ix + 1, iy + 1, 4, Math.max(1, Math.min(eh, 6) - 2)); ctx.fillStyle = '#ffffff'; ctx.fillRect(ix + 3, iy + 1, 1, 1);
      ctx.fillStyle = '#1a100a'; ctx.fillRect(ex - 8, ey - eh / 2 - 1, 16, female ? 2 : 1.5);
    }
    // brows: thick, readable at distance
    ctx.save(); ctx.translate(ex, 22 - E.brow * 1.8); ctx.rotate((E.browTilt * 0.13) * side); ctx.fillStyle = brows; ctx.fillRect(-8, -1.5, 16, female ? 3 : 4); ctx.restore();
  }
  // mouth
  ctx.fillStyle = lip; const mx = 32, my = 50;
  switch (E.mouth) {
    case 'smile': ctx.fillRect(mx - 9, my, 18, 2); ctx.fillRect(mx - 11, my - 2, 3, 2); ctx.fillRect(mx + 8, my - 2, 3, 2); break;
    case 'grin': ctx.fillStyle = '#5a1a14'; ctx.fillRect(mx - 10, my - 3, 20, 6); ctx.fillStyle = '#f4f0e8'; ctx.fillRect(mx - 9, my - 3, 18, 2); break;
    case 'o': ctx.fillStyle = '#3a0a08'; ctx.fillRect(mx - 4, my - 4, 8, 9); ctx.fillStyle = lip; ctx.fillRect(mx - 5, my - 5, 10, 1); ctx.fillRect(mx - 5, my + 5, 10, 1); break;
    case 'scream': ctx.fillStyle = '#3a0a08'; ctx.fillRect(mx - 7, my - 5, 14, 12); ctx.fillStyle = '#f4f0e8'; ctx.fillRect(mx - 6, my - 5, 12, 2); ctx.fillStyle = '#c85a5a'; ctx.fillRect(mx - 4, my + 3, 8, 3); break;
    case 'frown': ctx.fillRect(mx - 8, my + 1, 16, 2); ctx.fillRect(mx - 10, my + 3, 3, 2); ctx.fillRect(mx + 7, my + 3, 3, 2); break;
    case 'grimace': ctx.fillStyle = '#f4f0e8'; ctx.fillRect(mx - 9, my - 1, 18, 4); ctx.fillStyle = '#3a0a08'; for (let i = -8; i < 9; i += 4) ctx.fillRect(mx + i, my - 1, 1, 4); break;
    case 'smirk': ctx.fillRect(mx - 6, my, 14, 2); ctx.fillRect(mx + 7, my - 2, 3, 2); break;
    default: ctx.fillRect(mx - 8, my, 16, 2);
  }
}

// ------------------------------------------------------------------ clothing textures
function clothTex(key, base, detail = null) {
  const c = canvas(32, 32), g = c.getContext('2d'); g.fillStyle = base; g.fillRect(0, 0, 32, 32);
  const r = new RNG(key.length * 13); const b = C(base);
  for (let i = 0; i < 70; i++) { const k = 0.9 + r.next() * 0.16; g.fillStyle = `rgb(${b.r * 255 * k | 0},${b.g * 255 * k | 0},${b.b * 255 * k | 0})`; g.fillRect(r.int(0, 31), r.int(0, 31), 2, 1); }
  if (detail === 'jeans') { g.fillStyle = 'rgba(255,255,255,0.06)'; for (let x = 0; x < 32; x += 2) g.fillRect(x, 0, 1, 32); g.fillStyle = 'rgba(200,160,60,0.5)'; g.fillRect(15, 0, 1, 32); } // diagonal-ish twill, never horizontal stripes (read as leggings)
  if (detail === 'stripes') { g.fillStyle = 'rgba(255,255,255,0.8)'; for (let y = 2; y < 32; y += 6) g.fillRect(0, y, 32, 2); }
  if (detail === 'plaid') { g.fillStyle = 'rgba(0,0,0,0.25)'; for (let i = 0; i < 32; i += 8) { g.fillRect(i, 0, 3, 32); g.fillRect(0, i, 32, 3); } }
  return toTex(c);
}
/** Front-of-torso texture: shirt/jacket with open front (tee visible), collar, buttons. */
function torsoTex(o) {
  const c = canvas(32, 48), g = c.getContext('2d');
  g.fillStyle = o.shirt; g.fillRect(0, 0, 32, 48);
  if (o.jacket) { g.fillStyle = o.jacket; g.fillRect(0, 0, 11, 48); g.fillRect(21, 0, 11, 48); g.fillStyle = 'rgba(0,0,0,0.3)'; g.fillRect(10, 0, 1, 48); g.fillRect(21, 0, 1, 48); g.fillStyle = o.jacket; g.fillRect(7, 0, 4, 8); g.fillRect(21, 0, 4, 8); }
  else { g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(12, 0, 8, 4); if (o.buttons) { g.fillStyle = 'rgba(255,255,255,0.7)'; for (let y = 8; y < 44; y += 8) g.fillRect(15, y, 2, 2); } }
  if (o.logo) { g.fillStyle = o.logo; g.fillRect(12, 14, 8, 8); }
  if (o.belt) { g.fillStyle = '#2a1a10'; g.fillRect(0, 44, 32, 4); g.fillStyle = '#c8a040'; g.fillRect(14, 44, 4, 4); }
  return toTex(c);
}

// ------------------------------------------------------------------ geometry helpers
/** Tapered limb segment hanging DOWN from its pivot (0,0,0) to (0,-len,0). */
function limb(len, r0, r1, sides = 6) { const g = new THREE.CylinderGeometry(r0, r1, len, sides, 2); g.translate(0, -len / 2, 0); return g; }
/**
 * Tapered, chamfered torso block (replaces BoxGeometry torsos, which read as crates). Centred on its origin like a box.
 * Cross-section: rectangle with 45-degree chamfered corners; widths/depths taper from bottom (wB,dB) to top (wT,dT).
 * Groups: 0 = sides/back/caps (material[0]), 1 = the FRONT face (material[1], planar UV 0..1 like a box face).
 * Normals are smoothed around the section so Gouraud lighting rounds the corners; explicit normal + uv (F-044).
 */
function torsoPrism(wB, wT, h, dB, dT, c = 0.035) {
  const sec = (w, d) => { const x = w / 2, z = d / 2, k = Math.min(c, x * 0.45, z * 0.45);
    // CCW seen from above (+Y), starting at the front-right corner so segment 0..1 is the FRONT face (+Z)
    return [[x - k, z], [-(x - k), z], [-x, z - k], [-x, -(z - k)], [-(x - k), -z], [x - k, -z], [x, -(z - k)], [x, z - k]]; };
  const B = sec(wB, dB), T = sec(wT, dT), y0 = -h / 2, y1 = h / 2, n = B.length;
  // smooth vertex normal per section vertex = normalised sum of the two adjacent edge normals
  const edgeN = (P, i) => { const a = P[i], b = P[(i + 1) % n]; const ex = b[0] - a[0], ez = b[1] - a[1]; const l = Math.hypot(ex, ez) || 1; return [ez / l, -ex / l]; };
  const vN = (P, i) => { const e0 = edgeN(P, (i + n - 1) % n), e1 = edgeN(P, i); const x = e0[0] + e1[0], z = e0[1] + e1[1]; const l = Math.hypot(x, z) || 1; return [x / l, 0, z / l]; };
  const pos = [], nor = [], uv = [], groups = [];
  const tri = (verts, g) => { groups.push(g); for (const v of verts) { pos.push(v.p[0], v.p[1], v.p[2]); nor.push(...v.n); uv.push(...v.uv); } };
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n, front = i === 0;
    const b0 = { p: [B[i][0], y0, B[i][1]], n: vN(B, i) }, b1 = { p: [B[j][0], y0, B[j][1]], n: vN(B, j) };
    const t0 = { p: [T[i][0], y1, T[i][1]], n: vN(T, i) }, t1 = { p: [T[j][0], y1, T[j][1]], n: vN(T, j) };
    if (front) { const fn = [0, 0, 1]; [b0, b1, t0, t1].forEach((v) => (v.n = fn)); } // flat front keeps the tee/jacket texture evenly lit
    // front: u runs left (-x) -> right (+x) as seen from the front, like BoxGeometry's +Z face
    b0.uv = [front ? 1 : 0, 0]; b1.uv = [front ? 0 : 1, 0]; t0.uv = [front ? 1 : 0, 1]; t1.uv = [front ? 0 : 1, 1];
    tri([b0, t0, b1], front ? 1 : 0); tri([b1, t0, t1], front ? 1 : 0);
  }
  for (const [P, y, up] of [[T, y1, 1], [B, y0, -1]]) for (let i = 1; i < n - 1; i++) {
    const vs = [0, i, i + 1].map((k) => ({ p: [P[k][0], y, P[k][1]], n: [0, up, 0], uv: [0.5, 0.5] }));
    tri(up > 0 ? [vs[0], vs[2], vs[1]] : vs, 0);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  // merge consecutive same-material triangles into draw groups
  let start = 0; for (let t = 1; t <= groups.length; t++) if (t === groups.length || groups[t] !== groups[start]) { g.addGroup(start * 3, (t - start) * 3, groups[start]); start = t; }
  // winding check: every side/cap triangle must face away from the centre (cheap guard against a flipped section order)
  const p = g.attributes.position; const A = new THREE.Vector3(), Bv = new THREE.Vector3(), Cv = new THREE.Vector3(), N = new THREE.Vector3(), Ctr = new THREE.Vector3();
  for (let t = 0; t < p.count; t += 3) { A.fromBufferAttribute(p, t); Bv.fromBufferAttribute(p, t + 1); Cv.fromBufferAttribute(p, t + 2); N.subVectors(Bv, A).cross(Cv.clone().sub(A)); Ctr.copy(A).add(Bv).add(Cv).divideScalar(3); if (N.dot(Ctr) < 0) { for (const at of [p, g.attributes.normal, g.attributes.uv]) { const s = at.itemSize; for (let q = 0; q < s; q++) { const tmp = at.array[(t + 1) * s + q]; at.array[(t + 1) * s + q] = at.array[(t + 2) * s + q]; at.array[(t + 2) * s + q] = tmp; } } } }
  return g;
}
function boxDown(w, h, d) { const g = new THREE.BoxGeometry(w, h, d, 1, 2, 1); g.translate(0, -h / 2, 0); return g; }
function M(geo, mat, name, pos = null) { const m = new THREE.Mesh(geo, mat); m.name = name; if (pos) m.position.set(...pos); return m; }
function joint(name, x, y, z, parent) { const j = new THREE.Group(); j.name = name; j.position.set(x, y, z); parent.add(j); return j; }

// ------------------------------------------------------------------ person
/**
 * person(E?, opts) -> THREE.Group with userData { rig, pose(p), walk(phase, amt), face(expr), look(x,y), blink(k), hold(obj, side), height }
 * opts: { skin, hair: 'short'|'long'|'bald'|'bun'|'cap'|'buzz', hairColor, shirt, jacket, pants, shoes, female, build (0.9..1.15), beard, seed, logo, buttons, skirt }
 */
export function person(opts = {}) {
  const o = { skin: '#d8a07a', hair: 'short', hairColor: '#3a2414', shirt: '#2a2a2e', jacket: null, pants: '#34466a', shoes: '#1a1a1a', female: false, build: 1, beard: null, eye: '#4a3018', ...opts };
  const S = 1.0, bw = o.build; // stature scale kept at 1 (1.75 m); use build for width
  const root = new THREE.Group(); root.name = o.name || 'person';
  const skinMat = ps1({ color: o.skin, spec: 0.1 });
  // clothing v2 (engine/assets/clothes.js): baked folds/seams/shading per body part
  const topColor = o.jacket || o.shirt, denim = o.denim !== false, clothSpec = { spec: o.leather ? 0.35 : 0.05, specPow: 12 };
  const sideMat = ps1({ map: torsoSide(topColor, o.pattern && !o.jacket ? o.pattern : ''), ...clothSpec });
  const chestMat = [sideMat, ps1({ map: chestFront(o), ...clothSpec })], bellyMat = [sideMat, ps1({ map: bellyFront(o), ...clothSpec })];
  const longArm = !!(o.jacket || o.longSleeves);
  const sleeveMat = ps1({ map: sleeve(topColor, longArm ? 'upper' : 'short', { skin: o.skin }), ...clothSpec });
  const forearmMat = longArm ? ps1({ map: sleeve(topColor, 'lower'), ...clothSpec }) : skinMat;
  const shoulderMat = ps1({ map: torsoSide(topColor, 'sh'), ...clothSpec });
  const pantsMat = ps1({ map: torsoSide(o.pants, 'p' + denim) });
  const thighMat = ps1({ map: trouser(o.pants, 'thigh', { denim }) }), shinMat = ps1({ map: trouser(o.pants, 'shin', { denim }) });
  const palmMat = ps1({ map: handTex(o.skin, 'palm'), spec: 0.1 }), fingerMat = ps1({ map: handTex(o.skin, 'fingers'), spec: 0.1 });
  const shoeMat = ps1({ color: o.shoes, spec: 0.3 }), shoeTopMat = ps1({ map: shoeTop(o.shoes), spec: 0.3 });
  const soleMat = ps1({ color: new THREE.Color(o.shoes).getHSL({}).l > 0.5 ? 0x6a6a6a : 0xe0dcd2, spec: 0.1 });
  const hairMat = ps1({ color: o.hairColor, spec: 0.15 });

  // joints (root at floor)
  const hips = joint('hips', 0, 0.92, 0, root);
  const pw = 0.34 * bw * (o.female ? 1.06 : 1); const pelvis = M(torsoPrism(pw * 0.98, pw, 0.16, 0.2, 0.2, 0.03), [pantsMat, ps1({ map: pelvisFront(o) })], 'pelvis'); pelvis.position.y = -0.02; hips.add(pelvis);
  const spine = joint('spine', 0, 0.06, 0, hips);
  const chest = joint('chest', 0, 0.22, 0, spine);
  // torso: lower (belly) + upper (chest) so spine bends read
  const belly = M(torsoPrism(0.32 * bw, 0.33 * bw, 0.24, 0.2 * bw, 0.2 * bw, 0.035), bellyMat, 'belly'); belly.position.y = 0.1; spine.add(belly);
  const ribs = M(torsoPrism((o.female ? 0.32 : 0.35) * bw, (o.female ? 0.36 : 0.41) * bw, 0.3, 0.22 * bw, 0.21 * bw, 0.04), chestMat, 'chest_mesh'); ribs.position.y = 0.13; chest.add(ribs);
  const neckJ = joint('neck', 0, 0.29, 0, chest);
  if (o.jacket) { const cg = new THREE.CylinderGeometry(0.068, 0.082, 0.045, 10, 1, true); cg.translate(0, 0.012, -0.012); const collar = M(cg, ps1({ map: torsoSide(o.jacket, 'collar'), side: THREE.DoubleSide, ...clothSpec }), 'collar'); collar.rotation.x = -0.12; chest.add(collar); collar.position.y = 0.272; } // jacket collar
  neckJ.add(M(new THREE.CylinderGeometry(0.054, 0.06, 0.085, 8), ps1({ color: new THREE.Color(o.skin).multiplyScalar(0.86), spec: 0.08 }), 'neck_mesh', [0, 0.03, 0.006])); // wider + forward: sits under the jaw, not behind it
  const headJ = joint('head', 0, 0.035, 0, neckJ);
  // head v3 (engine/assets/head.js): sculpted head + nose + ears, one wrap texture with baked shading, hair shell
  const H3 = buildHead({ skin: o.skin, eye: o.eye, hair: o.hair, hairColor: o.hairColor, brows: o.brows || (o.hair === 'bald' ? '#6a6a6a' : o.hairColor), beard: o.beard, female: o.female, lip: o.lip, wrinkles: o.wrinkles, capColor: o.capColor, seed: (o.name || 'p').length * 13 + 5 });
  headJ.add(H3.group);
  const faceState = { expr: 'neutral', blink: 0, look: [0, 0] };
  const redraw = () => H3.set(faceState);
  // arms
  const arms = {};
  for (const [side, sx] of [['L', 1], ['R', -1]]) {
    const sh = joint('shoulder' + side, sx * 0.21 * bw, 0.27, 0, chest);
    // shoulder cap: flattened and pulled toward the torso (a round ball read as a blob on a box)
    { const d = new THREE.SphereGeometry(0.06 * bw, 8, 5); d.scale(1.05, 0.62, 1.0); d.translate(-sx * 0.01, -0.012, 0); sh.add(M(d, shoulderMat, 'deltoid')); }
    sh.add(M(limb(0.3, 0.06 * bw, 0.05 * bw, 8), sleeveMat, 'upper_arm'));
    const el = joint('elbow' + side, 0, -0.3, 0, sh);
    el.add(M(limb(0.26, 0.049 * bw, 0.038, 8), forearmMat, 'forearm'));
    const wr = joint('wrist' + side, 0, -0.26, 0, el);
    const palm = M(boxDown(0.075, 0.1, 0.03), palmMat, 'palm'); wr.add(palm);
    const fingers = joint('fingers' + side, 0, -0.1, 0.004, wr); fingers.add(M(boxDown(0.07, 0.075, 0.024), fingerMat, 'fingers'));
    const index = joint('index' + side, -sx * 0.024, -0.1, 0.004, wr); index.add(M(boxDown(0.018, 0.08, 0.02), fingerMat, 'index'));
    const thumb = joint('thumb' + side, -sx * 0.035, -0.03, 0.02, wr); thumb.rotation.z = -sx * 0.5; thumb.add(M(boxDown(0.02, 0.065, 0.022), fingerMat, 'thumb'));
    const grip = joint('grip' + side, 0, -0.12, 0.03, wr);
    arms[side] = { sh, el, wr, fingers, index, thumb, grip };
  }
  // legs
  const legs = {};
  for (const [side, sx] of [['L', 1], ['R', -1]]) {
    const hp = joint('hip' + side, sx * 0.095 * bw, -0.04, 0, hips);
    hp.add(M(limb(0.44, 0.086 * bw, 0.06 * bw, 8), thighMat, 'thigh')); // trouser leg, not a bare stick (was 0.075 -> 0.055)
    const kn = joint('knee' + side, 0, -0.44, 0, hp);
    kn.add(M(limb(0.42, 0.058 * bw, 0.047, 8), o.skirt ? skinMat : shinMat, 'shin'));
    const an = joint('ankle' + side, 0, -0.42, 0, kn);
    // shoe: contrasting sole + upper (laces on top) + lower rounded toe box
    { const sole = new THREE.BoxGeometry(0.104, 0.022, 0.26); sole.translate(0, -0.056, 0.05); an.add(M(sole, soleMat, 'shoe'));
      const up = new THREE.BoxGeometry(0.094, 0.06, 0.17); up.translate(0, -0.016, 0.01); an.add(M(up, [shoeMat, shoeMat, shoeTopMat, shoeMat, shoeMat, shoeMat], 'shoe_upper'));
      an.add(M(new THREE.BoxGeometry(0.094, 0.045, 0.08).translate(0, -0.024, 0.13), shoeMat, 'shoe_toe')); }
    legs[side] = { hp, kn, an };
  }
  if (o.skirt) { const sk = new THREE.CylinderGeometry(0.18 * bw, 0.3 * bw, 0.46, 8, 1, true); sk.translate(0, -0.2, 0); hips.add(M(sk, ps1({ map: clothTex('sk' + o.skirt, o.skirt), side: THREE.DoubleSide }), 'skirt')); }
  root.add(blobShadow(0.7, 0.5, { strength: 0.5, inner: 0.35 }));

  // ---------------------------------------------------------------- pose API
  const rig = { root, hips, spine, chest, neck: neckJ, head: headJ, arms, legs };
  const base = {}; // rest rotations
  const J = { hips, spine, chest, neck: neckJ, head: headJ, shL: arms.L.sh, shR: arms.R.sh, elL: arms.L.el, elR: arms.R.el, wrL: arms.L.wr, wrR: arms.R.wr, fiL: arms.L.fingers, fiR: arms.R.fingers, inL: arms.L.index, inR: arms.R.index, hipL: legs.L.hp, hipR: legs.R.hp, knL: legs.L.kn, knR: legs.R.kn, anL: legs.L.an, anR: legs.R.an };
  // Relaxed hand by default: a pose that doesn't set a side's fingers gets a light curl (fingers + index), so hands read
  // as hands instead of flat 17 cm planks (review: "tan slab reads as a broken forearm"). Poses that DO set fingers
  // (point, cheer, ...) are untouched, so e.g. the pointing index stays extended.
  const REL = { fiL: [-0.55, 0, 0], fiR: [-0.55, 0, 0], inL: [-0.4, 0, 0], inR: [-0.4, 0, 0] };
  const pose = (p, k = 1) => {
    for (const [name, j] of Object.entries(J)) {
      const side = name.slice(-1), relaxed = !p['fi' + side] && (name === 'fi' + side || name === 'in' + side);
      const r = p[name] || (relaxed ? REL[name] : null) || [0, 0, 0]; j.rotation.set(r[0] * k, r[1] * k, r[2] * k);
    }
    hips.position.y = 0.92 + (p.drop || 0) * k; hips.position.z = (p.hipZ || 0) * k;
  };
  root.userData = {
    rig, joints: J, height: 1.75,
    pose, poseBlend: (a, b, k) => pose(blendPose(a, b, k)),
    face: (expr) => { if (faceState.expr !== expr) { faceState.expr = expr; redraw(); } },
    look: (x, y) => { faceState.look = [x, y]; redraw(); },
    blink: (b) => { const v = b > 0.5 ? 1 : 0; if (faceState.blink !== v) { faceState.blink = v; redraw(); } },
    hold: (obj, side = 'R') => { arms[side].grip.add(obj); return obj; },
    headWorld: () => headJ.localToWorld(H3.headLocal.clone()),
    eyesWorld: () => headJ.localToWorld(H3.eyesLocal.clone()),
  };
  pose(POSES.idle);
  return root;
}

// ------------------------------------------------------------------ poses
// [x, y, z] euler per joint. Conventions: shoulder x<0 swings the arm FORWARD, z>0 lifts the LEFT arm sideways
// (mirror sign for R), elbow x<0 bends forward, hip x<0 lifts the leg forward, knee x>0 bends back.
const P = (o) => o;
export const POSES = {
  idle: P({ shL: [0.05, 0, 0.12], shR: [0.05, 0, -0.12], elL: [-0.15, 0, 0], elR: [-0.15, 0, 0] }),
  stand: P({ shL: [0, 0, 0.08], shR: [0, 0, -0.08] }),
  point: P({ shR: [-1.45, 0.15, -0.05], elR: [-0.1, 0, 0], fiR: [-1.6, 0, 0], shL: [0.05, 0, 0.12], elL: [-0.2, 0, 0], chest: [0, -0.15, 0], head: [0, -0.1, 0] }),
  pointUp: P({ shR: [-2.9, 0, -0.1], elR: [-0.1, 0, 0], fiR: [-1.6, 0, 0], shL: [0.05, 0, 0.12], head: [-0.3, 0, 0] }),
  shrug: P({ shL: [0, 0, 0.35], shR: [0, 0, -0.35], elL: [-1.6, 0.6, 0], elR: [-1.6, -0.6, 0], wrL: [0, 0, 0.6], wrR: [0, 0, -0.6], head: [0, 0, 0.18], neck: [0.1, 0, 0] }),
  handsUp: P({ shL: [-2.6, 0, 0.5], shR: [-2.6, 0, -0.5], elL: [-0.4, 0, 0], elR: [-0.4, 0, 0], head: [-0.1, 0, 0], chest: [-0.08, 0, 0] }),
  surprised: P({ shL: [-0.5, 0, 0.5], shR: [-0.5, 0, -0.5], elL: [-1.9, 0, 0], elR: [-1.9, 0, 0], wrL: [0.3, 0, 0], wrR: [0.3, 0, 0], chest: [-0.12, 0, 0], head: [-0.12, 0, 0] }),
  facepalm: P({ shR: [-1.9, 0.3, -0.2], elR: [-2.3, 0, 0], wrR: [0.2, 0, 0], head: [0.35, 0, 0], neck: [0.15, 0, 0], shL: [0, 0, 0.1] }),
  // supporting hand tucked under the elbow and curled (a straight flat hand read as a plank sticking out)
  think: P({ shR: [-1.2, 0.3, -0.1], elR: [-2.5, 0, 0], shL: [-0.45, -0.55, 0.15], elL: [-1.55, 0, 0], wrL: [0.35, 0, -0.45], fiL: [-1.35, 0, 0], inL: [-1.2, 0, 0], head: [0.05, 0, 0.12] }),
  wave: P({ shR: [-0.3, 0, -2.4], elR: [-0.3, 0, -0.6], head: [0, -0.1, 0] }),
  reach: P({ shR: [-1.5, 0, -0.05], elR: [-0.05, 0, 0], shL: [-1.4, 0, 0.05], elL: [-0.05, 0, 0], chest: [0.2, 0, 0], spine: [0.1, 0, 0] }),
  holdOut: P({ shR: [-1.1, 0.1, 0], elR: [-0.6, 0, 0], shL: [0.05, 0, 0.12] }),
  carry: P({ shL: [-0.7, -0.3, 0.1], shR: [-0.7, 0.3, -0.1], elL: [-1.1, 0, 0], elR: [-1.1, 0, 0] }),
  // arms folded: the shoulder Y-twist must be NEGATIVE on L / positive on R so the forward elbow bend swings the
  // forearms ACROSS the chest (the old signs swung them outward to shoulder height, F-061)
  cross: P({ shL: [-0.22, -0.8, 0.1], shR: [-0.22, 0.8, -0.1], elL: [-1.75, 0, 0], elR: [-1.75, 0, 0], wrL: [0, 0, -0.2], wrR: [0, 0, 0.2] }),
  sit: P({ hipL: [-1.5, 0, 0.05], hipR: [-1.5, 0, -0.05], knL: [1.5, 0, 0], knR: [1.5, 0, 0], drop: -0.46, shL: [-0.3, 0, 0.1], shR: [-0.3, 0, -0.1], elL: [-0.9, 0, 0], elR: [-0.9, 0, 0] }),
  lie: P({ drop: -0.8, hips: [-1.57, 0, 0], shL: [0, 0, 0.2], shR: [0, 0, -0.2] }),
  scared: P({ shL: [-1.1, -0.5, 0.3], shR: [-1.1, 0.5, -0.3], elL: [-2.0, 0, 0], elR: [-2.0, 0, 0], chest: [0.15, 0, 0], head: [0.1, 0, 0], knL: [0.3, 0, 0], knR: [0.3, 0, 0], hipL: [-0.2, 0, 0], hipR: [-0.2, 0, 0], drop: -0.05 }),
  cheer: P({ shL: [-2.8, 0, 0.35], shR: [-2.8, 0, -0.35], elL: [-0.2, 0, 0], elR: [-0.2, 0, 0], fiL: [-1.4, 0, 0], fiR: [-1.4, 0, 0], head: [-0.2, 0, 0] }),
  float: P({ shL: [-0.4, 0, 1.2], shR: [-0.8, 0, -1.3], elL: [-0.6, 0, 0], elR: [-0.4, 0, 0], hipL: [-0.5, 0, 0.1], hipR: [0.2, 0, -0.1], knL: [0.9, 0, 0], knR: [0.4, 0, 0], spine: [0.15, 0, 0] }),
  fall: P({ shL: [-2.2, 0, 1.0], shR: [-2.0, 0, -1.1], hipL: [-0.9, 0, 0.1], hipR: [0.3, 0, 0], knL: [1.1, 0, 0], knR: [0.8, 0, 0], chest: [-0.3, 0, 0], head: [-0.4, 0, 0] }),
  sleep: P({ drop: -0.8, hips: [-1.57, 0, 0], shL: [0, 0, 0.1], shR: [-0.8, 0, -0.3], elR: [-1.8, 0, 0], head: [0, 0.3, 0] }),
  sick: P({ spine: [0.35, 0, 0], chest: [0.2, 0, 0], shL: [-0.7, 0.4, 0.1], shR: [-0.7, -0.4, -0.1], elL: [-1.2, 0, 0], elR: [-1.2, 0, 0], head: [0.3, 0, 0], knL: [0.2, 0, 0], knR: [0.2, 0, 0] }),
  type: P({ hipL: [-1.5, 0, 0.05], hipR: [-1.5, 0, -0.05], knL: [1.5, 0, 0], knR: [1.5, 0, 0], drop: -0.46, shL: [-0.9, 0, 0.1], shR: [-0.9, 0, -0.1], elL: [-0.8, 0, 0], elR: [-0.8, 0, 0], wrL: [0.4, 0, 0], wrR: [0.4, 0, 0], head: [0.15, 0, 0] }),
};
/** Upper-body pose on seated legs (any standing pose -> sitting version). F-045: standing poses reset the hips. */
export function seated(p) { const s = POSES.sit; return { ...p, hipL: s.hipL, hipR: s.hipR, knL: s.knL, knR: s.knR, anL: [0, 0, 0], anR: [0, 0, 0], drop: s.drop, hips: p.hips }; }
export function blendPose(a, b, k) {
  const out = {}; const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
  for (const key of keys) {
    const va = a[key] ?? (key === 'drop' || key === 'hipZ' ? 0 : [0, 0, 0]), vb = b[key] ?? (key === 'drop' || key === 'hipZ' ? 0 : [0, 0, 0]);
    out[key] = Array.isArray(va) ? va.map((x, i) => x + (vb[i] - x) * k) : va + (vb - va) * k;
  }
  return out;
}
/** Procedural walk (phase in cycles; amt 0..1 walk->run). Returns a pose object. */
export function walkPose(phase, amt = 0.5, base = POSES.idle) {
  // stride half-angle A: 0.47 rad walking .. 0.6 running (real walks ~0.35-0.45; slightly exaggerated for readability)
  const s = Math.sin(phase * Math.PI * 2), c = Math.cos(phase * Math.PI * 2), A = 0.35 + amt * 0.35;
  return {
    ...base, hipL: [-s * A, 0, 0.03], hipR: [s * A, 0, -0.03],
    knL: [Math.max(0, c) * A * 1.4 + 0.08, 0, 0], knR: [Math.max(0, -c) * A * 1.4 + 0.08, 0, 0],
    anL: [s * 0.2, 0, 0], anR: [-s * 0.2, 0, 0],
    shL: [s * A * 0.8, 0, 0.1], shR: [-s * A * 0.8, 0, -0.1], elL: [-0.3 - amt * 0.9, 0, 0], elR: [-0.3 - amt * 0.9, 0, 0],
    // hips drop at CONTACT (legs spread, |s| = 1) by legLen * (1 - cos(stride)), so the planted foot stays on the ground.
    // The old bob dropped at PASSING instead, which lifted both feet 7-25 cm at every contact (F-060, found by V-FEET).
    chest: [amt * 0.12, s * 0.08, 0], drop: -0.88 * (1 - Math.cos(s * A)),
  };
}

// ------------------------------------------------------------------ cast (recurring characters)
export const CAST = {
  // the everyman protagonist: denim jacket over a white tee (original design)
  hero: { name: 'hero', skin: '#d69a72', hair: 'short', hairColor: '#4a2c16', shirt: '#e8e6e0', jacket: '#3a5a8a', pants: '#2a2a30', shoes: '#6a3a1a', eye: '#2a4a6a', denim: false },
  friend: { name: 'friend', skin: '#8a5a3a', hair: 'buzz', hairColor: '#1a1210', shirt: '#c83a2a', pants: '#3a3a44', shoes: '#e8e8e8', beard: '#1a1210' },
  woman: { name: 'woman', female: true, skin: '#e4ac8c', hair: 'long', hairColor: '#b8682a', shirt: '#6a3a8a', pants: '#2a2a3a', shoes: '#1a1a1a', eye: '#3a6a3a', build: 0.92 },
  doctor: { name: 'doctor', skin: '#cc9676', hair: 'bald', wrinkles: true, shirt: '#f0f0f0', jacket: '#f4f4f0', pants: '#5a6a7a', shoes: '#1a1a1a', beard: '#8a8a8a', longSleeves: true },
  scientist: { name: 'scientist', female: true, skin: '#c89070', hair: 'bun', hairColor: '#1a1210', shirt: '#3a8a6a', jacket: '#f0f0ec', pants: '#2a2a30', shoes: '#3a2a1a', build: 0.92 },
  kid: { name: 'kid', skin: '#e4b08e', hair: 'cap', capColor: '#2a6ac8', hairColor: '#6a4a2a', shirt: '#e8c040', pants: '#4a6a3a', shoes: '#c83a2a' },
  worker: { name: 'worker', skin: '#b87a5a', hair: 'short', hairColor: '#2a1a10', shirt: '#e87a2a', pants: '#3a4a6a', shoes: '#4a3a2a', pattern: 'plaid', build: 1.1, beard: '#2a1a10' },
};
export const castMember = (key, over = {}) => person({ ...CAST[key], ...over });

/** First-person arms (right + optional left) to parent to the camera. Returns group with userData.pose(fn). */
export function povArms({ skin = '#e0a882', sleeve = '#3a5a8a' } = {}) {
  const g = new THREE.Group(); g.name = 'pov_arms';
  const mk = (side) => {
    const sx = side === 'R' ? 1 : -1; const a = new THREE.Group(); a.position.set(sx * 0.2, -0.28, -0.1);
    const sleeveM = ps1({ map: clothTex('pov' + sleeve, sleeve) }), skinM = ps1({ color: skin, spec: 0.1 });
    const fore = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.045, 0.36, 6), sleeveM); fore.rotation.x = Math.PI / 2; fore.position.z = -0.12; a.add(fore);
    const hand = new THREE.Group(); hand.position.z = -0.33; a.add(hand);
    const palm = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.03, 0.1), skinM); palm.position.z = -0.03; hand.add(palm);
    const fingers = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.024, 0.08), skinM); fingers.position.z = -0.11; hand.add(fingers);
    const thumb = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.022, 0.06), skinM); thumb.position.set(-sx * 0.045, 0.005, -0.04); thumb.rotation.y = sx * 0.5; hand.add(thumb);
    const grip = new THREE.Group(); grip.position.set(0, 0.03, -0.1); hand.add(grip);
    a.userData = { hand, fingers, grip }; g.add(a); return a;
  };
  g.userData.R = mk('R'); g.userData.L = mk('L');
  g.traverse((m) => { if (m.isMesh) { m.userData.noCollide = true; m.frustumCulled = false; } });
  return g;
}
