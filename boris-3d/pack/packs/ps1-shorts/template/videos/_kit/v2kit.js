// v2 production kit: bright, dressed, character-driven sets shared across the v2 shorts.
// Every placement uses real dimensions (docs/MEASUREMENTS.md).
import * as THREE from 'three';
import { room, windowUnit, duskSky, shellChair } from '../../engine/assets/interior.js';
import { desk, deskLamp, bookshelf, posterArt, HT } from '../../engine/assets/home.js';
import { crtTV, greyConsole, phone, chip } from '../../engine/assets/tech.js';
import { pcTower, keyboard } from '../../engine/assets/chip.js';
import { castMember, POSES, povArms } from '../../engine/assets/people.js';
import { liquidVoid, VOIDS } from '../../engine/assets/fx.js';
import { LOOKS } from '../../engine/core/post.js';
import { liveTex } from '../../engine/core/tex.js';
export { LOOKS, VOIDS, POSES };

export const daySky = () => duskSky({ top: '#3a7ad8', mid: '#8ac0ec', low: '#d8ecf8', silhouettes: false, seed: 5 });

/** Wobbly dessert jelly on a plate (literal "shake like jelly" gag). userData.update(t, amp) */
export function jelly(E, { color = '#3ad84a' } = {}) {
  const { geo } = E; const g = new THREE.Group(); g.name = 'jelly';
  g.add(geo.mesh(geo.cyl(0.11, 0.09, 0.012, 16), { color: 0xf4f2ec, spec: 0.6 }, { name: 'plate' }));
  const bg = new THREE.BoxGeometry(0.12, 0.1, 0.12, 4, 4, 4); bg.translate(0, 0.062, 0);
  const base = bg.attributes.position.array.slice();
  const body = geo.mesh(bg, { color, emissive: new THREE.Color(color).multiplyScalar(0.3), spec: 1.0, specPow: 40 }, { name: 'jelly_body' }); g.add(body);
  g.add(geo.blobShadow(0.3, 0.3, { strength: 0.35 }));
  g.userData.update = (t, amp = 0.012) => { const p = bg.attributes.position; for (let i = 0; i < p.count; i++) { const y = base[i * 3 + 1] - 0.012; const k = y / 0.1; p.setX(i, base[i * 3] + Math.sin(t * 13) * amp * k); p.setZ(i, base[i * 3 + 2] + Math.cos(t * 11) * amp * 0.6 * k); p.setY(i, base[i * 3 + 1] * (1 + Math.sin(t * 17) * amp * 2)); } p.needsUpdate = true; bg.computeVertexNormals(); };
  return g;
}

/** 90s bedroom-office, bright afternoon. Hero seated at a desk with a beige CRT (screen = texture). */
export function office90s(E, { name = 'office', screen = null } = {}) {
  const { T, geo } = E;
  const S = E.set(name, { fog: { color: 0xe0d8c8, near: 6, far: 16 }, ambient: 0x4e4a44, hemi: { sky: 0x9a968e, ground: 0x5a4c3c }, post: { ...LOOKS.interior }, near: 0.02 });
  S.groundY = 0; S.wrap = 0.5;
  const W = 4.2, D = 4.0, H = 2.6;
  S.add(room({ w: W, d: D, h: H, floor: T.wood('#8a5a34', '#6a4424', 6, 64, 17), floorMpr: 1.2, wall: HT.wallpaper('#d8ccb0', '#cec2a6'), wallMpr: 0.9, ceiling: T.ceiling(), ceilMpr: 0.6,
    openings: { e: [{ x: 0.3, w: 1.3, y0: 0.95, y1: 2.15 }] }, wainscot: { h: 0.9, tex: T.wood('#a87850', '#8a6038', 8, 64, 5), mpr: 1, trim: 0x6a4428 } }));
  const win = windowUnit({ w: 1.2, h: 1.14, panes: [2, 2], sky: daySky(), sill: 0.98, frameColor: 0xf0ece4, glow: 1.1 }); win.position.set(W / 2 - 0.01, 0, 0.3); win.rotation.y = -Math.PI / 2; S.add(win);
  S.dir([-0.8, -0.55, -0.15], 0xfff0d8, 0.62);     // afternoon sun through the east window
  S.point([0, 2.35, -0.3], 0xfff4e4, 0.85, 6.5);  // ceiling light
  const dk = desk({ w: 1.4, d: 0.7 }); S.prop(dk, { name: 'desk' }); S.placeOn(dk, 0, -D / 2 + 0.4);
  const top = dk.getObjectByName('desk_top');
  const crt = crtTV({ screen, w: 0.5, h: 0.42, d: 0.44, color: 0xd8d0bc }); S.prop(crt, { name: 'crt', allowOverlap: ['desk'] }); S.placeOn(crt, -0.15, -D / 2 + 0.34, { surfaces: [top] });
  const kb = keyboard(); S.prop(kb, { name: 'keyboard', allowOverlap: ['desk'] }); S.placeOn(kb, -0.15, -D / 2 + 0.66, { surfaces: [top] });
  const con = greyConsole({}); S.prop(con, { name: 'console', allowOverlap: ['desk'] }); S.placeOn(con, 0.45, -D / 2 + 0.42, { rotY: -0.25, surfaces: [top] });
  const lamp = deskLamp({ color: 0x3a6a3a }); S.prop(lamp, { name: 'lamp', allowOverlap: ['desk'] }); S.placeOn(lamp, -0.58, -D / 2 + 0.25, { rotY: -0.4, surfaces: [top] });
  const jl = jelly(E); S.prop(jl, { name: 'jelly', allowOverlap: ['desk'] }); S.placeOn(jl, 0.28, -D / 2 + 0.66, { surfaces: [top] });
  const tower = pcTower(); S.prop(tower, { name: 'tower' }); S.placeOn(tower, 1.0, -D / 2 + 0.35);
  const chair = shellChair({ color: 0x2a4a8a }); S.prop(chair, { name: 'chair' }); S.placeOn(chair, -0.15, -D / 2 + 1.22, { rotY: Math.PI });
  const hero = castMember('hero'); hero.position.set(-0.15, 0, -D / 2 + 1.2); hero.rotation.y = Math.PI; S.add(hero); hero.userData.pose(POSES.type);
  const bs = bookshelf({ seed: 4 }); S.prop(bs, { name: 'bookshelf' }); S.placeOn(bs, -W / 2 + 0.2, 0.2, { rotY: Math.PI / 2 });
  const p1 = geo.mesh(new THREE.PlaneGeometry(0.5, 0.7), geo.decal(E.ps1({ map: posterArt(3, 'GALAXY', '#101840', '#e05a8a') })), { x: 1.15, y: 1.65, z: -D / 2 + 0.012, name: 'poster' }); S.add(p1);
  const sc = crt.userData.screenCenter.clone(); crt.localToWorld(sc);
  const glow = S.point([sc.x, sc.y, sc.z + 0.3], 0xa8c8ff, 0.7, 1.8);
  S.onUpdate((t) => { jl.userData.update(t, 0.004); });
  return { S, hero, crt, con, kb, jelly: jl, desk: dk, chair, lamp, tower, glow, top, W, D };
}

