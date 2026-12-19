// Tech kit: CRT TV, retro grey console (generic/unbranded), gamepad, CD + jewel case, PCB, chips,
// smartphone. Metres, +Y up, origin at bottom-centre, fronts face +Z.
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { T, liveTex } from '../core/tex.js';
import { box, cyl, mesh, blobShadow, decal, heightAO } from '../core/geo.js';
import { RNG } from '../core/prng.js';

/** CRT television. screen: a liveTex (or texture). Returns group with userData.screen mesh. */
export function crtTV({ w = 0.62, h = 0.5, d = 0.48, color = 0x2a2a2c, screen = null, on = true } = {}) {
  const g = new THREE.Group(); g.name = 'crtTV';
  const shell = { color, spec: 0.25, specPow: 12 };
  g.add(mesh(heightAO(box(w, h, d * 0.55, { base: true }), { y0: 0, y1: 0.1, min: 0.7 }), { ...shell, vcol: true }, { z: d * 0.225, name: 'tv_front' }));
  // tapered back (tube housing)
  const back = new THREE.CylinderGeometry(0.16, 0.3, d * 0.5, 4, 1); back.rotateY(Math.PI / 4); back.rotateX(Math.PI / 2); back.scale(w / 0.62, h / 0.62, 1);
  g.add(mesh(back, shell, { y: h * 0.5, z: -d * 0.2, name: 'tv_back' }));
  // bezel inset + curved screen
  const sw = w * 0.78, sh = h * 0.66, sy = h * 0.56;
  g.add(mesh(box(sw + 0.03, sh + 0.03, 0.01), { color: 0x0e0e10 }, { y: sy, z: d * 0.5 + 0.002, name: 'tv_bezel' }));
  const sg = new THREE.PlaneGeometry(sw, sh, 8, 6); const p = sg.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) / sw, y = p.getY(i) / sh; p.setZ(i, 0.018 * (1 - (x * x + y * y) * 2)); }
  sg.computeVertexNormals();
  const scr = mesh(sg, { map: screen?.tex || screen || null, color: on ? 0xffffff : 0x1a1d1c, lit: !on, emFog: 1, affine: 0.3, env: T.envSoftbox('studio'), envStr: 0.12 }, { y: sy, z: d * 0.5 + 0.004, name: 'tv_screen' });
  g.add(scr); g.userData.screen = scr;
  // control strip: power LED + knobs
  g.add(mesh(box(0.012, 0.006, 0.004), { color: 0, emissive: on ? 0xff2a10 : 0x200000 }, { x: w * 0.4, y: h * 0.12, z: d * 0.5 + 0.002, name: 'tv_led' }));
  for (let i = 0; i < 3; i++) g.add(mesh(cyl(0.012, 0.012, 0.01, 8).rotateX(Math.PI / 2), { color: 0x151515 }, { x: -w * 0.35 + i * 0.04, y: h * 0.1, z: d * 0.5 + 0.005, name: 'tv_knob' }));
  g.add(blobShadow(w * 1.2, d * 1.2, { strength: 0.5, inner: 0.5 }));
  g.userData.screenCenter = new THREE.Vector3(0, sy, d * 0.5 + 0.02);
  return g;
}

/** Generic grey 90s disc console (deliberately unbranded). */
export function greyConsole({ color = 0xb4b2ad, lidOpen = 0 } = {}) {
  const g = new THREE.Group(); g.name = 'console';
  const W = 0.27, D = 0.19, H = 0.06, m = { map: T.noise('#b4b2ad', 0.05, 16, 3), color, spec: 0.3, specPow: 14 };
  g.add(mesh(box(W, H * 0.6, D, { base: true }), m, { name: 'con_base' }));
  g.add(mesh(box(W * 0.94, H * 0.3, D * 0.88, { base: true }), m, { y: H * 0.6, name: 'con_top' }));
  // disc lid (round) hinge at back
  const lid = new THREE.Group(); lid.name = 'con_lid'; lid.position.set(-W * 0.14, H * 0.9, -D * 0.33);
  lid.add(mesh(cyl(0.065, 0.065, 0.008, 16), { color: 0xa9a7a2, spec: 0.35 }, { z: 0.065, name: 'con_lid_disc' }));
  lid.rotation.x = -lidOpen * 1.2; g.add(lid); g.userData.lid = lid;
  // buttons + LED + ports
  for (const [x, c] of [[0.07, 0x8a8984], [0.105, 0x8a8984]]) g.add(mesh(cyl(0.011, 0.011, 0.006, 10), { color: c }, { x, y: H * 0.9, z: -D * 0.05, name: 'con_button' }));
  g.add(mesh(box(0.006, 0.004, 0.003), { color: 0, emissive: 0x30ff40 }, { x: 0.105, y: H * 0.35, z: D / 2 + 0.001, name: 'con_led' }));
  for (const x of [-0.06, 0.06]) g.add(mesh(box(0.04, 0.012, 0.004), { color: 0x2a2a2a }, { x, y: H * 0.3, z: D / 2 + 0.001, name: 'con_port' }));
  // grooved stripe
  g.add(mesh(box(W * 0.95, 0.002, 0.002), { color: 0x6a6964 }, { y: H * 0.6, z: D / 2 + 0.001, name: 'con_groove' }));
  g.add(blobShadow(W * 1.25, D * 1.35, { strength: 0.55, inner: 0.5 }));
  return g;
}

