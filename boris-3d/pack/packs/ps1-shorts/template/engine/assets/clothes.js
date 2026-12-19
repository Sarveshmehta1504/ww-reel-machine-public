// Clothing textures v2: baked folds, seams and shading per body part (the reference look: garments read through painted
// creases and gradients, not geometry). All original, procedural, posterised like the rest of the kit.
// UV conventions: torsoPrism front face = image as seen from the front (u -> viewer's right); limb() cylinders:
// u = 0 at the FRONT (+z), 0.25 / 0.75 at the sides, v = 1 at the top (canvas row 0).
import * as THREE from 'three';
import { canvas, toTex } from '../core/tex.js';
import { RNG } from '../core/prng.js';

const cache = new Map();
const col = (hex) => new THREE.Color(hex);
const rgb = (c, k = 1, a = 1) => `rgba(${Math.min(255, c.r * 255 * k) | 0},${Math.min(255, c.g * 255 * k) | 0},${Math.min(255, c.b * 255 * k) | 0},${a})`;
function make(key, w, h, paint, { repeat = false } = {}) {
  if (cache.has(key)) return cache.get(key);
  const c = canvas(w, h), x = c.getContext('2d'); paint(x, w, h, new RNG([...key].reduce((a, ch) => a * 31 + ch.charCodeAt(0), 7) >>> 0));
  const t = toTex(c, { repeat, posterize: 5 }); cache.set(key, t); return t;
}
function fabric(x, w, h, base, r, { weave = 0.06, pattern = null } = {}) {
  x.fillStyle = rgb(base); x.fillRect(0, 0, w, h);
  for (let i = 0; i < w * h * 0.07; i++) { x.fillStyle = rgb(base, 1 + (r.next() - 0.5) * weave * 2); x.fillRect(r.int(0, w - 1), r.int(0, h - 1), 2, 1); }
  if (pattern === 'jeans') { x.fillStyle = 'rgba(255,255,255,0.06)'; for (let i = -h; i < w; i += 3) { x.save(); x.translate(i, 0); x.fillRect(0, 0, 1, h); x.restore(); } }
  if (pattern === 'stripes') { x.fillStyle = 'rgba(255,255,255,0.75)'; for (let y = 3; y < h; y += 8) x.fillRect(0, y, w, 3); }
  if (pattern === 'plaid') { x.fillStyle = 'rgba(0,0,0,0.22)'; for (let i = 0; i < Math.max(w, h); i += 12) { x.fillRect(i, 0, 4, h); x.fillRect(0, i, w, 4); } x.fillStyle = 'rgba(255,255,255,0.12)'; for (let i = 6; i < Math.max(w, h); i += 12) { x.fillRect(i, 0, 1, h); x.fillRect(0, i, w, 1); } }
}
const vgrad = (x, w, h, y0, y1, c, a0, a1) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, c.replace(/[\d.]+\)$/, `${a0})`)); g.addColorStop(1, c.replace(/[\d.]+\)$/, `${a1})`)); x.fillStyle = g; x.fillRect(0, y0, w, y1 - y0); };
const hgrad = (x, w, h, x0, x1, c, a0, a1) => { const g = x.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, c.replace(/[\d.]+\)$/, `${a0})`)); g.addColorStop(1, c.replace(/[\d.]+\)$/, `${a1})`)); x.fillStyle = g; x.fillRect(x0, 0, x1 - x0, h); };
const crease = (x, x0, y0, x1, y1, c, wdt = 1) => { x.strokeStyle = c; x.lineWidth = wdt; x.beginPath(); x.moveTo(x0, y0); x.quadraticCurveTo((x0 + x1) / 2 + (y1 - y0) * 0.15, (y0 + y1) / 2, x1, y1); x.stroke(); };
const SH = 'rgba(0,0,0,1)', HI = 'rgba(255,255,255,1)';

