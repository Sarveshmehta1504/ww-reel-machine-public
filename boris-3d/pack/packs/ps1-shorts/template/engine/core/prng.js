// Deterministic randomness + noise. NEVER use Math.random in scenes (see docs/FAILURES.md F-003).
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export class RNG {
  constructor(seed = 1) { this.r = mulberry32(seed); }
  next() { return this.r(); }
  range(a, b) { return a + (b - a) * this.r(); }
  int(a, b) { return Math.floor(this.range(a, b + 1)); }
  pick(arr) { return arr[Math.floor(this.r() * arr.length)]; }
  chance(p) { return this.r() < p; }
  sign() { return this.r() < 0.5 ? -1 : 1; }
  gauss() { let u = 0, v = 0; while (!u) u = this.r(); while (!v) v = this.r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
}

export function hash1(n) { const s = Math.sin(n * 127.1) * 43758.5453123; return s - Math.floor(s); }
export function hash2(x, y) { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123; return s - Math.floor(s); }

const fade = (t) => t * t * (3 - 2 * t);
export function noise1(x) { const i = Math.floor(x), f = x - i; return hash1(i) + (hash1(i + 1) - hash1(i)) * fade(f); }
export function noise2(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y), fx = fade(x - ix), fy = fade(y - iy);
  const a = hash2(ix, iy), b = hash2(ix + 1, iy), c = hash2(ix, iy + 1), d = hash2(ix + 1, iy + 1);
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
}
export function fbm2(x, y, oct = 4) { let v = 0, amp = 0.5, f = 1, n = 0; for (let i = 0; i < oct; i++) { v += amp * noise2(x * f, y * f); n += amp; amp *= 0.5; f *= 2; } return v / n; }
export function fbm1(x, oct = 3) { let v = 0, amp = 0.5, f = 1, n = 0; for (let i = 0; i < oct; i++) { v += amp * noise1(x * f); n += amp; amp *= 0.5; f *= 2; } return v / n; }

// Poisson-disk scatter in a rect with rejection predicate. Deterministic.
export function poisson(rng, w, h, minDist, maxTries = 30, reject = null) {
  const cell = minDist / Math.SQRT2, gw = Math.ceil(w / cell), gh = Math.ceil(h / cell);
  const grid = new Array(gw * gh).fill(-1), pts = [], active = [];
  const add = (p) => { pts.push(p); active.push(p); grid[Math.floor(p[1] / cell) * gw + Math.floor(p[0] / cell)] = pts.length - 1; };
  let first = null;
  for (let i = 0; i < 100 && !first; i++) { const p = [rng.range(0, w), rng.range(0, h)]; if (!reject || !reject(p[0], p[1])) first = p; }
  if (!first) return pts;
  add(first);
  while (active.length) {
    const idx = Math.floor(rng.next() * active.length), s = active[idx]; let found = false;
    for (let k = 0; k < maxTries; k++) {
      const a = rng.range(0, Math.PI * 2), r = rng.range(minDist, 2 * minDist);
      const p = [s[0] + Math.cos(a) * r, s[1] + Math.sin(a) * r];
      if (p[0] < 0 || p[1] < 0 || p[0] >= w || p[1] >= h) continue;
      if (reject && reject(p[0], p[1])) continue;
      const gx = Math.floor(p[0] / cell), gy = Math.floor(p[1] / cell); let ok = true;
      for (let y = Math.max(0, gy - 2); y <= Math.min(gh - 1, gy + 2) && ok; y++)
        for (let x = Math.max(0, gx - 2); x <= Math.min(gw - 1, gx + 2); x++) {
          const j = grid[y * gw + x]; if (j >= 0) { const q = pts[j]; if ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 < minDist * minDist) { ok = false; break; } }
        }
      if (ok) { add(p); found = true; break; }
    }
    if (!found) active.splice(idx, 1);
  }
  return pts;
}
