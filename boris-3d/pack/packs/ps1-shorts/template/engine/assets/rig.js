// Imported rigged characters (FBX with a Mixamo skeleton) driven like our procedural cast.
//   const W = await rigged(E, S, { skin: 'HS_CHARA_hero.png' });  S.add(W);
//   in a beat: W.userData.pose({ Head: [0.2, 0.5, 0] }) / .walk(phase, amt) / .clip('turn', t) / .ground(false)
// Per frame: the scene's update() calls W.userData.reset(); beats set state; the set's onUpdate (registered here) commits:
// clip frame -> additive bone offsets (bone-local Euler, radians) -> procedural walk -> foot-lock to the floor.
// Bone-axis conventions for this rig were measured in videos/_riglab (docs/ASSETS.md "Imported rig"), not guessed.
import * as THREE from 'three';
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { ps1 } from '../core/material.js';
import { canvas, toTex } from '../core/tex.js';

const MODELS = {
  hs: {
    url: '/assets/models/high-school-character/source/Sketchfab_2020_12_11_17_17_43.fbx',
    texDir: '/assets/models/high-school-character/textures/',
    clips: { idle: 'IDLE_ANIM', turn: 'TURN_ANIM', idle2: 'Armature_New|Idle_anim' },
  },
};
const fbxCache = new Map(), texCache = new Map();
const loadFBX = (url) => { if (!fbxCache.has(url)) fbxCache.set(url, new FBXLoader().loadAsync(url)); return fbxCache.get(url); };
function loadTex(src) {
  if (!texCache.has(src)) texCache.set(src, new Promise((res, rej) => { const im = new Image(); im.onload = () => { const cv = canvas(im.width, im.height); cv.getContext('2d').drawImage(im, 0, 0); res(toTex(cv, { repeat: false, posterize: 5 })); }; im.onerror = rej; im.src = src; }));
  return texCache.get(src);
}

const CHILD = { Spine2: 'Neck', Neck: 'Head', Head: 'HeadTop_End', LeftArm: 'LeftForeArm', LeftForeArm: 'LeftHand', RightArm: 'RightForeArm', RightForeArm: 'RightHand', LeftUpLeg: 'LeftLeg', LeftLeg: 'LeftFoot', RightUpLeg: 'RightLeg', RightLeg: 'RightFoot' };
const AIM_ORDER = ['Spine2', 'Neck', 'Head', 'LeftArm', 'LeftForeArm', 'RightArm', 'RightForeArm', 'LeftUpLeg', 'LeftLeg', 'RightUpLeg', 'RightLeg'];
const _q = new THREE.Quaternion(), _e = new THREE.Euler(), _v = new THREE.Vector3(), _v2 = new THREE.Vector3(), _m = new THREE.Matrix4();

