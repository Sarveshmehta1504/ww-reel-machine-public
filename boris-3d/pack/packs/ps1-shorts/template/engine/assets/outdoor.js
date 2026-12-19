// Outdoor daylight kit: cloud sky dome, suburban house, picket fence, lawn, deciduous tree, mailbox, sign.
// Dimensions follow docs/MEASUREMENTS.md (door 2.03 x 0.91 m, storey 2.7 m, fence 1.0 m, mailbox 1.05 m).
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { T, paint, toTex, canvas } from '../core/tex.js';
import { box, cyl, mesh, blobShadow, decal, plane, heightAO } from '../core/geo.js';
import { RNG, fbm2 } from '../core/prng.js';

/** Bright daytime sky dome with puffy clouds (perspective-correct, never fogged). radius must be < set.far (F-040). */
export function skyDome({ radius = 300, top = '#3a7ad8', horizon = '#bcd8f4', clouds = 0.55, seed = 3, sunset = false } = {}) {
  const tex = T.draw(`sky${top}${horizon}${clouds}${seed}${sunset}`, 256, 128, (c, w, h) => {
    const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, top); g.addColorStop(0.62, horizon); g.addColorStop(1, horizon); c.fillStyle = g; c.fillRect(0, 0, w, h);
    const d = c.getImageData(0, 0, w, h);
    for (let y = 0; y < h * 0.62; y++) for (let x = 0; x < w; x++) {
      const n = fbm2(x * 0.045 + seed * 7, y * 0.09, 5); const k = Math.max(0, (n - (1 - clouds * 0.6)) * 4.5) * (1 - y / (h * 0.62)) ** 0.3;
      if (k <= 0) continue; const i = (y * w + x) * 4; const sh = n > 0.62 ? 255 : 228; const a = Math.min(1, k);
      d.data[i] += (sh - d.data[i]) * a; d.data[i + 1] += (sh - d.data[i + 1]) * a; d.data[i + 2] += ((sunset ? 220 : 255) - d.data[i + 2]) * a;
    }
    c.putImageData(d, 0, 0);
  }, { repeat: true });
  tex.wrapT = THREE.ClampToEdgeWrapping;
  const g = new THREE.SphereGeometry(radius, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.55);
  const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - (1 - uv.getY(i)) / 0.55 * 0.62);
  const m = new THREE.Mesh(g, ps1({ map: tex, lit: false, fog: false, side: THREE.BackSide, affine: 0 })); m.name = 'sky'; m.userData.noCollide = true; m.renderOrder = -10;
  return m;
}