/** Chest front (neckline / lapels / open jacket V). 64x96. */
export function chestFront(o) {
  const key = `chest|${o.shirt}|${o.jacket}|${o.pattern}|${o.buttons}|${o.logo}|${o.female}`;
  return make(key, 64, 96, (x, w, h, r) => {
    const sc = col(o.shirt); fabric(x, w, h, sc, r, { pattern: o.pattern });
    // tee neckline: ribbed collar + shadow under it
    x.fillStyle = rgb(sc, 0.72); x.beginPath(); x.ellipse(32, 0, 13, 9, 0, 0, Math.PI); x.fill(); x.fillStyle = rgb(sc, 1.05); x.beginPath(); x.ellipse(32, 0, 10, 6, 0, 0, Math.PI); x.fill();
    vgrad(x, w, h, 8, 16, SH.replace('1)', '0.25)'), 0.25, 0);
    if (o.buttons && !o.jacket) { x.fillStyle = rgb(sc, 0.85); x.fillRect(30, 8, 4, h - 8); x.fillStyle = 'rgba(255,255,255,0.8)'; for (let y = 16; y < h; y += 16) x.fillRect(31, y, 2, 2); }
    if (o.logo) { x.fillStyle = o.logo; x.fillRect(24, 30, 16, 12); x.fillStyle = 'rgba(255,255,255,0.6)'; x.fillRect(26, 34, 12, 2); }
    // chest folds / bust shading
    crease(x, 18, 58, 28, 78, SH.replace('1)', '0.12)'), 2); crease(x, 46, 58, 36, 80, SH.replace('1)', '0.12)'), 2);
    if (o.jacket) {
      const jc = col(o.jacket);
      // panels: inner edge runs from the collar (x 21 / 43 at top) down to (24 / 40) - an open jacket V
      for (const s of [-1, 1]) {
        x.fillStyle = rgb(jc); x.beginPath(); const outer = s < 0 ? 0 : w, inTop = s < 0 ? 21 : 43, inBot = s < 0 ? 24 : 40;
        x.moveTo(outer, 0); x.lineTo(inTop, 0); x.lineTo(inBot, h); x.lineTo(outer, h); x.closePath(); x.fill();
        // lapel: darker folded-back triangle along the inner edge, top 45%
        const inMid = inTop + (inBot - inTop) * 0.46;
        x.fillStyle = rgb(jc, 0.8); x.beginPath(); x.moveTo(inTop, 0); x.lineTo(inTop + s * 13, 0); x.lineTo(inMid + s * 3, h * 0.46); x.lineTo(inMid, h * 0.46); x.closePath(); x.fill();
        x.strokeStyle = rgb(jc, 0.55); x.lineWidth = 1; x.beginPath(); x.moveTo(inTop + s * 13, 0); x.lineTo(inMid + s * 3, h * 0.46); x.stroke(); // lapel crease
        x.strokeStyle = rgb(jc, 0.45); x.beginPath(); x.moveTo(inTop, 0); x.lineTo(inBot, h); x.stroke(); // front edge
        crease(x, outer + s * -6, 30, outer + s * -14, 70, SH.replace('1)', '0.14)'), 2); // side folds
      }
      hgrad(x, w, h, 0, 10, SH.replace('1)', '0.3)'), 0.3, 0); hgrad(x, w, h, w - 10, w, SH.replace('1)', '0.3)'), 0, 0.3);
      vgrad(x, w, h, 0, 14, HI.replace('1)', '0.12)'), 0.12, 0); // shoulder highlight
    } else { hgrad(x, w, h, 0, 12, SH.replace('1)', '0.22)'), 0.22, 0); hgrad(x, w, h, w - 12, w, SH.replace('1)', '0.22)'), 0, 0.22); }
  });
}

/** Belly front (pockets / hem). 64x64. */
export function bellyFront(o) {
  const key = `belly|${o.shirt}|${o.jacket}|${o.pattern}|${o.buttons}`;
  return make(key, 64, 64, (x, w, h, r) => {
    const sc = col(o.shirt); fabric(x, w, h, sc, r, { pattern: o.pattern });
    if (o.buttons && !o.jacket) { x.fillStyle = rgb(sc, 0.85); x.fillRect(30, 0, 4, h); x.fillStyle = 'rgba(255,255,255,0.8)'; for (let y = 8; y < h; y += 16) x.fillRect(31, y, 2, 2); }
    for (const y of [22, 38]) crease(x, 26, y, 38, y + 3, SH.replace('1)', '0.1)'), 1); // shirt waist wrinkles
    if (o.jacket) {
      const jc = col(o.jacket);
      for (const s of [-1, 1]) {
        const outer = s < 0 ? 0 : w, inner = s < 0 ? 24 : 40;
        x.fillStyle = rgb(jc); x.fillRect(Math.min(outer, inner), 0, Math.abs(inner - outer), h);
        x.strokeStyle = rgb(jc, 0.45); x.lineWidth = 1; x.beginPath(); x.moveTo(inner, 0); x.lineTo(inner, h); x.stroke();
        const px0 = s < 0 ? 5 : 43; x.fillStyle = rgb(jc, 0.78); x.fillRect(px0, 30, 16, 4); x.fillStyle = rgb(jc, 0.6); x.fillRect(px0, 34, 16, 1); // pocket flap
        crease(x, outer + s * -4, 4, outer + s * -10, 26, SH.replace('1)', '0.14)'), 2);
      }
      x.fillStyle = rgb(jc, 0.72); x.fillRect(0, h - 5, 24, 5); x.fillRect(40, h - 5, 24, 5); // hem band
      hgrad(x, w, h, 0, 8, SH.replace('1)', '0.3)'), 0.3, 0); hgrad(x, w, h, w - 8, w, SH.replace('1)', '0.3)'), 0, 0.3);
    } else { x.fillStyle = rgb(sc, 0.8); x.fillRect(0, h - 4, w, 4); hgrad(x, w, h, 0, 10, SH.replace('1)', '0.22)'), 0.22, 0); hgrad(x, w, h, w - 10, w, SH.replace('1)', '0.22)'), 0, 0.22); }
    vgrad(x, w, h, h - 18, h, SH.replace('1)', '0.2)'), 0, 0.2);
  });
}

