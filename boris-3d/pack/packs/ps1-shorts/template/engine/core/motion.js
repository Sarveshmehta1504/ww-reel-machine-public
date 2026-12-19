// Motion library: mocap clips from any humanoid rig, replayed on any other humanoid rig.
//   const lib = await loadMotionLibrary('/assets/anim/quaternius_ual/UAL_Standard.glb');  // CC0, 46 clips
//   character.userData.play('Walk_Loop', t) / .blend('Idle_Loop', t, 'Push_Loop', t2, w)   (see engine/assets/glbrig.js)
// Retargeting by DIRECTIONS, not rotations: each clip is baked (30 fps) into character-space limb directions
// (upper arm -> elbow, thigh -> knee, ...) plus hip and head orientation deltas. A direction means the same thing on a
// T-pose rig and an A-pose rig, so bind-pose differences (the usual retargeting failure) drop out. Twist is not carried
// (fine at PS1 resolution). Each baked clip also records its travel speed so feet don't skate.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// ---------------------------------------------------------------- bone names -> canonical names (any common rig)
const SYN = { upperarm: 'Arm', arm: 'Arm', forearm: 'ForeArm', lowerarm: 'ForeArm', hand: 'Hand', shoulder: 'Shoulder', clavicle: 'Shoulder',
  upleg: 'UpLeg', thigh: 'UpLeg', upperleg: 'UpLeg', leg: 'Leg', shin: 'Leg', calf: 'Leg', lowerleg: 'Leg', foot: 'Foot', toe: 'Toe', toebase: 'Toe', toes: 'Toe', ball: 'Toe' };
const CENTRAL = { hips: 'Hips', pelvis: 'Hips', neck: 'Neck', neck01: 'Neck', neck1: 'Neck', head: 'Head', headend: 'HeadTop', headtop: 'HeadTop', headtopend: 'HeadTop', headfront: 'HeadFront' };
/** 'mixamorig:LeftUpLeg' | 'DEF-thigh.L' | 'RightToeBase' | 'L_UpperArm' -> 'LeftUpLeg' | 'LeftUpLeg' | 'RightToe' | 'LeftArm'; null if not a tracked bone. */
export function canonName(raw) {
  // prefixes only WITH their separator: a bare /^rig/ ate the "rig" of "Right..." (F-077)
  let n = raw.replace(/^(mixamorig:?|armature[:_]|bip0?1[_ ]|rig[:_]|def[-_.])/i, '');
  let side = '';
  const pre = n.match(/^([Ll]eft|[Rr]ight)[_.\- ]?|^([lrLR])[_.\- ](?=\w)|^([LR])(?=[A-Z])/);
  if (pre) { side = /^l/i.test(pre[0]) ? 'Left' : 'Right'; n = n.slice(pre[0].length); }
  else {
    // GLTFLoader sanitises node names ('DEF-thigh.L' arrives as 'DEF-thighL'), so also accept a bare L/R after a lowercase letter
    const suf = n.match(/[_.\- ](l|r|left|right)$/i) || n.match(/(Left|Right)$/) || n.match(/(?<=[a-z0-9])([LR])$/);
    if (suf) { side = /^l/i.test(suf[1]) ? 'Left' : 'Right'; n = n.slice(0, -suf[0].length); }
  }
  const base = n.toLowerCase().replace(/[^a-z0-9]/g, '');
  if (side) return SYN[base] ? side + SYN[base] : null;
  return CENTRAL[base] || null;
}
/** canonical -> bone for a skeleton root; chest = the neck's parent, low spine = the hips' child on the way to the neck. */
export function mapBones(root) {
  const B = {}; root.traverse((o) => { if (!o.isBone) return; const c = canonName(o.name); if (c && !B[c]) B[c] = o; });
  if (B.Neck?.parent?.isBone) B.Chest = B.Neck.parent;
  if (B.Hips && B.Neck) { let p = B.Neck; while (p.parent && p.parent !== B.Hips) p = p.parent; if (p.parent === B.Hips && p !== B.Neck) B.SpineLow = p; }
  return B;
}

// segments baked as directions: bone -> the joint it points at
export const SEGMENTS = {
  SpineLow: 'Chest', Chest: 'Neck', Neck: 'Head',
  LeftShoulder: 'LeftArm', LeftArm: 'LeftForeArm', LeftForeArm: 'LeftHand', RightShoulder: 'RightArm', RightArm: 'RightForeArm', RightForeArm: 'RightHand',
  LeftUpLeg: 'LeftLeg', LeftLeg: 'LeftFoot', LeftFoot: 'LeftToe', RightUpLeg: 'RightLeg', RightLeg: 'RightFoot', RightFoot: 'RightToe',
};
export const ROT_BONES = ['Hips', 'Head']; // carried as orientation deltas from rest (direction can't express yaw)

/** Character basis of a rig in REST pose, in the space of `space` (an Object3D): columns = left, up, forward. */
export function restBasis(B, space) {
  const p = (b) => space.worldToLocal(b.getWorldPosition(new THREE.Vector3()));
  const left = p(B.LeftUpLeg).sub(p(B.RightUpLeg)).normalize();
  const up = p(B.Neck).sub(p(B.Hips)); up.addScaledVector(left, -up.dot(left)).normalize();
  const fwd = new THREE.Vector3().crossVectors(left, up).normalize();
  return new THREE.Matrix4().makeBasis(left, up, fwd);
}

