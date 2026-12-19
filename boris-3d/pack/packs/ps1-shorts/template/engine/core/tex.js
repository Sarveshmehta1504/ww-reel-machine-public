// Procedural PS1 texture library. Everything is painted on small canvases, posterized to a
// 5-bit-per-channel palette with light noise, then sampled NEAREST with no mipmaps.
// Texel density rule: most surfaces target ~64 texels / metre (see docs/STYLE_GUIDE.md §Texel density).
import * as THREE from 'three';
import { RNG, fbm2, noise2 } from './prng.js';

const cache = new Map();

export function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

export function toTex(c, { repeat = true, posterize = 5, keepAlpha = true } = {}) {
  if (posterize) {
    const ctx = c.getContext('2d'); const d = ctx.getImageData(0, 0, c.width, c.height); const p = d.data;
    const lv = (1 << posterize) - 1;
    for (let i = 0; i < p.length; i += 4) {
      p[i] = Math.round(Math.round(p[i] / 255 * lv) / lv * 255);
      p[i + 1] = Math.round(Math.round(p[i + 1] / 255 * lv) / lv * 255);
      p[i + 2] = Math.round(Math.round(p[i + 2] / 255 * lv) / lv * 255);
      if (keepAlpha) p[i + 3] = p[i + 3] > 127 ? 255 : 0;
    }
    ctx.putImageData(d, 0, 0);
  }
  const t = new THREE.CanvasTexture(c);
  t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;
  t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  t.colorSpace = THREE.NoColorSpace;
  t.flipY = true;
  t.needsUpdate = true;
  return t;
}

function memo(key, fn) { if (!cache.has(key)) cache.set(key, fn()); return cache.get(key); }

const hex = (c) => { const v = new THREE.Color(c); return [v.r * 255, v.g * 255, v.b * 255]; };
const rgb = (a) => `rgb(${a[0] | 0},${a[1] | 0},${a[2] | 0})`;
const mixc = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

/** Per-pixel painter: fn(x,y,u,v) -> [r,g,b,a?] in 0..255 */
export function paint(w, h, fn) {
  const c = canvas(w, h), ctx = c.getContext('2d'), d = ctx.createImageData(w, h), p = d.data;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const o = fn(x, y, x / w, y / h); const i = (y * w + x) * 4;
    p[i] = o[0]; p[i + 1] = o[1]; p[i + 2] = o[2]; p[i + 3] = o[3] ?? 255;
  }
  ctx.putImageData(d, 0, 0); return c;
}