/** Suburban 1-2 storey house. Faces +Z. w (width), d (depth). Door 2.03 m, windows sill 0.9 m. */
export function house({ w = 9, d = 8, storeys = 2, wall = '#e8e2d4', trim = '#f8f8f4', roof = '#5a4a44', door = '#8a2a2a', seed = 1, garage = false } = {}) {
  const g = new THREE.Group(); g.name = 'house'; const H = storeys * 2.7;
  const siding = T.draw('siding' + wall, 32, 32, (c, W, h) => { c.fillStyle = wall; c.fillRect(0, 0, W, h); c.fillStyle = 'rgba(0,0,0,0.12)'; for (let y = 3; y < h; y += 4) c.fillRect(0, y, W, 1); });
  g.add(mesh(heightAO(box(w, H, d, { base: true, mpr: 2.0, maxEdge: 1.5 }), { y0: 0, y1: 1, min: 0.75 }), { map: siding, vcol: true }, { name: 'house_walls' }));
  // gable roof: triangular prism along X
  const rh = 2.4, ov = 0.4; const shape = new THREE.Shape(); shape.moveTo(-(d / 2 + ov), 0); shape.lineTo(0, rh); shape.lineTo(d / 2 + ov, 0); shape.lineTo(-(d / 2 + ov), 0);
  const rg = new THREE.ExtrudeGeometry(shape, { depth: w + ov * 2, bevelEnabled: false }); rg.rotateY(Math.PI / 2); rg.translate(-(w / 2 + ov), H, 0);
  const shingles = T.draw('shing' + roof, 32, 32, (c, W, h) => { c.fillStyle = roof; c.fillRect(0, 0, W, h); c.fillStyle = 'rgba(0,0,0,0.25)'; for (let y = 0; y < h; y += 4) { c.fillRect(0, y, W, 1); for (let x = (y / 4) % 2 * 4; x < W; x += 8) c.fillRect(x, y, 1, 4); } });
  const rp = rg.attributes.position, ruv = new Float32Array(rp.count * 2); for (let i = 0; i < rp.count; i++) { ruv[i * 2] = rp.getX(i) / 2; ruv[i * 2 + 1] = (rp.getY(i) + Math.abs(rp.getZ(i))) / 2; } rg.setAttribute('uv', new THREE.BufferAttribute(ruv, 2)); rg.computeVertexNormals();
  g.add(mesh(rg, { map: shingles, side: THREE.DoubleSide }, { name: 'house_roof' }));
  // door + porch step + windows
  const dz = d / 2 + 0.02;
  g.add(mesh(box(1.05, 2.15, 0.08, { base: true }), { color: trim }, { x: -w * 0.18, z: dz, name: 'door_frame' }));
  g.add(mesh(box(0.91, 2.03, 0.06, { base: true }), { color: door, spec: 0.3 }, { x: -w * 0.18, z: dz + 0.02, name: 'door' }));
  g.add(mesh(cyl(0.03, 0.03, 0.02, 6).rotateX(Math.PI / 2), { color: 0xc8a040, spec: 0.8 }, { x: -w * 0.18 + 0.33, y: 1.0, z: dz + 0.06, name: 'door_knob' }));
  g.add(mesh(box(1.8, 0.18, 1.0, { base: true }), { map: T.concrete('#b8b4ac', 3, 32, 0.2) }, { x: -w * 0.18, z: d / 2 + 0.5, name: 'porch_step' }));
  const glass = T.draw('winglass', 16, 16, (c) => { const gr = c.createLinearGradient(0, 0, 16, 16); gr.addColorStop(0, '#9ac8e8'); gr.addColorStop(1, '#3a5a7a'); c.fillStyle = gr; c.fillRect(0, 0, 16, 16); c.fillStyle = 'rgba(255,255,255,0.5)'; c.fillRect(2, 2, 3, 10); });
  const win = (x, y) => { g.add(mesh(box(1.3, 1.45, 0.08), { color: trim }, { x, y, z: dz, name: 'window_frame' })); g.add(mesh(new THREE.PlaneGeometry(1.14, 1.29), { map: glass, spec: 0.8, specPow: 40 }, { x, y, z: dz + 0.045, name: 'window_glass' })); g.add(mesh(box(0.05, 1.29, 0.02), { color: trim }, { x, y, z: dz + 0.05, name: 'window_bar' })); g.add(mesh(box(1.14, 0.05, 0.02), { color: trim }, { x, y, z: dz + 0.05, name: 'window_bar' })); };
  win(w * 0.22, 1.6); if (storeys > 1) { win(-w * 0.18, 4.3); win(w * 0.22, 4.3); }
  if (garage) { g.add(mesh(box(2.8, 2.3, 0.08, { base: true }), { map: T.draw('garagedoor', 16, 16, (c) => { c.fillStyle = '#e8e8e4'; c.fillRect(0, 0, 16, 16); c.fillStyle = '#b8b8b4'; for (let y = 3; y < 16; y += 4) c.fillRect(0, y, 16, 1); }) }, { x: w * 0.22, z: dz, name: 'garage_door' })); }
  g.add(blobShadow(w * 1.15, d * 1.15, { strength: 0.45, inner: 0.7 }));
  g.userData.doorWorld = () => g.localToWorld(new THREE.Vector3(-w * 0.18, 0, d / 2 + 1.2));
  return g;
}

