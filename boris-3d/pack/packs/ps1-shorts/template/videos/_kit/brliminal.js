// Liminal-space sets for the Backrooms shorts: empty night mall, school hallway / waiting room / office floor
// (one fluorescent set, three rooms far apart), brain void, the EXIT door that gets sealed, and an ORIGINAL
// shadow figure (generic tall silhouette; not any fan-canon Backrooms entity). All names/signs are generic words.
import * as THREE from 'three';
import { room, shellChair } from '../../engine/assets/interior.js';
import { desk } from '../../engine/assets/home.js';
import { LOOKS } from '../../engine/core/post.js';
import { RNG, hash2, fbm2 } from '../../engine/core/prng.js';
import { liquidVoid, VOIDS } from '../../engine/assets/fx.js';
import { monitor } from './brkit.js';

const signTex = (E, word, bg, fg) => E.T.draw('sign_' + word + bg, 96, 24, (c, w, h) => { c.fillStyle = bg; c.fillRect(0, 0, w, h); c.fillStyle = fg; c.font = 'bold 16px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(word, w / 2, h / 2 + 1); });

/** Empty mall at night: 7 m wide, 44 m long along -z; shuttered storefronts, planters, benches, skylights. */
export function mallSet(E, name) {
  const { T, geo, ps1 } = E; const r = new RNG(21);
  const S = E.set(name, { fog: { color: 0x1c2436, near: 9, far: 32 }, background: 0x1c2436, ambient: 0x3a4460, hemi: { sky: 0x6a7aa0, ground: 0x3a342c }, post: { ...LOOKS.night, exposure: 1.35, vignette: 0.26, saturation: 1.0 }, near: 0.03 });
  S.groundY = 0; S.wrap = 0.5;
  const W = 7, L = 44, H = 4.2;
  const floor = geo.mesh(geo.plane(W + 2, L, { mpr: 1.2, maxEdge: 1.2 }), { map: T.tiles('#c8c2b4', '#b8b2a4', '#7a766e', 2, 32, 9, 0.12), spec: 0.8, specPow: 40, affine: 0.3 }, { z: -L / 2 + 4, name: 'mall_floor' }); floor.userData.shell = true; S.add(floor);
  const ceil = geo.mesh(geo.plane(W + 2, L, { mpr: 1.2, maxEdge: 1.2 }), { map: T.ceiling(8), color: 0x9a9aa4 }, { y: H, z: -L / 2 + 4, rx: Math.PI, name: 'mall_ceiling' }); ceil.userData.shell = true; S.add(ceil);
  const shutter = T.draw('shutter', 32, 32, (c, w, h) => { c.fillStyle = '#8a8e96'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 4) { c.fillStyle = '#6a6e76'; c.fillRect(0, y, w, 1); c.fillStyle = '#a4a8b0'; c.fillRect(0, y + 1, w, 1); } });
  const words = ['SHOES', 'BOOKS', 'CAFE', 'TOYS', 'GIFTS', 'SPORTS', 'MUSIC', 'PHOTO', 'SWEETS', 'TECH'];
  const cols = ['#2a4a8a', '#8a2a3a', '#2a6a4a', '#8a6a1a', '#5a2a7a'];
  let k = 0;
  for (let z = 2; z > -L + 6; z -= 5) for (const side of [-1, 1]) {
    const x = side * (W / 2);
    const front = geo.mesh(geo.box(0.2, H, 5, { base: true, mpr: 1 }), { map: T.concrete('#8a8478', 31, 64, 0.2), color: 0xb0aaa0 }, { x: x + side * 0.1, z: z - 2.5, name: 'mall_wall' }); front.userData.shell = true; S.add(front);
    const sh = geo.mesh(new THREE.PlaneGeometry(4.2, 2.8), { map: shutter, spec: 0.5, specPow: 20, uvScale: [4.2, 2.8] }, { x: x - side * 0.005, y: 1.4, z: z - 2.5, ry: -side * Math.PI / 2, name: 'mall_shutter' }); sh.userData.noCollide = true; S.add(sh);
    const word = words[k % words.length], col = cols[k % cols.length]; k++;
    const sign = geo.mesh(new THREE.PlaneGeometry(2.4, 0.6), { map: signTex(E, word, col, '#fff4d8'), lit: false, color: r.chance(0.35) ? 0x303030 : 0x9a9a9a, emFog: 0.7 }, { x: x - side * 0.02, y: 3.3, z: z - 2.5, ry: -side * Math.PI / 2, name: 'mall_sign' }); sign.userData.noCollide = true; S.add(sign);
  }
  // planters + benches down the middle, skylight strips, a few night lights
  const planterTex = T.concrete('#6a6660', 33, 32, 0.2);
  for (let z = -3; z > -L + 6; z -= 10) {
    const p = geo.mesh(geo.box(1.2, 0.5, 1.2, { base: true }), { map: planterTex }, { x: -1.7, z, name: 'planter' }); S.prop(p, { name: 'planter' + z });
    for (let i = 0; i < 5; i++) { const b = geo.mesh(new THREE.IcosahedronGeometry(0.28 + r.range(0, 0.15), 0), { color: 0x2a5a2a, spec: 0.1 }, { x: -1.7 + r.range(-0.35, 0.35), y: 0.62 + r.range(0, 0.4), z: z + r.range(-0.35, 0.35), name: 'planter_leaf' }); b.userData.noCollide = true; S.add(b); }
    const bench = geo.mesh(geo.box(1.6, 0.45, 0.45, { base: true }), { map: T.wood('#6a4a2a', '#4a3018', 3, 32, 7) }, { x: -1.7, z: z - 3, name: 'bench' }); S.prop(bench, { name: 'bench' + z });
  }
  for (let z = 0; z > -L + 4; z -= 6) { const sk = geo.mesh(new THREE.PlaneGeometry(2.2, 3.6), { color: 0x0a1030, emissive: 0x0c1440, lit: false }, { y: H - 0.01, z, rx: Math.PI / 2, name: 'skylight' }); sk.userData.noCollide = true; S.add(sk); }
  for (let z = -2; z > -L + 4; z -= 8) { S.point([0, H - 0.4, z], 0xffe0b0, 1.25, 8); const lamp = geo.mesh(geo.box(0.8, 0.06, 0.8), { color: 0, emissive: 0xffe8c0, lit: false }, { y: H - 0.03, z, name: 'night_light' }); lamp.userData.noCollide = true; S.add(lamp); }
  S.dir([0.2, -1, -0.3], 0x3a4a80, 0.35);
  return { S, W, L };
}

/** School-locker doors: 0.5 m wide x 1 m tall per texture repeat (use uvScale [1, 0.5] on mpr-0.5 boxes). */
export const lockerTex = (E) => E.T.draw('lockers', 32, 64, (c, w, h) => { c.fillStyle = '#3a6a9a'; c.fillRect(0, 0, w, h); c.fillStyle = '#2a4a6a'; c.fillRect(0, 0, 1, h); c.fillRect(w - 1, 0, 1, h); for (let y = 6; y < 18; y += 3) c.fillRect(8, y, 16, 1); c.fillStyle = '#c8c8c8'; c.fillRect(24, 30, 3, 6); c.fillStyle = '#2a4a6a'; c.fillRect(0, h / 2, w, 1); });

/** One fluorescent set with three empty rooms far apart: school hallway (x=0), waiting room (x=40), office floor (x=80). */
export function liminalSet(E, name) {
  const { T, geo, ps1 } = E; const r = new RNG(5);
  const S = E.set(name, { fog: { color: 0xc8ccc4, near: 9, far: 26 }, background: 0xc8ccc4, ambient: 0x5a5e58, hemi: { sky: 0xd8dcd4, ground: 0x5a5448 }, post: { ...LOOKS.interior, saturation: 0.92, exposure: 0.86 }, near: 0.03 });
  S.groundY = 0; S.wrap = 0.5;
  const troffer = (x, z, y) => {
    const g = new THREE.Group(); g.name = 'lim_troffer'; g.position.set(x, y, z); S.add(g);
    g.add(geo.mesh(geo.box(1.26, 0.04, 0.66), { color: 0x9a9ea4, spec: 0.3 }, { y: -0.02, name: 'lim_troffer_frame' }));
    const diff = geo.mesh(geo.box(1.2, 0.01, 0.6), ps1({ color: 0, emissive: 0x8a9098, lit: false, emFog: 0.8 }), { y: -0.045, name: 'lim_troffer_diffuser' }); g.add(diff);
    const tubes = [-0.15, 0.15].map((dz) => { const t = geo.mesh(geo.cyl(0.02, 0.02, 1.14, 6).rotateZ(Math.PI / 2), ps1({ color: 0, emissive: 0xf6faff, lit: false, emFog: 0.9 }), { y: -0.07, z: dz, name: 'lim_tube' }); g.add(t); return t; });
    const L = S.point([x, y - 0.45, z], 0xf4f8ff, 0.7, 5);
    g.userData.setK = (k) => { const off = 0.16; tubes.forEach((t) => t.material.uniforms.uEmissive.value.setRGB(off + (0.96 - off) * k, off + (0.98 - off) * k, off + (1 - off) * k)); diff.material.uniforms.uEmissive.value.setRGB(0.2 + 0.34 * k, 0.21 + 0.35 * k, 0.22 + 0.38 * k); L.userData.intensity = 0.7 * k; };
    g.traverse((o) => (o.userData.noCollide = true)); return g;
  };
  const tile = T.tiles('#d8d4c8', '#c8c4b8', '#8a867c', 4, 64, 12, 0.1);
  // --- hallway: 3 m wide, 30 m long, lockers both sides, classroom doors
  const hw = new THREE.Group(); hw.name = 'hallway'; S.add(hw);
  const HW = 3, HL = 30, HH = 2.9;
  const hr = room({ w: HW, d: HL, h: HH, floor: tile, floorMpr: 1.2, wall: T.noise('#c8d0c8', 0.05, 32, 4), wallMpr: 1, ceiling: T.ceiling(3), ceilMpr: 1.2 }); hr.position.z = -HL / 2 + 3; hw.add(hr);
  const floorMesh = hw.getObjectByName('floor'); if (floorMesh) floorMesh.material.uniforms.uSpecStr.value = 0.7;
  const lockers = lockerTex(E);
  for (const side of [-1, 1]) for (let z = 1.5; z > -HL + 5; z -= 6) {
    const lk = geo.mesh(geo.box(0.4, 1.9, 4.0, { base: true, mpr: 0.5 }), { map: lockers, spec: 0.4, uvScale: [1, 0.5] }, { x: side * (HW / 2 - 0.2), z: z - 2, name: 'lockers' }); S.prop(lk, { name: 'lockers' + side + z }); hw.add(lk);
    const door = geo.mesh(geo.box(0.06, 2.1, 0.95, { base: true }), { map: T.wood('#8a6a44', '#6a4a2c', 2, 32, 9) }, { x: side * (HW / 2 - 0.03), z: z - 4.8, name: 'class_door' }); door.userData.noCollide = true; hw.add(door);
  }
  for (let z = 0; z > -HL + 4; z -= 3) hw.add(troffer(0, z, HH));
  // --- waiting room at x = 40: rows of linked chairs, reception window, wall clock, dark TV, plant
  const wr = new THREE.Group(); wr.name = 'waiting'; wr.position.x = 40; S.add(wr);
  wr.add(room({ w: 7, d: 6, h: 2.8, floor: T.tiles('#b8c0c4', '#a8b0b4', '#6a7074', 2, 32, 13, 0.1), floorMpr: 1.2, wall: T.noise('#d8d0b8', 0.05, 32, 5), wallMpr: 1, ceiling: T.ceiling(4), ceilMpr: 1.2 }));
  for (let row = 0; row < 3; row++) for (let i = 0; i < 5; i++) {
    const ch = shellChair({ color: 0x4a7a9a, seatH: 0.45 }); ch.position.set(40 - 2 + i * 0.62, 0, 0.8 - row * 1.3); S.prop(ch, { name: `wchair${row}_${i}` }); S.placeOn(ch, 40 - 1.4 + i * 0.62, 0.8 - row * 1.3);
  }
  const rec = geo.mesh(geo.box(2.4, 1.1, 0.6, { base: true }), { map: T.wood('#a88a64', '#8a6c48', 3, 32, 14) }, { x: 40 + 1.8, z: -2.4, name: 'reception' }); S.prop(rec, { name: 'reception' });
  const clock = geo.mesh(geo.cyl(0.18, 0.18, 0.04, 16).rotateX(Math.PI / 2), { color: 0xf4f4f0 }, { x: 40, y: 2.1, z: -2.97, name: 'clock' }); clock.userData.noCollide = true; S.add(clock);
  const hands = geo.mesh(geo.box(0.02, 0.14, 0.01), { color: 0x1a1a1a }, { x: 40, y: 2.13, z: -2.94, rz: 0.8, name: 'clock_hand' }); hands.userData.noCollide = true; S.add(hands);
  const tv = geo.mesh(geo.box(0.9, 0.55, 0.08), { color: 0x141418, spec: 0.6 }, { x: 40 - 2.2, y: 2.0, z: -2.94, name: 'wall_tv' }); tv.userData.noCollide = true; S.add(tv);
  for (let x = -2.4; x <= 2.4; x += 2.4) for (let z = -1.2; z <= 1.2; z += 2.4) S.add(troffer(40 + x, z, 2.8));
  // --- office floor at x = 80: cubicles (low fabric partitions) with desks + dark monitors
  const of = new THREE.Group(); of.name = 'office'; of.position.x = 80; S.add(of);
  of.add(room({ w: 12, d: 12, h: 2.8, floor: T.noise('#6a6e78', 0.1, 64, 8), floorMpr: 1.2, wall: T.noise('#d8d8d0', 0.05, 32, 6), wallMpr: 1, ceiling: T.ceiling(6), ceilMpr: 1.2 }));
  const fabric = T.noise('#8a909a', 0.12, 32, 9);
  const cub = [];
  for (let cx = -3.6; cx <= 3.6; cx += 2.4) for (let cz = -3.6; cz <= 2.4; cz += 2.4) {
    const x = 80 + cx, z = cz;
    for (const [dx, dz, w, d] of [[0, -1.1, 2.2, 0.06], [-1.1, 0, 0.06, 2.2]]) { const p = geo.mesh(geo.box(w, 1.35, d, { base: true, mpr: 0.8 }), { map: fabric }, { x: x + dx, z: z + dz, name: 'cubicle_wall' }); p.userData.shell = true; S.add(p); cub.push(p); }
    const dk = desk({ w: 1.2, d: 0.6 }); S.prop(dk, { name: `cdesk${cx}${cz}` }); S.placeOn(dk, x - 0.1, z - 0.7);
    const top = dk.getObjectByName('desk_top');
    const mon = monitor(E, { screen: E.T.noise('#0a0c10', 0.02, 8, 1) }); S.prop(mon, { name: `cmon${cx}${cz}`, allowOverlap: [`cdesk${cx}${cz}`] }); S.placeOn(mon, x - 0.1, z - 0.8, { surfaces: [top] });
    const ch = shellChair({ color: 0x2a2a30 }); S.prop(ch, { name: `cchair${cx}${cz}` }); S.placeOn(ch, x - 0.1, z - 0.1, { rotY: Math.PI + r.range(-0.4, 0.4) });
  }
  for (let x = -4.8; x <= 4.8; x += 2.4) for (let z = -4.8; z <= 4.8; z += 2.4) S.add(troffer(80 + x, z, 2.8));
  return { S, HW, HL };
}

/** Low-poly brain on a dark void (hemispheres with folds) + orbiting "memory" cards. */
export function brainVoid(E, name, { memTex = null } = {}) {
  const { geo, ps1 } = E;
  const S = E.set(name, { fog: { color: 0x000000, near: 30, far: 60 }, ambient: 0x3a3040, hemi: { sky: 0x9a8aa0, ground: 0x2a2030 }, post: { ...LOOKS.void } });
  S.add(liquidVoid(VOIDS.circuit || Object.values(VOIDS)[0]));
  S.dir([-0.5, -0.7, -0.6], 0xffffff, 0.9); S.dir([0.7, 0.2, 0.4], 0xc8d8ff, 0.4);
  const brain = new THREE.Group(); brain.name = 'brain';
  // v2 (review: v1 read as 'two pink balls'): ridged-noise gyri, grooves darkened through vertex colour, a visible
  // central fissure, flattened underside, cerebellum + stem. Faceted on purpose (PS1).
  const lobe = (s, R, sx, sy, sz, freq, seed) => {
    const g = new THREE.IcosahedronGeometry(R, 4); const p = g.attributes.position, col = [];
    for (let i = 0; i < p.count; i++) {
      const v = new THREE.Vector3().fromBufferAttribute(p, i).normalize();
      const n = fbm2(v.x * freq + seed, v.y * freq * 0.8 + v.z * freq * 1.1, 3), ridge = Math.pow(1 - Math.abs(Math.sin(n * 20)), 0.7);
      const r = R * (0.92 + 0.15 * ridge); let x = v.x * r * sx, y = v.y * r * sy, z = v.z * r * sz;
      if (y < -0.18 * R / 0.6) y = -0.18 * R / 0.6 + (y + 0.18 * R / 0.6) * 0.45;
      if (s && x * s < -0.26) x = -s * 0.26 + (x + s * 0.26) * 0.3; // flat medial face -> visible fissure between hemispheres
      p.setXYZ(i, x, y, z); const k = 0.32 + 0.68 * ridge; col.push(0.95 * k, 0.6 * k, 0.64 * k);
    }
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
    return new THREE.Mesh(g, ps1({ vcol: true, spec: 0.35, specPow: 18 }));
  };
  for (const s of [-1, 1]) { const m = lobe(s, 0.6, 0.52, 0.66, 0.92, 4.4, s * 7); m.position.x = s * 0.3; m.name = 'hemisphere'; brain.add(m); }
  const cb = lobe(0, 0.3, 1.25, 0.6, 0.7, 6, 3); cb.position.set(0, -0.36, -0.36); cb.name = 'cerebellum'; brain.add(cb);
  const stem = geo.mesh(geo.cyl(0.08, 0.11, 0.42, 8), { color: 0xd88a94 }, { y: -0.72, z: -0.18, name: 'brain_stem' }); brain.add(stem);
  S.add(brain);
  const cards = [];
  if (memTex) for (let i = 0; i < 24; i++) { const c = geo.mesh(new THREE.PlaneGeometry(0.42, 0.32), ps1({ map: memTex, lit: false, side: THREE.DoubleSide, affine: 0 }), { name: 'memory_card' }); c.userData.noCollide = true; c.userData.i = i; S.add(c); S.billboard(c); cards.push(c); }
  return { S, brain, cards };
}

/** EXIT door on a wall face (faces +Z; origin bottom-centre of the doorway). userData.seal(k 0..1) slides a wallpaper panel down over it. */
export function exitDoor(E, { wallTex } = {}) {
  const { geo } = E; const g = new THREE.Group(); g.name = 'exit_door';
  g.add(geo.mesh(geo.box(1.1, 2.25, 0.06, { base: true }), { color: 0x6a5a3a }, { z: 0.03, name: 'door_frame' }));
  const door = geo.mesh(geo.box(0.92, 2.12, 0.05, { base: true }), { map: E.T.wood('#8a7a58', '#6a5a3c', 2, 32, 17) }, { z: 0.06, name: 'door_leaf' }); g.add(door);
  g.add(geo.mesh(new THREE.SphereGeometry(0.035, 8, 6), { color: 0xc8b070, spec: 0.8 }, { x: 0.35, y: 1.02, z: 0.1, name: 'door_knob' }));
  const signM = E.ps1({ map: signTex(E, 'EXIT', '#1a0a0a', '#ff3a2a'), lit: false, emFog: 0.9 });
  const sign = geo.mesh(new THREE.PlaneGeometry(0.5, 0.14), signM, { y: 2.42, z: 0.09, name: 'exit_sign' }); g.add(sign);
  g.add(geo.mesh(geo.box(0.54, 0.18, 0.06), { color: 0x2a2a2a }, { y: 2.42, z: 0.05, name: 'exit_box' }));
  const panel = geo.mesh(geo.box(1.16, 2.62, 0.04, { base: true, mpr: 0.6 }), { map: wallTex }, { z: 0.14, name: 'seal_panel' }); panel.userData.noCollide = true; g.add(panel);
  g.userData.seal = (k) => { panel.visible = k > 0.001; panel.position.y = 2.62 * (1 - k); panel.scale.y = 1; signM.uniforms.uColor.value.setScalar(k > 0.95 ? 0.08 : 1); };
  g.userData.seal(0); g.userData.sign = sign;
  return g;
}

/** Original tall shadow figure (plain silhouette with two pale eyes). Faces +Z, origin at the feet. */
export function shadowFigure(E, { h = 2.3 } = {}) {
  const { geo } = E; const g = new THREE.Group(); g.name = 'shadow_figure';
  const m = { color: 0x050505, lit: false, fogAmt: 0.35 };
  g.add(geo.mesh(geo.box(0.36, h * 0.42, 0.2, { base: true }), m, { y: h * 0.46, name: 'sf_body' }));
  g.add(geo.mesh(new THREE.IcosahedronGeometry(0.15, 1), m, { y: h * 0.95, name: 'sf_head' }));
  for (const s of [-1, 1]) { g.add(geo.mesh(geo.box(0.08, h * 0.48, 0.08, { base: true }), m, { x: s * 0.24, y: h * 0.4, rz: s * 0.06, name: 'sf_arm' })); g.add(geo.mesh(geo.box(0.11, h * 0.46, 0.11, { base: true }), m, { x: s * 0.1, name: 'sf_leg' })); }
  for (const s of [-1, 1]) g.add(geo.mesh(geo.box(0.035, 0.02, 0.01), { color: 0, emissive: 0xe8e8d8, lit: false, fogAmt: 0.2 }, { x: s * 0.05, y: h * 0.96, z: 0.145, name: 'sf_eye' }));
  return g;
}