/** Gamepad with grips, d-pad and 4 face buttons (generic shapes/colours). */
export function gamepad({ color = 0xa8a6a1 } = {}) {
  const g = new THREE.Group(); g.name = 'gamepad';
  const m = { color, spec: 0.3 };
  g.add(mesh(box(0.13, 0.025, 0.055, { base: true }), m, { name: 'pad_body' }));
  for (const s of [-1, 1]) { const grip = mesh(cyl(0.022, 0.018, 0.055, 8).rotateX(Math.PI / 2 - 0.35), m, { x: s * 0.052, y: 0.012, z: 0.03, rz: s * 0.12, name: 'pad_grip' }); g.add(grip); }
  g.add(mesh(box(0.024, 0.004, 0.008), { color: 0x3a3a3a }, { x: -0.045, y: 0.026, z: 0.0, name: 'pad_dpad' }), mesh(box(0.008, 0.004, 0.024), { color: 0x3a3a3a }, { x: -0.045, y: 0.026, name: 'pad_dpad' }));
  [[0.045, -0.011], [0.056, 0], [0.045, 0.011], [0.034, 0]].forEach(([x, z], i) => g.add(mesh(cyl(0.0048, 0.0048, 0.004, 8), { color: [0x2a8a5a, 0xc23a3a, 0x3a5ac2, 0xc26aa2][i] }, { x, y: 0.025, z, name: 'pad_btn' })));
  g.add(mesh(cyl(0.0015, 0.0015, 0.6, 4).rotateX(Math.PI / 2), { color: 0x202020 }, { y: 0.01, z: -0.33, name: 'pad_cable' }));
  g.add(blobShadow(0.2, 0.12, { strength: 0.45 }));
  return g;
}

/** Compact disc: data side (iridescent-ish via env) or label side. */
export function disc({ label = null } = {}) {
  const g = new THREE.Group(); g.name = 'disc';
  const ring = new THREE.RingGeometry(0.0075, 0.06, 24, 1); ring.rotateX(-Math.PI / 2);
  const rainbow = T.draw('cdrainbow', 32, 32, (c, w, h) => { for (let x = 0; x < w; x++) for (let y = 0; y < h; y++) { const a = Math.atan2(y - h / 2, x - w / 2); const hue = (a / Math.PI * 180 + 360) % 360; c.fillStyle = `hsl(${hue},70%,${55 + 20 * Math.sin(a * 3)}%)`; c.fillRect(x, y, 1, 1); } }, { repeat: false });
  // Flat surfaces sample ONE matcap texel (constant colour) -> iridescence must live in the map (F-024).
  const sectors = T.draw('cdsectors', 64, 64, (c, w, h) => { for (let x = 0; x < w; x++) for (let y = 0; y < h; y++) { const dx = x - w / 2, dy = y - h / 2, a = Math.atan2(dy, dx), r = Math.hypot(dx, dy) / (w / 2); const hue = ((a / Math.PI) * 360 * 2 + r * 90 + 720) % 360; const band = 0.5 + 0.5 * Math.cos(a * 4); c.fillStyle = `hsl(${hue},${35 + band * 45}%,${40 + band * 30}%)`; c.fillRect(x, y, 1, 1); } }, { repeat: false });
  const uv = ring.attributes.uv; const rp = ring.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, rp.getX(i) / 0.12 + 0.5, -rp.getZ(i) / 0.12 + 0.5);
  g.add(mesh(ring, { map: sectors, color: 0xb8bcc4, spec: 0.5, specPow: 30, side: THREE.DoubleSide }, { y: 0.0006, name: 'disc_data' }));
  if (label) g.add(mesh(new THREE.RingGeometry(0.02, 0.058, 24, 1).rotateX(-Math.PI / 2), decal(ps1({ map: label })), { y: 0.0014, name: 'disc_label' }));
  return g;
}

/** Jewel case with cover art texture. Lies flat, front faces +Y. Stand it with rotation.x. */
export function jewelCase({ art = null, w = 0.142, h = 0.125, d = 0.01 } = {}) {
  const g = new THREE.Group(); g.name = 'jewelCase';
  g.add(mesh(box(w, d, h, { base: true }), { color: 0x1a1a1c, spec: 0.8, specPow: 40 }, { name: 'case_body' }));
  g.add(mesh(new THREE.PlaneGeometry(w * 0.93, h * 0.95).rotateX(-Math.PI / 2), decal(ps1({ map: art, spec: 0.6, specPow: 40, env: T.envSoftbox('studio'), envStr: 0.12 })), { x: 0.004, y: d + 0.0005, name: 'case_art' }));
  g.add(mesh(box(0.008, d + 0.002, h, { base: true }), { color: 0x0a0a0a }, { x: -w / 2 + 0.004, name: 'case_spine' }));
  return g;
}

