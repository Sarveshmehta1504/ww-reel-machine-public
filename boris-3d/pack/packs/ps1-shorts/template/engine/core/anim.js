// Acting helpers: motion INSIDE a shot (reference study: characters move within the beat, the camera mostly doesn't).
// All functions are pure in (lt, t): no frame history, so stills/QA/renders at any time are identical (determinism rule).
//   hu.pose(react(seated(POSES.type), seated(POSES.surprised), lt))      // anticipation -> snap -> overshoot -> settle
//   hu.pose(alive(POSES.cross, t))                                       // breathing + head drift on a held pose
//   hu.pose(poseSeq([[0, POSES.idle], [0.3, POSES.point, 'back'], [1.4, POSES.shrug]], lt))
import { blendPose, POSES, seated } from '../assets/people.js';

export const EASE = {
  linear: (k) => k,
  inOut: (k) => (k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2),
  out: (k) => 1 - (1 - k) ** 3,
  in: (k) => k * k * k,
  // mild overshoot (~8%) then settle: reads as weight without looking rubbery at 30 fps
  back: (k) => { const c1 = 1.2, c3 = c1 + 1; return 1 + c3 * (k - 1) ** 3 + c1 * (k - 1) ** 2; },
};
const clamp01 = (x) => Math.max(0, Math.min(1, x));

/** Keyframed pose sequence. keys: [[time, pose, ease='inOut'], ...] sorted by time; ease applies to the segment ENDING at that key. */
export function poseSeq(keys, lt) {
  if (lt <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, p1, e = 'inOut'] = keys[i], [t0, p0] = keys[i - 1];
    if (lt <= t1) return blendPose(p0, p1, EASE[e](clamp01((lt - t0) / Math.max(1e-3, t1 - t0))));
  }
  return keys[keys.length - 1][1];
}

/**
 * One-call reaction: hold `from`, a small anticipation dip away from the target, a fast move into `to` with overshoot, settle.
 * at: when the move starts (s into the beat); dur: move length; anticip: 0..0.3 counter-move amount.
 */
export function react(from, to, lt, { at = 0.06, dur = 0.26, anticip = 0.12 } = {}) {
  const a0 = Math.max(0, at - 0.1);
  if (lt < a0) return from;
  if (lt < at) return blendPose(from, to, -anticip * EASE.out((lt - a0) / Math.max(1e-3, at - a0)));
  return blendPose(from, to, EASE.back(clamp01((lt - at) / dur)));
}

/** Additive idle life on any pose: breathing (spine/chest/shoulders) + slow head drift. amt 0..1; seed de-syncs characters. */
export function alive(p, t, amt = 1, seed = 0) {
  const add = (r, dx = 0, dy = 0, dz = 0) => { const b = r || [0, 0, 0]; return [b[0] + dx, b[1] + dy, b[2] + dz]; };
  const br = Math.sin(t * 2.2 + seed) * amt;
  return {
    ...p,
    spine: add(p.spine, br * 0.012),
    chest: add(p.chest, br * 0.014),
    shL: add(p.shL, 0, 0, br * 0.012), shR: add(p.shR, 0, 0, -br * 0.012),
    neck: add(p.neck, Math.sin(t * 0.61 + seed * 1.7) * 0.02 * amt, Math.sin(t * 0.47 + seed) * 0.05 * amt),
    head: add(p.head, 0, 0, Math.sin(t * 0.73 + seed * 2.3) * 0.03 * amt),
  };
}

/** Scalar/vector keyframes for props and cameras: keys [[time, value(s), ease], ...]. */
export function valSeq(keys, lt) {
  const lerp = (a, b, k) => (Array.isArray(a) ? a.map((x, i) => x + (b[i] - x) * k) : a + (b - a) * k);
  if (lt <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, v1, e = 'inOut'] = keys[i], [t0, v0] = keys[i - 1];
    if (lt <= t1) return lerp(v0, v1, EASE[e](clamp01((lt - t0) / Math.max(1e-3, t1 - t0))));
  }
  return keys[keys.length - 1][1];
}

/**
 * The default acting call used by every v2 beat that sets a static pose: react from a neutral base (standing idle,
 * or seated idle when the target is seated) into `p` on the cut, then keep breathing. seed de-syncs characters/beats.
 */
export function act(p, lt, t, { from = null, at = null, dur = 0.26, life = 1, seed = 0 } = {}) {
  const base = from || ((p.drop || 0) <= -0.3 ? seated(POSES.idle) : POSES.idle);
  const start = at ?? 0.04 + ((seed * 37) % 5) * 0.02; // 0.04-0.12 s after the cut, varied so reactions never look stamped
  return alive(react(base, p, lt, { at: start, dur }), t, life, seed);
}