/** White picket fence run along +X, length L. Height 1.0 m, picket spacing 0.15 m. */
export function picketFence({ L = 8, color = 0xf4f2ec } = {}) {
  const g = new THREE.Group(); g.name = 'fence'; const m = ps1({ color, spec: 0.2 });
  const n = Math.round(L / 0.15); const pick = new THREE.BoxGeometry(0.08, 0.95, 0.025); pick.translate(0, 0.475, 0);
  const inst = new THREE.InstancedMesh(pick, m, n); const M = new THREE.Matrix4();
  for (let i = 0; i < n; i++) { M.makeTranslation(-L / 2 + i * 0.15 + 0.075, 0, 0); inst.setMatrixAt(i, M); } inst.name = 'pickets'; g.add(inst);
  for (const y of [0.3, 0.75]) g.add(mesh(box(L, 0.07, 0.04), m, { y, z: -0.03, name: 'fence_rail' }));
  return g;
}

/** Deciduous tree: trunk + clustered low-poly crown blobs (icosahedra) with leaf texture. h ~ 6 m. */
export function leafyTree({ h = 6, seed = 1, leaf = '#4a7a2a' } = {}) {
  const r = new RNG(seed); const g = new THREE.Group(); g.name = 'tree';
  g.add(mesh(cyl(0.16, 0.24, h * 0.55, 7), { map: T.bark(false, 40 + seed) }, { name: 'trunk' }));
  const crownMat = ps1({ map: T.noise(leaf, 0.35, 32, seed + 4), spec: 0.05 });
  for (let i = 0; i < 6; i++) { const s = r.range(1.1, 1.8); const b = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 0), crownMat); b.position.set(r.range(-1, 1), h * 0.55 + r.range(0.3, 1.8), r.range(-1, 1)); b.rotation.set(r.next(), r.next(), 0); b.name = 'crown'; g.add(b); }
  g.add(blobShadow(4, 4, { strength: 0.45, inner: 0.4 }));
  return g;
}

/** Street sign / placard with big readable text (iconic prop). Faces +Z. */
export function signBoard(text, { w = 1.2, h = 0.8, bg = '#f4f2ec', fg = '#1a1a1a', post = true, font = 'bold 22px sans-serif' } = {}) {
  const g = new THREE.Group(); g.name = 'sign:' + text;
  const lines = String(text).split('\n');
  const tex = T.draw('sign' + text + bg + fg, 128, Math.round(128 * h / w), (c, W, H) => { c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.font = font; c.textAlign = 'center'; c.textBaseline = 'middle'; lines.forEach((l, i) => c.fillText(l, W / 2, H / 2 + (i - (lines.length - 1) / 2) * 26)); c.strokeStyle = fg; c.lineWidth = 3; c.strokeRect(3, 3, W - 6, H - 6); }, { repeat: false });
  g.add(mesh(box(w, h, 0.03), { color: 0xd8d8d0 }, { y: post ? 1.6 : 0, name: 'sign_board' }));
  g.add(mesh(new THREE.PlaneGeometry(w * 0.98, h * 0.98), { map: tex, affine: 0 }, { y: post ? 1.6 : 0, z: 0.017, name: 'sign_face' }));
  if (post) g.add(mesh(cyl(0.03, 0.03, 1.6 - h / 2, 6), { color: 0x5a5a5a }, { name: 'sign_post' }));
  return g;
}

/** Mailbox on a post (1.05 m). */
export function mailbox({ color = 0x2a4a8a } = {}) {
  const g = new THREE.Group(); g.name = 'mailbox';
  g.add(mesh(box(0.08, 0.95, 0.08, { base: true }), { map: T.wood('#8a6a4a', '#6a4a2a', 1, 16, 3) }, { name: 'mb_post' }));
  g.add(mesh(box(0.2, 0.22, 0.48, { base: true }), { color, spec: 0.5 }, { y: 0.95, name: 'mb_box' }));
  g.add(mesh(box(0.02, 0.12, 0.05), { color: 0xc82a2a }, { x: 0.11, y: 1.1, z: 0.1, name: 'mb_flag' }));
  g.add(blobShadow(0.4, 0.6, { strength: 0.4 }));
  return g;
}