/** Green PCB slab with procedural traces. size in metres. Top at y = thickness. */
export function pcb({ w = 0.3, d = 0.2, seed = 3, color = '#1f5a2c' } = {}) {
  const r = new RNG(seed);
  const tex = T.draw('pcb' + seed + color, 128, 128, (c, W, H) => {
    c.fillStyle = color; c.fillRect(0, 0, W, H);
    c.strokeStyle = '#3f9a52'; c.lineWidth = 1;
    for (let i = 0; i < 70; i++) { let x = r.int(0, W), y = r.int(0, H); c.beginPath(); c.moveTo(x + 0.5, y + 0.5); for (let k = 0; k < 4; k++) { if (r.chance(0.5)) x += r.int(-40, 40); else y += r.int(-40, 40); c.lineTo(x + 0.5, y + 0.5); } c.stroke(); }
    c.fillStyle = '#c9a44a'; for (let i = 0; i < 60; i++) c.fillRect(r.int(0, W), r.int(0, H), 2, 2);
    c.fillStyle = '#e8e8e0'; for (let i = 0; i < 12; i++) c.fillRect(r.int(0, W - 8), r.int(0, H), r.int(3, 8), 1);
  });
  const g = new THREE.Group(); g.name = 'pcb';
  g.add(mesh(box(w, 0.0016, d, { base: true, mpr: 0.12 }), { map: tex, spec: 0.35, specPow: 20, affine: 0.4 }, { name: 'pcb_board' }));
  g.userData.top = 0.0016; return g;
}

/** QFP/DIP chip with a laser-etched label. */
export function chip({ w = 0.028, d = 0.028, h = 0.003, text = 'CPU', sub = '', pins = true, color = '#1a1a1c' } = {}) {
  const g = new THREE.Group(); g.name = 'chip_' + text;
  const lab = T.draw('chip' + text + sub + w, 64, 64, (c, W, H) => {
    c.fillStyle = color; c.fillRect(0, 0, W, H); c.fillStyle = '#9a9a98'; c.textAlign = 'center';
    c.font = 'bold 11px monospace'; c.fillText(text, W / 2, H / 2); c.font = '8px monospace'; c.fillText(sub, W / 2, H / 2 + 12);
    c.beginPath(); c.arc(8, 8, 3, 0, 7); c.fillStyle = '#0a0a0a'; c.fill();
  }, { repeat: false });
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [ps1({ color }), ps1({ color }), ps1({ map: lab, spec: 0.3 }), ps1({ color }), ps1({ color }), ps1({ color })]);
  body.position.y = h / 2 + 0.0004; body.name = 'chip_body'; g.add(body);
  if (pins) {
    const n = Math.max(4, Math.round(w / 0.0016)); const pm = ps1({ color: 0xc8c8c0, spec: 0.8, env: T.envSoftbox('studio'), envStr: 0.4 });
    const pinG = new THREE.BoxGeometry(0.0006, 0.0008, 0.0022);
    const inst = new THREE.InstancedMesh(pinG, pm, n * 4); let k = 0; const M = new THREE.Matrix4();
    for (let side = 0; side < 4; side++) for (let i = 0; i < n; i++) {
      const u = -w / 2 + (i + 0.5) * (w / n) * 0.92 + w * 0.04; const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), side * Math.PI / 2);
      const pos = new THREE.Vector3(u, 0.0005, d / 2 + 0.0009).applyQuaternion(q); M.compose(pos, q, new THREE.Vector3(1, 1, 1)); inst.setMatrixAt(k++, M);
    }
    inst.name = 'chip_pins'; g.add(inst);
  }
  return g;
}

/** Modern smartphone (slab), screen liveTex/texture. Lies flat, screen up (+Y). */
export function phone({ screen = null, color = 0x18181a } = {}) {
  const g = new THREE.Group(); g.name = 'phone';
  const W = 0.072, L = 0.15, H = 0.008;
  g.add(mesh(box(W, H, L, { base: true }), { color, spec: 0.6, env: T.envSoftbox('studio'), envStr: 0.25 }, { name: 'phone_body' }));
  g.add(mesh(new THREE.PlaneGeometry(W * 0.92, L * 0.94).rotateX(-Math.PI / 2), decal(ps1({ map: screen?.tex || screen, lit: false, emFog: 1, env: T.envSoftbox('studio'), envStr: 0.1 })), { y: H + 0.0004, name: 'phone_screen' }));
  g.add(blobShadow(W * 1.4, L * 1.2, { strength: 0.5 }));
  return g;
}
