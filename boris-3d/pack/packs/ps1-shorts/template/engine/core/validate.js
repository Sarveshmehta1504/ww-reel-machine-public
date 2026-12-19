// Automated shot & set QA. Every code maps to an entry in docs/FAILURES.md.
//  V-CLIP     camera within clearance of geometry (near-plane clipping)          -> F-010
//  V-INSIDE   camera inside a solid mesh's volume                                -> F-010
//  V-CROP     promised subject cropped by frame edge                             -> F-011
//  V-OFFSCR   promised subject completely off-screen / behind camera             -> F-011
//  V-TINY     subject too small to read                                          -> F-012
//  V-OCCL     subject occluded by other geometry                                 -> F-013
//  V-SAFE     subject centre outside Shorts safe area                            -> F-014
//  V-WHIP     camera angular velocity too high (unintended whip pan)             -> F-015
//  V-JUMP     jump cut (same set, near-identical angle across a cut)             -> F-016
//  V-SHORT    shot shorter than readable minimum                                 -> F-017
//  V-FLOAT    grounded prop not resting on anything                              -> F-020
//  V-ISECT    solid props interpenetrating                                       -> F-021
//  V-DARK / V-HOT  frame too dark / blown out                                     -> F-018
//  V-UNDER    camera below ground plane                                          -> F-010
import * as THREE from 'three';
import { isChildOf } from './set.js';

const DIRS = []; for (const x of [-1, 0, 1]) for (const y of [-1, 0, 1]) for (const z of [-1, 0, 1]) if (x || y || z) DIRS.push(new THREE.Vector3(x, y, z).normalize());
const rc = new THREE.Raycaster();

function solidMeshes(scene) {
  const out = []; scene.traverse((o) => { if (o.isMesh && o.visible && !o.userData.noCollide && !(o.material?.transparent && o.material?.depthWrite === false)) out.push(o); }); return out;
}
/** World bbox of an object's SOLID parts only (blob shadows / decals / wires excluded - F-025). */
export function solidBox(obj) {
  const b = new THREE.Box3(); obj.updateWorldMatrix(true, true);
  obj.traverse((o) => { if ((o.isMesh || o.isInstancedMesh) && o.visible && !o.userData.noCollide && o.name !== 'blob_shadow') { o.geometry.boundingBox || o.geometry.computeBoundingBox(); b.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld)); } });
  return b;
}
function worldVisible(o) { while (o) { if (!o.visible) return false; o = o.parent; } return true; }

function withDoubleSide(meshes, fn) {
  const saved = meshes.map((m) => m.material.side); meshes.forEach((m) => (m.material.side = THREE.DoubleSide));
  try { return fn(); } finally { meshes.forEach((m, i) => (m.material.side = saved[i])); }
}

