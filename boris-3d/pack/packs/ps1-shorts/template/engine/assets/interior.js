// Interior kit: rooms, drop ceilings, light panels, windows, tables, chairs, counters, menu boards.
// Conventions (docs/ASSETS.md): metres, +Y up, origin at floor contact point (bottom-centre),
// every builder returns a THREE.Group with a descriptive .name, and never Math.random.
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { T, paint, toTex } from '../core/tex.js';
import { box, plane, wallPlane, cyl, mesh, heightAO, vcolor, merge, worldUV, blobShadow } from '../core/geo.js';
import { RNG } from '../core/prng.js';

/**
 * Rectangular room shell. Floor at y=0, centred on origin. Walls face inward. Optional openings
 * are handled by giving wall = false per side and building custom walls.
 * o: { w, d, h, floor:tex, wall:tex, ceiling:tex|null, floorMpr, wallMpr, sides:{n,s,e,w}, wainscot:{h,tex,trim} }
 */
export function room(o) {
  const g = new THREE.Group(); g.name = o.name || 'room';
  const { w, d, h } = o; const sides = { n: true, s: true, e: true, w: true, ...(o.sides || {}) };
  const floor = mesh(plane(w, d, { mpr: o.floorMpr ?? 1 }), { map: o.floor, color: o.floorColor ?? 0xffffff, affine: 0.35 }, { name: 'floor' });
  floor.userData.shell = true; g.add(floor);
  if (o.ceiling !== null) {
    const c = mesh(plane(w, d, { mpr: o.ceilMpr ?? 0.6 }), { map: o.ceiling, color: o.ceilColor ?? 0xffffff, affine: 0.35 }, { y: h, rx: Math.PI, name: 'ceiling' });
    c.userData.shell = true; g.add(c);
  }
  const wallMat = ps1({ map: o.wall, color: o.wallColor ?? 0xffffff, vcol: true, affine: 0.4 });
  const mk = (len, x, z, ry, nm) => {
    const holes = o.openings?.[nm.slice(-1)] || [];
    const geo = heightAO(holes.length ? wallWithHoles(len, h, holes, o.wallMpr ?? 1) : wallPlane(len, h, { mpr: o.wallMpr ?? 1, maxEdge: 0.5 }), { y0: 0, y1: 0.5, min: 0.7 });
    const m = new THREE.Mesh(geo, wallMat); m.position.set(x, 0, z); m.rotation.y = ry; m.name = nm; m.userData.shell = true; g.add(m);
    if (o.wainscot) {
      const wh = Math.min(o.wainscot.h, ...holes.map((ho) => ho.y0 - 0.06));
      const ws = mesh(box(len, wh, 0.03, { mpr: o.wainscot.mpr ?? 0.5, maxEdge: 0.5 }), { map: o.wainscot.tex, color: o.wainscot.color ?? 0xffffff }, { name: nm + '_wainscot' });
      ws.position.set(0, wh / 2, 0.015); m.add(ws);
      if (o.wainscot.trim) { const tr = mesh(box(len, 0.05, 0.05), { color: o.wainscot.trim }, { y: wh, z: 0.025, name: nm + '_trim' }); m.add(tr); }
    }
  };
  if (sides.n) mk(w, 0, -d / 2, 0, 'wall_n');
  if (sides.s) mk(w, 0, d / 2, Math.PI, 'wall_s');
  if (sides.w) mk(d, -w / 2, 0, Math.PI / 2, 'wall_w');
  if (sides.e) mk(d, w / 2, 0, -Math.PI / 2, 'wall_e');
  return g;
}

/**
 * Wall plane (faces +Z, origin bottom-centre) with rectangular holes [{x (centre), w, y0, y1}].
 * UVs stay continuous across pieces because worldUV runs AFTER translation.
 */
export function wallWithHoles(len, h, holes, mpr = 1) {
  const xs = new Set([-len / 2, len / 2]); for (const o of holes) { xs.add(o.x - o.w / 2); xs.add(o.x + o.w / 2); }
  const cuts = [...xs].sort((a, b) => a - b); const parts = [];
  const piece = (x0, x1, y0, y1) => { if (x1 - x0 < 1e-3 || y1 - y0 < 1e-3) return; const g = new THREE.PlaneGeometry(x1 - x0, y1 - y0, Math.max(1, Math.ceil((x1 - x0) / 0.5)), Math.max(1, Math.ceil((y1 - y0) / 0.5))); g.translate((x0 + x1) / 2, (y0 + y1) / 2, 0); parts.push(g); };
  for (let i = 0; i < cuts.length - 1; i++) {
    const a = cuts[i], b = cuts[i + 1], mid = (a + b) / 2; const hole = holes.find((o) => mid > o.x - o.w / 2 && mid < o.x + o.w / 2);
    if (hole) { piece(a, b, 0, hole.y0); piece(a, b, hole.y1, h); } else piece(a, b, 0, h);
  }
  const g = merge(parts); g.computeVertexNormals(); return worldUV(g, mpr);
}