/** Load (cached) + clone one rigged character. Returns a Group whose userData drives it (see header). */
export async function rigged(E, S, { model = 'hs', skin = 'HS_CHARA_hero.png', height = 1.75, name = 'wanderer', lightMul = 0.8, tint = null } = {}) {
  const M = MODELS[model];
  const [src, tex] = await Promise.all([loadFBX(M.url), loadTex(M.texDir + skin)]);
  const inner = SkeletonUtils.clone(src); inner.name = name + '_fbx';
  const mat = ps1({ map: tex, spec: 0.12, specPow: 14, affine: 0.3, lightMul, ...(tint ? { color: tint } : {}) });
  inner.traverse((o) => { if (o.isMesh) { o.material = mat; o.frustumCulled = false; o.userData.noCollide = false; } });
  const clips = {}; for (const [k, n] of Object.entries(M.clips)) clips[k] = src.animations.find((a) => a.name === n);
  // Own clip sampler instead of THREE.AnimationMixer: PropertyMixer.apply() only writes a bone when the sampled value
  // CHANGED since its last write, so at a repeated clip time (held poses, or a second commit in the same frame for a
  // live screen) the additive offsets below accumulated frame after frame (found by the _riglab axis probe, F-066).
  const samplers = Object.fromEntries(Object.entries(clips).filter(([, c]) => c).map(([k, c]) => [k, c.tracks.map((tr) => {
    const pb = THREE.PropertyBinding.parseTrackName(tr.name), node = THREE.PropertyBinding.findNode(inner, pb.nodeName);
    return node && ['quaternion', 'position', 'scale'].includes(pb.propertyName) ? { node, prop: pb.propertyName, it: tr.createInterpolant() } : null;
  }).filter(Boolean)]));
  const sample = (k, t) => { for (const s of samplers[k]) s.node[s.prop].fromArray(s.it.evaluate(t)); };
  const B = {}; inner.traverse((o) => { if (o.isBone) B[o.name.replace(/^mixamorig:?/, '')] = o; });
  const g = new THREE.Group(); g.name = name; g.add(inner);
  // PS1 blob contact shadow at the group's floor origin (hidden while lying / lifted off the ground)
  const blob = E.geo.blobShadow(0.7, 0.55, { strength: 0.42 }); blob.name = name + '_shadow'; g.add(blob);
  // scale from the idle rest frame
  sample('idle', 0); inner.updateMatrixWorld(true);
  const box0 = new THREE.Box3().setFromObject(inner, true), sz = box0.getSize(new THREE.Vector3());
  const sc = height / sz.y; inner.scale.multiplyScalar(sc); inner.position.y = -box0.min.y * sc; const baseY = inner.position.y;
  g.updateMatrixWorld(true);
  const ankleLocal = (b) => g.worldToLocal(b.getWorldPosition(_v)).y;
  const ankle0 = Math.min(ankleLocal(B.LeftFoot), ankleLocal(B.RightFoot));

  const st = { clip: 'idle', ct: 0, off: {}, aims: {}, walk: null, ground: true, lying: false, extraY: 0 };
  // aim: swing a bone so the direction to its child points along a CHARACTER-space vector (+X char's left, +Y up, +Z fwd).
  // Symmetric by construction (mirror = negate x), unlike large bone-local Euler offsets on an asymmetric idle frame.
  const _gq = new THREE.Quaternion(), _pq = new THREE.Quaternion(), _bq = new THREE.Quaternion(), _dq = new THREE.Quaternion(), _a = new THREE.Vector3(), _b = new THREE.Vector3();
  const aimBone = (name, dir) => {
    const b = B[name], c = B[CHILD[name]]; if (!b || !c) return;
    b.updateWorldMatrix(true, true);
    _a.subVectors(c.getWorldPosition(_v), b.getWorldPosition(_v2)).normalize();
    _b.set(dir[0], dir[1], dir[2]).normalize().applyQuaternion(g.getWorldQuaternion(_gq));
    _dq.setFromUnitVectors(_a, _b);
    b.getWorldQuaternion(_bq); b.parent.getWorldQuaternion(_pq);
    b.quaternion.copy(_pq.invert().multiply(_dq.multiply(_bq)));
    b.updateWorldMatrix(false, true);
  };
  const addOff = (P) => { for (const [k, v] of Object.entries(P)) { const o = st.off[k] || (st.off[k] = [0, 0, 0]); o[0] += v[0] || 0; o[1] += v[1] || 0; o[2] += v[2] || 0; } };
  const u = g.userData;
  Object.assign(u, {
    B, inner, clips, shadow: blob,
    reset(t = 0) { st.clip = 'idle'; st.ct = t; st.off = {}; st.aims = {}; st.walk = null; st.ground = true; st.lying = false; st.extraY = 0; },
    /** additive bone-local offsets { Bone: [x,y,z] } (radians); several calls accumulate */
    pose(P) { addOff(P); return u; },
    /** { Bone: [x,y,z] } character-space directions (see header); later calls override per bone */
    aim(A) { Object.assign(st.aims, A); return u; },
    clip(name, t) { st.clip = name; st.ct = t; return u; },
    walk(phase, amt = 1) { st.walk = { phase, amt }; return u; },
    ground(on = true) { st.ground = on; return u; },
    lying(on = true) { st.lying = on; st.ground = !on; return u; },
    lift(y) { st.extraY = y; return u; },
    commit() {
      const dur = clips[st.clip].duration; sample(st.clip, ((st.ct % dur) + dur) % dur);
      const P = {}; for (const [k, v] of Object.entries(st.off)) P[k] = v.slice();
      if (st.walk) { const W = walkOffsets(st.walk.phase, st.walk.amt); for (const [k, v] of Object.entries(W)) { const o = P[k] || (P[k] = [0, 0, 0]); o[0] += v[0]; o[1] += v[1]; o[2] += v[2]; } }
      for (const [k, v] of Object.entries(P)) { const b = B[k]; if (!b) continue; b.quaternion.multiply(_q.setFromEuler(_e.set(v[0], v[1], v[2], 'XYZ'))); }
      inner.position.y = baseY; blob.visible = !st.lying && Math.abs(st.extraY) < 0.3; g.updateMatrixWorld(true);
      for (const k of AIM_ORDER) if (st.aims[k]) aimBone(k, st.aims[k]);
      if (st.ground) { const a = Math.min(ankleLocal(B.LeftFoot), ankleLocal(B.RightFoot)); inner.position.y += ankle0 - a; }
      inner.position.y += st.extraY; g.updateMatrixWorld(true); // lift/sink AFTER the foot lock (the lock used to cancel it)
    },
    headWorld: () => { const h = B.Head.getWorldPosition(new THREE.Vector3()), top = B.HeadTop_End.getWorldPosition(_v2); return h.lerp(top, 0.42).add(fwd(0.04)); },
    eyesWorld: () => { const h = B.Head.getWorldPosition(new THREE.Vector3()), top = B.HeadTop_End.getWorldPosition(_v2); return h.lerp(top, 0.45).add(fwd(0.09)); },
    // shim for V-FEET (validate.js): ankles + a "lying" flag through hips.position.y
    rig: { hips: { position: { get y() { return st.lying ? 0 : 1; } } }, legs: { L: { an: B.LeftFoot }, R: { an: B.RightFoot } } },
    height,
  });
  // head forward = character facing turned by the head bone's yaw (measured: the head bone's local +Z points out of the face)
  const fwd = (d) => { B.Head.updateWorldMatrix(true, false); _m.extractRotation(B.Head.matrixWorld); return new THREE.Vector3(0, 0, 1).applyMatrix4(_m).setY(0).normalize().multiplyScalar(d); };
  u.reset(0); u.commit();
  S.onUpdate(() => u.commit());
  return g;
}