const FPS = 30;
const cache = new Map();
/** Load + bake every clip of a GLB animation library. Returns { clips: { name: Baked }, names, sourceLegLength }. */
export function loadMotionLibrary(url) {
  if (cache.has(url)) return cache.get(url);
  const p = new GLTFLoader().loadAsync(url).then((gltf) => {
    const root = gltf.scene; root.updateMatrixWorld(true);
    const B = mapBones(root);
    const bones = []; root.traverse((o) => { if (o.isBone) bones.push([o, o.quaternion.clone(), o.position.clone()]); });
    const restore = () => { for (const [b, q, pos] of bones) { b.quaternion.copy(q); b.position.copy(pos); } root.updateMatrixWorld(true); };
    restore();
    const basis = restBasis(B, root), basisQ = new THREE.Quaternion().setFromRotationMatrix(basis), basisInv = basisQ.clone().invert();
    const rootQ = root.getWorldQuaternion(new THREE.Quaternion()), rootQi = rootQ.clone().invert();
    const restW = {}; for (const k of ROT_BONES) restW[k] = B[k].getWorldQuaternion(new THREE.Quaternion());
    const legLen = B.LeftUpLeg.getWorldPosition(new THREE.Vector3()).distanceTo(B.LeftLeg.getWorldPosition(new THREE.Vector3())) + B.LeftLeg.getWorldPosition(new THREE.Vector3()).distanceTo(B.LeftFoot.getWorldPosition(new THREE.Vector3()));
    const toChar = (vWorld) => vWorld.applyQuaternion(rootQi).applyQuaternion(basisInv); // world -> root space -> character space
    const clips = {};
    for (const clip of gltf.animations) {
      const samplers = clip.tracks.map((tr) => { const pb = THREE.PropertyBinding.parseTrackName(tr.name), node = THREE.PropertyBinding.findNode(root, pb.nodeName); return node && ['quaternion', 'position'].includes(pb.propertyName) ? { node, prop: pb.propertyName, it: tr.createInterpolant() } : null; }).filter(Boolean);
      const n = Math.max(2, Math.round(clip.duration * FPS) + 1), frames = [];
      const footZ = [];
      for (let i = 0; i < n; i++) {
        restore(); const t = Math.min(clip.duration, i / FPS);
        for (const s of samplers) { if (s.prop === 'position' && (s.node === B.Hips || s.node.name === 'root')) continue; s.node[s.prop].fromArray(s.it.evaluate(t)); }
        root.updateMatrixWorld(true);
        const f = { dirs: {}, rots: {} };
        for (const [k, c] of Object.entries(SEGMENTS)) if (B[k] && B[c]) f.dirs[k] = toChar(B[c].getWorldPosition(new THREE.Vector3()).sub(B[k].getWorldPosition(new THREE.Vector3()))).normalize();
        for (const k of ROT_BONES) { const d = B[k].getWorldQuaternion(new THREE.Quaternion()).multiply(restW[k].clone().invert()); f.rots[k] = basisInv.clone().multiply(rootQi).multiply(d).multiply(rootQ).multiply(basisQ); }
        const fl = toChar(B.LeftFoot.getWorldPosition(new THREE.Vector3()).sub(B.Hips.getWorldPosition(new THREE.Vector3()))), fr = toChar(B.RightFoot.getWorldPosition(new THREE.Vector3()).sub(B.Hips.getWorldPosition(new THREE.Vector3())));
        footZ.push(fl.y < fr.y ? ['L', fl.z] : ['R', fr.z]);
        frames.push(f);
      }
      // travel speed (source units/s): the planted (lower) foot slides BACKWARDS relative to the hips at walking speed
      let sum = 0, cnt = 0; for (let i = 1; i < footZ.length; i++) if (footZ[i][0] === footZ[i - 1][0]) { const v = -(footZ[i][1] - footZ[i - 1][1]) * FPS; if (v > 0) { sum += v; cnt++; } }
      clips[clip.name] = { name: clip.name, duration: clip.duration, frames, loop: /loop/i.test(clip.name), speedPerLeg: cnt ? (sum / cnt) / legLen : 0 };
    }
    restore();
    return { clips, names: Object.keys(clips), legLength: legLen };
  });
  cache.set(url, p); return p;
}

/** Sample a baked clip at time t -> pose { dirs: {seg: Vector3}, rots: {bone: Quaternion} } (loops wrap, others clamp). */
export function samplePose(clip, t) {
  const d = clip.duration || 1 / FPS; let tt = clip.loop ? ((t % d) + d) % d : Math.max(0, Math.min(d, t));
  const x = tt * FPS, i = Math.min(clip.frames.length - 1, Math.floor(x)), j = Math.min(clip.frames.length - 1, i + 1), k = x - i;
  const A = clip.frames[i], Bf = clip.frames[j], out = { dirs: {}, rots: {} };
  for (const s in A.dirs) out.dirs[s] = A.dirs[s].clone().lerp(Bf.dirs[s], k).normalize();
  for (const r in A.rots) out.rots[r] = A.rots[r].clone().slerp(Bf.rots[r], k);
  return out;
}
/** Blend two poses (w = weight of b). */
export function blendPose(a, b, w) {
  if (w <= 0) return a; if (w >= 1) return b; const out = { dirs: {}, rots: {} };
  for (const s in a.dirs) out.dirs[s] = b.dirs[s] ? a.dirs[s].clone().lerp(b.dirs[s], w).normalize() : a.dirs[s];
  for (const r in a.rots) out.rots[r] = b.rots[r] ? a.rots[r].clone().slerp(b.rots[r], w) : a.rots[r];
  return out;
}