/** Torso sides/back (garment colour, seams, bottom shading). 32x32, used per prism side segment. */
export function torsoSide(color, key = '') {
  return make(`tside|${color}|${key}`, 32, 32, (x, w, h, r) => { const c = col(color); fabric(x, w, h, c, r); vgrad(x, w, h, 16, h, SH.replace('1)', '0.25)'), 0, 0.25); crease(x, 8, 6, 12, 26, SH.replace('1)', '0.1)'), 1); });
}

/** Pelvis front: belt, buckle, fly, front pockets. 64x48. */
export function pelvisFront(o) {
  return make(`pelvis|${o.pants}|${o.denim}|${o.belt}`, 64, 48, (x, w, h, r) => {
    const pc = col(o.pants); fabric(x, w, h, pc, r, { pattern: o.denim === false ? null : 'jeans' });
    x.fillStyle = '#2a1a10'; x.fillRect(0, 0, w, 7); x.fillStyle = '#c8a040'; x.fillRect(29, 1, 6, 5); x.fillStyle = '#2a1a10'; x.fillRect(31, 2, 2, 3); // belt + buckle
    x.strokeStyle = rgb(pc, 0.55); x.lineWidth = 1; x.beginPath(); x.moveTo(32, 7); x.lineTo(32, 30); x.quadraticCurveTo(32, 36, 27, 38); x.stroke(); // fly
    for (const s of [-1, 1]) { x.beginPath(); x.moveTo(32 + s * 26, 8); x.quadraticCurveTo(32 + s * 18, 12, 32 + s * 14, 8); x.stroke(); } // pocket curves
    if (o.denim !== false) { x.strokeStyle = 'rgba(200,150,60,0.6)'; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(32 + s * 25, 10); x.quadraticCurveTo(32 + s * 18, 14, 32 + s * 14, 10); x.stroke(); } }
    crease(x, 22, 30, 30, 44, SH.replace('1)', '0.15)'), 2); crease(x, 42, 30, 34, 44, SH.replace('1)', '0.15)'), 2);
  });
}

/** Sleeve textures. part: 'upper' (elbow creases at the bottom) | 'lower' (creases at the top, cuff at the bottom). 32x64. */
export function sleeve(color, part, { cuff = true, key = '', skin = '#d69a72' } = {}) {
  return make(`sleeve|${color}|${part}|${cuff}|${key}|${skin}`, 32, 64, (x, w, h, r) => {
    const c = col(color); fabric(x, w, h, c, r);
    if (part === 'short') { const k = col(skin); x.fillStyle = rgb(k); x.fillRect(0, 34, w, h - 34); x.fillStyle = rgb(c, 0.75); x.fillRect(0, 30, w, 4); vgrad(x, w, h, 34, 40, SH.replace('1)', '0.25)'), 0.25, 0); crease(x, 3, 12, 11, 20, SH.replace('1)', '0.15)'), 1); return; } // tee: hem at 47%, bare arm below
    hgrad(x, w, h, 10, 16, SH.replace('1)', '0.18)'), 0, 0.18); hgrad(x, w, h, 16, 22, SH.replace('1)', '0.18)'), 0.18, 0); // back seam darkening (u 0.5 = back)
    const sh = SH.replace('1)', '0.2)');
    if (part === 'upper') { vgrad(x, w, h, 0, 8, HI.replace('1)', '0.1)'), 0.1, 0); crease(x, 2, 50, 10, 56, sh, 2); crease(x, 24, 52, 30, 58, sh, 2); crease(x, 4, 58, 9, 62, sh, 1); }
    else { crease(x, 3, 4, 10, 10, sh, 2); crease(x, 23, 5, 29, 11, sh, 2); if (cuff) { x.fillStyle = rgb(c, 0.72); x.fillRect(0, h - 7, w, 7); x.fillStyle = rgb(c, 0.55); x.fillRect(0, h - 8, w, 1); } }
  });
}

