// Geometry helpers. Two rules enforced here (see docs/FAILURES.md F-001, F-002):
//  1. Big faces are SUBDIVIDED (maxEdge) so affine texture warping stays a subtle wobble, not a tear.
//  2. UVs are WORLD-SCALED (metres per texture repeat) so texel density is consistent across props.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { ps1 } from './material.js';

/** Box-project UVs from local position by dominant normal axis. mpr = metres per repeat. */
export function worldUV(g, mpr = 1, offset = [0, 0]) {
  const p = g.attributes.position, n = g.attributes.normal; const uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), nx = n.getX(i), ny = n.getY(i), nz = n.getZ(i);
    const ax = Math.abs(nx), ay = Math.abs(ny), az = Math.abs(nz); let u, v;
    if (ax >= ay && ax >= az) { u = nx > 0 ? -z : z; v = y; }
    else if (ay >= az) { u = x; v = ny > 0 ? -z : z; }
    else { u = nz > 0 ? x : -x; v = y; }
    uv[i * 2] = u / mpr + offset[0]; uv[i * 2 + 1] = v / mpr + offset[1];
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return g;
}

const seg = (len, maxEdge) => Math.max(1, Math.ceil(len / maxEdge));

/** Box with world UVs, subdivided. Origin at bottom-centre when base=true. */
export function box(w, h, d, { mpr = 1, maxEdge = 0.5, base = false, uvOffset } = {}) {
  const g = new THREE.BoxGeometry(w, h, d, seg(w, maxEdge), seg(h, maxEdge), seg(d, maxEdge));
  if (base) g.translate(0, h / 2, 0);
  return worldUV(g, mpr, uvOffset);
}

/** Horizontal plane (floor) subdivided, facing +Y. */
export function plane(w, d, { mpr = 1, maxEdge = 0.5 } = {}) {
  const g = new THREE.PlaneGeometry(w, d, seg(w, maxEdge), seg(d, maxEdge)); g.rotateX(-Math.PI / 2);
  return worldUV(g, mpr);
}

/** Vertical plane facing +Z (wall), origin bottom-centre. */
export function wallPlane(w, h, { mpr = 1, maxEdge = 0.5 } = {}) {
  const g = new THREE.PlaneGeometry(w, h, seg(w, maxEdge), seg(h, maxEdge)); g.translate(0, h / 2, 0);
  return worldUV(g, mpr);
}

/** Cylinder with proper wrap UVs (u around, v up in metres). */
export function cyl(rTop, rBot, h, radial = 10, { mpr = null, capped = true, base = true, heightSegs = null } = {}) {
  const g = new THREE.CylinderGeometry(rTop, rBot, h, radial, heightSegs ?? Math.max(1, Math.ceil(h / 0.75)), !capped);
  if (base) g.translate(0, h / 2, 0);
  if (mpr) { const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, uv.getY(i) * h / mpr); }
  return g;
}

/** Lathe from [[r,y],...] profile; uv v = y normalised. */
export function lathe(profile, radial = 12) {
  return new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(r, y)), radial);
}

export function merge(geos) { return mergeGeometries(geos.map((g) => (g.index ? g.toNonIndexed() : g)), false); }

/** Mesh shortcut. */
export function mesh(geo, mat, { x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1, name, cast = true } = {}) {
  const m = new THREE.Mesh(geo, mat.isMaterial ? mat : ps1(mat));
  m.position.set(x, y, z); m.rotation.set(rx, ry, rz); if (s !== 1) m.scale.setScalar(s);
  if (name) m.name = name;
  return m;
}

/** Vertex-colour ambient occlusion by height (cheap, reads as grounded contact shading). */
export function heightAO(g, { y0 = 0, y1 = 0.4, min = 0.55, tint = [1, 1, 1] } = {}) {
  const p = g.attributes.position; const c = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) {
    const t = Math.min(1, Math.max(0, (p.getY(i) - y0) / (y1 - y0))); const k = min + (1 - min) * t;
    c[i * 3] = k * tint[0]; c[i * 3 + 1] = k * tint[1]; c[i * 3 + 2] = k * tint[2];
  }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g;
}