/** Concept void: animated liquid background + key/rim lights. */
export function voidSet(E, name, type = 'circuit') {
  const S = E.set(name, { fog: { color: 0x000000, near: 30, far: 60 }, ambient: 0x2a2a30, hemi: { sky: 0x8a8a9a, ground: 0x2a2a30 }, post: { ...LOOKS.void } });
  S.add(liquidVoid(VOIDS[type])); S.dir([-0.5, -0.7, -0.6], 0xffffff, 0.8); S.dir([0.7, 0.2, 0.4], 0xc8d8ff, 0.35);
  return S;
}

/** Phone photo screen ("IMG 3.1 MB"). */
export function photoScreen(label = 'IMG_0001.JPG  3.1 MB') {
  const s = liveTex(64, 128, (c, w, h) => {
    const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#f0a060'); g.addColorStop(0.6, '#c05070'); g.addColorStop(1, '#302040'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    c.fillStyle = '#20182a'; c.beginPath(); c.moveTo(0, h * 0.72); c.lineTo(w * 0.4, h * 0.6); c.lineTo(w, h * 0.7); c.lineTo(w, h); c.lineTo(0, h); c.fill();
    c.fillStyle = '#ffe8a0'; c.beginPath(); c.arc(w * 0.6, h * 0.5, 8, 0, 7); c.fill();
    // two centred lines, shrunk to fit: the one-line label ran off both edges of a 64 px screen (F-056 family)
    const lines = label.split(/\s{2,}/); c.fillStyle = 'rgba(0,0,0,0.65)'; c.fillRect(0, h - 8 - lines.length * 9, w, 8 + lines.length * 9); c.fillStyle = '#fff'; c.textAlign = 'center';
    lines.forEach((l, i) => { let fs = 8; do { c.font = `bold ${fs}px sans-serif`; fs--; } while (c.measureText(l).width > w - 16 && fs > 4); c.fillText(l, w / 2, h - 4 - (lines.length - 1 - i) * 9); });
  });
  s.update(0); return s;
}

/** POV rig: arms + optional held object, attached to the set's camera. userData.setVisible(bool) */
export function povRig(E, S, held = null, { heldOffset = [0.02, -0.07, -0.36] } = {}) {
  // F-048: default arm spread (±0.2 m) put the hands outside a 9:16 frame -> "floating phone". When holding,
  // hands grip the held object's edges and sit inside the lower frame.
  const arms = povArms({}); S.attach(arms, held ? [0, 0.2, 0.02] : [0, 0, 0]);
  if (held) { arms.userData.R.position.x = 0.075; arms.userData.L.position.x = -0.075; arms.userData.R.rotation.z = 0.25; arms.userData.L.rotation.z = -0.25; }
  let holder = null;
  if (held) {
    holder = new THREE.Group(); holder.add(held); holder.updateMatrixWorld(true);
    // F-048 residual fix: thumbs live in the HELD object's space, curled over the lower side edges of its front face,
    // so they always read on top of the handset whatever the arm geometry does (arm-rig thumbs are hidden).
    const bb = new THREE.Box3().setFromObject(held), skin = E.ps1({ color: 0xe0a882, spec: 0.1 });
    const hh = bb.max.y - bb.min.y, tw = Math.max(0.012, (bb.max.x - bb.min.x) * 0.13);
    for (const sx of [-1, 1]) {
      const th = new THREE.Mesh(new THREE.BoxGeometry(tw, tw * 3.6, tw * 0.85), skin); th.name = 'pov_thumb';
      th.position.set(sx > 0 ? bb.max.x - tw * 0.3 : bb.min.x + tw * 0.3, bb.min.y + hh * 0.36, bb.max.z + tw * 0.5);
      th.rotation.z = sx * 0.55; th.userData.noCollide = true; th.frustumCulled = false; holder.add(th);
    }
    for (const side of ['R', 'L']) arms.userData[side].traverse((m) => { if (m.isMesh && m.geometry?.parameters?.depth === 0.06 && m.geometry?.parameters?.width === 0.022) m.visible = false; });
    S.attach(holder, heldOffset);
  }
  const setVisible = (v) => { arms.visible = v; if (holder) holder.visible = v; };
  setVisible(false);
  return { arms, holder, setVisible };
}

export { castMember, phone, chip, crtTV, greyConsole };
