// Rigged GLB characters (e.g. Meshy auto-rigs) driven by mocap clips + direction layers in our engine.
//   const lib = await loadMotionLibrary('/assets/anim/quaternius_ual/UAL_Standard.glb');     // engine/core/motion.js
//   const C = await glbCharacter(E, S, { url: '/assets/models/x/x.glb', height: 2.3, lib }); S.add(C);
//   per beat:  u.play('Walk_Loop', lt)                         base clip (loops wrap)
//              u.blend('Idle_Loop', lt, 'Push_Loop', lt, w)     crossfade two clips (w = weight of the second)
//              u.over({ RightArm: [x,y,z], ... }, w)           weighted override of limb directions (a wave on top of idle)
//              u.look(yaw, pitch) / u.lean(fwd, side)           additive head turn / torso lean
//              u.walk(phase, amt)                               procedural fallback when no clip is playing
//   u.speed('Walk_Loop') = the clip's travel speed on THIS character (m/s), so moving at it keeps the feet planted.
// Directions are in character space (+X = the character's LEFT, +Y up, +Z forward). Every commit restores the bind pose
// first, so a commit is idempotent (F-066). Retargeting by direction makes T-pose clips work on A-pose rigs.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { ps1 } from '../core/material.js';
import { canvas, toTex } from '../core/tex.js';
import { mapBones, restBasis, SEGMENTS, samplePose, blendPose } from '../core/motion.js';

