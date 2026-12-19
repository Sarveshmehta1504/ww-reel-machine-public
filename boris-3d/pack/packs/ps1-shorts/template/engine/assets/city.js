// City kit: procedural buildings (lit windows), streetlights, road + sidewalk strip, parked car, sign, pole.
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { T } from '../core/tex.js';
import { box, cyl, mesh, blobShadow, decal, heightAO, plane } from '../core/geo.js';
import { RNG } from '../core/prng.js';

/** Facade texture: brick/concrete with a grid of windows, some lit. Returns {map, emissiveMap}. */
export function facade(seed = 1, { base = '#6a5a4c', lit = 0.3, floors = 4, cols = 4, warm = '#ffd890' } = {}) {
  const r = new RNG(seed); const W = 64, H = 64; const litMask = [];
  for (let i = 0; i < floors * cols; i++) litMask.push(r.chance(lit));
  const draw = (emit) => (c) => {
    c.fillStyle = emit ? '#000' : base; c.fillRect(0, 0, W, H);
    if (!emit) { c.fillStyle = 'rgba(0,0,0,0.15)'; for (let y = 0; y < H; y += 4) c.fillRect(0, y, W, 1); }
    const cw = W / cols, fh = H / floors;
    for (let f = 0; f < floors; f++) for (let k = 0; k < cols; k++) {
      const on = litMask[f * cols + k]; const x = k * cw + cw * 0.2, y = f * fh + fh * 0.2, w = cw * 0.6, h = fh * 0.55;
      if (emit) { if (on) { c.fillStyle = warm; c.fillRect(x, y, w, h); c.fillStyle = 'rgba(0,0,0,0.5)'; c.fillRect(x, y + h * 0.6, w, 1); } }
      else { c.fillStyle = on ? '#8a7a5a' : '#12141a'; c.fillRect(x, y, w, h); c.fillStyle = '#3a3a3a'; c.fillRect(x - 1, y + h, w + 2, 1); }
    }
  };
  return { map: T.draw(`fac${seed}${base}${lit}${floors}${cols}`, W, H, draw(false)), emissiveMap: T.draw(`face${seed}${base}${lit}${floors}${cols}`, W, H, draw(true)) };
}

/** Box building with facade on all sides + roof parapet. floorH ~3m. Origin bottom-centre. */
export function building({ w = 8, d = 8, floors = 4, seed = 1, base = '#6a5a4c', lit = 0.3 } = {}) {
  const g = new THREE.Group(); g.name = 'building'; const h = floors * 3;
  const cols = Math.max(2, Math.round(w / 2.2));
  const f = facade(seed, { base, lit, floors, cols });
  const geo = new THREE.BoxGeometry(w, h, d, cols, floors, Math.max(1, Math.round(d / 2.2))); geo.translate(0, h / 2, 0);
  // uv: one texture repeat covers the whole facade
  const uv = geo.attributes.uv; const p = geo.attributes.position, n = geo.attributes.normal;
  for (let i = 0; i < uv.count; i++) { const ax = Math.abs(n.getX(i)) > 0.5; const u = ax ? (p.getZ(i) / d + 0.5) : (p.getX(i) / w + 0.5); uv.setXY(i, n.getY(i) !== 0 ? 0.01 : u, p.getY(i) / h); }
  g.add(mesh(geo, { map: f.map, emissiveMap: f.emissiveMap, emissive: 0xffffff, emFog: 0.65, affine: 0.4 }, { name: 'bld_body' }));
  g.add(mesh(box(w + 0.3, 0.5, d + 0.3, { base: true }), { color: 0x3a3632 }, { y: h, name: 'bld_parapet' }));
  return g;
}

