// Real-world sets + props for the Backrooms shorts (all original designs; fictional shop / site names).
import * as THREE from 'three';
import { room, windowUnit, duskSky, shellChair } from '../../engine/assets/interior.js';
import { desk, deskLamp, bookshelf, bed, HT } from '../../engine/assets/home.js';
import { pcTower, keyboard } from '../../engine/assets/chip.js';
import { crtTV } from '../../engine/assets/tech.js';
import { rigged } from '../../engine/assets/rig.js';
import { LOOKS } from '../../engine/core/post.js';
import { RNG, hash2 } from '../../engine/core/prng.js';
import { monitor } from './brkit.js';

/** Cork investigation board: photo slot (rtt texture), index cards, red string. Faces +Z, origin bottom-centre. */
export function corkboard(E, { photo, w = 1.1, h = 0.75, cards = [] } = {}) {
  const { geo, T } = E; const g = new THREE.Group(); g.name = 'corkboard';
  const cork = T.draw('cork', 32, 32, (c, W, H) => { c.fillStyle = '#a8784a'; c.fillRect(0, 0, W, H); for (let i = 0; i < 160; i++) { c.fillStyle = hash2(i, 1) > 0.5 ? '#8a5e36' : '#c09060'; c.fillRect((hash2(i, 2) * W) | 0, (hash2(i, 3) * H) | 0, 1, 1); } });
  g.add(geo.mesh(geo.box(w + 0.05, h + 0.05, 0.02, { base: true }), { color: 0x4a3420 }, { name: 'cork_frame' }));
  g.add(geo.mesh(geo.box(w, h, 0.025, { base: true, mpr: 0.3 }), { map: cork }, { y: 0.025, z: 0.004, name: 'cork_face' }));
  const face = 0.02, items = {}, py = 0.025 + h * 0.55;
  const pin = (x, y) => { const p = geo.mesh(new THREE.SphereGeometry(0.012, 6, 4), { color: 0, emissive: 0xc02020, lit: false }, { x, y, z: face + 0.02, name: 'pin' }); p.userData.noCollide = true; g.add(p); return p; };
  if (photo) {
    const ph = geo.mesh(new THREE.PlaneGeometry(0.34, 0.255), E.ps1({ map: photo, lit: false, affine: 0 }), { x: -0.18, y: py, z: face + 0.004, name: 'board_photo' }); ph.userData.noCollide = true; g.add(ph);
    const border = geo.mesh(new THREE.PlaneGeometry(0.37, 0.3), { color: 0xf4f2ea }, { x: -0.18, y: py - 0.012, z: face + 0.002, name: 'board_photo_border' }); border.userData.noCollide = true; g.add(border);
    items.photo = ph; pin(-0.18, py + 0.13);
  }
  cards.forEach((cd) => {
    const tex = T.draw('card_' + cd.key, 64, 40, (c, W, H) => { c.fillStyle = cd.bg || '#f4f0dc'; c.fillRect(0, 0, W, H); c.fillStyle = '#9ab'; for (let y = 12; y < H; y += 7) c.fillRect(2, y, W - 4, 1); c.fillStyle = '#1a1a3a'; c.font = 'bold 11px sans-serif'; c.textAlign = 'center'; (cd.lines || []).forEach((l, k) => c.fillText(l, W / 2, 12 + k * 13)); if (cd.draw) cd.draw(c, W, H); });
    const m = geo.mesh(new THREE.PlaneGeometry(0.2, 0.125), E.ps1({ map: tex, affine: 0 }), { x: cd.x, y: 0.025 + cd.y, z: face + 0.004, rz: cd.rot || 0, name: 'card_' + cd.key }); m.userData.noCollide = true; g.add(m); items[cd.key] = m; pin(cd.x, 0.025 + cd.y + 0.05);
  });
  // red string from the photo pin to every card pin
  if (photo) for (const cd of cards) {
    const a = new THREE.Vector3(-0.18, py + 0.13, face + 0.022), b = new THREE.Vector3(cd.x, 0.025 + cd.y + 0.05, face + 0.022), len = a.distanceTo(b);
    const s = geo.mesh(new THREE.BoxGeometry(len, 0.004, 0.003), { color: 0, emissive: 0xb01818, lit: false }, { name: 'red_string' }); s.position.copy(a).lerp(b, 0.5); s.rotation.z = Math.atan2(b.y - a.y, b.x - a.x); s.userData.noCollide = true; g.add(s);
  }
  g.userData.items = items; return g;
}