const cache = new Map();
const load = (url) => { if (!cache.has(url)) cache.set(url, new GLTFLoader().loadAsync(url)); return cache.get(url); };
const ORDER = ['SpineLow', 'Chest', 'Neck', 'LeftShoulder', 'LeftArm', 'LeftForeArm', 'RightShoulder', 'RightArm', 'RightForeArm', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot'];
const _v = new THREE.Vector3(), _v2 = new THREE.Vector3(), _q = new THREE.Quaternion(), _p = new THREE.Quaternion(), _d = new THREE.Quaternion(), _a = new THREE.Vector3(), _b = new THREE.Vector3();

export async function glbCharacter(E, S, { url, height = 1.75, name = 'glb_char', lib = null, texSize = 256, posterize = 5, lightMul = 0.9, spec = 0.1 } = {}) {
  const gltf = await load(url);
  const inner = SkeletonUtils.clone(gltf.scene); inner.name = name + '_glb';
  // PS1 material: base-colour map resampled small + posterised, nearest filtering, our shader
  const mats = new Map();
  inner.traverse((o) => {
    if (!o.isMesh) return; o.frustumCulled = false;
    const src = [].concat(o.material)[0];
    if (!mats.has(src)) {
      let map = null;
      if (src.map?.image) { const cv = canvas(texSize, texSize); cv.getContext('2d').drawImage(src.map.image, 0, 0, texSize, texSize); map = toTex(cv, { repeat: false, posterize }); map.flipY = src.map.flipY; }
      mats.set(src, ps1({ map, color: map ? 0xffffff : (src.color?.getHex?.() ?? 0xcccccc), spec, specPow: 14, affine: 0.3, lightMul }));
    }
    o.material = mats.get(src);
  });
  const B = mapBones(inner);
  const g = new THREE.Group(); g.name = name; g.add(inner);
  const blob = E.geo.blobShadow(0.9, 0.7, { strength: 0.42 }); g.add(blob);
  inner.updateMatrixWorld(true);
  const box0 = new THREE.Box3().setFromObject(inner, true), sz = box0.getSize(new THREE.Vector3());
  const sc = height / sz.y; inner.scale.multiplyScalar(sc); inner.position.y = -box0.min.y * sc; const baseY = inner.position.y;
  g.updateMatrixWorld(true);
  const bones = []; inner.traverse((o) => { if (o.isBone) bones.push([o, o.quaternion.clone(), o.position.clone()]); });
  // character basis in g space (char -> g): the rig may not face +Z in its own file
  const basisQ = new THREE.Quaternion().setFromRotationMatrix(restBasis(B, g));
  const legLen = B.LeftUpLeg.getWorldPosition(_v).distanceTo(B.LeftLeg.getWorldPosition(_v2)) + B.LeftLeg.getWorldPosition(_v).distanceTo(B.LeftFoot.getWorldPosition(_v2));
  const headTop = () => (B.HeadTop ? B.HeadTop.getWorldPosition(new THREE.Vector3()) : B.Head.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 0.22 * height / 1.75, 0)));
  const footY = () => Math.min(g.worldToLocal(B.LeftFoot.getWorldPosition(_v)).y, g.worldToLocal(B.RightFoot.getWorldPosition(_v2)).y);
  const foot0 = footY();
  const st = { base: null, over: [], look: [0, 0], lean: [0, 0], walk: null, ground: true, extraY: 0 };
  const charToWorld = () => g.getWorldQuaternion(new THREE.Quaternion()).multiply(basisQ);
  const aimBone = (b, dirChar, child, M) => {
    if (!b || !child) return;
    b.updateWorldMatrix(true, true);
    _a.subVectors(child.getWorldPosition(_v), b.getWorldPosition(_v2)).normalize();
    _b.copy(dirChar).normalize().applyQuaternion(M);
    _d.setFromUnitVectors(_a, _b); b.getWorldQuaternion(_q); b.parent.getWorldQuaternion(_p);
    b.quaternion.copy(_p.invert().multiply(_d.multiply(_q))); b.updateWorldMatrix(false, true);
  };
  // orientation bones (hips, head): world = (M * delta * M^-1) * restWorld, delta measured on the source in char space
  const rotBone = (b, deltaChar, restWorld, M) => {
    if (!b) return; const w = M.clone().multiply(deltaChar).multiply(M.clone().invert()).multiply(restWorld);
    b.parent.updateWorldMatrix(true, false); b.parent.getWorldQuaternion(_p); b.quaternion.copy(_p.invert().multiply(w)); b.updateWorldMatrix(false, true);
  };
  const clipOf = (n) => { const c = lib?.clips[n]; if (!c) throw new Error(`motion clip "${n}" not in library (have: ${lib ? lib.names.join(', ') : 'no library'})`); return c; };
  const u = g.userData;
  Object.assign(u, {
    B, inner, shadow: blob, height, lib,
    reset() { st.base = null; st.over = []; st.look = [0, 0]; st.lean = [0, 0]; st.walk = null; st.ground = true; st.extraY = 0; },
    play(n, t) { st.base = samplePose(clipOf(n), t); return u; },
    blend(n1, t1, n2, t2, w) { st.base = blendPose(samplePose(clipOf(n1), t1), samplePose(clipOf(n2), t2), w); return u; },
    over(A, w = 1) { st.over.push([A, w]); return u; },
    aim(A) { st.over.push([A, 1]); return u; },
    look(yaw, pitch = 0) { st.look = [yaw, pitch]; return u; },
    lean(fwd, side = 0) { st.lean = [fwd, side]; return u; },
    walk(phase, amt = 1) { st.walk = { phase, amt }; return u; },
    ground(on = true) { st.ground = on; return u; },
    lift(y) { st.extraY = y; return u; },
    speed(n) { return clipOf(n).speedPerLeg * legLen; },
    duration(n) { return clipOf(n).duration; },
    commit() {
      for (const [b, q, p] of bones) { b.quaternion.copy(q); b.position.copy(p); }
      inner.position.y = baseY; g.updateMatrixWorld(true);
      const M = charToWorld();
      const restHips = B.Hips.getWorldQuaternion(new THREE.Quaternion()), restHead = B.Head.getWorldQuaternion(new THREE.Quaternion());
      // 1) base pose: clip (or procedural walk) directions, 2) weighted overrides, 3) additive lean
      const dirs = {}; let rots = {};
      if (st.base) { for (const k in st.base.dirs) dirs[k] = st.base.dirs[k].clone(); rots = st.base.rots; }
      else if (st.walk) for (const [k, v] of Object.entries(walkAims(st.walk.phase, st.walk.amt))) dirs[k] = new THREE.Vector3(...v);
      for (const [A, w] of st.over) for (const [k, v] of Object.entries(A)) { const o = new THREE.Vector3(...v).normalize(); if (dirs[k]) dirs[k].lerp(o, w).normalize(); else if (w >= 0.5) dirs[k] = o; }
      const [lf, ls] = st.lean;
      if (lf || ls) { const c = dirs.Chest || new THREE.Vector3(0, 1, 0); c.applyAxisAngle(new THREE.Vector3(1, 0, 0), lf).applyAxisAngle(new THREE.Vector3(0, 0, 1), -ls); dirs.Chest = c.normalize(); }
      // 4) apply: hips orientation, then the chain root -> tips, the head's orientation right after the neck
      if (rots.Hips) rotBone(B.Hips, rots.Hips, restHips, M);
      for (const k of ORDER) {
        if (dirs[k]) aimBone(B[k], dirs[k], B[SEGMENTS[k]], M);
        if (k === 'Neck') {
          const [yaw, pitch] = st.look;
          if (rots.Head || yaw || pitch) {
            let d = rots.Head ? rots.Head.clone() : new THREE.Quaternion();
            if (yaw || pitch) d = new THREE.Quaternion().setFromEuler(new THREE.Euler(-pitch, yaw, 0, 'YXZ')).multiply(d);
            rotBone(B.Head, d, restHead, M);
          }
        }
      }
      if (st.ground) inner.position.y += foot0 - footY();
      inner.position.y += st.extraY; blob.visible = Math.abs(st.extraY) < 0.3; g.updateMatrixWorld(true);
    },
    headWorld: () => B.Head.getWorldPosition(new THREE.Vector3()).lerp(headTop(), 0.45),
    eyesWorld: () => B.Head.getWorldPosition(new THREE.Vector3()).lerp(headTop(), 0.5),
    rig: { hips: { position: { y: 1 } }, legs: { L: { an: B.LeftFoot }, R: { an: B.RightFoot } } },
  });
  u.reset(); u.commit();
  S.onUpdate(() => u.commit());
  return g;
}

/** Procedural walk as limb directions (character space). phase in radians, amt 0..1. Fallback when no clip plays. */
export function walkAims(phase, amt = 1) {
  const s = Math.sin(phase), c = Math.cos(phase), sw = 0.42 * amt;
  const leg = (sgn, kneeK) => { const a = sgn * s * sw; const thigh = [0.04 * (sgn > 0 ? 1 : -1), -Math.cos(a), Math.sin(a)]; const k = kneeK * 0.9 * amt; const shin = [thigh[0], -Math.cos(a - k), Math.sin(a - k)]; return [thigh, shin]; };
  const [lt, ls] = leg(1, Math.max(0, c)), [rt, rs] = leg(-1, Math.max(0, -c));
  const arm = (sgn) => { const a = -sgn * s * 0.35 * amt; return [[0.18 * sgn, -Math.cos(a), Math.sin(a)], [0.12 * sgn, -Math.cos(a + 0.25), Math.sin(a + 0.25)]]; };
  const [la, lf] = arm(1), [ra, rf] = arm(-1);
  return { LeftUpLeg: lt, LeftLeg: ls, RightUpLeg: rt, RightLeg: rs, LeftArm: la, LeftForeArm: lf, RightArm: ra, RightForeArm: rf, LeftFoot: [0, -0.35, 1], RightFoot: [0, -0.35, 1] };
}