/** Drop-ceiling fluorescent panel: emissive box + frame. Returns group; attach a point light yourself. */
export function lightPanel({ w = 1.2, d = 0.6, color = 0xdff5e6, strength = 1.0 } = {}) {
  const g = new THREE.Group(); g.name = 'lightPanel';
  const frame = mesh(box(w + 0.06, 0.03, d + 0.06), { color: 0x6a6d6a }, { y: -0.015, name: 'panel_frame' });
  const diff = mesh(box(w, 0.02, d), { color: 0x000000, emissive: new THREE.Color(color).multiplyScalar(strength), lit: false, emFog: 0.85 }, { y: -0.035, name: 'panel_diffuser' });
  // two tube hot-spots read like real fluorescent troffers
  for (const z of [-d * 0.22, d * 0.22]) g.add(mesh(box(w * 0.94, 0.01, d * 0.12), { color: 0, emissive: new THREE.Color(0xffffff).lerp(new THREE.Color(color), 0.4).multiplyScalar(1.2 * strength), lit: false, emFog: 0.9 }, { y: -0.047, z, name: 'panel_tube' }));
  g.add(frame, diff); return g;
}

/** Window with mullions, glass shows an emissive "sky" texture. Origin bottom-centre on wall plane, faces +Z. */
export function windowUnit({ w = 2.4, h = 1.6, panes = [3, 2], sky, frameColor = 0x2f3a33, sill = 0.9, depth = 0.12, glow = 1 } = {}) {
  const g = new THREE.Group(); g.name = 'window';
  const glass = mesh(new THREE.PlaneGeometry(w, h), { map: sky, lit: false, color: new THREE.Color(glow, glow, glow), emFog: 1, fogAmt: 0.25 }, { y: sill + h / 2, z: -depth / 2, name: 'window_glass' });
  glass.userData.noCollide = true; g.add(glass);
  const fm = { color: frameColor, spec: 0.15 };
  const t = 0.06;
  g.add(mesh(box(w + t * 2, t, depth), fm, { y: sill - t / 2, name: 'window_frame' }), mesh(box(w + t * 2, t, depth), fm, { y: sill + h + t / 2, name: 'window_frame' }));
  for (let i = 0; i <= panes[0]; i++) g.add(mesh(box(i === 0 || i === panes[0] ? t : t * 0.6, h, depth), fm, { x: -w / 2 + (w / panes[0]) * i, y: sill + h / 2, name: 'window_mullion' }));
  for (let j = 1; j < panes[1]; j++) g.add(mesh(box(w, t * 0.6, depth), fm, { y: sill + (h / panes[1]) * j, name: 'window_mullion' }));
  g.add(mesh(box(w + t * 4, 0.04, depth + 0.1), { color: frameColor }, { y: sill - t - 0.02, z: 0.05, name: 'window_sill' }));
  return g;
}

/** Dusk sky texture with city/tree silhouettes for window glass. */
export function duskSky({ top = '#3b1d6e', mid = '#b04aa8', low = '#ff9a8a', seed = 4, w = 128, h = 64, silhouettes = true } = {}) {
  const r = new RNG(seed); const c3 = (s) => new THREE.Color(s);
  const A = c3(top), B = c3(mid), C = c3(low);
  const bld = []; let x = 0; while (x < w) { const bw = r.int(6, 18); bld.push([x, bw, r.int(8, 26), r.chance(0.3)]); x += bw; }
  const trees = Array.from({ length: 6 }, () => [r.int(0, w), r.int(10, 22), r.int(6, 12)]);
  return toTex(paint(w, h, (px, py) => {
    const v = py / h; let col = v < 0.55 ? A.clone().lerp(B, v / 0.55) : B.clone().lerp(C, (v - 0.55) / 0.45);
    if (silhouettes) {
      const fromBottom = h - py; const S = [18, 12, 34];
      for (const [bx, bw, bh, pole] of bld) if (px >= bx && px < bx + bw && fromBottom < bh) return S;
      for (const [tx, th, tw] of trees) { const dx = Math.abs(px - tx); if (fromBottom < th - dx * 1.6 + Math.sin(px * 2) * 1.5) return [14, 10, 26]; }
      if (Math.abs(px - 70) < 1 && fromBottom < 40) return S; // utility pole
      if (fromBottom > 36 && fromBottom < 37 && px > 40 && px < 100) return [30, 20, 50]; // wire
    }
    return [col.r * 255, col.g * 255, col.b * 255];
  }), { repeat: false });
}