/** Trouser legs. part: 'thigh' (pocket seam top, knee creases bottom) | 'shin' (knee creases top, hem bottom). 32x64. */
export function trouser(color, part, { denim = true, key = '' } = {}) {
  return make(`trouser|${color}|${part}|${denim}|${key}`, 32, 64, (x, w, h, r) => {
    const c = col(color); fabric(x, w, h, c, r, { pattern: denim ? 'jeans' : null });
    x.strokeStyle = rgb(c, 0.6); x.lineWidth = 1; for (const u of [8, 24]) { x.beginPath(); x.moveTo(u, 0); x.lineTo(u, h); x.stroke(); } // side seams (u 0.25 / 0.75)
    if (denim) { x.strokeStyle = 'rgba(200,150,60,0.55)'; for (const u of [9, 23]) { x.beginPath(); x.moveTo(u, 0); x.lineTo(u, h); x.stroke(); } }
    x.fillStyle = rgb(c, 1.12, 1); x.fillRect(0, 0, 1, h); x.fillRect(w - 1, 0, 1, h); // front crease highlight (u = 0)
    hgrad(x, w, h, 12, 16, SH.replace('1)', '0.16)'), 0, 0.16); hgrad(x, w, h, 16, 20, SH.replace('1)', '0.16)'), 0.16, 0); // inner/back shade
    const sh = SH.replace('1)', '0.22)');
    if (part === 'thigh') { crease(x, 26, 54, 31, 60, sh, 2); crease(x, 1, 54, 6, 60, sh, 2); vgrad(x, w, h, 0, 10, SH.replace('1)', '0.12)'), 0.12, 0); }
    else { crease(x, 27, 3, 31, 9, sh, 2); crease(x, 1, 4, 5, 10, sh, 2); x.fillStyle = rgb(c, 0.7); x.fillRect(0, h - 5, w, 5); crease(x, 0, h - 10, 12, h - 7, sh, 1); }
  });
}

/** Hands: palm (subtle shading) and fingers (separations + knuckle crease). 16x16. */
export function handTex(skin, part) {
  return make(`hand|${skin}|${part}`, 16, 16, (x, w, h, r) => {
    const c = col(skin).multiplyScalar(0.9); x.fillStyle = rgb(c); x.fillRect(0, 0, w, h); x.fillStyle = rgb(c, 0.85); x.fillRect(0, 0, 1, h); x.fillRect(w - 1, 0, 1, h);
    if (part === 'fingers') { x.fillStyle = rgb(c, 0.72); for (const u of [4, 8, 12]) x.fillRect(u, 3, 1, h - 3); x.fillStyle = rgb(c, 0.8); x.fillRect(0, 2, w, 1); x.fillStyle = rgb(c, 1.08); for (const u of [1, 5, 9, 13]) x.fillRect(u, h - 3, 2, 2); }
    else { x.fillStyle = rgb(c, 0.85); x.fillRect(0, h - 3, w, 3); x.fillStyle = rgb(c, 0.9); x.fillRect(0, 0, 2, h); x.fillRect(w - 2, 0, 2, h); }
  });
}

/** Shoe upper top face with laces / tongue. 16x32. */
export function shoeTop(color, key = '') {
  return make(`shoetop|${color}|${key}`, 16, 32, (x, w, h, r) => {
    const c = col(color); x.fillStyle = rgb(c); x.fillRect(0, 0, w, h); x.fillStyle = rgb(c, 0.75); x.fillRect(5, 4, 6, 18);
    x.fillStyle = c.getHSL({}).l > 0.6 ? '#9a9a9a' : '#e8e4dc'; for (let y = 6; y < 22; y += 4) x.fillRect(4, y, 8, 1);
    x.fillStyle = rgb(c, 1.15); x.fillRect(2, 24, 12, 6);
  });
}