/** 2019 bedroom at night: desk + flat monitor (UI liveTex + photo quad), corkboard, bed, window. Hero seated at the desk. */
// walls are warm tan: the first pass used blue wallpaper and the hero's blue jacket vanished into it (review, F-073)
export async function nightRoom(E, name, { screen, photo = null, board = true, crt = false, wall = ['#8a7456', '#7e6a4c'] } = {}) {
  const { T } = E;
  const S = E.set(name, { fog: { color: 0x10121a, near: 4, far: 12 }, background: 0x10121a, ambient: 0x2e3244, hemi: { sky: 0x4a5270, ground: 0x221e1a }, post: { ...LOOKS.night, exposure: 1.12, vignette: 0.3, saturation: 1.05 }, near: 0.02 });
  S.groundY = 0; S.wrap = 0.5;
  const W = 3.6, D = 3.4, Hh = 2.5;
  S.add(room({ w: W, d: D, h: Hh, floor: HT.carpet('#4e4a52', 3), floorMpr: 1.0, wall: HT.wallpaper(wall[0], wall[1], 3), wallMpr: 0.9, ceiling: T.noise('#8a8a92', 0.08, 32, 3), openings: { e: [{ x: 0.2, w: 1.1, y0: 0.9, y1: 2.0 }] } }));
  const win = windowUnit({ w: 1.0, h: 1.0, panes: [2, 2], sky: duskSky({ top: '#050818', mid: '#101a3e', low: '#2a3a6e', seed: 9 }), sill: 0.95, frameColor: 0xd8d4c8, glow: 0.8 }); win.position.set(W / 2 - 0.01, 0, 0.2); win.rotation.y = -Math.PI / 2; S.add(win);
  S.dir([-1, -0.6, 0.2], 0x4a5a90, 0.35);
  const dk = desk({ w: 1.3, d: 0.65 }); S.prop(dk, { name: 'desk' }); S.placeOn(dk, -0.2, -D / 2 + 0.36); const top = dk.getObjectByName('desk_top');
  // crt: 1993-style beige tube monitor instead of the 2019 flat panel (noclip short)
  const mon = crt ? crtTV({ screen, w: 0.5, h: 0.42, d: 0.44, color: 0xd8d0bc }) : monitor(E, { screen, photo }); S.prop(mon, { name: 'monitor', allowOverlap: ['desk'] }); S.placeOn(mon, -0.2, -D / 2 + (crt ? 0.3 : 0.3), { surfaces: [top] });
  const kb = keyboard(); S.prop(kb, { name: 'keyboard', allowOverlap: ['desk'] }); S.placeOn(kb, -0.2, -D / 2 + (crt ? 0.6 : 0.55), { surfaces: [top] });
  const lamp = deskLamp({ color: 0x2a2a2e }); S.prop(lamp, { name: 'lamp', allowOverlap: ['desk'] }); S.placeOn(lamp, -0.7, -D / 2 + 0.25, { rotY: -0.5, surfaces: [top] });
  const tower = pcTower({ color: crt ? 0xd8d0bc : 0x1c1c20 }); S.prop(tower, { name: 'tower' }); S.placeOn(tower, 0.62, -D / 2 + 0.3);
  const chair = shellChair({ color: 0x2a2a30 }); S.prop(chair, { name: 'chair' }); S.placeOn(chair, -0.2, -D / 2 + 1.05, { rotY: Math.PI });
  const b = bed({ duvet: '#6a3a3a' }); S.prop(b, { name: 'bed' }); S.placeOn(b, -W / 2 + 0.55, 0.45);
  const bs = bookshelf({ seed: 12, h: 1.2 }); S.prop(bs, { name: 'bookshelf' }); S.placeOn(bs, W / 2 - 0.2, -1.0, { rotY: -Math.PI / 2 });
  let cb = null;
  if (board) {
    cb = corkboard(E, { photo, cards: [
      { key: 'name', x: 0.26, y: 0.56, lines: ['NAME:', '???'], rot: 0.05 },
      { key: 'where', x: 0.3, y: 0.24, lines: ['WHERE:', '???'], rot: -0.06 },
      { key: 'map', x: -0.3, y: 0.12, lines: [], rot: 0.03, bg: '#dfe8d0', draw: (c) => { c.strokeStyle = '#6a8a6a'; c.lineWidth = 2; c.beginPath(); c.moveTo(0, 30); c.lineTo(20, 18); c.lineTo(38, 24); c.lineTo(64, 8); c.stroke(); c.fillStyle = '#c02020'; c.font = 'bold 20px sans-serif'; c.textAlign = 'center'; c.fillText('?', 34, 30); } },
    ] });
    cb.position.set(0.62, 1.2, -D / 2 + 0.005); S.add(cb);
  }
  const sc = mon.userData.screenCenter.clone(); mon.localToWorld(sc);
  const glow = S.point([sc.x, sc.y, sc.z + 0.4], 0xa8c0ff, 1.4, 2.6);
  const bulb = lamp.userData.bulb.clone(); lamp.localToWorld(bulb); S.point([bulb.x, bulb.y + 0.1, bulb.z + 0.1], 0xffd8a0, 0.8, 2.2);
  S.point([0, 2.2, 0.6], 0x8a90b0, 0.35, 4);
  S.point([0.3, 2.3, 0.4], 0xffd8b0, 0.75, 5); // warm ceiling fill so the room reads (first pass was murky)
  const hero = await rigged(E, S); S.add(hero);
  const seat = new THREE.Vector3(-0.2, 0, -D / 2 + 1.0);
  return { S, mon, kb, lamp, tower, chair, bed: b, board: cb, hero, seat, glow, W, D, desk: dk, top };
}