/**
 * Measured bone-local axis conventions of this Mixamo rig (videos/_riglab numeric probe: world displacement of the end
 * effector for +0.5 rad; world +X = the character's LEFT, +Z = forward):
 *   UpLeg  +x = hip flexion (leg forward), same sign both sides      Leg  -x = knee flexion (foot back)
 *   Foot   +x = toes up                                               Spine/Neck/Head +x = bend/nod forward, +z = lean to char's right
 *   LeftArm +z / RightArm -z = swing forward;  Arm -x = raise out to the side (both sides)
 *   LeftForeArm +z / RightForeArm -z = elbow flexion
 *   mirror Left -> Right: (x, y, z) -> (x, -y, -z)
 */
export const mirror = ([x, y, z]) => [x, -y, -z];
/** Symmetric pose from the LEFT side only ({ Arm: [..], ForeArm: [..] } -> LeftArm + mirrored RightArm), plus extras. */
export function sym(left, extra = {}) {
  const P = { ...extra }; for (const [k, v] of Object.entries(left)) { P['Left' + k] = v; P['Right' + k] = mirror(v); } return P;
}
/** Named poses (additive on the idle clip). Head yaw: Head/Neck +y turns the face toward the character's LEFT. */
export const RPOSES = {
  lookUp: { Neck: [-0.35, 0, 0], Head: [-0.45, 0, 0], Spine2: [-0.08, 0, 0] },
  lookDown: { Neck: [0.3, 0, 0], Head: [0.45, 0, 0] },
  crouch: sym({ UpLeg: [1.25, 0, 0], Leg: [-2.0, 0, 0], Foot: [0.55, 0, 0], Arm: [0.1, 0, 0.5], ForeArm: [0, 0, 1.0] }, { Spine: [0.45, 0, 0], Neck: [-0.25, 0, 0] }),
  sit: sym({ UpLeg: [1.5, 0, 0], Leg: [-1.5, 0, 0] }),
};
/** Arm poses as AIM directions (character space, +X = char's left). symAim mirrors Left -> Right by negating x. */
export function symAim(left, extra = {}) { const A = { ...extra }; for (const [k, v] of Object.entries(left)) { A['Left' + k] = v; A['Right' + k] = [-v[0], v[1], v[2]]; } return A; }
export const APOSES = {
  scared: symAim({ Arm: [0.3, -0.75, 0.55], ForeArm: [-0.35, 0.85, 0.35] }),      // hands up in front of the face
  hug: symAim({ Arm: [0.25, -0.85, 0.4], ForeArm: [-1, 0.3, 0.35] }),            // arms wrapped across the chest
  shrug: symAim({ Arm: [0.4, -1, 0.05], ForeArm: [0.55, 0.05, 1] }),
  pushWall: symAim({ Arm: [0.12, -0.05, 1], ForeArm: [0.05, 0.12, 1] }),
  typing: symAim({ Arm: [0.12, -0.9, 0.42], ForeArm: [-0.12, -0.12, 1] }),
  armsUp: symAim({ Arm: [0.45, 1, 0.1], ForeArm: [0.2, 1, 0.12] }),
  armsOut: symAim({ Arm: [1, 0.25, 0.15], ForeArm: [1, 0.35, 0.2] }),           // falling / flailing
  handOnWall: { RightArm: [-0.25, 0.15, 1], RightForeArm: [-0.15, 0.4, 1] },
  point: { RightArm: [-0.1, 0.15, 1], RightForeArm: [-0.05, 0.2, 1] },
  phone: { RightArm: [-0.05, -1, 0.25], RightForeArm: [0.3, 0.55, 1] },
  rubEyes: symAim({ Arm: [0.2, -0.7, 0.45], ForeArm: [-0.3, 0.95, 0.25] }),
};
/** look(yaw, pitch): head+neck turn, yaw > 0 = toward the character's LEFT, pitch > 0 = up. */
export const look = (yaw, pitch = 0) => ({ Neck: [-pitch * 0.4, yaw * 0.4, 0], Head: [-pitch * 0.6, yaw * 0.6, 0] });

