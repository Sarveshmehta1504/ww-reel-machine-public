import * as THREE from 'three';
export { THREE };
THREE.ColorManagement.enabled = false;

export const OUT_W = 1920, OUT_H = 1080;
export const RW = 960, RH = 540;

// ---------------------------------------------------------------- utilities
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ss = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
export const smoother = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const range = (t, a, b) => clamp((t - a) / (b - a));
export const easeOutBack = (t, s = 1.7) => { t = clamp(t); const u = t - 1; return 1 + u * u * ((s + 1) * u + s); };
export const easeOutCubic = (t) => { t = clamp(t); return 1 - Math.pow(1 - t, 3); };
export const easeInCubic = (t) => { t = clamp(t); return t * t * t; };
export const easeOutElastic = (t) => { t = clamp(t); if (t === 0 || t === 1) return t; return Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * (2 * Math.PI) / 3) + 1; };
export const pop = (t, a, d = 0.35) => easeOutBack(range(t, a, a + d), 2.2);
export function rng(seed) {
  let a = seed >>> 0;
  return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export const hash = (n) => { const r = rng(n * 7919 + 13); return r(); };

// ---------------------------------------------------------------- global lighting uniforms
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const C = (c = 0) => new THREE.Color(c);
export const G = {
  uAmb: { value: C(0x303030) },
  uSky: { value: C(0x202020) },
  uGround: { value: C(0x101010) },
  uDirDir: { value: [V(-0.4, -1, -0.3).normalize(), V(0.5, -0.3, 0.8).normalize()] },
  uDirCol: { value: [C(0x808080), C(0x202020)] },
  uPtPos: { value: [V(), V(), V(), V(), V(), V()] },
  uPtCol: { value: [C(0), C(0), C(0), C(0), C(0), C(0)] },
  uPtRange: { value: [1, 1, 1, 1, 1, 1] },
  uSnap: { value: new THREE.Vector2(RW / 2, RH / 2) },
  uFogCol: { value: C(0x000000) },
  uFogNear: { value: 20 },
  uFogFar: { value: 60 },
};

export function setLights(o) {
  G.uAmb.value.set(o.amb ?? 0x303030);
  G.uSky.value.set(o.sky ?? 0x000000);
  G.uGround.value.set(o.ground ?? 0x000000);
  const d = o.dirs || [];
  for (let i = 0; i < 2; i++) {
    if (d[i]) { G.uDirDir.value[i].set(...d[i].dir).normalize(); G.uDirCol.value[i].set(d[i].col); }
    else G.uDirCol.value[i].set(0);
  }
  const p = o.pts || [];
  for (let i = 0; i < 6; i++) {
    if (p[i]) { G.uPtPos.value[i].set(...p[i].pos); G.uPtCol.value[i].set(p[i].col); G.uPtRange.value[i] = p[i].range ?? 6; }
    else { G.uPtCol.value[i].set(0); }
  }
  G.uFogCol.value.set(o.fog ?? 0);
  G.uFogNear.value = o.fogNear ?? 15;
  G.uFogFar.value = o.fogFar ?? 45;
}
export function setPoint(i, pos, col, rangeV) {
  if (pos) G.uPtPos.value[i].set(...pos);
  if (col !== undefined) { if (col instanceof THREE.Color) G.uPtCol.value[i].copy(col); else G.uPtCol.value[i].set(col); }
  if (rangeV !== undefined) G.uPtRange.value[i] = rangeV;
}
export function lerpColor(a, b, t) { return new THREE.Color(a).lerp(new THREE.Color(b), clamp(t)); }

// ---------------------------------------------------------------- PS1 material
const VS = /* glsl */`
uniform vec3 uAmb; uniform vec3 uSky; uniform vec3 uGround;
uniform vec3 uDirDir[2]; uniform vec3 uDirCol[2];
uniform vec3 uPtPos[6]; uniform vec3 uPtCol[6]; uniform float uPtRange[6];
uniform vec2 uSnap; uniform float uFogNear; uniform float uFogFar;
uniform float uSnapOn; uniform float uAoOn;
varying vec3 vLight; varying vec2 vUv; varying vec3 vUvw; varying float vFog;
#ifdef USE_COLOR
varying vec3 vCol;
#endif
void main(){
  mat4 m = modelMatrix;
  #ifdef USE_INSTANCING
  m = m * instanceMatrix;
  #endif
  vec4 wp = m * vec4(position, 1.0);
  vec3 n = normalize(mat3(m) * normal);
  vec3 L = uAmb + mix(uGround, uSky, n.y * 0.5 + 0.5);
  for (int i = 0; i < 2; i++) L += uDirCol[i] * max(dot(n, -uDirDir[i]), 0.0);
  for (int i = 0; i < 6; i++) {
    vec3 d = uPtPos[i] - wp.xyz; float dist = length(d);
    float a = clamp(1.0 - dist / max(uPtRange[i], 0.001), 0.0, 1.0); a *= a;
    L += uPtCol[i] * a * (0.3 + 0.7 * max(dot(n, d / max(dist, 1e-4)), 0.0));
  }
  float ao = mix(0.5, 1.0, smoothstep(0.0, 0.75, wp.y));
  ao = mix(ao, 1.0, step(0.85, n.y));
  vLight = L * mix(1.0, ao, uAoOn);
  vec4 mv = viewMatrix * wp;
  vec4 cp = projectionMatrix * mv;
  if (cp.w > 0.0 && uSnapOn > 0.5) { vec2 s = cp.xy / cp.w; s = floor(s * uSnap + 0.5) / uSnap; cp.xy = s * cp.w; }
  vUv = uv; vUvw = vec3(uv * cp.w, cp.w);
  vFog = clamp((-mv.z - uFogNear) / max(uFogFar - uFogNear, 0.01), 0.0, 1.0);
  #ifdef USE_COLOR
  vCol = color;
  #endif
  gl_Position = cp;
}`;
const FS = /* glsl */`
uniform vec3 uColor; uniform vec3 uEmissive; uniform sampler2D uMap; uniform float uHasMap;
uniform float uUnlit; uniform vec3 uFogCol; uniform float uFogAmt; uniform float uAffine; uniform float uOpacity;
uniform vec2 uUvOff; uniform vec2 uUvRep; uniform float uBlend;
varying vec3 vLight; varying vec2 vUv; varying vec3 vUvw; varying float vFog;
#ifdef USE_COLOR
varying vec3 vCol;
#endif
void main(){
  vec2 uv = mix(vUv, vUvw.xy / vUvw.z, uAffine) * uUvRep + uUvOff;
  vec4 tex = uHasMap > 0.5 ? texture2D(uMap, uv) : vec4(1.0);
  if (uBlend < 0.5 && tex.a < 0.5) discard;
  vec3 base = uColor * tex.rgb;
  #ifdef USE_COLOR
  base *= vCol;
  #endif
  vec3 c = mix(base * vLight, base, uUnlit) + uEmissive;
  c = mix(c, uFogCol, vFog * uFogAmt);
  gl_FragColor = vec4(c, uBlend > 0.5 ? tex.a * uOpacity : uOpacity);
}`;

export function mat(color = 0xffffff, o = {}) {
  const m = new THREE.ShaderMaterial({
    vertexShader: VS, fragmentShader: FS,
    uniforms: {
      ...G,
      uColor: { value: new THREE.Color(color) },
      uEmissive: { value: new THREE.Color(o.emissive ?? 0) },
      uMap: { value: o.map ?? null },
      uHasMap: { value: o.map ? 1 : 0 },
      uUnlit: { value: o.unlit ? 1 : 0 },
      uFogAmt: { value: o.fogAmt ?? 1 },
      uAffine: { value: o.affine ?? 0 },
      uOpacity: { value: o.opacity ?? 1 },
      uUvOff: { value: new THREE.Vector2(0, 0) },
      uUvRep: { value: new THREE.Vector2(o.rep?.[0] ?? 1, o.rep?.[1] ?? 1) },
      uSnapOn: { value: o.snap === false ? 0 : 1 },
      uAoOn: { value: o.ao === false || o.unlit ? 0 : 1 },
      uBlend: { value: o.blend || o.additive ? 1 : 0 },
    },
    vertexColors: !!o.vertexColors,
    transparent: !!o.transparent || !!o.blend || !!o.additive || (o.opacity ?? 1) < 1,
    side: o.side ?? THREE.FrontSide,
    depthWrite: o.depthWrite ?? !(o.blend || o.additive),
  });
  if (o.blending) m.blending = o.blending;
  if (o.additive) m.blending = THREE.AdditiveBlending;
  if (o.decal) { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; }
  return m;
}
export function setCol(m, c) { if (c instanceof THREE.Color) m.uniforms.uColor.value.copy(c); else m.uniforms.uColor.value.set(c); }
export function setEm(m, c) { if (c instanceof THREE.Color) m.uniforms.uEmissive.value.copy(c); else m.uniforms.uEmissive.value.set(c); }

// ---------------------------------------------------------------- geometry
function flat(g) { const n = g.index ? g.toNonIndexed() : g; n.computeVertexNormals(); return n; }
export const geo = {
  box: (w, h, d) => new THREE.BoxGeometry(w, h, d),
  cyl: (rt, rb, h, s = 8, open = false) => flat(new THREE.CylinderGeometry(rt, rb, h, s, 1, open)),
  sph: (r, ws = 8, hs = 6) => flat(new THREE.SphereGeometry(r, ws, hs)),
  hemi: (r, ws = 8, hs = 4) => flat(new THREE.SphereGeometry(r, ws, hs, 0, Math.PI * 2, 0, Math.PI / 2)),
  cone: (r, h, s = 6) => flat(new THREE.ConeGeometry(r, h, s)),
  plane: (w, h, sx = 1, sy = 1) => new THREE.PlaneGeometry(w, h, sx, sy),
  ico: (r, d = 0) => flat(new THREE.IcosahedronGeometry(r, d)),
  torus: (r, t, rs = 6, ts = 10) => flat(new THREE.TorusGeometry(r, t, rs, ts)),
  oct: (r) => flat(new THREE.OctahedronGeometry(r)),
};
export function mesh(g, m, x = 0, y = 0, z = 0, parent) {
  const o = new THREE.Mesh(g, m); o.position.set(x, y, z); if (parent) parent.add(o); return o;
}
export function grp(parent, x = 0, y = 0, z = 0) { const g = new THREE.Group(); g.position.set(x, y, z); if (parent) parent.add(g); return g; }
export function box(parent, w, h, d, color, x = 0, y = 0, z = 0, o = {}) {
  return mesh(geo.box(w, h, d), color instanceof THREE.Material ? color : mat(color, o), x, y, z, parent);
}

// ---------------------------------------------------------------- canvas textures
export function canvasTex(w, h, draw, o = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d'); x.imageSmoothingEnabled = false;
  if (draw) draw(x, w, h);
  const t = new THREE.CanvasTexture(c);
  t.magFilter = THREE.NearestFilter;
  t.minFilter = o.mip ? THREE.LinearMipmapLinearFilter : THREE.NearestFilter;
  t.generateMipmaps = !!o.mip;
  t.wrapS = t.wrapT = o.clamp ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping;
  t.colorSpace = THREE.NoColorSpace;
  t.userData.ctx = x; t.userData.canvas = c;
  return t;
}

// ---------------------------------------------------------------- pixel font (5x7)
const F = {
  A: '01110,10001,10001,11111,10001,10001,10001', B: '11110,10001,10001,11110,10001,10001,11110',
  C: '01110,10001,10000,10000,10000,10001,01110', D: '11110,10001,10001,10001,10001,10001,11110',
  E: '11111,10000,10000,11110,10000,10000,11111', F: '11111,10000,10000,11110,10000,10000,10000',
  G: '01110,10001,10000,10111,10001,10001,01111', H: '10001,10001,10001,11111,10001,10001,10001',
  I: '01110,00100,00100,00100,00100,00100,01110', J: '00111,00010,00010,00010,00010,10010,01100',
  K: '10001,10010,10100,11000,10100,10010,10001', L: '10000,10000,10000,10000,10000,10000,11111',
  M: '10001,11011,10101,10101,10001,10001,10001', N: '10001,10001,11001,10101,10011,10001,10001',
  O: '01110,10001,10001,10001,10001,10001,01110', P: '11110,10001,10001,11110,10000,10000,10000',
  Q: '01110,10001,10001,10001,10101,10010,01101', R: '11110,10001,10001,11110,10100,10010,10001',
  S: '01111,10000,10000,01110,00001,00001,11110', T: '11111,00100,00100,00100,00100,00100,00100',
  U: '10001,10001,10001,10001,10001,10001,01110', V: '10001,10001,10001,10001,10001,01010,00100',
  W: '10001,10001,10001,10101,10101,10101,01010', X: '10001,10001,01010,00100,01010,10001,10001',
  Y: '10001,10001,01010,00100,00100,00100,00100', Z: '11111,00001,00010,00100,01000,10000,11111',
  0: '01110,10001,10011,10101,11001,10001,01110', 1: '00100,01100,00100,00100,00100,00100,01110',
  2: '01110,10001,00001,00010,00100,01000,11111', 3: '11111,00010,00100,00010,00001,10001,01110',
  4: '00010,00110,01010,10010,11111,00010,00010', 5: '11111,10000,11110,00001,00001,10001,01110',
  6: '00110,01000,10000,11110,10001,10001,01110', 7: '11111,00001,00010,00100,01000,01000,01000',
  8: '01110,10001,10001,01110,10001,10001,01110', 9: '01110,10001,10001,01111,00001,00010,01100',
  "'": '00100,00100,01000,00000,00000,00000,00000', ',': '00000,00000,00000,00000,01100,00100,01000',
  '.': '00000,00000,00000,00000,00000,01100,01100', '!': '00100,00100,00100,00100,00100,00000,00100',
  '?': '01110,10001,00001,00010,00100,00000,00100', '-': '00000,00000,00000,11111,00000,00000,00000',
  '$': '00100,01111,10100,01110,00101,11110,00100', '+': '00000,00100,00100,11111,00100,00100,00000',
  '%': '11000,11001,00010,00100,01000,10011,00011', ':': '00000,01100,01100,00000,01100,01100,00000',
  '/': '00000,00001,00010,00100,01000,10000,00000', '&': '01100,10010,10100,01000,10101,10010,01101',
  '"': '01010,01010,00000,00000,00000,00000,00000', '*': '00000,00100,10101,01110,10101,00100,00000',
  '#': '01010,01010,11111,01010,11111,01010,01010', '=': '00000,00000,11111,00000,11111,00000,00000',
  '(': '00010,00100,01000,01000,01000,00100,00010', ')': '01000,00100,00010,00010,00010,00100,01000',
  ' ': '00000,00000,00000,00000,00000,00000,00000',
};
export const FONT = {};
for (const k in F) FONT[k] = F[k].split(',').map(r => r.split('').map(Number));
export function textWidth(str, s = 1) { return str.length ? (str.length * 6 - 1) * s : 0; }
export function drawText(ctx, str, x, y, s = 1, color = '#fff', align = 'left') {
  str = String(str).toUpperCase();
  if (align === 'center') x -= textWidth(str, s) / 2; else if (align === 'right') x -= textWidth(str, s);
  x = Math.round(x); y = Math.round(y);
  ctx.fillStyle = color;
  for (let i = 0; i < str.length; i++) {
    const g = FONT[str[i]] || FONT['?'];
    for (let r = 0; r < 7; r++) for (let c = 0; c < 5; c++) if (g[r][c]) ctx.fillRect(x + (i * 6 + c) * s, y + r * s, s, s);
  }
}
export function drawTextOutlined(ctx, str, x, y, s, color, outline = '#000', ow = 1, align = 'left') {
  for (let dx = -ow; dx <= ow; dx++) for (let dy = -ow; dy <= ow; dy++) if (dx || dy) drawText(ctx, str, x + dx, y + dy, s, outline, align);
  drawText(ctx, str, x, y, s, color, align);
}

// text plane (sign). returns mesh; width in meters derived from height
export function textSign(str, o = {}) {
  const s = o.px ?? 2, pad = o.pad ?? 2;
  const lines = String(str).split('\n');
  const tw = Math.max(...lines.map(l => textWidth(l, s))) + pad * 2 * s;
  const th = lines.length * 8 * s - s + pad * 2 * s;
  const tex = canvasTex(tw, th, (x) => {
    if (o.bg) { x.fillStyle = o.bg; x.fillRect(0, 0, tw, th); }
    if (o.border) { x.fillStyle = o.border; x.fillRect(0, 0, tw, s); x.fillRect(0, th - s, tw, s); x.fillRect(0, 0, s, th); x.fillRect(tw - s, 0, s, th); }
    lines.forEach((l, i) => {
      const y = pad * s + i * 8 * s;
      if (o.outline) drawTextOutlined(x, l, tw / 2, y, s, o.color ?? '#fff', o.outline, s, 'center');
      else drawText(x, l, tw / 2, y, s, o.color ?? '#fff', 'center');
    });
  }, { clamp: true });
  const h = o.h ?? 0.5, w = h * tw / th;
  const m = mesh(geo.plane(w, h), mat(o.tint ?? 0xffffff, { map: tex, unlit: o.unlit ?? true, side: o.side ?? THREE.DoubleSide, fogAmt: o.fogAmt ?? 0.5, transparent: false }));
  m.userData.w = w; m.userData.h = h;
  return m;
}
// dynamic text panel
export function dynSign(w, h, cw, ch, draw, o = {}) {
  const tex = canvasTex(cw, ch, null, { clamp: true });
  const m = mesh(geo.plane(w, h), mat(0xffffff, { map: tex, unlit: o.unlit ?? true, side: THREE.DoubleSide, fogAmt: o.fogAmt ?? 0.3 }));
  let key = null;
  m.userData.set = (k, ...args) => { if (k === key) return; key = k; const x = tex.userData.ctx; x.clearRect(0, 0, cw, ch); draw(x, cw, ch, k, ...args); tex.needsUpdate = true; };
  return m;
}

// billboard helper
export function faceCam(obj, cam) { obj.quaternion.copy(cam.quaternion); }

// ---------------------------------------------------------------- camera
export function camKeys(cam, t, keys, o = {}) {
  // keys: [time, [px,py,pz], [tx,ty,tz], fov?]
  let i = 0; while (i < keys.length - 1 && t > keys[i + 1][0]) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const u = a === b ? 0 : (o.ease ?? smoother)(range(t, a[0], b[0]));
  const p = a[1].map((v, k) => lerp(v, b[1][k], u));
  const q = a[2].map((v, k) => lerp(v, b[2][k], u));
  cam.position.set(...p);
  cam.up.set(0, 1, 0);
  cam.lookAt(...q);
  const fa = a[3] ?? 50, fb = b[3] ?? fa;
  const f = lerp(fa, fb, u);
  if (cam.fov !== f) { cam.fov = f; cam.updateProjectionMatrix(); }
  if (o.roll) cam.rotateZ(o.roll);
  if (o.shake) {
    const s = o.shake; cam.rotateX(Math.sin(t * 13.1) * s * 0.01 + Math.sin(t * 7.3) * s * 0.006);
    cam.rotateY(Math.sin(t * 11.7 + 1) * s * 0.01);
  }
}
export function newCam(fov = 50) { return new THREE.PerspectiveCamera(fov, OUT_W / OUT_H, 0.05, 200); }
export function handheld(cam, t, amt = 1) {
  cam.rotateX((Math.sin(t * 1.3) * 0.004 + Math.sin(t * 2.9 + 1) * 0.002) * amt);
  cam.rotateY((Math.sin(t * 1.1 + 2) * 0.004 + Math.sin(t * 2.3) * 0.002) * amt);
}

// ---------------------------------------------------------------- faces
const BM = (s) => s.split(',').map(r => r.split('').map(ch => ch === '#' ? 1 : ch === 'o' ? 2 : 0));
const EYE_BM = {
  heart: BM('.##.##.,#######,#######,.#####.,..###..,...#...'),
  star: BM('...#...,..###..,#######,.#####.,..###..,.##.##.,.#...#.'),
  spiral: BM('.#####.,#.....#,#.###.#,#.#.#.#,#.#...#,#..###.,.#.....'),
  x: BM('#...#,.#.#.,..#..,.#.#.,#...#'),
  dollar: BM('..#..,.####,#.#..,.###.,..#.#,####.,..#..'),
};
export const EXPR = {
  neutral: { eyes: 'normal', brow: 0, mouth: 'flat' },
  happy: { eyes: 'happy', brow: 0.2, mouth: 'smile', blush: 1 },
  smile: { eyes: 'normal', brow: 0.1, mouth: 'smile' },
  grin: { eyes: 'normal', brow: 0.2, mouth: 'grin' },
  smug: { eyes: 'half', brow: -0.5, mouth: 'smirk' },
  evil: { eyes: 'narrow', brow: -1, mouth: 'teeth' },
  worried: { eyes: 'normal', brow: 1, mouth: 'wavy', sweat: 1 },
  sad: { eyes: 'sad', brow: 1, mouth: 'frown' },
  devastated: { eyes: 'wide', brow: 1.2, mouth: 'openwavy', tears: 1 },
  cry: { eyes: 'closedsad', brow: 1.2, mouth: 'openfrown', tears: 1 },
  shock: { eyes: 'wide', brow: 0.8, mouth: 'o' },
  dizzy: { eyes: 'spiral', brow: 0.6, mouth: 'wavy' },
  confused: { eyes: 'odd', brow: 0.5, mouth: 'smirk2' },
  drunk: { eyes: 'half', brow: 0.3, mouth: 'open', blush: 2 },
  love: { eyes: 'heart', brow: 0.3, mouth: 'open', blush: 1 },
  starry: { eyes: 'star', brow: 0.4, mouth: 'open' },
  dollar: { eyes: 'dollar', brow: 0.2, mouth: 'grin' },
  bliss: { eyes: 'happy', brow: 0.6, mouth: 'open', blush: 1 },
  determined: { eyes: 'normal', brow: -0.7, mouth: 'flat' },
  angry: { eyes: 'narrow', brow: -1.2, mouth: 'frown' },
  warm: { eyes: 'happy', brow: 0.7, mouth: 'smile' },
};
export function drawFace(x, e, o) {
  if (!o.noClear) x.clearRect(0, 0, 32, 32);
  const P = (px, py, w = 1, h = 1, c = '#000') => { x.fillStyle = c; x.fillRect(px, py, w, h); };
  const bm = (b, cx, cy, c, c2) => { const h = b.length, w = b[0].length; const ox = cx - (w >> 1), oy = cy - (h >> 1); b.forEach((r, j) => r.forEach((v, i) => { if (v) P(ox + i, oy + j, 1, 1, v === 2 ? c2 : c); })); };
  const skin = o.skinDark || '#9a6a4a';
  const eyes = o.blink && ['normal', 'wide', 'sad', 'odd', 'narrow'].includes(e.eyes) ? 'closed' : e.eyes;
  const lx = o.look?.[0] ?? 0, ly = o.look?.[1] ?? 0;
  for (const side of [-1, 1]) {
    const cx = 16 + side * 6, cy = 14;
    switch (eyes) {
      case 'normal': case 'odd': {
        const big = eyes === 'odd' && side === 1 ? 1 : 0;
        P(cx - 2 - big, cy - 3 - big, 5 + big * 2, 6 + big * 2, '#fff'); P(cx - 1 + lx, cy - 2 + ly, 3, 4, o.iris || '#111'); P(cx + lx, cy - 1 + ly, 1, 2, '#080808'); P(cx - 1 + lx, cy - 2 + ly, 1, 1, '#fff'); P(cx - 3, cy - 4 - big, 7 + big, 1, o.lash || '#2a1a10'); break;
      }
      case 'wide': P(cx - 3, cy - 4, 7, 8, '#fff'); P(cx - 1 + lx, cy - 1 + ly, 2, 2, '#111'); break;
      case 'narrow': P(cx - 2, cy - 1, 5, 3, '#fff'); P(cx - 1 + lx, cy - 1, 2, 3, '#111'); break;
      case 'half': P(cx - 2, cy - 1, 5, 3, '#fff'); P(cx - 1 + lx, cy - 1, 3, 3, '#111'); P(cx - 3, cy - 2, 7, 1, '#222'); break;
      case 'sad': P(cx - 2, cy - 2, 5, 5, '#fff'); P(cx - 1 + lx, cy - 1, 3, 4, '#111'); P(side < 0 ? cx - 2 : cx, cy - 2, 3, 1, skin); P(side < 0 ? cx - 2 : cx + 2, cy - 1, 1, 1, skin); break;
      case 'closed': P(cx - 2, cy, 5, 1, '#111'); break;
      case 'closedsad': P(cx - 2, cy, 5, 1, '#111'); P(side < 0 ? cx - 3 : cx + 3, cy - 1, 1, 1, '#111'); break;
      case 'happy': P(cx - 2, cy + 1, 1, 1, '#111'); P(cx - 1, cy, 1, 1, '#111'); P(cx, cy - 1, 1, 1, '#111'); P(cx + 1, cy, 1, 1, '#111'); P(cx + 2, cy + 1, 1, 1, '#111'); break;
      case 'heart': bm(EYE_BM.heart, cx, cy, '#ff2050'); break;
      case 'star': bm(EYE_BM.star, cx, cy, '#ffd820'); break;
      case 'spiral': bm(EYE_BM.spiral, cx, cy, '#111'); break;
      case 'x': bm(EYE_BM.x, cx, cy, '#111'); break;
      case 'dollar': bm(EYE_BM.dollar, cx, cy, '#20b040'); break;
    }
    // brows: positive = inner raised (sad), negative = inner lowered (angry)
    const b = e.brow ?? 0, by = 8 - (e.brows_up ?? 0);
    for (let i = 0; i < 5; i++) {
      const inner = side < 0 ? i / 4 : 1 - i / 4; // 1 at inner end
      const dy = Math.round(-b * inner * 2 + (b > 0 ? b * 0.5 : 0));
      P(cx - 2 + i, by + dy + (eyes === 'wide' ? -1 : 0), 1, 2, o.browCol || '#3a2010');
    }
    if (e.blush) { P(cx - 3 + (side > 0 ? 1 : 0), cy + 4, 4, 2, e.blush > 1 ? '#ff5060' : '#ff8a90'); }
  }
  const mx = 16, my = 24, t = o.t || 0;
  const talk = o.talk ? (Math.sin(t * 22) > 0) : false;
  let mouth = e.mouth; if (talk && ['flat', 'smile', 'smirk', 'grin'].includes(mouth)) mouth = 'open';
  switch (mouth) {
    case 'flat': P(mx - 3, my, 7, 1, o.lip || '#3a1010'); break;
    case 'smile': P(mx - 5, my - 1, 1, 1, '#3a1010'); P(mx + 5, my - 1, 1, 1, '#3a1010'); P(mx - 4, my, 2, 1, '#3a1010'); P(mx + 3, my, 2, 1, '#3a1010'); P(mx - 2, my + 1, 5, 1, '#3a1010'); break;
    case 'frown': P(mx - 2, my - 1, 5, 1, '#3a1010'); P(mx - 4, my, 2, 1, '#3a1010'); P(mx + 3, my, 2, 1, '#3a1010'); P(mx - 5, my + 1, 1, 1, '#3a1010'); P(mx + 5, my + 1, 1, 1, '#3a1010'); break;
    case 'grin': P(mx - 5, my - 2, 11, 1, '#3a1010'); P(mx - 5, my - 1, 11, 3, '#2a0808'); P(mx - 4, my - 1, 9, 1, '#fff'); P(mx - 3, my + 2, 7, 1, '#3a1010'); P(mx - 2, my + 1, 5, 1, '#d04050'); break;
    case 'teeth': P(mx - 6, my - 2, 13, 4, '#2a0808'); P(mx - 5, my - 2, 11, 1, '#fff'); P(mx - 4, my + 1, 9, 1, '#fff'); P(mx - 7, my - 3, 1, 1, '#2a0808'); P(mx + 7, my - 3, 1, 1, '#2a0808'); for (let i = -4; i <= 4; i += 2) P(mx + i, my - 2, 1, 1, '#aaa'); break;
    case 'smirk': P(mx - 3, my + 1, 5, 1, '#3a1010'); P(mx + 2, my, 2, 1, '#3a1010'); P(mx + 4, my - 1, 1, 1, '#3a1010'); break;
    case 'smirk2': P(mx - 4, my, 3, 1, '#3a1010'); P(mx - 1, my + 1, 3, 1, '#3a1010'); P(mx + 2, my, 3, 1, '#3a1010'); break;
    case 'wavy': for (let i = -4; i <= 4; i++) P(mx + i, my + ((i & 1) ? 0 : 1), 1, 1, '#3a1010'); break;
    case 'o': P(mx - 2, my - 2, 5, 5, '#2a0808'); P(mx - 1, my + 1, 3, 1, '#c03040'); break;
    case 'open': P(mx - 4, my - 1, 9, 1, '#3a1010'); P(mx - 4, my, 9, 2, '#2a0808'); P(mx - 3, my + 2, 7, 1, '#2a0808'); P(mx - 2, my + 2, 5, 1, '#d04050'); break;
    case 'openfrown': P(mx - 3, my - 1, 7, 1, '#2a0808'); P(mx - 4, my, 9, 3, '#2a0808'); P(mx - 2, my + 2, 5, 1, '#d04050'); break;
    case 'openwavy': P(mx - 3, my - 1, 7, 4, '#2a0808'); for (let i = -4; i <= 4; i++) P(mx + i, my - 2 + ((i & 1) ? 0 : 1), 1, 1, '#3a1010'); P(mx - 2, my + 2, 5, 1, '#c03040'); break;
  }
  if (e.tears) {
    for (const side of [-1, 1]) {
      const cx = 16 + side * 6 + side * 2;
      for (let k = 0; k < 3; k++) { const yy = 17 + ((Math.floor(t * 12) + k * 4) % 12); P(cx, yy, 1, 2, '#5ac8ff'); }
      P(cx - 1, 16, 3, 1, '#5ac8ff');
    }
  }
  if (e.sweat) { const yy = 4 + (Math.floor(t * 6) % 6); P(27, yy, 2, 3, '#8ad8ff'); P(27, yy, 1, 1, '#fff'); }
  if (o.mustache) { P(mx - 5, my - 3, 4, 2, o.hairCol || '#2a1a10'); P(mx + 2, my - 3, 4, 2, o.hairCol || '#2a1a10'); P(mx - 6, my - 2, 1, 1, o.hairCol || '#2a1a10'); P(mx + 6, my - 2, 1, 1, o.hairCol || '#2a1a10'); }
  if (o.glasses) { for (const s of [-1, 1]) { const cx = 16 + s * 6; P(cx - 3, 10, 7, 1, '#111'); P(cx - 3, 17, 7, 1, '#111'); P(cx - 3, 10, 1, 8, '#111'); P(cx + 3, 10, 1, 8, '#111'); } P(13, 12, 6, 1, '#111'); }
}

// ---------------------------------------------------------------- character rig
const hex = (c) => '#' + new THREE.Color(c).getHexString();
export function makeChar(o = {}) {
  const skin = o.skin ?? 0xe8b08a, shirt = o.shirt ?? 0x3060c0, pants = o.pants ?? 0x283040, shoes = o.shoes ?? 0x201818;
  const hair = o.hair ?? 0x3a2414, sleeve = o.sleeve ?? shirt;
  const mSkin = mat(skin), mShirt = mat(shirt), mPants = mat(pants), mShoe = mat(shoes), mHair = mat(hair), mSleeve = mat(sleeve);
  const belly = o.belly ?? 1, chest = o.chest ?? 1;
  const root = new THREE.Group();
  const hips = grp(root, 0, 0.8, 0);
  box(hips, 0.44 * Math.max(belly * 0.9, 1), 0.2, 0.28 * Math.max(belly * 0.9, 1), mPants, 0, 0.02, 0);
  const legs = [];
  for (const s of [-1, 1]) {
    const hip = grp(hips, 0.12 * s, -0.02, 0);
    box(hip, 0.19, 0.4, 0.21, mPants, 0, -0.2, 0);
    const knee = grp(hip, 0, -0.4, 0);
    box(knee, 0.17, 0.36, 0.19, mPants, 0, -0.17, 0);
    box(knee, 0.2, 0.1, 0.32, mShoe, 0, -0.35, 0.05);
    legs.push({ hip, knee });
  }
  const spine = grp(hips, 0, 0.1, 0);
  const tg = new THREE.CylinderGeometry(0.34 * chest, 0.27 * belly, 0.62, 4, 1); tg.rotateY(Math.PI / 4); tg.scale(1, 1, 0.62);
  const torsoG = flat(tg);
  const torso = mesh(torsoG, mShirt, 0, 0.31, 0, spine);
  if (o.belly > 1.1) mesh(geo.sph(0.2 * belly, 6, 4), mShirt, 0, 0.14, 0.06, spine).scale.set(1.15, 0.9, 0.85);
  if (o.suit) {
    // white shirt V + tie
    const vg = new THREE.BufferGeometry();
    vg.setAttribute('position', new THREE.Float32BufferAttribute([-0.11, 0.62, 0, 0.11, 0.62, 0, 0, 0.3, 0], 3));
    vg.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 0, 0, 0, 0], 2)); vg.computeVertexNormals();
    const v = mesh(vg, mat(o.shirtV ?? 0xf0f0f0), 0, 0, 0.16 * chest + 0.005, spine); v.rotation.x = -0.12;
    if (o.tie !== false) { const tie = box(spine, 0.05, 0.22, 0.02, o.tie ?? 0xc02020, 0, 0.47, 0.175 * chest); tie.rotation.x = -0.12; }
    if (o.bowtie) { box(spine, 0.14, 0.05, 0.03, o.bowtie, 0, 0.6, 0.17 * chest); }
    if (o.chain) { const ch = mesh(geo.torus(0.13, 0.015, 3, 10), mat(0xffd040, { emissive: 0x201000 }), 0, 0.56, 0.1, spine); ch.rotation.x = 1.25; }
  }
  if (o.vest) { box(spine, 0.46, 0.34, 0.02, o.vest, 0, 0.36, 0.165); }
  const neck = grp(spine, 0, 0.64, 0);
  box(neck, 0.14, 0.08, 0.14, mSkin, 0, 0.02, 0);
  const head = grp(neck, 0, 0.3, 0);
  const hw = o.headW ?? 0.52, hh = 0.5, hd = 0.46;
  box(head, hw, hh, hd, mSkin);
  // face plane
  const fc = document.createElement('canvas'); fc.width = fc.height = 32;
  const fctx = fc.getContext('2d');
  const ftex = new THREE.CanvasTexture(fc); ftex.magFilter = ftex.minFilter = THREE.NearestFilter; ftex.generateMipmaps = false; ftex.colorSpace = THREE.NoColorSpace;
  const faceM = mat(0xffffff, { map: ftex });
  mesh(geo.plane(hw - 0.02, hh - 0.02), faceM, 0, 0, hd / 2 + 0.004, head);
  box(head, 0.07, 0.1, 0.07, mSkin, 0, -0.02, hd / 2 + 0.03);
  for (const s of [-1, 1]) box(head, 0.05, 0.12, 0.08, mSkin, s * (hw / 2 + 0.02), 0, 0);
  // hair styles
  const hs = o.hairStyle ?? 'short';
  if (hs === 'short' || hs === 'slick' || hs === 'bun' || hs === 'long' || hs === 'messy') {
    box(head, hw + 0.04, 0.12, hd + 0.04, mHair, 0, hh / 2 + 0.03, -0.0);
    box(head, hw + 0.04, hh * 0.75, 0.08, mHair, 0, 0.08, -hd / 2 - 0.02);
    for (const s of [-1, 1]) box(head, 0.05, 0.2, hd * 0.7, mHair, s * (hw / 2 + 0.02), 0.16, -0.05);
    if (hs === 'slick') { const q = box(head, hw + 0.05, 0.08, 0.2, mHair, 0, hh / 2 + 0.1, 0.1); q.rotation.x = 0.2; }
    if (hs === 'messy') { const r = rng(o.seed ?? 3); for (let i = 0; i < 7; i++) { const b = box(head, 0.14, 0.12, 0.14, mHair, (r() - 0.5) * hw, hh / 2 + 0.1, (r() - 0.5) * hd); b.rotation.set(r(), r(), r()); } }
    if (hs === 'bun') box(head, 0.2, 0.2, 0.2, mHair, 0, hh / 2 + 0.16, -0.12).rotation.y = 0.785;
    if (hs === 'long') { box(head, hw + 0.08, 0.6, 0.12, mHair, 0, -0.1, -hd / 2 - 0.02); for (const s of [-1, 1]) box(head, 0.07, 0.55, hd * 0.6, mHair, s * (hw / 2 + 0.03), -0.05, -0.08); }
  } else if (hs === 'bald') {
    for (const s of [-1, 1]) box(head, 0.05, 0.16, hd * 0.8, mHair, s * (hw / 2 + 0.02), 0.02, -0.03);
  }
  if (o.hat === 'top') { box(head, 0.7, 0.03, 0.62, 0x151515, 0, hh / 2 + 0.03, 0); mesh(geo.cyl(0.25, 0.25, 0.4, 8), mat(0x151515), 0, hh / 2 + 0.24, 0, head); }
  let crown = null; if (o.hat === 'crown') { crown = grp(head, 0, hh / 2 + 0.02, 0); const cm = mat(0xffc830, { emissive: 0x403000, side: THREE.DoubleSide }); mesh(geo.cyl(0.28, 0.26, 0.16, 6, true), cm, 0, 0.08, 0, crown); for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; mesh(geo.cone(0.06, 0.14, 4), cm, Math.sin(a) * 0.27, 0.22, Math.cos(a) * 0.27, crown); } mesh(geo.oct(0.05), mat(0xff2040, { unlit: true }), 0, 0.09, 0.28, crown); }
  if (o.sunglasses) box(head, hw + 0.02, 0.08, 0.02, 0x080808, 0, 0.04, hd / 2 + 0.012);
  // arms
  const arms = [];
  for (const s of [-1, 1]) {
    const sh = grp(spine, 0.31 * s * chest, 0.55, 0);
    mesh(geo.cyl(0.085, 0.075, 0.34, 5), mSleeve, 0, -0.16, 0, sh);
    const el = grp(sh, 0, -0.33, 0);
    mesh(geo.cyl(0.075, 0.065, 0.3, 5), o.shortSleeve ? mSkin : mSleeve, 0, -0.15, 0, el);
    const hand = grp(el, 0, -0.34, 0);
    box(hand, 0.12, 0.13, 0.12, mSkin, 0, 0, 0);
    box(hand, 0.04, 0.07, 0.05, mSkin, 0.06 * -s * -1, 0.02, 0.06);
    arms.push({ sh, el, hand });
  }
  if (o.cigar) { const cg = grp(head, 0.1, -0.13, hd / 2); const c = mesh(geo.cyl(0.02, 0.02, 0.2, 5), mat(0x6a3a1a), 0, 0, 0.09, cg); c.rotation.x = Math.PI / 2 + 0.25; mesh(geo.cyl(0.021, 0.021, 0.02, 5), mat(0xff6020, { unlit: true }), 0, -0.025, 0.19, cg).rotation.x = Math.PI / 2 + 0.25; }
  const ch = {
    root, hips, spine, neck, head, torso, crown, legs, arms, faceM, ftex, fctx, key: '', expr: 'neutral', look: [0, 0], talk: false,
    blinkSeed: o.seed ?? 1, faceOpts: { mustache: o.mustache, hairCol: hex(hair), browCol: hex(new THREE.Color(hair).multiplyScalar(0.7)), skinDark: hex(new THREE.Color(skin).multiplyScalar(0.8)), glasses: o.glasses },
    opts: o,
  };
  ch.setFace = (expr, t = 0, extra = {}) => {
    const e = typeof expr === 'string' ? EXPR[expr] : expr;
    const bp = 3.3 + (ch.blinkSeed % 5) * 0.37;
    const blink = extra.blink ?? (((t + ch.blinkSeed * 0.71) % bp) < 0.13);
    const animated = e.tears || e.sweat || extra.talk;
    const key = JSON.stringify([expr, blink, extra.look, extra.talk ? Math.sin(t * 22) > 0 : 0, animated ? Math.floor(t * 12) : 0]);
    if (key === ch.key) return;
    ch.key = key;
    drawFace(ch.fctx, e, { ...ch.faceOpts, blink, look: extra.look, t, talk: extra.talk });
    ch.ftex.needsUpdate = true;
  };
  ch.setFace('neutral');
  return ch;
}

