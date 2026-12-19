import { THREE, mat, mesh, grp, box, geo, EXPR, drawFace, rng, canvasTex, radialTex } from './engine.js';
// procedural fabric textures (cached per build via key)
const fabCache = {};
export function resetFab() { for (const k in fabCache) delete fabCache[k]; }
function fabric(col, kind = 'knit') {
  const key = kind + col; if (fabCache[key]) return fabCache[key];
  const c = new THREE.Color(col); const h = (k) => '#' + c.clone().multiplyScalar(k).getHexString();
  const r = rng(col % 997 + kind.length);
  const t = canvasTex(16, 16, (x) => {
    x.fillStyle = h(1); x.fillRect(0, 0, 16, 16);
    for (let i = 0; i < 70; i++) { x.fillStyle = r() < 0.5 ? h(1.08) : h(0.9); x.fillRect(r() * 16 | 0, r() * 16 | 0, 1, 1); }
    if (kind === 'denim') { x.fillStyle = h(1.18); for (let i = -16; i < 16; i += 3) for (let j = 0; j < 16; j++) x.fillRect((i + j) & 15, j, 1, 1); x.fillStyle = '#c89040'; x.fillRect(15, 0, 1, 16); }
    if (kind === 'suit') { x.fillStyle = h(1.25); x.fillRect(4, 0, 1, 16); x.fillRect(12, 0, 1, 16); }
    if (kind === 'dress') { x.fillStyle = h(1.3); for (let j = 0; j < 16; j += 4) x.fillRect(0, j, 16, 1); }
  }, { mip: true });
  fabCache[key] = t; return t;
}
const fmat = (col, kind, rep = [2, 2]) => mat(0xffffff, { map: fabric(col, kind), rep });
let blobTexC = null;
export function blobTex() { return blobTexC || (blobTexC = radialTex(0.5)); }
export function resetBlob() { blobTexC = null; }
export function blob(parent, rx, rz, a = 0.55, y = 0.012) { const m = mesh(geo.plane(rx * 2, rz * 2), mat(0x000000, { map: blobTex(), blend: true, unlit: true, opacity: a, decal: true, fogAmt: 0 }), 0, y, 0, parent); m.rotation.x = -Math.PI / 2; return m; }
function strand(parent, m, x, y, z, len, w, rx, rz, bend = 0.3, ry = 0) {
  const g = grp(parent, x, y, z); g.rotation.set(rx, ry, rz);
  mesh(geo.cyl(w * 0.9, w, len * 0.55, 4), m, 0, -len * 0.275, 0, g);
  const g2 = grp(g, 0, -len * 0.55, 0); g2.rotation.x = bend;
  mesh(geo.cyl(w * 0.25, w * 0.9, len * 0.45, 4), m, 0, -len * 0.225, 0, g2);
  return g;
}

const hex = (c) => '#' + new THREE.Color(c).getHexString();
const shade = (c, k) => hex(new THREE.Color(c).multiplyScalar(k));

// sculpted low-poly head: sphere with narrowed jaw + planar front UVs
function headGeo(w, h, d, o = {}) {
  const g = new THREE.SphereGeometry(0.5, 12, 10);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    let x = p.getX(i) * w, y = p.getY(i) * h, z = p.getZ(i) * d;
    const ny = y / (h / 2);
    if (ny < 0) { const k = Math.pow(-ny, 1.4); x *= 1 - (o.jaw ?? 0.32) * k; z *= 1 - 0.12 * k; if (z > 0) z += 0.012 * k; }
    if (ny > 0.2 && z < 0) z *= 1.08; // back of skull
    if (z > 0 && Math.abs(ny) < 0.3) z *= 1.03;
    p.setXYZ(i, x, y, z);
  }
  const n = g.toNonIndexed();
  const pos = n.attributes.position, uv = n.attributes.uv;
  for (let t = 0; t < pos.count; t += 3) {
    const cz = (pos.getZ(t) + pos.getZ(t + 1) + pos.getZ(t + 2)) / 3;
    for (let k = 0; k < 3; k++) {
      if (cz > -0.01) uv.setXY(t + k, pos.getX(t + k) / w + 0.5, pos.getY(t + k) / h + 0.5);
      else uv.setXY(t + k, 0.02, 0.5);
    }
  }
  n.computeVertexNormals();
  return n;
}
function limb(r0, r1, len, s = 6) { const g = geo.cyl(r0, r1, len, s); return g; }