/** Procedural walk on top of the idle clip. phase in radians (2π = one full stride cycle), amt 0..1. */
export function walkOffsets(phase, amt = 1) {
  const s = Math.sin(phase), c = Math.cos(phase);
  const swing = 0.34 * amt, knee = 0.85 * amt, arm = 0.3 * amt;
  // knee flexes during the SWING phase (hip moving forward: d(hip)/dphase > 0), plus a little at contact
  const kneeL = Math.max(0, c) * knee + 0.06 * amt, kneeR = Math.max(0, -c) * knee + 0.06 * amt;
  return {
    LeftUpLeg: [s * swing, 0, 0], RightUpLeg: [-s * swing, 0, 0],
    LeftLeg: [-kneeL, 0, 0], RightLeg: [-kneeR, 0, 0],
    LeftFoot: [0.2 * s * amt, 0, 0], RightFoot: [-0.2 * s * amt, 0, 0],
    LeftArm: [0, 0, -s * arm], RightArm: [0, 0, -s * arm],
    LeftForeArm: [0, 0, 0.25 * amt + Math.max(0, -s) * 0.2 * amt], RightForeArm: [0, 0, -0.25 * amt - Math.max(0, s) * 0.2 * amt],
    Spine: [0.04 * amt, 0.07 * s * amt, 0], Hips: [0, -0.06 * s * amt, 0],
  };
}