/** Fill vertex colour with a constant (so merged geos with/without AO share the attribute). */
export function vcolor(g, rgb = [1, 1, 1]) {
  const n = g.attributes.position.count, c = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { c[i * 3] = rgb[0]; c[i * 3 + 1] = rgb[1]; c[i * 3 + 2] = rgb[2]; }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g;
}

/**
 * World-space text plane (for words floating in 3D). height h metres; width follows the text.
 * Crisp: texture is drawn at 2x then posterised with binary alpha. Faces +Z.
 */
const _txtCache = new Map();
export function textPlane(str, { h = 0.3, color = '#ffffff', bg = null, font = 'VT323', px = 32, pad = 4, emissive = true, outline = '#000' } = {}) {
  const key = [str, color, bg, font, px, pad, outline].join('|');
  let tex = _txtCache.get(key), aspect;
  const c = document.createElement('canvas'); const ctx = c.getContext('2d'); ctx.font = `${px}px "${font}"`;
  const w = Math.ceil(ctx.measureText(str).width) + pad * 2, hh = px + pad * 2; aspect = w / hh;
  if (!tex) {
    c.width = w; c.height = hh; const g = c.getContext('2d'); g.font = `${px}px "${font}"`; g.textBaseline = 'middle';
    if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, hh); }
    if (outline) { g.fillStyle = outline; for (const [dx, dy] of [[-2, 0], [2, 0], [0, -2], [0, 2]]) g.fillText(str, pad + dx, hh / 2 + dy); }
    g.fillStyle = color; g.fillText(str, pad, hh / 2);
    const d = g.getImageData(0, 0, w, hh); for (let i = 3; i < d.data.length; i += 4) d.data[i] = d.data[i] > 110 ? 255 : 0; g.putImageData(d, 0, 0);
    tex = new THREE.CanvasTexture(c); tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false; tex.colorSpace = THREE.NoColorSpace;
    _txtCache.set(key, tex);
  }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(h * aspect, h), ps1({ map: tex, lit: !emissive, alphaTest: 0.5, side: THREE.DoubleSide, emFog: 0.6, affine: 0 }));
  m.name = 'text:' + str; m.userData.noCollide = true; m.userData.width = h * aspect;
  return m;
}

/** Wireframe overlay of a geometry's triangle edges (unlit, fog-free). */
export function wire(geo, color = 0x7dffb0, opacity = 1) {
  const w = new THREE.LineSegments(new THREE.WireframeGeometry(geo), new THREE.LineBasicMaterial({ color, transparent: opacity < 1, opacity, depthTest: true }));
  w.name = 'wire'; w.userData.noCollide = true; return w;
}

/** Bounding box of object in world space (cached-free helper). */
export function bbox(obj) { obj.updateWorldMatrix(true, true); return new THREE.Box3().setFromObject(obj); }

/** Put obj so its bbox bottom sits at y (on a surface). Returns obj. */
export function sitOn(obj, y = 0) { const b = bbox(obj); obj.position.y += y - b.min.y; obj.updateWorldMatrix(true, true); return obj; }

/**
 * PS1-style blob contact shadow: a soft dark quad lying just above the support surface.
 * Every grounded prop should get one (docs/STYLE_GUIDE.md §Grounding). Not a collider.
 */
import { T } from './tex.js';
/** Make a material safe to lie on another surface. Vertex snapping shifts depth planes by up to
 *  half a pixel, which is more than a few mm at distance, so decals need polygonOffset (F-004). */
export function decal(m, factor = -2, units = -8) { m.polygonOffset = true; m.polygonOffsetFactor = factor; m.polygonOffsetUnits = units; return m; }
export function blobShadow(w, d, { strength = 0.55, y = 0.012, color = 0x000000, inner = 0.45 } = {}) {
  const g = new THREE.PlaneGeometry(w, d); g.rotateX(-Math.PI / 2);
  const m = decal(ps1({ map: T.blob('shadow', inner), color, transparent: true, opacity: strength, lit: false, fog: true, depthWrite: false, affine: 0 }));
  const s = new THREE.Mesh(g, m); s.position.y = y; s.name = 'blob_shadow'; s.userData.noCollide = true; s.renderOrder = -1; return s;
}
