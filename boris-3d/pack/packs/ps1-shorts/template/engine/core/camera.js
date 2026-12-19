// Shot-based camera direction. A video is a list of shots; each shot owns a camera path,
// a look-at path, FOV, easing, deterministic handheld, and the SUBJECTS it promises to show
// (validated by engine/core/validate.js - see docs/CINEMATOGRAPHY.md).
import * as THREE from 'three';
import { fbm1 } from './prng.js';

export const EASE = {
  linear: (t) => t,
  inSine: (t) => 1 - Math.cos((t * Math.PI) / 2),
  outSine: (t) => Math.sin((t * Math.PI) / 2),
  inOutSine: (t) => -(Math.cos(Math.PI * t) - 1) / 2,
  inOutCubic: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  outCubic: (t) => 1 - Math.pow(1 - t, 3),
  inCubic: (t) => t * t * t,
  outQuart: (t) => 1 - Math.pow(1 - t, 4),
  inOutQuad: (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2),
  // gentle: mostly linear drift with soft ends - the default for slow documentary moves
  drift: (t) => { const a = 0.18; if (t < a) return (t * t) / (2 * a * (1 - a)); if (t > 1 - a) return 1 - ((1 - t) * (1 - t)) / (2 * a * (1 - a)); return (t - a / 2) / (1 - a); },
};

const V = (a) => (a.isVector3 ? a.clone() : new THREE.Vector3(...a));

/** Path sampler from 1..n points. Uses centripetal Catmull-Rom with arc-length parametrisation. */
export class Path {
  constructor(pts) {
    this.pts = pts.map(V);
    this.curve = this.pts.length >= 2 ? new THREE.CatmullRomCurve3(this.pts, false, 'centripetal') : null;
    if (this.curve) this.curve.arcLengthDivisions = 400;
  }
  at(u) { if (!this.curve) return this.pts[0].clone(); if (this.pts.length === 2) return this.pts[0].clone().lerp(this.pts[1], u); return this.curve.getPointAt(Math.min(1, Math.max(0, u))); }
}

// ---------- move builders (return point arrays) ----------
export const moves = {
  orbit(center, radius, height, a0, a1, n = 8) {
    const c = V(center); const out = [];
    for (let i = 0; i <= n; i++) { const a = THREE.MathUtils.degToRad(a0 + (a1 - a0) * (i / n)); out.push([c.x + Math.sin(a) * radius, c.y + height, c.z + Math.cos(a) * radius]); }
    return out;
  },
  /** Point at distance/azimuth/elevation from a target (degrees). az=0 looks from +Z toward target. */
  sph(target, dist, az, el) {
    const t = V(target), a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(el);
    return [t.x + Math.sin(a) * Math.cos(e) * dist, t.y + Math.sin(e) * dist, t.z + Math.cos(a) * Math.cos(e) * dist];
  },
};

/**
 * Director: holds shots, evaluates the camera at time t.
 * shot: { name, set, t0, t1 (or dur), pos:[..], look:[..] | Object3D | fn(u), fov:n|[a,b], ease, shake:{amp,rot,freq},
 *         roll:n|[a,b], subjects:[Object3D], allow:{fastPan,crop,occlusion}, post:{}|fn(u,lt), seed }
 */
export class Director {
  constructor() { this.shots = []; this._t = 0; }
  add(s) {
    if (s.t0 == null) s.t0 = this._t;
    if (s.t1 == null) s.t1 = s.t0 + s.dur;
    this._t = s.t1;
    s.posPath = typeof s.pos === 'function' ? null : new Path(Array.isArray(s.pos[0]) || s.pos[0]?.isVector3 ? s.pos : [s.pos]);
    s.lookPath = (typeof s.look === 'function' || s.look?.isObject3D) ? null : new Path(Array.isArray(s.look[0]) || s.look[0]?.isVector3 ? s.look : [s.look]);
    s.ease = s.ease || 'drift';
    s.seed = s.seed ?? this.shots.length * 13.37 + 1;
    this.shots.push(s); return s;
  }
  get duration() { return this.shots.reduce((m, s) => Math.max(m, s.t1), 0); }
  shotAt(t) { for (let i = this.shots.length - 1; i >= 0; i--) if (t >= this.shots[i].t0) return this.shots[i]; return this.shots[0]; }

  /** Evaluate camera state for shot s at absolute time t into cam. Returns {u, lt}. */
  apply(s, t, cam) {
    const lt = t - s.t0, D = s.t1 - s.t0, raw = Math.min(1, Math.max(0, lt / D));
    const u = (EASE[s.ease] || EASE.drift)(raw);
    const p = s.posPath ? s.posPath.at(u) : V(s.pos(u, lt));
    let l;
    if (s.look?.isObject3D) { l = new THREE.Vector3(); s.look.getWorldPosition(l); if (s.lookOffset) l.add(V(s.lookOffset)); }
    else l = s.lookPath ? s.lookPath.at(u) : V(s.look(u, lt));
    // deterministic handheld: low-frequency fbm on position + rotation
    const sh = s.shake;
    if (sh) {
      const f = sh.freq ?? 0.35, k = s.seed, tt = t * f;
      const n = (o) => (fbm1(tt + o + k, 3) - 0.5) * 2;
      p.x += n(0) * (sh.amp ?? 0.01); p.y += n(10) * (sh.amp ?? 0.01); p.z += n(20) * (sh.amp ?? 0.01);
      const r = sh.rot ?? 0.25, dist = p.distanceTo(l);
      const tan = THREE.MathUtils.degToRad(r) * dist;
      l.x += n(30) * tan; l.y += n(40) * tan; l.z += n(50) * tan;
    }
    cam.position.copy(p); cam.up.set(0, 1, 0); cam.lookAt(l);
    const roll = Array.isArray(s.roll) ? s.roll[0] + (s.roll[1] - s.roll[0]) * u : (s.roll || 0);
    if (roll) cam.rotateZ(THREE.MathUtils.degToRad(roll));
    const fov = Array.isArray(s.fov) ? s.fov[0] + (s.fov[1] - s.fov[0]) * u : (s.fov || 50);
    if (cam.fov !== fov) { cam.fov = fov; cam.updateProjectionMatrix(); }
    if (s.near && cam.near !== s.near) { cam.near = s.near; cam.updateProjectionMatrix(); }
    cam.updateMatrixWorld(true);
    return { u, lt, raw, look: l };
  }
}