/** Streetlight: pole + arm + sodium head. Returns userData.lampPos (local). */
export function streetlight({ h = 5.5, arm = 1.4, color = 0xffc070, on = true } = {}) {
  const g = new THREE.Group(); g.name = 'streetlight'; const m = { color: 0x2a2c2e, spec: 0.3 };
  g.add(mesh(cyl(0.07, 0.1, h, 6), m, { name: 'sl_pole' }));
  g.add(mesh(box(arm, 0.08, 0.08), m, { x: arm / 2, y: h, name: 'sl_arm' }));
  g.add(mesh(box(0.5, 0.12, 0.24), m, { x: arm, y: h - 0.04, name: 'sl_head' }));
  g.add(mesh(box(0.42, 0.02, 0.18), { color: 0, emissive: on ? color : 0x101010, lit: false, emFog: 0.9 }, { x: arm, y: h - 0.11, name: 'sl_bulb' }));
  g.add(blobShadow(0.5, 0.5, { strength: 0.4 }));
  g.userData.lampPos = new THREE.Vector3(arm, h - 0.3, 0);
  return g;
}

/** Straight road segment along Z with sidewalks. Returns group; surfaces named road/sidewalk. */
export function street({ len = 60, roadW = 7, walkW = 2.5, seed = 1 } = {}) {
  const g = new THREE.Group(); g.name = 'street';
  const asphalt = T.concrete('#3a3a3c', seed, 64, 0.5);
  const road = mesh(plane(roadW, len, { mpr: 2.5, maxEdge: 1 }), { map: asphalt, affine: 0.35 }, { name: 'road' }); road.userData.shell = true; g.add(road);
  for (let z = -len / 2 + 1.5; z < len / 2; z += 4.5) g.add(mesh(new THREE.PlaneGeometry(0.15, 2.2).rotateX(-Math.PI / 2), decal(ps1({ color: 0xc8b870 })), { y: 0.005, z, name: 'road_dash' }));
  const walkTex = T.tiles('#6e6a64', '#66625c', '#3a3834', 2, 32, seed + 3, 0.3);
  for (const s of [-1, 1]) {
    const wk = mesh(box(walkW, 0.15, len, { base: true, mpr: 1.5, maxEdge: 1 }), { map: walkTex, affine: 0.35 }, { x: s * (roadW / 2 + walkW / 2), name: 'sidewalk' }); wk.userData.shell = true; g.add(wk);
    g.add(mesh(box(0.15, 0.16, len, { base: true, maxEdge: 1 }), { color: 0x8a8680 }, { x: s * (roadW / 2 + 0.075), name: 'curb' }));
  }
  return g;
}

/** Low-poly parked car (boxy 90s sedan). Faces +Z. */
export function car({ color = 0x6a1a1a } = {}) {
  const g = new THREE.Group(); g.name = 'car'; const m = { color, spec: 0.7, specPow: 30, env: T.envSoftbox('studio'), envStr: 0.25 };
  g.add(mesh(box(1.7, 0.6, 4.3, { base: true }), m, { y: 0.28, name: 'car_body' }));
  g.add(mesh(box(1.5, 0.5, 2.2, { base: true }), { color: 0x14181c, spec: 0.9, env: T.envSoftbox('studio'), envStr: 0.5 }, { y: 0.88, z: -0.2, name: 'car_cabin' }));
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(mesh(cyl(0.32, 0.32, 0.22, 10).rotateZ(Math.PI / 2), { color: 0x0e0e0e }, { x: sx * 0.78, y: 0.32, z: sz * 1.35, name: 'car_wheel' }));
  for (const sx of [-1, 1]) { g.add(mesh(box(0.3, 0.12, 0.02), { color: 0, emissive: 0x401010 }, { x: sx * 0.6, y: 0.7, z: -2.16, name: 'car_tail' })); g.add(mesh(box(0.3, 0.12, 0.02), { color: 0xd8d8c8 }, { x: sx * 0.6, y: 0.7, z: 2.16, name: 'car_head' })); }
  g.add(blobShadow(2.2, 4.8, { strength: 0.65, inner: 0.6 }));
  return g;
}