// ---------- Surfaces ----------
export const T = {
  /** Flat noisy colour (grime). */
  noise(color = '#888', amt = 0.15, size = 32, seed = 1) {
    return memo(`noise${color}${amt}${size}${seed}`, () => {
      const b = hex(color);
      return toTex(paint(size, size, (x, y) => { const n = (fbm2(x * 0.3 + seed, y * 0.3, 3) - 0.5) * 2 * amt + 1; return b.map((v) => Math.min(255, v * n)); }));
    });
  },

  /** Square floor/wall tiles with grout + grime. cells per texture = n. */
  tiles(a = '#b9c7b0', b = null, grout = '#3a4038', n = 4, size = 64, seed = 3, dirt = 0.25) {
    return memo(`tiles${a}${b}${grout}${n}${size}${seed}${dirt}`, () => {
      const A = hex(a), B = hex(b || a), Gr = hex(grout), r = new RNG(seed); const cell = size / n;
      const shade = Array.from({ length: n * n }, () => 0.9 + r.next() * 0.18);
      return toTex(paint(size, size, (x, y) => {
        const cx = Math.floor(x / cell), cy = Math.floor(y / cell);
        const lx = x - cx * cell, ly = y - cy * cell;
        if (lx < 1 || ly < 1) return Gr;
        const base = (cx + cy) % 2 ? B : A; const g = fbm2(x * 0.15 + seed, y * 0.15, 3);
        const k = shade[cy * n + cx] * (1 - dirt * Math.max(0, g - 0.45) * 2);
        return base.map((v) => Math.min(255, v * k));
      }));
    });
  },

  /** Drop ceiling tile (speckled acoustic tile with a frame). */
  ceiling(seed = 5) {
    return memo(`ceiling${seed}`, () => {
      const r = new RNG(seed);
      return toTex(paint(32, 32, (x, y) => {
        if (x === 0 || y === 0) return [70, 70, 68];
        const s = r.next() < 0.07 ? 0.86 : 1; const g = 175 * s * (0.95 + fbm2(x * 0.3, y * 0.3) * 0.08);
        return [g, g, g * 0.97];
      }));
    });
  },

  /** Wood planks / grain. dir 'h' grains run along U. */
  wood(c1 = '#6b4424', c2 = '#4a2c16', planks = 4, size = 64, seed = 7) {
    return memo(`wood${c1}${c2}${planks}${size}${seed}`, () => {
      const A = hex(c1), B = hex(c2), r = new RNG(seed); const ph = size / planks;
      const offs = Array.from({ length: planks }, () => r.range(0, 100));
      return toTex(paint(size, size, (x, y) => {
        const p = Math.floor(y / ph), ly = y - p * ph; if (ly < 1) return B.map((v) => v * 0.6);
        const g = Math.sin((x * 0.08 + offs[p]) + noise2(x * 0.05 + offs[p], y * 0.4) * 6) * 0.5 + 0.5;
        return mixc(A, B, g * 0.7 + fbm2(x * 0.5, y * 0.2 + offs[p]) * 0.3);
      }));
    });
  },

  /** Brushed / painted metal with scratches. */
  metal(c = '#8a8d92', seed = 11, size = 32, scratch = 0.08) {
    return memo(`metal${c}${seed}${size}${scratch}`, () => {
      const A = hex(c), r = new RNG(seed);
      return toTex(paint(size, size, (x, y) => {
        const k = 0.9 + noise2(x * 0.1, y * 2.5 + seed) * 0.15 + (r.next() < scratch ? 0.15 : 0);
        return A.map((v) => Math.min(255, v * k));
      }));
    });
  },

  /** Concrete / asphalt. */
  concrete(c = '#6f6d69', seed = 13, size = 64, stains = 0.3) {
    return memo(`conc${c}${seed}${size}${stains}`, () => {
      const A = hex(c);
      return toTex(paint(size, size, (x, y) => {
        const n = fbm2(x * 0.2 + seed, y * 0.2, 4), s = fbm2(x * 0.04, y * 0.04 + seed, 3);
        const k = 0.85 + n * 0.3 - Math.max(0, s - 0.55) * stains * 2;
        return A.map((v) => Math.min(255, v * k));
      }));
    });
  },

  /** Grass / ground with small flowers optional. */
  grass(c1 = '#3f6b2a', c2 = '#6b8f3a', size = 64, seed = 17, dirt = 0.2) {
    return memo(`grass${c1}${c2}${size}${seed}${dirt}`, () => {
      const A = hex(c1), B = hex(c2), D = hex('#6a5a3c');
      return toTex(paint(size, size, (x, y) => {
        const n = fbm2(x * 0.25 + seed, y * 0.25, 3), m = noise2(x * 0.9, y * 0.9 + seed);
        let col = mixc(A, B, n * 0.8 + m * 0.4 - 0.2);
        if (fbm2(x * 0.06, y * 0.06 + seed * 3, 3) < dirt + 0.28) col = mixc(col, D, 0.6);
        return col;
      }));
    });
  },

  /** Tree bark: vertical streaks. birch=true gives white bark with black dashes. */
  bark(birch = false, seed = 19) {
    return memo(`bark${birch}${seed}`, () => {
      const r = new RNG(seed);
      const marks = Array.from({ length: 14 }, () => [r.int(0, 15), r.int(0, 63), r.int(2, 6)]);
      return toTex(paint(16, 64, (x, y) => {
        if (birch) {
          for (const [mx, my, ml] of marks) if (Math.abs(y - my) < 1 && ((x - mx + 16) % 16) < ml) return [30, 28, 26];
          const g = 215 + noise2(x * 0.5, y * 0.2) * 30; return [g, g, g * 0.96];
        }
        const n = noise2(x * 0.9, y * 0.12 + seed) * 0.6 + noise2(x * 2, y * 0.5) * 0.4;
        const k = 0.55 + n * 0.6; return [96 * k, 70 * k, 50 * k];
      }));
    });
  },

  /** Foliage clump with alpha cut-out. */
  leaves(c1 = '#2e5a1e', c2 = '#6f9a3a', seed = 23, size = 64, density = 0.62) {
    return memo(`leaves${c1}${c2}${seed}${size}${density}`, () => {
      const A = hex(c1), B = hex(c2), r = new RNG(seed);
      const c = canvas(size, size), ctx = c.getContext('2d');
      for (let i = 0; i < size * 7; i++) {
        const x = r.range(0, size), y = r.range(0, size), dx = x / size - 0.5, dy = y / size - 0.5;
        if (Math.sqrt(dx * dx + dy * dy) > 0.5 * (0.8 + r.next() * 0.25)) continue;
        if (r.next() > density + 0.3) continue;
        const t = Math.min(1, Math.max(0, 0.9 - y / size + r.range(-0.3, 0.3)));
        ctx.fillStyle = rgb(mixc(A, B, t)); const s = r.range(2, 5);
        ctx.fillRect(x - s / 2, y - s / 2, s, s * 0.7);
      }
      return toTex(c, { repeat: false });
    });
  },

  /** Generic label / sign made of text on a solid colour. For fictional brands only. */
  label({ w = 64, h = 32, bg = '#c22', fg = '#fff', text = 'COLA', font = 'bold 14px sans-serif', y = null, stripe = null, border = null, key = null } = {}) {
    return memo(key || `label${w}${h}${bg}${fg}${text}${font}${stripe}${border}`, () => {
      const c = canvas(w, h), ctx = c.getContext('2d');
      ctx.fillStyle = bg; ctx.fillRect(0, 0, w, h);
      if (stripe) { ctx.fillStyle = stripe.color; ctx.fillRect(0, stripe.y, w, stripe.h); }
      if (border) { ctx.strokeStyle = border; ctx.lineWidth = 2; ctx.strokeRect(1, 1, w - 2, h - 2); }
      ctx.fillStyle = fg; ctx.font = font; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(text, w / 2, y ?? h / 2);
      return toTex(c, { repeat: false });
    });
  },

  /** Custom canvas drawing → texture. draw(ctx,w,h). */
  draw(key, w, h, draw, opts = {}) {
    return memo(`draw:${key}`, () => { const c = canvas(w, h); draw(c.getContext('2d'), w, h); return toTex(c, opts); });
  },

  /** Soft round blob used for fake shadows and glows (NOT posterized so edges stay soft-ish). */
  blob(key = 'blob', inner = 0.0, hard = false) {
    return memo(`blob${key}${inner}${hard}`, () => {
      const s = 32; const c = paint(s, s, (x, y) => {
        const dx = (x + 0.5) / s - 0.5, dy = (y + 0.5) / s - 0.5, d = Math.sqrt(dx * dx + dy * dy) * 2;
        let a = 1 - Math.max(0, (d - inner) / (1 - inner)); a = Math.max(0, Math.min(1, a));
        if (hard) a = a > 0.5 ? 1 : 0; else a = a * a * (3 - 2 * a); return [255, 255, 255, a * 255];
      });
      const t = toTex(c, { repeat: false, posterize: 0, keepAlpha: false });
      return t;
    });
  },

  /** Low-res "matcap" environment used for chrome/aluminium shine. */
  envSoftbox(key = 'studio', top = '#ffffff', mid = '#6d6f78', bottom = '#1a1a1e', hot = '#fff7e0') {
    return memo(`env${key}`, () => {
      const T1 = hex(top), M = hex(mid), B = hex(bottom), H = hex(hot);
      return toTex(paint(32, 32, (x, y) => {
        const u = x / 31 * 2 - 1, v = y / 31 * 2 - 1; // v=-1 top in canvas space (flipY on)
        let c = v < 0 ? mixc(M, T1, Math.min(1, -v * 1.3)) : mixc(M, B, Math.min(1, v * 1.4));
        const hx = u + 0.35, hy = v + 0.45; if (hx * hx * 2 + hy * hy * 6 < 0.08) c = H;
        if (Math.abs(u - 0.5) < 0.06 && v < 0.3) c = mixc(c, T1, 0.6);
        return c;
      }), { repeat: false, posterize: 5 });
    });
  },
};

export function clearTexCache() { cache.clear(); }

/** Animated canvas texture (screens, displays). draw(ctx,w,h,t) is called by .update(t). */
export function liveTex(w, h, draw) {
  const c = canvas(w, h), ctx = c.getContext('2d'); const t = toTex(c, { repeat: false, posterize: 0 });
  let last = null;
  return { tex: t, ctx, update(time) { if (time === last) return; last = time; ctx.clearRect(0, 0, w, h); draw(ctx, w, h, time); t.needsUpdate = true; } };
}