/** Diner/booth table: pedestal base, laminate top with metal edge. Top height ~0.74. */
export function table({ w = 1.2, d = 0.75, h = 0.74, top, edge = 0xa33a2a, leg = 0x1c1c1c, pedestal = true } = {}) {
  const g = new THREE.Group(); g.name = 'table'; g.add(blobShadow(w * 1.25, d * 1.35, { strength: 0.55, inner: 0.55 }));
  g.add(mesh(box(w, 0.035, d, { mpr: 0.8 }), { map: top }, { y: h - 0.0175, name: 'table_top' }));
  g.add(mesh(box(w + 0.02, 0.03, d + 0.02), { color: edge, spec: 0.3 }, { y: h - 0.05, name: 'table_edge' }));
  if (pedestal) {
    g.add(mesh(cyl(0.045, 0.045, h - 0.06, 8), { color: leg, spec: 0.2 }, { name: 'table_leg' }));
    g.add(mesh(box(0.55, 0.03, 0.08, { base: true }), { color: leg }, { name: 'table_foot' }));
    g.add(mesh(box(0.08, 0.03, 0.45, { base: true }), { color: leg }, { name: 'table_foot' }));
  } else {
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(mesh(box(0.05, h - 0.05, 0.05, { base: true }), { color: leg }, { x: sx * (w / 2 - 0.06), z: sz * (d / 2 - 0.06), name: 'table_leg' }));
  }
  return g;
}

/** Moulded fast-food chair (one-piece shell) on a steel post. Faces +Z (sitter looks toward +Z). */
export function shellChair({ color = 0xc23a2e, leg = 0x1a1a1a, seatH = 0.46 } = {}) {
  const g = new THREE.Group(); g.name = 'chair'; g.add(blobShadow(0.62, 0.62, { strength: 0.5, inner: 0.35 }));
  const m = { color, spec: 0.55, specPow: 16 };
  const seat = mesh(box(0.44, 0.05, 0.42, { maxEdge: 0.2 }), m, { y: seatH, name: 'chair_seat' });
  // slightly dished seat: pull centre verts down
  const p = seat.geometry.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) > 0 && Math.abs(p.getX(i)) < 0.2 && Math.abs(p.getZ(i)) < 0.18) p.setY(i, p.getY(i) - 0.012);
  seat.geometry.computeVertexNormals();
  const back = mesh(box(0.44, 0.4, 0.045, { maxEdge: 0.2 }), m, { y: seatH + 0.24, z: -0.21, rx: -0.12, name: 'chair_back' });
  const lip = mesh(box(0.44, 0.06, 0.05), m, { y: seatH + 0.02, z: -0.205, rx: 0.6, name: 'chair_seat' });
  g.add(seat, back, lip);
  g.add(mesh(cyl(0.025, 0.025, seatH - 0.02, 6), { color: leg, spec: 0.3 }, { name: 'chair_post' }));
  g.add(mesh(box(0.4, 0.025, 0.05, { base: true }), { color: leg }, { name: 'chair_foot' }), mesh(box(0.05, 0.025, 0.4, { base: true }), { color: leg }, { name: 'chair_foot' }));
  return g;
}

/** Service counter with panelled front. Front faces +Z. */
export function counter({ w = 4, h = 1.05, d = 0.7, front, top = 0x9aa39a, trim = 0x505a52 } = {}) {
  const g = new THREE.Group(); g.name = 'counter';
  g.add(mesh(heightAO(box(w, h - 0.05, d, { base: true, mpr: 0.8 }), { y0: 0, y1: 0.35, min: 0.6 }), { map: front, vcol: true }, { name: 'counter_body' }));
  g.add(mesh(box(w + 0.06, 0.05, d + 0.1, { base: true }), { color: top, spec: 0.35 }, { y: h - 0.05, z: 0.03, name: 'counter_top' }));
  g.add(mesh(box(w, 0.1, 0.02, { base: true }), { color: 0x151515 }, { z: d / 2 + 0.005, name: 'counter_kick' }));
  g.add(mesh(box(w + 0.02, 0.03, 0.03), { color: trim }, { y: h - 0.07, z: d / 2 + 0.03, name: 'counter_trim' }));
  return g;
}

/** Back-lit menu board with drawn items. Faces +Z. */
export function menuBoard({ w = 1.3, h = 0.7, seed = 1, accent = '#ff4fa0', title = 'MENU', photo = null } = {}) {
  const r = new RNG(seed); const key = `menu${seed}${accent}${title}`;
  const tex = T.draw(key, 64, 36, (ctx, W, H) => {
    ctx.fillStyle = '#101014'; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = accent; ctx.font = 'bold 7px monospace'; ctx.fillText(title, 3, 8);
    for (let i = 0; i < 5; i++) { ctx.fillStyle = i % 2 ? '#e8e8e8' : accent; const lw = r.int(18, 34); ctx.fillRect(4, 12 + i * 5, lw, 2); ctx.fillStyle = '#e8e8e8'; ctx.fillRect(W - 12, 12 + i * 5, 7, 2); }
    if (photo) { ctx.fillStyle = photo; ctx.fillRect(W - 24, 2, 20, 9); }
  }, { repeat: false });
  const g = new THREE.Group(); g.name = 'menuBoard';
  g.add(mesh(box(w + 0.05, h + 0.05, 0.06), { color: 0x0b0b0b }, { name: 'menu_frame' }));
  g.add(mesh(new THREE.PlaneGeometry(w, h), { map: tex, lit: false, emFog: 0.9, color: 0xffffff, emissive: 0x151515 }, { z: 0.031, name: 'menu_face' }));
  return g;
}