/** Three detectives at three desks in a dark shared office (procedural cast added by the scene, lit by screens). */
export function detectiveRoom(E, name, { screens = [] } = {}) {
  const { T } = E;
  const S = E.set(name, { fog: { color: 0x0c0e14, near: 5, far: 13 }, background: 0x0c0e14, ambient: 0x262a38, hemi: { sky: 0x404860, ground: 0x1a1612 }, post: { ...LOOKS.night, exposure: 1.1, vignette: 0.32 }, near: 0.02 });
  S.groundY = 0;
  S.add(room({ w: 6, d: 4, h: 2.6, floor: T.tiles('#5a5a60', '#52525a', '#3a3a40', 2, 32, 5, 0.15), floorMpr: 1.2, wall: HT.wallpaper('#4a5060', '#444a5a', 7), wallMpr: 0.9, ceiling: T.ceiling() }));
  const desks = [];
  [-1.6, 0, 1.6].forEach((x, i) => {
    const dk = desk({ w: 1.2, d: 0.6 }); S.prop(dk, { name: 'ddesk' + i }); S.placeOn(dk, x, -1.55); const top = dk.getObjectByName('desk_top');
    const mon = monitor(E, { screen: screens[i] }); S.prop(mon, { name: 'dmon' + i, allowOverlap: ['ddesk' + i] }); S.placeOn(mon, x, -1.62, { surfaces: [top] });
    const ch = shellChair({ color: [0x2a4a8a, 0x8a2a2a, 0x2a6a3a][i] }); S.prop(ch, { name: 'dchair' + i }); S.placeOn(ch, x, -0.85, { rotY: Math.PI });
    const sc = mon.userData.screenCenter.clone(); mon.localToWorld(sc); S.point([sc.x, sc.y, sc.z + 0.45], 0xa8c8ff, 1.3, 2.4);
    desks.push({ dk, mon, ch, x, top });
  });
  S.point([0, 2.3, 0.5], 0x8088a8, 0.4, 5);
  return { S, desks };
}

