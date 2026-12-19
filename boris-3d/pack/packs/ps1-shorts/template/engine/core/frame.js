// Measurement-based auto framing (docs/VISUAL_STANDARD.md §2, docs/MEASUREMENTS.md "Camera reference").
// Instead of hand-typing camera coordinates, a shot names WHAT it frames and HOW BIG; the camera position is
// solved from the subject's real bounding box, the portrait aspect and the FOV so the subject fills the frame
// exactly as specified. This removed the #1 v1 failure class (crops / tiny subjects / empty frames).
import * as THREE from 'three';
import { solidBox } from './validate.js';

const D2R = Math.PI / 180;
// fraction of FRAME HEIGHT the framed extent should occupy
const FILL = { ECU: 1.0, CU: 0.9, MCU: 0.85, MS: 0.85, FS: 0.82, WS: 0.5, EWS: 0.25, OBJ: 0.62, INSERT: 0.8 };

/** Solve camera distance so a box of (w,h) fills `fill` of a portrait frame at vertical fov. */
export function distanceFor(w, h, depth, fov, aspect, fill) {
  const tv = Math.tan(fov * D2R / 2), th = tv * aspect;
  return Math.max(h / (2 * fill * tv), w / (2 * fill * th)) + depth / 2;
}

function personExtent(p, size) {
  p.updateWorldMatrix(true, true);
  const head = p.userData.headWorld ? p.userData.headWorld() : new THREE.Vector3().setFromMatrixPosition(p.matrixWorld).add(new THREE.Vector3(0, 1.62, 0));
  const feet = new THREE.Vector3().setFromMatrixPosition(p.matrixWorld);
  const hgt = Math.max(0.5, head.y - feet.y + 0.14);
  switch (size) {
    case 'ECU': return { c: head.clone().add(new THREE.Vector3(0, -0.02, 0)), w: 0.16, h: 0.12, d: 0.2 };        // eyes
    case 'CU': return { c: head.clone().add(new THREE.Vector3(0, -0.04, 0)), w: 0.3, h: 0.34, d: 0.24 };          // face + chin
    case 'MCU': return { c: head.clone().add(new THREE.Vector3(0, -0.2, 0)), w: 0.5, h: 0.62, d: 0.3 };           // head + shoulders
    case 'MS': return { c: head.clone().add(new THREE.Vector3(0, -0.42 * hgt / 1.6, 0)), w: 0.7, h: 1.0 * hgt / 1.6, d: 0.35 }; // waist up
    case 'FS': return { c: new THREE.Vector3(feet.x, feet.y + hgt / 2, feet.z), w: 0.8, h: hgt + 0.1, d: 0.4 };
    default: return { c: new THREE.Vector3(feet.x, feet.y + hgt / 2, feet.z), w: 3, h: hgt * 2.2, d: 1 };        // WS
  }
}

/**
 * frameFor(subject, size, opts) -> { pos:[x,y,z], look:[x,y,z], fov }
 * subject: Object3D (person => uses head/feet), or [x,y,z] point with opts.box = [w,h,d]
 * opts: az (deg, 0 = in front of subject along its facing), el (deg), fov, aspect, fill (override),
 *       offset [x,y,z] added to look target, rel (true: az relative to subject facing), shift (screen-space vertical bias: +0.1 puts subject higher)
 */
export function frameFor(subject, size = 'MS', o = {}) {
  const fov = o.fov ?? (size === 'ECU' || size === 'CU' ? 40 : 45), aspect = o.aspect ?? 9 / 16;
  let c, w, h, d, facing = 0;
  if (subject?.isObject3D && subject.userData?.rig) { ({ c, w, h, d } = personExtent(subject, size)); subject.updateWorldMatrix(true, false); facing = new THREE.Euler().setFromQuaternion(subject.getWorldQuaternion(new THREE.Quaternion()), 'YXZ').y; }
  else if (subject?.isObject3D) { const b = solidBox(subject); c = b.getCenter(new THREE.Vector3()); const s = b.getSize(new THREE.Vector3()); w = Math.max(s.x, s.z); h = s.y; d = Math.min(s.x, s.z); facing = new THREE.Euler().setFromQuaternion(subject.getWorldQuaternion(new THREE.Quaternion()), 'YXZ').y; }
  else { c = new THREE.Vector3(...subject); [w, h, d] = o.box || [1, 1, 1]; }
  if (o.offset) c.add(new THREE.Vector3(...o.offset));
  const fill = o.fill ?? FILL[size] ?? 0.6;
  const dist = o.dist ?? distanceFor(w, h, d, fov, aspect, fill);
  const az = ((o.az ?? 0) * D2R) + (o.rel === false ? 0 : facing), el = (o.el ?? 5) * D2R;
  const dir = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
  const pos = c.clone().addScaledVector(dir, dist);
  // screen-space vertical bias: move the look target down so the subject sits higher (captions live at 0.67 H)
  const look = c.clone(); look.y -= (o.shift ?? 0.08) * 2 * Math.tan(fov * D2R / 2) * dist;
  return { pos: pos.toArray(), look: look.toArray(), fov, dist };
}

/**
 * cam(subject, size, opts) -> shot camera fields { pos:[p0,p1], look:[l0,l1], fov } with a motivated move:
 * move: 'still' | 'push' (default, 7% closer) | 'pull' | 'drift' (lateral 4%) | 'rise' | 'orbit' (±deg) | 'dolly' (custom from/to size)
 */
export function cam(subject, size = 'MS', o = {}) {
  const a = frameFor(subject, size, o); const mv = o.move ?? 'push', amt = o.amt ?? 1;
  const P = new THREE.Vector3(...a.pos), L = new THREE.Vector3(...a.look); const dir = P.clone().sub(L);
  let P1 = P.clone(), L1 = L.clone();
  if (mv === 'push') P1 = L.clone().add(dir.multiplyScalar(1 - 0.08 * amt));
  else if (mv === 'pull') P1 = L.clone().add(dir.multiplyScalar(1 + 0.1 * amt));
  else if (mv === 'drift') { const side = new THREE.Vector3(dir.z, 0, -dir.x).normalize(); P1.addScaledVector(side, a.dist * 0.05 * amt); L1.addScaledVector(side, a.dist * 0.03 * amt); }
  else if (mv === 'rise') { P1.y += a.dist * 0.08 * amt; }
  else if (mv === 'orbit') { const b = frameFor(subject, size, { ...o, az: (o.az ?? 0) + (o.deg ?? 20) }); P1 = new THREE.Vector3(...b.pos); L1 = new THREE.Vector3(...b.look); }
  else if (mv === 'to' && o.to) { const b = frameFor(o.toSubject || subject, o.to, { ...o, ...(o.toOpts || {}) }); P1 = new THREE.Vector3(...b.pos); L1 = new THREE.Vector3(...b.look); }
  return { pos: [P.toArray(), P1.toArray()], look: [L.toArray(), L1.toArray()], fov: a.fov };
}