/**
 * Real-scale crossover/sedan with a readable interior (MEASUREMENTS.md): L 4.68, W 1.90, roof 1.56, wheelbase 2.99,
 * wheel r 0.36, beltline 0.98, seat cushion top 0.55, H-point ~0.60. Faces +Z; driver on the car's LEFT (+X, US).
 * The glasshouse is see-through so seats, wheel and occupants read from outside (F-049).
 * userData: wheel (steering wheel, spin with .rotation.z), wheels[], seats {driver, front, rearL, rearR} (hip positions,
 * local; place a seated() person at [x, seatHip - 0.46, z]), lidar (spinning head when lidar:true), spin(t, speed).
 */
export function sedan({ color = 0xf0f0ec, trim = 0x1a1c20, accent = null, lidar = false, glass = 0x9ad0f0 } = {}) {
  const g = new THREE.Group(); g.name = lidar ? 'robotaxi' : 'sedan';
  const paint = { color, spec: 0.45, specPow: 30, env: T.envSoftbox('studio'), envStr: 0.18 };
  const dark = { color: trim, spec: 0.3 }, seatM = { color: 0x2a2a30, spec: 0.15 };
  const W = 1.9, half = W / 2;
  // lower body: hood (front), trunk (rear), floor pan + door skins around an OPEN cabin tub
  g.add(mesh(box(W, 0.62, 1.42, { base: true }), paint, { y: 0.24, z: 1.62, name: 'car_hood' }));
  g.add(mesh(box(W, 0.74, 0.8, { base: true }), paint, { y: 0.24, z: -1.94, name: 'car_trunk' }));
  g.add(mesh(box(W, 0.14, 2.52, { base: true }), dark, { y: 0.24, z: -0.28, name: 'car_floor' }));
  for (const s of [-1, 1]) g.add(mesh(box(0.07, 0.62, 2.52, { base: true }), paint, { x: s * (half - 0.035), y: 0.36, z: -0.28, name: 'car_door' }));
  g.add(mesh(box(W - 0.14, 0.26, 0.34, { base: true }), dark, { y: 0.72, z: 0.78, name: 'car_dash' }));
  // bumpers + lights (no badges)
  g.add(mesh(box(W + 0.02, 0.2, 0.12, { base: true }), dark, { y: 0.22, z: 2.3, name: 'car_bumper_f' }));
  g.add(mesh(box(W + 0.02, 0.2, 0.12, { base: true }), dark, { y: 0.24, z: -2.3, name: 'car_bumper_r' }));
  for (const s of [-1, 1]) {
    g.add(mesh(box(0.42, 0.1, 0.03), { color: 0xf4f4e8, emissive: 0x9a9a88, lit: false }, { x: s * 0.62, y: 0.74, z: 2.335, name: 'car_head' }));
    g.add(mesh(box(0.4, 0.1, 0.03), { color: 0x8a1010, emissive: 0x6a0a0a, lit: false }, { x: s * 0.64, y: 0.86, z: -2.345, name: 'car_tail' }));
  }
  if (accent != null) for (const s of [-1, 1]) g.add(mesh(box(0.02, 0.07, 3.9), { color: accent, emissive: accent, lit: false }, { x: s * (half + 0.005), y: 0.62, z: -0.1, name: 'car_stripe' }));
  // glasshouse: transparent greenhouse + pillars + opaque roof
  const glassM = ps1({ color: glass, transparent: true, opacity: 0.22, depthWrite: false, spec: 1, specPow: 40 });
  const gh = mesh(box(W - 0.12, 0.54, 2.2, { base: true }), glassM, { y: 0.98, z: -0.38, name: 'car_glass' }); gh.userData.noCollide = true; g.add(gh);
  for (const s of [-1, 1]) for (const [z, w] of [[0.7, 0.07], [-0.3, 0.1], [-1.46, 0.12]]) g.add(mesh(box(0.06, 0.54, w, { base: true }), dark, { x: s * (half - 0.08), y: 0.98, z, name: 'car_pillar' }));
  g.add(mesh(box(W - 0.1, 0.05, 2.26, { base: true }), lidar ? paint : dark, { y: 1.51, z: -0.38, name: 'car_roof' }));
  // wheels
  const wheels = [];
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const wh = mesh(cyl(0.36, 0.36, 0.24, 12).rotateZ(Math.PI / 2), { color: 0x0e0e0e }, { x: sx * 0.84, y: 0.36, z: sz * 1.495, name: 'car_wheel' }); wh.add(mesh(cyl(0.2, 0.2, 0.25, 8).rotateZ(Math.PI / 2), { color: 0xb8b8bc, spec: 0.8 }, { name: 'car_rim' })); g.add(wh); wheels.push(wh); }
  // interior: seats (cushion top 0.55), rear bench, steering wheel on the driver (+X) side
  const seat = (x, z, w, name) => {
    const s = new THREE.Group(); s.name = name; s.position.set(x, 0, z);
    s.add(mesh(box(w, 0.17, 0.5, { base: true }), seatM, { y: 0.38, name: 'seat_cushion' }));
    const back = mesh(box(w, 0.62, 0.1, { base: true }), seatM, { y: 0.52, z: -0.27, name: 'seat_back' }); back.rotation.x = -0.18; s.add(back);
    if (w < 0.8) s.add(mesh(box(0.26, 0.16, 0.08, { base: true }), seatM, { y: 1.16, z: -0.38, name: 'headrest' }));
    g.add(s); return s;
  };
  seat(0.42, 0.12, 0.52, 'seat_driver'); seat(-0.42, 0.12, 0.52, 'seat_front'); seat(0, -1.02, W - 0.3, 'seat_rear');
  // tilted flatter than a real car (~57° vs ~25°) so it still reads as a ring from overhead and side angles
  const wheel = mesh(new THREE.TorusGeometry(0.19, 0.03, 5, 14), { color: 0x141414 }, { x: 0.42, y: 1.0, z: 0.5, name: 'steering_wheel' });
  wheel.rotation.x = 1.0; wheel.add(mesh(box(0.34, 0.03, 0.02), { color: 0x141414 }, { name: 'wheel_spoke' })); g.add(wheel);
  g.add(mesh(cyl(0.025, 0.025, 0.3, 5).rotateX(Math.PI / 2 - 0.45), { color: 0x141414 }, { x: 0.42, y: 0.93, z: 0.66, name: 'steering_column' }));
  let head = null;
  if (lidar) {
    const dome = mesh(cyl(0.2, 0.22, 0.2, 12), { color: 0x2a2a2e, spec: 0.8 }, { y: 1.56, z: -0.3, name: 'lidar' }); g.add(dome);
    head = mesh(box(0.03, 0.09, 0.4), { color: 0, emissive: 0x3affc8, lit: false }, { y: 0.1, name: 'lidar_eye' }); dome.add(head);
    for (const s of [-1, 1]) g.add(mesh(box(0.08, 0.1, 0.12), { color: 0x2a2a2e }, { x: s * (half + 0.03), y: 0.95, z: 0.95, name: 'side_sensor' }));
  }
  g.add(blobShadow(2.4, 5.0, { strength: 0.65, inner: 0.6 }));
  g.userData.wheel = wheel; g.userData.wheels = wheels; g.userData.lidar = head ? head.parent : null;
  g.userData.seats = { driver: [0.42, 0.6, 0.1], front: [-0.42, 0.6, 0.1], rearL: [0.45, 0.6, -1.0], rearR: [-0.45, 0.6, -1.0] };
  g.userData.spin = (t, speed = 0) => { wheels.forEach((w) => (w.rotation.x = (t * speed) / 0.36)); if (head) head.parent.rotation.y = t * 9; };
  return g;
}

/** Utility pole with crossbar. */
export function utilityPole({ h = 8 } = {}) {
  const g = new THREE.Group(); g.name = 'utilityPole';
  g.add(mesh(cyl(0.12, 0.15, h, 6), { map: T.wood('#4a3a2a', '#3a2a1c', 1, 32, 5) }, { name: 'pole' }));
  g.add(mesh(box(1.8, 0.12, 0.12), { color: 0x3a2a1c }, { y: h - 0.6, name: 'pole_bar' }));
  return g;
}