export function makeChar2(o = {}) {
  const fem = !!o.female;
  const skin = o.skin ?? 0xe8b896, top = o.top ?? 0x202028, pants = o.pants ?? 0x1a1a22, shoes = o.shoes ?? 0x141010;
  const hair = o.hair ?? 0x2a1a12;
  const topKind = o.jacket ? 'suit' : 'knit';
  const mSkin = mat(skin), mTop = fmat(top, topKind), mPants = fmat(pants, o.jeans ? 'denim' : o.jacket ? 'suit' : 'knit', [2, 3]), mShoe = mat(shoes), mHair = mat(hair);
  const mHair2 = mat(new THREE.Color(hair).multiplyScalar(1.15));
  const mSleeve = o.sleeve ? fmat(o.sleeve, 'knit') : mTop;
  const root = new THREE.Group();
  const HIP = 0.94;
  const hips = grp(root, 0, HIP, 0);
  const shadow = o.noShadow ? null : blob(root, 0.36, 0.3, 0.6);
  // pelvis
  const pel = mesh(geo.cyl(fem ? 0.15 : 0.145, fem ? 0.16 : 0.14, 0.18, 8), mPants, 0, 0.0, 0, hips); pel.scale.z = 0.62;
  const legs = [];
  for (const s of [-1, 1]) {
    const hip = grp(hips, 0.085 * s, -0.04, 0);
    mesh(limb(0.075, 0.058, 0.45, 7), mPants, 0, -0.225, 0, hip);
    const knee = grp(hip, 0, -0.45, 0);
    mesh(limb(0.058, 0.045, 0.43, 7), o.dress ? mSkin : mPants, 0, -0.215, 0, knee);
    const foot = grp(knee, 0, -0.44, 0);
    if (o.heels) { box(foot, 0.08, 0.05, 0.2, mShoe, 0, 0.0, 0.04); box(foot, 0.02, 0.06, 0.02, mShoe, 0, -0.03, -0.05); }
    else { box(foot, 0.1, 0.075, 0.25, mShoe, 0, -0.005, 0.045); if (o.sneakers) box(foot, 0.102, 0.02, 0.252, 0xf0f0f0, 0, -0.035, 0.045); }
    legs.push({ hip, knee });
  }
  if (o.dress) { const sk = mesh(geo.cyl(0.16, 0.26, 0.55, 10, true), mat(0xffffff, { map: fabric(o.dress, 'dress'), rep: [4, 2], side: THREE.DoubleSide }), 0, -0.22, 0, hips); sk.scale.z = 0.75; }
  if (o.jacket) { const skirt = mesh(geo.cyl(0.175, 0.19, 0.2, 8, true), mat(top, { side: THREE.DoubleSide }), 0, -0.02, 0, hips); skirt.scale.z = 0.68; }
  const spine = grp(hips, 0, 0.08, 0);
  // torso: 8-seg tapered body
  const tw = o.build ?? 1;
  const chestG = new THREE.CylinderGeometry(0.2 * tw * (fem ? 0.85 : 1), 0.155 * tw * (o.belly ?? 1), 0.5, 8, 2);
  const cp = chestG.attributes.position;
  for (let i = 0; i < cp.count; i++) { const y = cp.getY(i); if (y > 0.2) { cp.setX(i, cp.getX(i) * 0.82); cp.setZ(i, cp.getZ(i) * 0.9); } if (y > -0.05 && y < 0.1 && (o.belly ?? 1) > 1.05 && cp.getZ(i) > 0) cp.setZ(i, cp.getZ(i) * (o.belly)); }
  chestG.scale(1, 1, 0.62);
  const torsoG = chestG.toNonIndexed(); torsoG.computeVertexNormals();
  const torso = mesh(torsoG, o.dress ? fmat(o.dress, 'dress', [4, 2]) : mTop, 0, 0.26, 0, spine);
  const yoke = mesh(geo.sph(0.5, 8, 4), o.dress ? mSkin : mTop, 0, 0.5, 0, spine); yoke.scale.set(0.34 * tw * (fem ? 0.88 : 1), 0.1, 0.2);
  if (fem) { for (const s of [-1, 1]) { const b = mesh(geo.sph(0.058, 7, 5), o.dress ? mat(o.dress) : mTop, 0.07 * s, 0.32, 0.075, spine); b.scale.set(1.1, 0.7, 0.35); } }
  if (o.jacket) {
    // shirt V, collar, tie, lapels, buttons, pocket square
    const vg = new THREE.BufferGeometry();
    vg.setAttribute('position', new THREE.Float32BufferAttribute([-0.085, 0.5, 0, 0.085, 0.5, 0, 0, 0.22, 0], 3));
    vg.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 0, 0, 0, 0], 2)); vg.computeVertexNormals();
    const v = mesh(vg, mat(o.shirt ?? 0xf2f2f2), 0, 0, 0.118, spine); v.rotation.x = -0.14;
    if (o.tie) { const tie = box(spine, 0.045, 0.24, 0.015, o.tie, 0, 0.35, 0.128); tie.rotation.x = -0.14; box(spine, 0.05, 0.035, 0.02, o.tie, 0, 0.475, 0.115); }
    if (o.tieTex) { const tie = mesh(geo.box(0.05, 0.25, 0.015), mat(0xffffff, { map: o.tieTex }), 0, 0.35, 0.128, spine); tie.rotation.x = -0.14; }
    if (o.bowtie) { box(spine, 0.12, 0.04, 0.02, o.bowtie, 0, 0.475, 0.12); }
    if (o.vest) { const vv = box(spine, 0.2, 0.22, 0.02, o.vest, 0, 0.22, 0.105); vv.rotation.x = 0.08; }
    const lap = mat(new THREE.Color(top).multiplyScalar(0.7));
    for (const s of [-1, 1]) { const l = box(spine, 0.05, 0.3, 0.02, lap, 0.06 * s, 0.37, 0.118); l.rotation.set(-0.14, 0, 0.32 * s); }
    for (let i = 0; i < 2; i++) box(spine, 0.018, 0.018, 0.01, 0x0a0a0a, 0, 0.14 + i * 0.07, 0.11);
    if (o.pocket) box(spine, 0.05, 0.025, 0.012, o.pocket, 0.105, 0.4, 0.108);
  }
  if (o.tee) { box(spine, 0.14, 0.03, 0.02, new THREE.Color(top).multiplyScalar(0.85), 0, 0.5, 0.09); }
  if (o.fur) { const fm = mat(o.fur); const r = rng(4); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; const b = mesh(geo.ico(0.06 + r() * 0.025, 0), fm, Math.cos(a) * 0.17, 0.45 + r() * 0.04 - (Math.sin(a) > 0.3 ? 0.06 : 0), Math.sin(a) * 0.11, spine); b.rotation.set(r() * 6, r() * 6, 0); } }
  if (o.pearls) { const pr = mesh(geo.torus(0.085, 0.012, 3, 12), mat(0xf8f4ec, { emissive: 0x202020 }), 0, 0.5, 0.03, spine); pr.rotation.x = 1.2; }
  if (o.chain) { const pr = mesh(geo.torus(0.09, 0.01, 3, 12), mat(0xffd040, { emissive: 0x302000 }), 0, 0.48, 0.03, spine); pr.rotation.x = 1.2; }
  const neck = grp(spine, 0, 0.51, 0);
  mesh(geo.cyl(0.05, 0.058, 0.1, 6), mSkin, 0, 0.03, 0, neck);
  if (o.jacket || o.collar) for (const s of [-1, 1]) { const c = box(neck, 0.07, 0.05, 0.02, o.shirt ?? 0xf2f2f2, 0.035 * s, 0.0, 0.05); c.rotation.set(-0.3, 0, -0.5 * s); }
  const head = grp(neck, 0, 0.19, 0.005);
  const HW = fem ? 0.2 : 0.215, HH = 0.27, HD = 0.235;
  // face texture 64 with skin base
  const fc = document.createElement('canvas'); fc.width = fc.height = 64;
  const fctx = fc.getContext('2d'); fctx.imageSmoothingEnabled = false;
  const ftex = new THREE.CanvasTexture(fc); ftex.magFilter = THREE.NearestFilter; ftex.minFilter = THREE.NearestFilter; ftex.generateMipmaps = false; ftex.colorSpace = THREE.NoColorSpace;
  const faceM = mat(0xffffff, { map: ftex });
  mesh(headGeo(HW, HH, HD, { jaw: fem ? 0.38 : o.beard ? 0.18 : 0.3 }), faceM, 0, 0, 0, head);
  // nose
  const ng = new THREE.ConeGeometry(0.022, 0.06, 4); ng.rotateX(-0.25);
  mesh(ng.toNonIndexed(), mSkin, 0, -0.012, HD / 2 + 0.01, head).rotation.y = Math.PI / 4;
  for (const s of [-1, 1]) { const e = mesh(geo.sph(0.03, 5, 4), mSkin, s * HW / 2, 0.0, -0.01, head); e.scale.set(0.5, 1.1, 0.8); }
  // hair
  const hs = o.hairStyle ?? 'short';
  const cap = (sx, sy, sz, y = 0.035, z = -0.008) => { const c = mesh(geo.hemi(0.5, 10, 4), mHair, 0, y, z, head); c.scale.set(HW * sx, HH * sy, HD * sz); return c; };
  if (hs === 'short' || hs === 'slick') {
    cap(1.08, 0.9, 1.1);
    const back = mesh(geo.sph(0.5, 8, 6), mHair, 0, 0.0, -0.035, head); back.scale.set(HW * 1.05, HH * 0.8, HD * 0.85);
    if (hs === 'slick') {
      const q = mesh(geo.sph(0.075, 6, 4), mHair2, 0.012, 0.135, 0.065, head); q.scale.set(1.35, 0.55, 1.05); q.rotation.z = -0.15;
      for (let i = 0; i < 5; i++) { const st = box(head, 0.012, 0.012, 0.2, mHair2, -0.06 + i * 0.03, 0.148 - Math.abs(i - 2) * 0.006, -0.01); st.rotation.x = 0.35; }
      box(head, 0.006, 0.02, 0.12, mat(new THREE.Color(hair).multiplyScalar(0.6)), -0.05, 0.148, 0.02).rotation.x = 0.3;
    } else { for (let i = 0; i < 6; i++) { const t = box(head, 0.04, 0.03, 0.04, mHair2, -0.06 + i * 0.025, 0.13, 0.085 - (i % 2) * 0.01); t.rotation.set(0.5, 0, 0.3 - i * 0.12); } }
    for (const s2 of [-1, 1]) box(head, 0.02, 0.07, 0.05, mHair, s2 * (HW / 2 + 0.002), 0.03, 0.03);
  } else if (hs === 'bald') {
    const ring = mesh(geo.torus(0.1, 0.028, 4, 12, Math.PI * 1.25), mHair, 0, -0.005, -0.012, head); ring.rotation.set(Math.PI / 2 + 0.1, 0, Math.PI * 1.125 - Math.PI); ring.scale.set(HW * 4.9, HD * 4.2, 1);
  } else if (hs === 'blonde') {
    cap(1.12, 0.98, 1.12, 0.03, -0.01);
    const back = mesh(geo.sph(0.5, 8, 6), mHair, 0, -0.02, -0.05, head); back.scale.set(HW * 1.08, HH * 0.9, HD * 0.82);
    for (let i = 0; i < 7; i++) { const a = -1.2 + i * 0.4; strand(head, i % 2 ? mHair : mHair2, Math.sin(a) * 0.1, 0.02, -0.05 - Math.cos(a) * 0.07, 0.3, 0.04, -0.2 - Math.cos(a) * 0.15, -Math.sin(a) * 0.35, 0.35); }
    for (const s2 of [-1, 1]) for (let i = 0; i < 3; i++) strand(head, i % 2 ? mHair2 : mHair, s2 * (HW / 2 + 0.018), 0.05, 0.0 - i * 0.045, 0.27 - i * 0.02, 0.026, 0.1, s2 * 0.2, -0.2);
    for (let i = 0; i < 3; i++) { const bg = box(head, 0.075, 0.03, 0.05, i % 2 ? mHair : mHair2, -0.055 + i * 0.05, 0.11 - i * 0.012, 0.095); bg.rotation.set(0.7, 0, -0.35); }
  } else if (hs === 'updo') {
    cap(1.06, 0.94, 1.08);
    const back = mesh(geo.sph(0.5, 8, 6), mHair, 0, 0.02, -0.04, head); back.scale.set(HW * 1.02, HH * 0.75, HD * 0.82);
    const bun = mesh(geo.sph(0.07, 7, 5), mHair2, 0, 0.1, -0.13, head); bun.scale.set(1.1, 0.9, 0.9);
    mesh(geo.torus(0.05, 0.008, 3, 8), mat(0xd8b040, { emissive: 0x201000 }), 0, 0.08, -0.095, head).rotation.x = 0.4;
    for (const s2 of [-1, 1]) strand(head, mHair2, s2 * (HW / 2 - 0.01), 0.07, 0.08, 0.2, 0.018, -0.05, s2 * 0.08, -0.2);
  }
  if (o.beard) { const b = mesh(geo.sph(0.5, 10, 6), mat(o.beard), 0, -0.085, -0.012, head); b.scale.set(HW * 0.98, HH * 0.5, HD * 0.93); }
  if (o.cigar) { const cg = grp(head, 0.045, -0.075, HD / 2); const c = mesh(geo.cyl(0.011, 0.011, 0.13, 5), mat(0x5a3016), 0, 0, 0.06, cg); c.rotation.x = Math.PI / 2 + 0.3; mesh(geo.cyl(0.012, 0.012, 0.012, 5), mat(0xff6020, { unlit: true }), 0, -0.018, 0.125, cg).rotation.x = Math.PI / 2 + 0.3; }
  // arms
  const arms = [];
  const sh0 = fem ? 0.17 : 0.2 * tw;
  for (const s of [-1, 1]) {
    const sh = grp(spine, sh0 * s, 0.45, 0);
    mesh(geo.sph(0.06, 6, 5), mSleeve, 0, -0.02, 0, sh);
    mesh(limb(0.06, 0.05, 0.3, 6), o.shortSleeve ? mSkin : mSleeve, 0, -0.15, 0, sh);
    if (o.shortSleeve) mesh(limb(0.066, 0.062, 0.13, 6), mSleeve, 0, -0.06, 0, sh);
    const el = grp(sh, 0, -0.3, 0);
    mesh(limb(0.048, 0.038, 0.27, 6), o.shortSleeve ? mSkin : mSleeve, 0, -0.135, 0, el);
    if (o.jacket) mesh(limb(0.041, 0.041, 0.03, 6), mat(o.shirt ?? 0xf2f2f2), 0, -0.265, 0, el);
    const hand = grp(el, 0, -0.29, 0);
    box(hand, 0.075, 0.08, 0.03, mSkin, 0, -0.02, 0);
    for (let f = 0; f < 4; f++) { const fg = grp(hand, -0.027 + f * 0.018, -0.06, 0); box(fg, 0.015, 0.055, 0.018, mSkin, 0, -0.025, 0); fg.rotation.x = -0.35; }
    const th = box(hand, 0.018, 0.045, 0.018, mSkin, 0.042 * -s, -0.02, 0.018); th.rotation.z = 0.5 * s;
    arms.push({ sh, el, hand });
  }
  if (o.ring) box(arms[1].hand, 0.018, 0.012, 0.022, 0xffd040, 0.018, -0.07, 0);
  const ch = { root, shadow, hips, spine, neck, head, torso, legs, arms, hipY: HIP, faceM, ftex, fctx, key: '', blinkSeed: o.seed ?? 1, opts: o };
  const faceOpts = {
    noClear: true, mustache: o.mustache, hairCol: hex(hair), browCol: hex(new THREE.Color(o.brow ?? hair).multiplyScalar(0.8)), skinDark: shade(skin, 0.82),
    iris: o.iris ?? '#3a2a18', lash: fem ? '#101010' : shade(skin, 0.55), lip: fem ? '#b02838' : shade(skin, 0.5),
  };
  function base(x) {
    x.fillStyle = hex(skin); x.fillRect(0, 0, 64, 64);
    // soft shading: temples, cheek hollows, under-chin
    x.fillStyle = shade(skin, 0.9); x.fillRect(0, 0, 6, 64); x.fillRect(58, 0, 6, 64); x.fillRect(0, 58, 64, 6);
    x.fillStyle = shade(skin, 0.94); x.fillRect(6, 38, 5, 14); x.fillRect(53, 38, 5, 14);
    x.fillStyle = shade(skin, 0.86); x.fillRect(29, 38, 6, 2); // nose shadow
    if (fem) { x.fillStyle = '#e89a9a'; x.globalAlpha = 0.35; x.fillRect(12, 36, 9, 4); x.fillRect(43, 36, 9, 4); x.globalAlpha = 1; }
    if (o.beard) { x.fillStyle = hex(o.beard); x.fillRect(10, 42, 44, 22); x.fillRect(6, 32, 6, 18); x.fillRect(52, 32, 6, 18); x.fillStyle = hex(skin); x.fillRect(24, 45, 16, 5); }
    else if (o.stubble) { x.fillStyle = shade(skin, 0.78); for (let j = 42; j < 60; j += 2) for (let i = 10 + (j % 4); i < 54; i += 4) x.fillRect(i, j, 1, 1); }
    if (fem) { x.fillStyle = '#6a4a70'; x.globalAlpha = 0.35; x.fillRect(14, 23, 12, 3); x.fillRect(38, 23, 12, 3); x.globalAlpha = 1; }
  }
  ch.setFace = (expr, t = 0, extra = {}) => {
    const e = typeof expr === 'string' ? EXPR[expr] : expr;
    const br = Math.sin(t * 1.9 + ch.blinkSeed); torso.scale.set(1 + br * 0.012, 1, 1 + br * 0.03);
    if (extra.look === undefined) { const seg = Math.floor((t + ch.blinkSeed * 0.37) / 1.7); const hsh = rng(seg * 31 + ch.blinkSeed)(); extra = { ...extra, look: hsh < 0.45 ? [0, 0] : hsh < 0.65 ? [1, 0] : hsh < 0.85 ? [-1, 0] : [0, 1] }; }
    const bp = 3.3 + (ch.blinkSeed % 5) * 0.37;
    const blink = extra.blink ?? (((t + ch.blinkSeed * 0.71) % bp) < 0.13);
    const animated = e.tears || e.sweat || extra.talk;
    const key = JSON.stringify([expr, blink, extra.look, extra.talk ? Math.sin(t * 22) > 0 : 0, animated ? Math.floor(t * 12) : 0]);
    if (key === ch.key) return; ch.key = key;
    const x = ch.fctx; x.clearRect(0, 0, 64, 64); base(x);
    x.save(); x.translate(32 - 16 * 1.45, 35 - 16 * 1.45); x.scale(1.45, 1.45);
    drawFace(x, e, { ...faceOpts, blink, look: extra.look, t, talk: extra.talk });
    x.restore();
    ch.ftex.needsUpdate = true;
  };
  ch.setFace('neutral');
  return ch;
}