export function validateSet(set) {
  const issues = []; set.scene.updateMatrixWorld(true);
  const all = solidMeshes(set.scene).filter(worldVisible);
  withDoubleSide(all, () => {
    for (const p of set.props) {
      const cfg = p.userData.prop; if (!cfg.ground || cfg.hangs) continue;
      const b = new THREE.Box3().setFromObject(p); const c = b.getCenter(new THREE.Vector3()); const sx = (b.max.x - b.min.x) * 0.3, sz = (b.max.z - b.min.z) * 0.3;
      const pts = [[0, 0], [sx, sz], [-sx, sz], [sx, -sz], [-sx, -sz]];
      let best = Infinity, supporter = null;
      for (const [dx, dz] of pts) {
        rc.set(new THREE.Vector3(c.x + dx, b.min.y + 0.03, c.z + dz), new THREE.Vector3(0, -1, 0)); rc.far = 5;
        const h = rc.intersectObjects(all, false).find((h) => !isChildOf(h.object, p));
        if (h && h.distance < best) { best = h.distance; supporter = h.object; }
      }
      if (best > 0.06) issues.push({ level: 'error', code: 'V-FLOAT', msg: `${cfg.name} floats ${(best === Infinity ? '∞' : (best - 0.03).toFixed(2))}m above support` });
    }
    const solids = set.props.filter((p) => p.userData.prop.solid && worldVisible(p));
    const boxes = solids.map((p) => solidBox(p));
    for (let i = 0; i < solids.length; i++) for (let j = i + 1; j < solids.length; j++) {
      const A = solids[i].userData.prop, B = solids[j].userData.prop;
      if (A.allowOverlap.includes(B.name) || B.allowOverlap.includes(A.name)) continue;
      const I = boxes[i].clone().intersect(boxes[j]); if (I.isEmpty()) continue;
      const s = I.getSize(new THREE.Vector3()); const vol = s.x * s.y * s.z;
      const vA = boxes[i].getSize(new THREE.Vector3()), vB = boxes[j].getSize(new THREE.Vector3());
      const minVol = Math.min(vA.x * vA.y * vA.z, vB.x * vB.y * vB.z);
      if (minVol > 0 && vol / minVol > 0.25) issues.push({ level: 'warn', code: 'V-ISECT', msg: `${A.name} ∩ ${B.name} bbox overlap ${(vol / minVol * 100) | 0}%` });
    }
  });
  return issues;
}

/**
 * Per-sample shot check. ctx: {set, cam, shot, t, prevFwd, dt, W, H}
 */