// poses: angles in radians. Applies over zero rest pose.
export function pose(ch, p = {}) {
  const [L, R] = ch.arms;
  L.sh.rotation.set(p.lsx ?? 0, p.lsy ?? 0, p.lsz ?? -0.12);
  R.sh.rotation.set(p.rsx ?? 0, p.rsy ?? 0, p.rsz ?? 0.12);
  L.el.rotation.set(p.lex ?? -0.15, 0, p.lez ?? 0);
  R.el.rotation.set(p.rex ?? -0.15, 0, p.rez ?? 0);
  const [LL, RL] = ch.legs;
  LL.hip.rotation.set(p.lhx ?? 0, 0, p.lhz ?? 0); RL.hip.rotation.set(p.rhx ?? 0, 0, p.rhz ?? 0);
  LL.knee.rotation.set(p.lkx ?? 0, 0, 0); RL.knee.rotation.set(p.rkx ?? 0, 0, 0);
  ch.spine.rotation.set(p.spx ?? 0, p.spy ?? 0, p.spz ?? 0);
  ch.neck.rotation.set(p.nx ?? 0, p.ny ?? 0, p.nz ?? 0);
  ch.hips.position.y = (ch.hipY ?? 0.8) + (p.hy ?? 0);
  ch.hips.rotation.set(p.hx ?? 0, p.hry ?? 0, p.hz ?? 0);
}
export function mixPose(a, b, t) {
  const o = {}; const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
  const def = { lsz: -0.12, rsz: 0.12, lex: -0.15, rex: -0.15 };
  for (const k of keys) o[k] = lerp(a[k] ?? def[k] ?? 0, b[k] ?? def[k] ?? 0, t);
  return o;
}
export const P = {
  idle: (t, s = 1) => ({ hz: Math.sin(t * 0.55) * 0.025 * s, spz: -Math.sin(t * 0.55) * 0.03 * s, spx: Math.sin(t * 1.7) * 0.02 * s, nx: Math.sin(t * 1.7 + 1) * 0.03 * s, lsz: -0.12 - Math.sin(t * 1.7) * 0.03 * s, rsz: 0.12 + Math.sin(t * 1.7) * 0.03 * s, hy: Math.sin(t * 3.4) * 0.006 * s }),
  walk: (t, sp = 1, amp = 1) => {
    const ph = t * sp * Math.PI * 2, s = Math.sin(ph), c = Math.cos(ph);
    return {
      lhx: -s * 0.55 * amp, rhx: s * 0.55 * amp, lkx: Math.max(0, c) * 0.8 * amp, rkx: Math.max(0, -c) * 0.8 * amp,
      lsx: s * 0.5 * amp, rsx: -s * 0.5 * amp, lex: -0.3 - Math.max(0, s) * 0.3, rex: -0.3 - Math.max(0, -s) * 0.3,
      hy: Math.abs(c) * 0.04 * amp - 0.02, spy: s * 0.08, spx: 0.05 * amp,
    };
  },
  run: (t, sp = 1.6) => {
    const ph = t * sp * Math.PI * 2, s = Math.sin(ph), c = Math.cos(ph);
    return { lhx: -s * 0.9, rhx: s * 0.9, lkx: Math.max(0, c) * 1.4 + 0.2, rkx: Math.max(0, -c) * 1.4 + 0.2, lsx: s * 0.9, rsx: -s * 0.9, lex: -1.2, rex: -1.2, hy: Math.abs(c) * 0.07 - 0.05, spx: 0.2, spy: s * 0.12 };
  },
  sit: () => ({ lhx: -1.5, rhx: -1.5, lkx: 1.5, rkx: 1.5, hy: -0.3 }),
  cheer: (t) => ({ lsx: -2.8, rsx: -2.8, lsz: -0.4, rsz: 0.4, lex: -0.3 + Math.sin(t * 12) * 0.2, rex: -0.3 - Math.sin(t * 12) * 0.2, nx: -0.2 }),
  slump: () => ({ spx: 0.35, nx: 0.35, lsz: -0.05, rsz: 0.05, lsx: 0.1, rsx: 0.1, hy: -0.03 }),
  rub: (t) => ({ lsx: -0.9, rsx: -0.9, lsz: 0.15 + Math.sin(t * 14) * 0.08, rsz: -0.15 + Math.sin(t * 14) * 0.08, lex: -1.1, rex: -1.1 }),
  holdOutR: (a = 1) => ({ rsx: -1.35 * a, rex: -0.15, rsz: 0.1 }),
  stopR: () => ({ rsx: -1.4, rex: -0.9, rsz: -0.1 }),
  pointR: () => ({ rsx: -1.5, rex: 0, rsz: 0.05 }),
  shrug: () => ({ lsz: -0.6, rsz: 0.6, lex: -1.4, rex: -1.4, lsx: -0.3, rsx: -0.3, nz: 0.12 }),
  thinkR: () => ({ rsx: -1.0, rex: -2.1, rsz: -0.3, nx: -0.1, ny: 0.2 }),
  drinkR: (a) => ({ rsx: -0.6 - a * 0.6, rex: -1.1 - a * 1.1, rsz: -0.25, nx: -0.25 * a }),
};

// ---------------------------------------------------------------- disposal
export function disposeScene(scene) {
  scene.traverse((o) => {
    if (o.geometry) o.geometry.dispose();
    if (o.material) {
      const ms = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of ms) { if (m.uniforms?.uMap?.value) m.uniforms.uMap.value.dispose(); m.dispose(); }
    }
  });
}

export function radialTex(soft = 1) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(soft < 1 ? 0.5 : 0.25, 'rgba(255,255,255,' + (soft < 1 ? 0.8 : 0.45) + ')'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; return t;
}