// poses tuned for new proportions
export const P2 = {
  sit: () => ({ lhx: -1.45, rhx: -1.45, lkx: 1.45, rkx: 1.45, hy: -0.42 }),
};

export const plaidTex = () => canvasTex(8, 32, (x) => { x.fillStyle = '#c8b890'; x.fillRect(0, 0, 8, 32); x.fillStyle = '#3a4a7a'; for (let j = 0; j < 32; j += 6) x.fillRect(0, j, 8, 2); x.fillStyle = '#8a2a2a'; x.fillRect(3, 0, 1, 32); });

// ---------------------------------------------------------------- cast
export const makeBoss = () => makeChar2({ top: 0x16161c, pants: 0x121216, jacket: true, tie: 0xc01818, pocket: 0xc01818, hairStyle: 'slick', hair: 0x1a120c, skin: 0xe6b08c, seed: 2, iris: '#3a2410', cigar: false, ring: true, stubble: true });
export const makeHostC = () => makeChar2({ top: 0x141a30, pants: 0x101424, jacket: true, bowtie: 0x101010, vest: 0x1a2040, hairStyle: 'short', hair: 0x6a4a2a, skin: 0xe8b894, seed: 11, iris: '#2a4a6a' });
export const makeWaiter = () => makeChar2({ top: 0xb01820, pants: 0x121212, jacket: true, bowtie: 0x101010, hairStyle: 'short', hair: 0x2a1a10, skin: 0xd8a07c, seed: 17 });
export const makeWoman = (fancy = false) => fancy
  ? makeChar2({ female: true, dress: 0xc01020, top: 0xc01020, fur: 0xf0ece4, sleeve: 0xe8e2d8, pearls: true, heels: true, shoes: 0x9a0a18, hairStyle: 'updo', hair: 0xd8b060, skin: 0xf2c8a8, iris: '#3a6a8a', seed: 5 })
  : makeChar2({ female: true, top: 0xf0f0ee, tee: true, shortSleeve: true, pants: 0x4a6a9a, jeans: true, sneakers: true, shoes: 0xe8e8e8, hairStyle: 'blonde', hair: 0xd8b060, skin: 0xf2c8a8, iris: '#3a6a8a', seed: 5 });