/** Showroom sofa (generic). Faces +Z, origin bottom-centre. */
export function sofa(E, { w = 1.9, color = 0x7a4a3a, seats = 3 } = {}) {
  const { geo } = E; const g = new THREE.Group(); g.name = 'sofa';
  const m = { color, spec: 0.1 }, dk = { color: new THREE.Color(color).multiplyScalar(0.8).getHex(), spec: 0.1 };
  g.add(geo.mesh(geo.box(w, 0.22, 0.85, { base: true }), dk, { y: 0.08, name: 'sofa_base' }));
  for (let i = 0; i < seats; i++) g.add(geo.mesh(geo.box((w - 0.36) / seats - 0.02, 0.14, 0.62, { base: true }), m, { x: -w / 2 + 0.18 + ((w - 0.36) / seats) * (i + 0.5), y: 0.3, z: 0.08, name: 'sofa_cushion' }));
  g.add(geo.mesh(geo.box(w, 0.5, 0.2, { base: true }), dk, { y: 0.3, z: -0.33, name: 'sofa_back' }));
  for (const s of [-1, 1]) g.add(geo.mesh(geo.box(0.18, 0.36, 0.85, { base: true }), dk, { x: s * (w / 2 - 0.09), y: 0.08, name: 'sofa_arm' }));
  for (const s of [-1, 1]) for (const t of [-1, 1]) g.add(geo.mesh(geo.box(0.05, 0.08, 0.05, { base: true }), { color: 0x2a1a10 }, { x: s * (w / 2 - 0.08), z: t * 0.35, name: 'sofa_foot' }));
  g.add(geo.blobShadow(w * 1.15, 1.1, { strength: 0.45 }));
  return g;
}

/** Small price tag on a stick (sits on furniture). */
export function priceTag(E, text = '$499') {
  const g = new THREE.Group(); g.name = 'price_tag';
  const card = E.geo.textPlane(text, { h: 0.08, color: '#c01818', bg: '#f8f6ee', px: 24, outline: null, emissive: false }); card.position.y = 0.2; g.add(card);
  g.add(E.geo.mesh(E.geo.box(0.008, 0.16, 0.008, { base: true }), { color: 0x2a2a2a }, { name: 'tag_stick' }));
  return g;
}

/** Hobby-shop gondola shelf with model-kit boxes. Faces +Z, origin bottom-centre. */
export function hobbyShelf(E, { w = 1.8, h = 1.9, seed = 3 } = {}) {
  const { geo } = E; const g = new THREE.Group(); g.name = 'hobby_shelf'; const r = new RNG(seed);
  const metal = { color: 0x8a8e96, spec: 0.5 };
  for (const s of [-1, 1]) g.add(geo.mesh(geo.box(0.04, h, 0.45, { base: true }), metal, { x: s * (w / 2 - 0.02), name: 'shelf_upright' }));
  g.add(geo.mesh(geo.box(w, h, 0.02, { base: true }), { color: 0x6a6e76 }, { z: -0.22, name: 'shelf_back' }));
  const cols = [0xc83a2a, 0x2a5ac8, 0xe8c83a, 0x3a9a4a, 0xe8e4dc, 0x1a1a1e, 0xe87a2a];
  for (let i = 0; i < 5; i++) {
    const y = 0.08 + i * (h - 0.1) / 4.6; g.add(geo.mesh(geo.box(w - 0.06, 0.03, 0.44, { base: true }), metal, { y, name: 'shelf_deck' }));
    if (i === 4) break; let x = -w / 2 + 0.07;
    while (x < w / 2 - 0.2) {
      const bw = r.range(0.14, 0.32), bh = r.range(0.07, 0.22), c = r.pick(cols);
      g.add(geo.mesh(geo.box(bw, bh, 0.3, { base: true }), { color: c, spec: 0.25 }, { x: x + bw / 2, y: y + 0.03, z: 0.02, name: 'kit_box' }));
      const lab = geo.mesh(new THREE.PlaneGeometry(bw * 0.7, bh * 0.4), { color: 0xf4f0e0 }, { x: x + bw / 2, y: y + 0.03 + bh * 0.55, z: 0.171, name: 'kit_label' }); lab.userData.noCollide = true; g.add(lab);
      x += bw + 0.03;
    }
  }
  g.add(geo.blobShadow(w * 1.1, 0.8, { strength: 0.4 }));
  return g;
}