export function validateSample({ set, cam, shot, t, prevFwd, dt }) {
  const issues = []; const allow = shot.allow || {};
  const all = solidMeshes(set.scene).filter(worldVisible);
  const fwd = new THREE.Vector3(); cam.getWorldDirection(fwd);
  withDoubleSide(all, () => {
    const clr = shot.clearance ?? 0.12;
    if (!allow.clip) {
      for (const d of DIRS) {
        rc.set(cam.position, d); rc.near = 0; rc.far = clr;
        const h = rc.intersectObjects(all, false)[0];
        if (h) { issues.push({ level: 'error', code: 'V-CLIP', msg: `camera ${(h.distance * 100).toFixed(0)}cm from "${h.object.name || h.object.parent?.name || 'mesh'}"` }); break; }
      }
      for (const m of all) {
        if (m.userData.shell) continue; m.geometry.boundingBox || m.geometry.computeBoundingBox();
        const local = m.worldToLocal(cam.position.clone());
        if (m.geometry.boundingBox.containsPoint(local)) {
          // only a real problem if the box is "closed" (not a floor/wall plane): require all extents > 2cm
          const s = m.geometry.boundingBox.getSize(new THREE.Vector3());
          if (s.x > 0.02 && s.y > 0.02 && s.z > 0.02 && s.x * s.y * s.z < 60) { issues.push({ level: 'error', code: 'V-INSIDE', msg: `camera inside "${m.name || m.parent?.name || 'mesh'}"` }); break; }
        }
      }
    }
    if (set.groundY != null && cam.position.y < set.groundY + 0.05 && !allow.clip) issues.push({ level: 'error', code: 'V-UNDER', msg: `camera y=${cam.position.y.toFixed(2)} below ground` });

    for (const subj of shot.subjects || []) {
      const b = solidBox(subj); if (b.isEmpty()) continue;
      const nm = subj.name || 'subject';
      const corners = []; for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) corners.push(new THREE.Vector3(x, y, z));
      const inFront = corners.map((c) => c.clone().applyMatrix4(cam.matrixWorldInverse).z < -cam.near);
      if (!inFront.some(Boolean)) { issues.push({ level: 'error', code: 'V-OFFSCR', msg: `"${nm}" behind camera` }); continue; }
      const ndc = corners.filter((_, i) => inFront[i]).map((c) => c.clone().project(cam));
      let x0 = Math.min(...ndc.map((p) => p.x)), x1 = Math.max(...ndc.map((p) => p.x)), y0 = Math.min(...ndc.map((p) => p.y)), y1 = Math.max(...ndc.map((p) => p.y));
      const area = Math.max(1e-6, (x1 - x0) * (y1 - y0));
      const ix = Math.max(0, Math.min(1, x1) - Math.max(-1, x0)), iy = Math.max(0, Math.min(1, y1) - Math.max(-1, y0));
      const visFrac = (ix * iy) / area, scrFrac = (ix * iy) / 4;
      if (ix * iy <= 0) { issues.push({ level: 'error', code: 'V-OFFSCR', msg: `"${nm}" off-screen` }); continue; }
      const cropLimit = allow.crop === true ? 0 : (typeof allow.crop === 'number' ? allow.crop : 0.8);
      // A subject that FILLS the frame (macro/close-up) is allowed to overflow.
      if (visFrac < cropLimit && scrFrac < 0.55) issues.push({ level: 'error', code: 'V-CROP', msg: `"${nm}" only ${(visFrac * 100) | 0}% in frame` });
      if (scrFrac < (shot.minSubject ?? 0.004)) issues.push({ level: 'warn', code: 'V-TINY', msg: `"${nm}" covers ${(scrFrac * 100).toFixed(2)}% of frame` });
      const cx = (Math.max(-1, x0) + Math.min(1, x1)) / 2, cy = (Math.max(-1, y0) + Math.min(1, y1)) / 2;
      const sx = cx * 0.5 + 0.5, sy = 0.5 - cy * 0.5;
      if (!allow.unsafe && (sy > 0.80 || sy < 0.1 || sx < 0.06 || sx > 0.9)) issues.push({ level: 'warn', code: 'V-SAFE', msg: `"${nm}" centre at (${sx.toFixed(2)},${sy.toFixed(2)}) outside Shorts safe area` });
      if (!allow.occlusion) {
        const c = b.getCenter(new THREE.Vector3()); const probes = [c, ...corners.map((k) => k.clone().lerp(c, 0.35))];
        let clear = 0, blocker = null;
        for (const pt of probes) {
          const dir = pt.clone().sub(cam.position); const dist = dir.length(); dir.normalize();
          rc.set(cam.position, dir); rc.near = cam.near; rc.far = dist + 0.001;
          const h = rc.intersectObjects(all, false).find((h) => !isChildOf(h.object, subj) && !(shot.ignoreOccluders || []).some((o) => isChildOf(h.object, o)));
          if (!h || h.distance >= dist - 0.02) clear++; else blocker = h.object;
        }
        if (clear / probes.length < (shot.minVisible ?? 0.45)) issues.push({ level: 'error', code: 'V-OCCL', msg: `"${nm}" ${(100 - clear / probes.length * 100) | 0}% occluded by "${blocker?.name || blocker?.parent?.name || 'mesh'}"` });
      }
    }
  });
  // Coverage map: which top-level object owns each pixel of a coarse ray grid. Catches foreground
  // clutter that is not the subject (F-019) - the bbox checks above cannot see it.
  if (!allow.foreground) {
    const cover = new Map(); let n = 0; const ndc = new THREE.Vector2();
    withDoubleSide(all, () => {
      for (let gy = 0; gy < 16; gy++) for (let gx = 0; gx < 9; gx++) {
        ndc.set((gx + 0.5) / 9 * 2 - 1, (gy + 0.5) / 16 * 2 - 1); rc.setFromCamera(ndc, cam); rc.near = cam.near; rc.far = 3;
        const h = rc.intersectObjects(all, false)[0]; n++; if (!h) continue;
        let o = h.object; while (o.parent && !o.userData.prop && o.parent !== set.scene) o = o.parent;
        if (o.userData.shell || h.object.userData.shell) continue;
        const k = cover.get(o) || { n: 0, d: 0 }; k.n++; k.d += h.distance; cover.set(o, k);
      }
    });
    const subjBottom = Math.min(...(shot.subjects || []).map((s) => solidBox(s).min.y), Infinity);
    for (const [o, k] of cover) {
      const frac = k.n / n, dist = k.d / k.n;
      if (solidBox(o).max.y <= subjBottom + 0.02) continue; // support surface under the subject (desk, board) is expected
      if (frac > 0.2 && dist < 2.5 && !(shot.subjects || []).some((s) => isChildOf(o, s) || isChildOf(s, o)) && !(shot.ignoreOccluders || []).includes(o))
        issues.push({ level: 'warn', code: 'V-FG', msg: `non-subject "${o.name || 'mesh'}" fills ${(frac * 100) | 0}% of frame at ${dist.toFixed(1)}m` });
    }
  }
  // V-FEET (F-059): characters are positioned per beat inside do(), so the build-time V-FLOAT never sees them.
  // Raycast down from each visible character's ankles; the sole sits ~0.065 m (x world scale) below the ankle joint.
  if (!allow.float) {
    const people = []; set.scene.traverse((o) => { if (o.userData?.rig && worldVisible(o)) people.push(o); });
    const down = new THREE.Vector3(0, -1, 0), a = new THREE.Vector3(), ws = new THREE.Vector3();
    for (const person of people) {
      const rig = person.userData.rig; if (rig.hips.position.y < 0.3) continue; // lying poses rest on the torso, not the feet
      // ray starts 0.3 m (x scale) ABOVE the ankle: a foot sunk a few mm into a floor would otherwise start under the
      // surface, miss it, and report "over nothing" (first version of this check did exactly that)
      const s = person.getWorldScale(ws).y, lift = 0.3 * s; let gap = Infinity;
      for (const side of ['L', 'R']) {
        rig.legs[side].an.getWorldPosition(a); a.y += lift; rc.set(a, down); rc.near = 0; rc.far = 3 + lift;
        const h = rc.intersectObjects(all, false).find((h) => !isChildOf(h.object, person));
        if (h) gap = Math.min(gap, (h.distance - lift - 0.065 * s) / s);
      }
      if (gap > 0.06) issues.push({ level: gap > 0.12 ? 'error' : 'warn', code: 'V-FEET', msg: `"${person.name}" feet ${gap === Infinity ? 'over nothing' : gap.toFixed(2) + 'm (body scale)'} above support` });
      else if (gap < -0.1) issues.push({ level: 'warn', code: 'V-SINK', msg: `"${person.name}" feet ${(-gap).toFixed(2)}m (body scale) sunk into support` });
    }
  }
  if (prevFwd && dt > 0 && !allow.fastPan) {
    const deg = THREE.MathUtils.radToDeg(prevFwd.angleTo(fwd)) / dt;
    if (deg > (shot.maxTurn ?? 45)) issues.push({ level: 'warn', code: 'V-WHIP', msg: `camera turning ${deg.toFixed(0)}°/s` });
  }
  return { issues, fwd };
}

export function validateCuts(director, sampleCam) {
  const issues = [];
  const shots = director.shots;
  for (let i = 0; i < shots.length; i++) {
    const s = shots[i]; const d = s.t1 - s.t0;
    if (d < (s.minDur ?? 1.2)) issues.push({ level: 'warn', code: 'V-SHORT', shot: s.name, t: s.t0, msg: `shot "${s.name}" is ${d.toFixed(2)}s` });
    if (i === 0) continue; const p = shots[i - 1]; if (p.set !== s.set) continue;
    const a = sampleCam(p, p.t1 - 1e-3), b = sampleCam(s, s.t0);
    const ang = THREE.MathUtils.radToDeg(a.fwd.angleTo(b.fwd)), dist = a.pos.distanceTo(b.pos);
    if (ang < 20 && dist < 0.6 && !s.allowJump) issues.push({ level: 'warn', code: 'V-JUMP', shot: s.name, t: s.t0, msg: `cut "${p.name}"→"${s.name}" only ${ang.toFixed(0)}° / ${dist.toFixed(2)}m apart` });
  }
  return issues;
}