export const makeRoller = () => makeChar2({ top: 0xa8c0d8, pants: 0x98b0c8, jacket: true, shirt: 0xf4f4f4, tieTex: plaidTex(), hairStyle: 'bald', hair: 0x4a3020, beard: 0x5a3a24, skin: 0xe0a882, belly: 1.15, build: 1.08, seed: 7, iris: '#4a3a20', chain: false, ring: true });
export const makeWorker = () => makeChar2({ top: 0x18181c, pants: 0x18181c, hairStyle: 'short', hair: 0x1a1a1a, skin: 0xd8a882, seed: 31, collar: false, noShadow: true });
const NPC_TOPS = [0x2a4a8a, 0xa02a2a, 0x3a7a4a, 0x7a4a8a, 0xd8a030, 0x303030, 0xe0e0e0, 0x8a5a3a];
export function makeNPC(seed) {
  const r = rng(seed * 13 + 1); const fem = r() < 0.45;
  const pick = (a) => a[(r() * a.length) | 0];
  return makeChar2({ female: fem, top: pick(NPC_TOPS), shortSleeve: r() < 0.3, pants: pick([0x2a3a5a, 0x1a1a1a, 0x5a4a3a, 0x3a3a3a]), hairStyle: fem ? pick(['blonde', 'updo']) : pick(['short', 'bald', 'slick']), hair: pick([0x1a120c, 0x5a3a1a, 0xd8b060, 0x8a8a8a, 0x3a2010]), skin: pick([0xf2c8a8, 0xe0a882, 0xb07850, 0x8a5a3a, 0xf0c0a0]), jacket: !fem && r() < 0.4, tie: pick([0xc01818, 0x1a3a8a]), seed: seed + 40, beard: !fem && r() < 0.2 ? 0x3a2414 : undefined });
}
