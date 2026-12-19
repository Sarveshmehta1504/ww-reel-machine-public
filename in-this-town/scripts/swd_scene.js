// Procedural Toy-3D Renderer for "Software Wala Din" (Three.js + 2D HUD/Caption Overlay)
// Rebuildable deterministically from time `t` for seekable frame/still/sheet rendering.
import * as T from 'three';
import { RoundedBoxGeometry } from '../node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js';

const { sin, cos, PI, abs, max, min, floor, pow } = Math;
const clamp = (x, a = 0, b = 1) => max(a, min(x, b));
const ease = (x) => { const c = clamp(x); return c * c * (3 - 2 * c); };
const easeOutBack = (x) => {
  const c = clamp(x);
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * pow(c - 1, 3) + c1 * pow(c - 1, 2);
};
const mix = (a, b, f) => a + (b - a) * f;

// 3-step toon gradient ramp
const gradData = new Uint8Array([90, 90, 90, 255, 185, 185, 185, 255, 255, 255, 255, 255]);
const toonGrad = new T.DataTexture(gradData, 3, 1, T.RGBAFormat);
toonGrad.minFilter = T.NearestFilter;
toonGrad.magFilter = T.NearestFilter;
toonGrad.needsUpdate = true;

const scene = new T.Scene();
const cam = new T.PerspectiveCamera(46, 9 / 16, 0.1, 180);
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFShadowMap;
renderer.toneMapping = T.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const keyLight = new T.DirectionalLight(0xfff4dd, 2.2);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
Object.assign(keyLight.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 70 });
keyLight.shadow.bias = -0.0004;
keyLight.shadow.normalBias = 0.02;
const hemiLight = new T.HemisphereLight(0xfff8ee, 0x8fa8d6, 1.35);
scene.add(keyLight, keyLight.target, hemiLight);
scene.fog = new T.FogExp2(0xd9ecff, 0.015);

// Reusable geometries
const GEOS = {
  box: new T.BoxGeometry(1, 1, 1),
  round: new RoundedBoxGeometry(1, 1, 1, 2, 0.14),
  sphere: new T.SphereGeometry(0.5, 20, 16),
  capsule: new T.CapsuleGeometry(0.32, 0.48, 8, 16),
  limb: new T.CapsuleGeometry(0.11, 0.34, 6, 12),
  cyl: new T.CylinderGeometry(0.5, 0.5, 1, 20),
  torus: new T.TorusGeometry(0.42, 0.12, 10, 24),
  cone: new T.ConeGeometry(0.5, 1, 12),
  bush: new T.DodecahedronGeometry(0.55, 1),
};

const matCache = new Map();
function toonMat(hex, opts = {}) {
  const key = `${hex}_${opts.emissive || 0}_${opts.flat ? 1 : 0}`;
  if (!matCache.has(key)) {
    matCache.set(key, new T.MeshToonMaterial({
      color: hex,
      gradientMap: toonGrad,
      emissive: opts.emissive || 0x000000,
      emissiveIntensity: opts.emissiveIntensity || 0,
    }));
  }
  return matCache.get(key);
}
const outlineMat = new T.MeshBasicMaterial({ color: 0x1a1525, side: T.BackSide });

// Dynamic per-frame root group
let frameRoot = new T.Group();
scene.add(frameRoot);

function addPart(parent, geo, colorHex, pos, scale, rot = [0, 0, 0], outline = true, matOpts = {}) {
  const m = new T.Mesh(geo, toonMat(colorHex, matOpts));
  m.position.set(pos[0], pos[1], pos[2]);
  m.scale.set(scale[0], scale[1], scale[2]);
  m.rotation.set(rot[0], rot[1], rot[2], 'YXZ');
  m.castShadow = true;
  m.receiveShadow = true;
  if (outline) {
    const out = new T.Mesh(geo, outlineMat);
    const pad = 0.032;
    out.scale.set(1 + pad / max(0.25, abs(scale[0])), 1 + pad / max(0.25, abs(scale[1])), 1 + pad / max(0.25, abs(scale[2])));
    m.add(out);
  }
  parent.add(m);
  return m;
}

function addLabelPlate(parent, text, bgHex, fgHex, pos, size = [2.6, 0.7, 0.12], rotY = 0) {
  const g = new T.Group();
  g.position.set(pos[0], pos[1], pos[2]);
  g.rotation.y = rotY;
  addPart(g, GEOS.round, bgHex, [0, 0, 0], size, [0, 0, 0], true);
  const c = document.createElement('canvas');
  c.width = 512; c.height = 144;
  const cx = c.getContext('2d');
  cx.fillStyle = '#' + bgHex.toString(16).padStart(6, '0');
  cx.fillRect(0, 0, 512, 144);
  cx.fillStyle = fgHex;
  cx.font = '900 54px "Arial Black", "Helvetica Neue", sans-serif';
  cx.textAlign = 'center';
  cx.textBaseline = 'middle';
  cx.fillText(text, 256, 74, 470);
  const tex = new T.CanvasTexture(c);
  tex.colorSpace = T.SRGBColorSpace;
  const face = new T.Mesh(
    new T.PlaneGeometry(size[0] * 0.92, size[1] * 0.86),
    new T.MeshBasicMaterial({ map: tex })
  );
  face.position.z = size[2] / 2 + 0.01;
  g.add(face);
  parent.add(g);
  return g;
}

// Toy-3D Character builder (sphere head r=0.5, capsule body, limbs, eyes, eyebrows, mouth)
function buildCharacter(parent, opts) {
  const {
    pos = [0, 0, 0], yaw = 0, scale = 1,
    shirt = 0x6b7280, pants = 0x222738, skin = 0xe8a87c,
    hair = 0x1b1926, hairStyle = 'wavy',
    glasses = false, mustache = false, cap = false, apron = false, backpack = false,
    expr = 'smile', talk = 0, blink = false, bob = 0, headTilt = 0,
    armL = [0, 0, 0.12], armR = [0, 0, -0.12], legL = [0, 0, 0], legR = [0, 0, 0],
    pose = 'stand',
  } = opts;

  const root = new T.Group();
  root.position.set(pos[0], pos[1] + bob, pos[2]);
  root.rotation.y = yaw;
  root.scale.setScalar(scale);

  if (pose === 'lie') {
    root.rotation.x = -PI / 2;
    root.position.y = pos[1] + 0.35;
  }

  // Legs
  addPart(root, GEOS.limb, pants, [-0.17, 0.36, 0], [1, 1, 1], legL);
  addPart(root, GEOS.limb, pants, [0.17, 0.36, 0], [1, 1, 1], legR);
  // Shoes
  addPart(root, GEOS.round, 0x1e2230, [-0.17, 0.1, 0.06], [0.24, 0.16, 0.34]);
  addPart(root, GEOS.round, 0x1e2230, [0.17, 0.1, 0.06], [0.24, 0.16, 0.34]);

  // Torso
  addPart(root, GEOS.capsule, shirt, [0, 0.96, 0], [1.05, 0.92, 0.92]);
  if (apron) {
    addPart(root, GEOS.round, 0x24283b, [0, 0.88, 0.24], [0.56, 0.72, 0.12]);
  }
  if (backpack) {
    addPart(root, GEOS.round, 0x2a3142, [0, 0.98, -0.34], [0.58, 0.68, 0.26]);
    addPart(root, GEOS.round, 0xe8b04a, [0, 1.06, -0.47], [0.32, 0.08, 0.05], [0, 0, 0], false);
  }

  // Arms
  const lPivot = new T.Group();
  lPivot.position.set(-0.42, 1.24, 0);
  lPivot.rotation.set(armL[0], armL[1], armL[2]);
  addPart(lPivot, GEOS.limb, shirt, [0, -0.22, 0], [0.95, 0.92, 0.95]);
  addPart(lPivot, GEOS.sphere, skin, [0, -0.46, 0], [0.22, 0.22, 0.22]);
  root.add(lPivot);

  const rPivot = new T.Group();
  rPivot.position.set(0.42, 1.24, 0);
  rPivot.rotation.set(armR[0], armR[1], armR[2]);
  addPart(rPivot, GEOS.limb, shirt, [0, -0.22, 0], [0.95, 0.92, 0.95]);
  addPart(rPivot, GEOS.sphere, skin, [0, -0.46, 0], [0.22, 0.22, 0.22]);
  root.add(rPivot);

  // Head group (big chunky toy head r=0.5)
  const head = new T.Group();
  head.position.set(0, 1.88, 0);
  head.rotation.z = headTilt;
  addPart(head, GEOS.sphere, skin, [0, 0, 0], [1.0, 0.98, 0.96]);

  // Ears
  addPart(head, GEOS.sphere, skin, [-0.48, -0.02, 0], [0.22, 0.26, 0.16]);
  addPart(head, GEOS.sphere, skin, [0.48, -0.02, 0], [0.22, 0.26, 0.16]);

  // Hair styles
  if (hairStyle === 'wavy') {
    addPart(head, GEOS.sphere, hair, [0, 0.16, -0.04], [1.04, 0.88, 1.02]);
    addPart(head, GEOS.sphere, hair, [-0.2, 0.44, 0.18], [0.44, 0.32, 0.4]);
    addPart(head, GEOS.sphere, hair, [0.16, 0.46, 0.22], [0.48, 0.34, 0.42]);
    addPart(head, GEOS.sphere, hair, [0.35, 0.32, 0.08], [0.36, 0.3, 0.36]);
  } else if (hairStyle === 'ponytail') {
    addPart(head, GEOS.sphere, hair, [0, 0.16, -0.05], [1.04, 0.88, 1.02]);
    addPart(head, GEOS.sphere, hair, [0, 0.06, -0.52], [0.42, 0.56, 0.42]);
  } else if (hairStyle === 'bun') {
    addPart(head, GEOS.sphere, hair, [0, 0.14, -0.05], [1.04, 0.86, 1.02]);
    addPart(head, GEOS.sphere, hair, [0, 0.42, -0.34], [0.42, 0.42, 0.42]);
  } else if (hairStyle === 'short') {
    addPart(head, GEOS.sphere, hair, [0, 0.18, -0.04], [1.02, 0.82, 1.0]);
  }

  if (cap) {
    addPart(head, GEOS.sphere, 0x264653, [0, 0.22, 0], [1.06, 0.65, 1.06]);
    addPart(head, GEOS.round, 0xe76f51, [0, 0.18, 0.42], [0.76, 0.1, 0.42]);
  }

  // Eyes (white spheres + black pupils)
  const eyeScaleY = blink ? 0.12 : 1.0;
  for (const sx of [-0.18, 0.18]) {
    addPart(head, GEOS.sphere, 0xffffff, [sx, 0.04, 0.43], [0.19, 0.21 * eyeScaleY, 0.12], [0, 0, 0], false);
    if (!blink) {
      addPart(head, GEOS.sphere, 0x111118, [sx, 0.04, 0.48], [0.1, 0.11, 0.08], [0, 0, 0], false);
    }
  }

  // Eyebrows
  const browTilt = expr === 'doubt' ? 0.28 : expr === 'shock' ? -0.15 : 0;
  const browY = expr === 'shock' ? 0.23 : 0.19;
  addPart(head, GEOS.round, 0x1b1926, [-0.18, browY, 0.46], [0.19, 0.05, 0.06], [0, 0, browTilt], false);
  addPart(head, GEOS.round, 0x1b1926, [0.18, browY + (expr === 'doubt' ? 0.04 : 0), 0.46], [0.19, 0.05, 0.06], [0, 0, -browTilt], false);

  if (glasses) {
    addPart(head, GEOS.torus, 0x222230, [-0.18, 0.04, 0.49], [0.24, 0.24, 0.12], [0, 0, 0], false);
    addPart(head, GEOS.torus, 0x222230, [0.18, 0.04, 0.49], [0.24, 0.24, 0.12], [0, 0, 0], false);
    addPart(head, GEOS.box, 0x222230, [0, 0.05, 0.49], [0.14, 0.03, 0.04], [0, 0, 0], false);
  }
  if (mustache) {
    addPart(head, GEOS.round, 0x221d2a, [-0.09, -0.11, 0.48], [0.18, 0.07, 0.07], [0, 0, 0.18], false);
    addPart(head, GEOS.round, 0x221d2a, [0.09, -0.11, 0.48], [0.18, 0.07, 0.07], [0, 0, -0.18], false);
  }

    // Mouth (animated with talk amplitude + expression)
  const mouthOpen = clamp(talk, 0, 1);
  if (expr === 'shock') {
    addPart(head, GEOS.sphere, 0x2b1520, [0, -0.22, 0.46], [0.14, 0.14, 0.08], [0, 0, 0], false);
  } else if (mouthOpen > 0.25) {
    addPart(head, GEOS.round, 0x2b1520, [0, -0.21, 0.46], [0.18, 0.045 + 0.07 * mouthOpen, 0.06], [0, 0, 0], false);
  } else if (expr === 'smile') {
    addPart(head, GEOS.round, 0x3b1f2b, [0, -0.2, 0.46], [0.19, 0.045, 0.05], [0, 0, 0], false);
  } else {
    addPart(head, GEOS.round, 0x3b1f2b, [0, -0.21, 0.46], [0.15, 0.038, 0.05], [0, 0, 0], false);
  }

  root.add(head);
  parent.add(root);
  return root;
}

// Rust-orange motorbike (not a mint scooter!)
function buildMotorbike(parent, pos, yaw = 0, wheelSpin = 0, bounce = 0, tilt = 0) {
  const g = new T.Group();
  g.position.set(pos[0], pos[1] + bounce, pos[2]);
  g.rotation.set(0, yaw, tilt, 'YXZ');

  // Wheels
  for (const wz of [-0.72, 0.72]) {
    const w = new T.Group();
    w.position.set(0, 0.36, wz);
    w.rotation.x = wheelSpin;
    addPart(w, GEOS.torus, 0x1e202b, [0, 0, 0], [0.76, 0.76, 0.85], [0, PI / 2, 0]);
    addPart(w, GEOS.cyl, 0xc4cbd6, [0, 0, 0], [0.36, 0.18, 0.36], [0, 0, PI / 2]);
    g.add(w);
  }
  // Frame & rust-orange fuel tank
  addPart(g, GEOS.round, 0x2b3040, [0, 0.56, 0], [0.38, 0.36, 1.35]);
  addPart(g, GEOS.round, 0xc85a28, [0, 0.88, 0.22], [0.46, 0.34, 0.62], [-0.15, 0, 0]);
  // Seat
  addPart(g, GEOS.round, 0x1b1926, [0, 0.82, -0.35], [0.42, 0.18, 0.68]);
  // Front fork + handlebars + headlight
  addPart(g, GEOS.cyl, 0x9aa4b5, [0, 0.78, 0.58], [0.12, 0.78, 0.12], [-0.35, 0, 0]);
  addPart(g, GEOS.round, 0x222634, [0, 1.12, 0.45], [0.82, 0.08, 0.1]);
  addPart(g, GEOS.sphere, 0xffe49e, [0, 0.95, 0.66], [0.24, 0.24, 0.2], [0, 0, 0], true, { emissive: 0xffcf66, emissiveIntensity: 0.7 });
  // Exhaust pipe
  addPart(g, GEOS.cyl, 0x8f98a8, [0.24, 0.38, -0.45], [0.11, 0.85, 0.11], [PI / 2, 0, 0]);

  parent.add(g);
  return g;
}

// Rounded tree & street lamp
function buildStreetProps(parent, streetZStart = -30, streetZEnd = 30) {
  // Road
  addPart(parent, GEOS.box, 0x353b4a, [0, -0.05, 0], [7.2, 0.1, 90], [0, 0, 0], false);
  // Sidewalks
  addPart(parent, GEOS.box, 0xd8cfc2, [-5.6, 0.06, 0], [4.0, 0.22, 90], [0, 0, 0], false);
  addPart(parent, GEOS.box, 0xd8cfc2, [5.6, 0.06, 0], [4.0, 0.22, 90], [0, 0, 0], false);
  // Lane dashes
  for (let z = streetZStart; z <= streetZEnd; z += 4.2) {
    addPart(parent, GEOS.box, 0xf7e7b4, [0, 0.015, z], [0.18, 0.02, 1.8], [0, 0, 0], false);
  }
  // Trees & lamps
  const bgCols = [0xf2c94c, 0xe89c6c, 0x7bc9a6, 0x92a8d1, 0xf2994a];
  for (let i = 0; i < 8; i++) {
    const z = -24 + i * 7.2;
    for (const side of [-1, 1]) {
      const bx = side * 8.4;
      const bh = 5.5 + ((i * 3 + (side > 0 ? 1 : 2)) % 4) * 1.4;
      const col = bgCols[(i + (side > 0 ? 2 : 0)) % bgCols.length];
      addPart(parent, GEOS.round, col, [bx, bh / 2, z], [4.4, bh, 5.2]);
      // Window grid
      for (let wy = 1.6; wy < bh - 0.8; wy += 1.4) {
        for (let wz = -1.4; wz <= 1.4; wz += 1.4) {
          addPart(parent, GEOS.box, 0xfff3d1, [bx - side * 2.22, wy, z + wz], [0.06, 0.72, 0.65], [0, 0, 0], false);
        }
      }
      // Tree
      const tx = side * 4.5;
      addPart(parent, GEOS.cyl, 0x7f4f32, [tx, 0.9, z + 3.2], [0.28, 1.6, 0.28]);
      addPart(parent, GEOS.bush, 0x45a858, [tx, 2.3, z + 3.2], [1.65, 1.65, 1.65]);
    }
  }
}

// Shop scene builder (parameterized by stop config!)
function buildShopScene(parent, stopCfg, opts = {}) {
  const { wallColor, signText, accentColor } = stopCfg;
  // Floor & walls
  addPart(parent, GEOS.box, 0xeae2d3, [0, -0.05, 0], [12, 0.1, 10], [0, 0, 0], false);
  addPart(parent, GEOS.box, wallColor, [0, 3.2, -3.5], [12, 6.6, 0.3], [0, 0, 0], false);
  addPart(parent, GEOS.box, wallColor, [-5.8, 3.2, 0], [0.3, 6.6, 10], [0, 0, 0], false);
  addPart(parent, GEOS.box, wallColor, [5.8, 3.2, 0], [0.3, 6.6, 10], [0, 0, 0], false);

  // Shop sign plate mounted on the counter front (matching reference framing, zero overlap with hook caption)
  if (stopCfg.id !== 'garage') {
    addPart(parent, GEOS.round, 0x7c4d34, [0, 0.55, -0.3], [3.8, 1.1, 1.1]);
    addPart(parent, GEOS.round, accentColor, [0, 1.12, -0.3], [3.95, 0.1, 1.22]);
    addLabelPlate(parent, signText, 0x181c28, '#e8b04a', [0, 0.56, 0.30], [2.8, 0.54, 0.10]);
  } else {
    // garage counter/sign handled inside buildShopScene
  }

  // Stop-specific props
  if (stopCfg.id === 'textiles') {
    // Thick bill register + calculator + fabric rolls
    addPart(parent, GEOS.round, 0xc93b3b, [-0.55, 1.24, -0.25], [0.75, 0.16, 0.55], [0, 0.12, 0]);
    addPart(parent, GEOS.round, 0x2c3345, [0.45, 1.22, -0.2], [0.36, 0.09, 0.48], [0.1, -0.2, 0]);
    for (let i = 0; i < 4; i++) {
      addPart(parent, GEOS.cyl, [0xe63946, 0x457b9d, 0xf4a261, 0x2a9d8f][i], [-2.8 + i * 0.45, 1.8, -2.9], [0.36, 1.2, 0.36]);
    }
  } else if (stopCfg.id === 'clinic') {
    // Monitor with Excel grid + sticky notes (offset to right so Neha is clearly visible)
    addPart(parent, GEOS.round, 0x222736, [1.28, 1.65, -0.35], [1.05, 0.72, 0.12]);
    addPart(parent, GEOS.box, 0xd8f3dc, [1.28, 1.65, -0.28], [0.92, 0.58, 0.02], [0, 0, 0], false);
    addPart(parent, GEOS.cyl, 0x33394a, [1.28, 1.24, -0.35], [0.14, 0.22, 0.14]);
    const noteCols = [0xffe066, 0xff8fa3, 0x72efdd, 0xfec89a];
    for (let i = 0; i < 6; i++) {
      addPart(parent, GEOS.box, noteCols[i % 4], [-2.2 + (i % 3) * 0.55, 2.3 + floor(i / 3) * 0.55, -3.32], [0.35, 0.35, 0.03], [0, 0, (i % 2 ? 0.1 : -0.1)], false);
    }
  } else if (stopCfg.id === 'garage') {
    // Tyre stack left + whiteboard center-left + car on red lift right + front tool bench with sign
    for (let i = 0; i < 3; i++) {
      addPart(parent, GEOS.torus, 0x1e202b, [-2.2, 0.22 + i * 0.32, -1.5], [0.9, 0.9, 1.05], [PI / 2, 0, 0]);
    }
    // Whiteboard
    addPart(parent, GEOS.round, 0xf8f9fa, [-1.5, 2.35, -3.15], [1.9, 1.15, 0.12]);
    addPart(parent, GEOS.box, 0xe63946, [-1.5, 2.55, -3.07], [1.1, 0.12, 0.02], [0, 0, 0], false);
    // Car body on red lift (right side, higher up so Salim Bhai is clearly visible beside it)
    addPart(parent, GEOS.box, 0xe63946, [1.85, 0.7, -1.2], [0.22, 1.4, 0.22]);
    addPart(parent, GEOS.round, 0x457b9d, [1.85, 1.65, -1.2], [1.85, 0.68, 2.7]);
    addPart(parent, GEOS.round, 0x6296b8, [1.85, 2.12, -1.35], [1.45, 0.48, 1.45]);
    for (const wx of [0.95, 2.75]) {
      for (const wz of [-2.1, -0.3]) {
        addPart(parent, GEOS.torus, 0x1e202b, [wx, 1.25, wz], [0.6, 0.6, 0.75], [0, PI / 2, 0]);
      }
    }
    // Tool bench + sign centered
    addPart(parent, GEOS.round, 0x334155, [0, 0.45, -0.3], [2.4, 0.9, 0.9]);
    addLabelPlate(parent, signText, 0x181c28, '#e8b04a', [0, 0.48, 0.20], [2.2, 0.48, 0.10]);
  } else if (stopCfg.id === 'coaching') {
    // Fee ledger + parents queueing behind
    addPart(parent, GEOS.round, 0x2b6cb0, [-0.4, 1.23, -0.2], [0.85, 0.14, 0.58], [0, -0.1, 0]);
    addPart(parent, GEOS.round, 0xfefae0, [-0.4, 1.31, -0.2], [0.72, 0.04, 0.48], [0, -0.1, 0], false);
    // Queue of 2 parents behind Karan
    buildCharacter(parent, { pos: [-1.7, 0, 1.9], yaw: 0.4, shirt: 0x457b9d, hairStyle: 'short', expr: 'neutral' });
    buildCharacter(parent, { pos: [-2.4, 0, 3.0], yaw: 0.3, shirt: 0xe76f51, hairStyle: 'bun', expr: 'doubt' });
  }
}

// Sky gradient background helper
function drawSky(ctx, W, H, tNorm) {
  // morning peach (0.0) -> afternoon cyan (0.45) -> dusk violet (1.0)
  let topCol, midCol, botCol;
  if (tNorm < 0.45) {
    const f = ease(tNorm / 0.45);
    topCol = mixHex('#ff9e7d', '#4ea8de', f);
    midCol = mixHex('#ffd1a9', '#90e0ef', f);
    botCol = mixHex('#fff1d6', '#caf0f8', f);
  } else {
    const f = ease((tNorm - 0.45) / 0.55);
    topCol = mixHex('#4ea8de', '#3c2a6b', f);
    midCol = mixHex('#90e0ef', '#8b5fbf', f);
    botCol = mixHex('#caf0f8', '#f2a679', f);
  }
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, topCol);
  g.addColorStop(0.55, midCol);
  g.addColorStop(1, botCol);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  scene.fog.color.set(botCol);
}

function mixHex(c1, c2, f) {
  const a = parseInt(c1.slice(1), 16), b = parseInt(c2.slice(1), 16);
  const r = Math.round(mix((a >> 16) & 255, (b >> 16) & 255, f));
  const g = Math.round(mix((a >> 8) & 255, (b >> 8) & 255, f));
  const bl = Math.round(mix(a & 255, b & 255, f));
  return `rgb(${r},${g},${bl})`;
}

// Overlay Canvas & Logo Image
const out = document.createElement('canvas');
const ctx = out.getContext('2d');
let W = 1080, H = 1920, plan = null, logoImg = null;

window.setup = async (width, story) => {
  W = out.width = width;
  H = out.height = Math.round((width * 16) / 9);
  renderer.setSize(W, H);
  plan = story;
  document.body.append(out);
  if (story.logoDataUrl) {
    logoImg = new Image();
    await new Promise((res) => {
      logoImg.onload = res;
      logoImg.onerror = res;
      logoImg.src = story.logoDataUrl;
    });
  }
};

function roundRect(x, y, w, h, r) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
}

function drawHUD(sIdx, curShot, t) {
  const sc = W / 1080;
  const barH = 120 * sc;
  // Top dark pill bar
  ctx.save();
  ctx.fillStyle = 'rgba(16, 19, 28, 0.90)';
  roundRect(24 * sc, 20 * sc, W - 48 * sc, 72 * sc, 18 * sc);
  ctx.fill();
  ctx.strokeStyle = 'rgba(232, 176, 74, 0.35)';
  ctx.lineWidth = 2 * sc;
  ctx.stroke();

  // Real logo on left (never redrawn)
  let textX = 42 * sc;
  if (logoImg && logoImg.naturalWidth > 0) {
    const lh = 34 * sc;
    const lw = (logoImg.naturalWidth / logoImg.naturalHeight) * lh;
    ctx.drawImage(logoImg, 40 * sc, 39 * sc, lw, lh);
    textX = 48 * sc + lw;
  }

  ctx.fillStyle = '#ffffff';
  ctx.font = `800 ${Math.round(21 * sc)}px "Helvetica Neue", Arial, sans-serif`;
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.fillText('CUSTOM SOFTWARE', textX + 6 * sc, 56 * sc);

  // Right chip
  const chip = curShot.chip || 'AHMEDABAD - PEHLA DIN';
  ctx.font = `800 ${Math.round(20 * sc)}px "Helvetica Neue", Arial, sans-serif`;
  const chipW = ctx.measureText(chip).width + 34 * sc;
  ctx.fillStyle = 'rgba(232, 176, 74, 0.18)';
  roundRect(W - 38 * sc - chipW, 34 * sc, chipW, 44 * sc, 22 * sc);
  ctx.fill();
  ctx.strokeStyle = '#e8b04a';
  ctx.lineWidth = 1.8 * sc;
  ctx.stroke();
  ctx.fillStyle = '#e8b04a';
  ctx.textAlign = 'center';
  ctx.fillText(chip, W - 38 * sc - chipW / 2, 56 * sc);

  // Thin progress bar
  const prog = clamp(t / plan.duration);
  ctx.fillStyle = 'rgba(255,255,255,0.16)';
  roundRect(36 * sc, 102 * sc, W - 72 * sc, 5 * sc, 3 * sc);
  ctx.fill();
  ctx.fillStyle = '#e8b04a';
  roundRect(36 * sc, 102 * sc, (W - 72 * sc) * prog, 5 * sc, 3 * sc);
  ctx.fill();

  // 4 progress dots
  const dots = curShot.dots || [0, 0, 0, 0];
  const dotColors = {
    0: 'rgba(255,255,255,0.22)', // pending
    1: '#e8b04a',                // active
    2: '#e63946',                // red (NA)
    3: '#f4a261',                // amber (BAAD MEIN)
    4: '#2ecc71',                // green (DEMO / DEAL)
  };
  const startX = W / 2 - 96 * sc;
  for (let i = 0; i < 4; i++) {
    const cx = startX + i * 64 * sc;
    const cy = 136 * sc;
    const st = dots[i] || 0;
    ctx.beginPath();
    ctx.arc(cx, cy, 17 * sc, 0, PI * 2);
    ctx.fillStyle = dotColors[st];
    ctx.fill();
    if (st === 1) {
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 3 * sc;
      ctx.stroke();
    }
    ctx.fillStyle = st === 0 ? '#cbd5e1' : '#111827';
    ctx.font = `900 ${Math.round(18 * sc)}px "Helvetica Neue", Arial, sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(String(i + 1), cx, cy + 1 * sc);
  }
  ctx.restore();
}

function drawCaptions(curShot, t) {
  const sc = W / 1080;
  // Upper-third hook caption (gold highlight for **...**)
  if (curShot.hook) {
    ctx.save();
    const parts = curShot.hook.split(/(\*\*.*?\*\*)/g).filter(Boolean).map((seg) => ({
      text: seg.replace(/\*\*/g, ''),
      hi: seg.startsWith('**') && seg.endsWith('**'),
    }));
    ctx.font = `900 ${Math.round(44 * sc)}px "Arial Black", "Helvetica Neue", sans-serif`;
    const totalW = parts.reduce((acc, p) => acc + ctx.measureText(p.text).width, 0);
    // Word wrap into max 2 lines if wide
    const maxW = W - 110 * sc;
    const lines = [[]];
    let curW = 0;
    for (const part of parts) {
      const words = part.text.split(/(\s+)/);
      for (const w of words) {
        if (!w) continue;
        const ww = ctx.measureText(w).width;
        if (curW + ww > maxW && lines[lines.length - 1].length > 0 && w.trim()) {
          lines.push([]);
          curW = 0;
        }
        lines[lines.length - 1].push({ text: w, hi: part.hi });
        curW += ww;
      }
    }
    const baseY = 235 * sc;
    for (let li = 0; li < lines.length; li++) {
      const line = lines[li];
      const lw = line.reduce((a, b) => a + ctx.measureText(b.text).width, 0);
      let x = (W - lw) / 2;
      const y = baseY + li * 54 * sc;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      for (const seg of line) {
        ctx.lineWidth = 10 * sc;
        ctx.strokeStyle = 'rgba(10, 12, 20, 0.88)';
        ctx.strokeText(seg.text, x, y);
        ctx.fillStyle = seg.hi ? '#e8b04a' : '#ffffff';
        ctx.fillText(seg.text, x, y);
        x += ctx.measureText(seg.text).width;
      }
    }
    ctx.restore();
  }

  // Lower-third running caption positioned cleanly above Instagram bottom UI safe-zone
  const grad = ctx.createLinearGradient(0, H - 540 * sc, 0, H);
  grad.addColorStop(0, 'rgba(10, 12, 20, 0)');
  grad.addColorStop(0.35, 'rgba(10, 12, 20, 0.62)');
  grad.addColorStop(1, 'rgba(10, 12, 20, 0.92)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, H - 540 * sc, W, 540 * sc);

  const shotWords = (plan.words || []).filter((w) => w[0] >= curShot.at - 0.05 && w[0] < curShot.end + 0.05);
  if (shotWords.length) {
    ctx.save();
    ctx.font = `800 ${Math.round(36 * sc)}px "Helvetica Neue", Arial, sans-serif`;
    const maxW = W - 120 * sc;
    const rows = [[]];
    let rw = 0;
    for (const w of shotWords) {
      const txt = w[2] + ' ';
      const ww = ctx.measureText(txt).width;
      if (rw + ww > maxW && rows[rows.length - 1].length > 0) {
        rows.push([]);
        rw = 0;
      }
      rows[rows.length - 1].push(w);
      rw += ww;
    }
    const startY = H - 365 * sc - (rows.length - 1) * 46 * sc;
    for (let r = 0; r < rows.length; r++) {
      const row = rows[r];
      const fullW = row.reduce((a, w) => a + ctx.measureText(w[2] + ' ').width, 0);
      let x = (W - fullW) / 2;
      const y = startY + r * 46 * sc;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      for (const w of row) {
        const revealed = t >= w[0];
        const active = t >= w[0] && t <= w[1] + 0.08;
        ctx.globalAlpha = revealed ? 1.0 : 0.25;
        ctx.lineWidth = 7 * sc;
        ctx.strokeStyle = 'rgba(0,0,0,0.85)';
        ctx.strokeText(w[2] + ' ', x, y);
        ctx.fillStyle = active ? '#e8b04a' : '#ffffff';
        ctx.fillText(w[2] + ' ', x, y);
        x += ctx.measureText(w[2] + ' ').width;
      }
    }
    ctx.restore();
  }
}

function drawOverlays(curShot, s, p, t) {
  const sc = W / 1080;
  const ov = curShot.overlay;
  if (!ov) return;

  if (ov.type === 'stamp') {
    const slam = clamp(s / 0.28);
    const scale = slam < 1 ? mix(2.2, 1.0, easeOutBack(slam)) : 1.0;
    ctx.save();
    ctx.translate(W / 2, H * 0.62);
    ctx.rotate((-8 * PI) / 180);
    ctx.scale(scale, scale);
    const bw = 640 * sc, bh = 190 * sc;
    ctx.shadowColor = 'rgba(0,0,0,0.45)';
    ctx.shadowBlur = 24 * sc;
    ctx.fillStyle = ov.color === 'amber' ? 'rgba(244, 162, 97, 0.18)' : 'rgba(230, 57, 70, 0.18)';
    roundRect(-bw / 2, -bh / 2, bw, bh, 24 * sc);
    ctx.fill();
    ctx.lineWidth = 14 * sc;
    ctx.strokeStyle = ov.color === 'amber' ? '#f4a261' : '#e63946';
    ctx.stroke();
    ctx.fillStyle = ov.color === 'amber' ? '#ffd166' : '#ff4d5a';
    ctx.font = `900 ${Math.round(60 * sc)}px "Arial Black", sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(ov.text, 0, 0);
    ctx.restore();
  } else if (ov.type === 'bubble') {
    const pop = easeOutBack(clamp(s / 0.25));
    ctx.save();
    ctx.translate(W / 2, H * 0.64);
    ctx.scale(pop, pop);
    const bw = 720 * sc, bh = 120 * sc;
    ctx.shadowColor = 'rgba(0,0,0,0.32)';
    ctx.shadowBlur = 20 * sc;
    ctx.fillStyle = '#ffffff';
    roundRect(-bw / 2, -bh / 2, bw, bh, 24 * sc);
    ctx.fill();
    ctx.fillStyle = '#181c28';
    ctx.font = `800 ${Math.round(32 * sc)}px "Helvetica Neue", Arial, sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(ov.text, 0, 0);
    ctx.restore();
  } else if (ov.type === 'phone_card') {
    const pop = easeOutBack(clamp(s / 0.3));
    ctx.save();
    ctx.translate(W / 2, H * 0.48 + sin(t * 2.5) * 6 * sc);
    ctx.scale(pop, pop);
    const cw = 680 * sc, ch = 360 * sc;
    ctx.shadowColor = 'rgba(0,0,0,0.4)';
    ctx.shadowBlur = 30 * sc;
    ctx.fillStyle = '#ffffff';
    roundRect(-cw / 2, -ch / 2, cw, ch, 28 * sc);
    ctx.fill();
    // Header
    ctx.fillStyle = '#075e54';
    roundRect(-cw / 2, -ch / 2, cw, 82 * sc, [28 * sc, 28 * sc, 0, 0]);
    ctx.fill();
    ctx.fillStyle = '#ffffff';
    ctx.font = `800 ${Math.round(28 * sc)}px "Helvetica Neue", Arial, sans-serif`;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(ov.title, -cw / 2 + 32 * sc, -ch / 2 + 41 * sc);
    // Body lines
    ctx.fillStyle = '#dcf8c6';
    roundRect(-cw / 2 + 32 * sc, -ch / 2 + 114 * sc, cw - 64 * sc, 108 * sc, 18 * sc);
    ctx.fill();
    ctx.fillStyle = '#111827';
    ctx.font = `700 ${Math.round(28 * sc)}px "Helvetica Neue", Arial, sans-serif`;
    ctx.fillText(ov.line1, -cw / 2 + 54 * sc, -ch / 2 + 168 * sc);
    ctx.fillStyle = '#25d366';
    roundRect(-cw / 2 + 32 * sc, -ch / 2 + 244 * sc, 280 * sc, 64 * sc, 16 * sc);
    ctx.fill();
    ctx.fillStyle = '#ffffff';
    ctx.font = `900 ${Math.round(24 * sc)}px "Helvetica Neue", Arial, sans-serif`;
    ctx.textAlign = 'center';
    ctx.fillText(ov.badge || 'AUTO SENT', -cw / 2 + 172 * sc, -ch / 2 + 276 * sc);
    ctx.restore();
  } else if (ov.type === 'alert_card') {
    const pop = easeOutBack(clamp(s / 0.25));
    const pulse = 1 + 0.03 * sin(t * 10);
    ctx.save();
    ctx.translate(W / 2, H * 0.47);
    ctx.scale(pop * pulse, pop * pulse);
    const cw = 680 * sc, ch = 260 * sc;
    ctx.shadowColor = 'rgba(230,57,70,0.45)';
    ctx.shadowBlur = 32 * sc;
    ctx.fillStyle = '#181c28';
    roundRect(-cw / 2, -ch / 2, cw, ch, 24 * sc);
    ctx.fill();
    ctx.lineWidth = 6 * sc;
    ctx.strokeStyle = '#e63946';
    ctx.stroke();
    ctx.fillStyle = '#e63946';
    roundRect(-cw / 2 + 28 * sc, -ch / 2 + 28 * sc, 210 * sc, 46 * sc, 12 * sc);
    ctx.fill();
    ctx.fillStyle = '#ffffff';
    ctx.font = `900 ${Math.round(22 * sc)}px "Helvetica Neue", Arial, sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('LOW STOCK ALERT', -cw / 2 + 133 * sc, -ch / 2 + 51 * sc);
    ctx.fillStyle = '#ffffff';
    ctx.font = `900 ${Math.round(62 * sc)}px "Arial Black", sans-serif`;
    ctx.fillText(ov.text, 0, 26 * sc);
    ctx.restore();
  } else if (ov.type === 'green_card') {
    const pop = easeOutBack(clamp(s / 0.25));
    ctx.save();
    ctx.translate(W / 2, H * 0.45);
    ctx.scale(pop, pop);
    const cw = 560 * sc, ch = 210 * sc;
    ctx.shadowColor = 'rgba(46,204,113,0.45)';
    ctx.shadowBlur = 30 * sc;
    ctx.fillStyle = '#10b981';
    roundRect(-cw / 2, -ch / 2, cw, ch, 28 * sc);
    ctx.fill();
    ctx.lineWidth = 6 * sc;
    ctx.strokeStyle = '#ffffff';
    ctx.stroke();
    ctx.fillStyle = '#ffffff';
    ctx.font = `900 ${Math.round(58 * sc)}px "Arial Black", sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(ov.text, 0, 0);
    ctx.restore();
  } else if (ov.type === 'scoreboard') {
    // 4 counters across the bottom-middle
    const items = [
      { label: 'NA', val: '1', col: '#e63946' },
      { label: 'BAAD MEIN', val: '1', col: '#f4a261' },
      { label: 'DEMO', val: '1', col: '#2ecc71' },
      { label: 'DEAL', val: '1', col: '#2ecc71' },
    ];
    const bw = 210 * sc, gap = 22 * sc;
    const totalW = items.length * bw + (items.length - 1) * gap;
    const startX = (W - totalW) / 2;
    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      const x = startX + i * (bw + gap);
      const y = H * 0.62;
      ctx.save();
      ctx.fillStyle = 'rgba(18, 22, 34, 0.92)';
      roundRect(x, y, bw, 130 * sc, 20 * sc);
      ctx.fill();
      ctx.lineWidth = 4 * sc;
      ctx.strokeStyle = it.col;
      ctx.stroke();
      ctx.fillStyle = it.col;
      ctx.font = `900 ${Math.round(48 * sc)}px "Arial Black", sans-serif`;
      ctx.textAlign = 'center';
      ctx.fillText(it.val, x + bw / 2, y + 54 * sc);
      ctx.fillStyle = '#ffffff';
      ctx.font = `800 ${Math.round(22 * sc)}px "Helvetica Neue", Arial, sans-serif`;
      ctx.fillText(it.label, x + bw / 2, y + 98 * sc);
      ctx.restore();
    }
  } else if (ov.type === 'end_card') {
    // Full dark gold-glow end card
    ctx.save();
    const bg = ctx.createRadialGradient(W / 2, H * 0.42, 40 * sc, W / 2, H * 0.42, 620 * sc);
    bg.addColorStop(0, 'rgba(232, 176, 74, 0.28)');
    bg.addColorStop(0.55, 'rgba(18, 20, 32, 0.95)');
    bg.addColorStop(1, '#0b0d14');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Real tm_logo.png large
    if (logoImg && logoImg.naturalWidth > 0) {
      const lw = 680 * sc;
      const lh = (logoImg.naturalHeight / logoImg.naturalWidth) * lw;
      ctx.shadowColor = 'rgba(232, 176, 74, 0.65)';
      ctx.shadowBlur = 36 * sc;
      ctx.drawImage(logoImg, (W - lw) / 2, H * 0.34 - lh / 2, lw, lh);
      ctx.shadowBlur = 0;
    }

    // Gold CTA pill
    const cw = 760 * sc, ch = 128 * sc;
    ctx.fillStyle = '#e8b04a';
    roundRect((W - cw) / 2, H * 0.52, cw, ch, 28 * sc);
    ctx.fill();
    ctx.fillStyle = '#111827';
    ctx.font = `900 ${Math.round(42 * sc)}px "Arial Black", sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('COMMENT KARO: SOFTWARE', W / 2, H * 0.52 + ch / 2);

    // Free demo badge
    const fw = 320 * sc, fh = 68 * sc;
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    roundRect((W - fw) / 2, H * 0.64, fw, fh, 34 * sc);
    ctx.fill();
    ctx.strokeStyle = '#e8b04a';
    ctx.lineWidth = 3 * sc;
    ctx.stroke();
    ctx.fillStyle = '#ffffff';
    ctx.font = `800 ${Math.round(30 * sc)}px "Helvetica Neue", Arial, sans-serif`;
    ctx.fillText('Free demo', W / 2, H * 0.64 + fh / 2);
    ctx.restore();
  }
}

window.frame = (timeSec) => {
  const t = clamp(timeSec, 0, plan.duration - 0.001);
  // Find current shot
  let sIdx = 0;
  for (let i = 0; i < plan.shots.length; i++) {
    if (t >= plan.shots[i].at) sIdx = i;
  }
  const curShot = plan.shots[sIdx];
  const nextAt = plan.shots[sIdx + 1]?.at ?? plan.duration;
  curShot.end = nextAt;
  const s = t - curShot.at;
  const p = clamp(s / max(0.1, nextAt - curShot.at));

  // Clear frameRoot
  scene.remove(frameRoot);
  frameRoot = new T.Group();
  scene.add(frameRoot);

  // Sky
  drawSky(ctx, W, H, t / plan.duration);

  // Audio amplitude / talk envelope from words
  const speaking = (plan.words || []).some((w) => t >= w[0] && t <= w[1]);
  const talkAmp = speaking ? 0.35 + 0.55 * abs(sin(t * 22)) : 0;
  const blink = (t % 3.8) > 3.68;
  const bob = sin(t * 3.5) * 0.03;

  // Stamp shake
  let shakeX = 0, shakeY = 0;
  if (curShot.overlay?.type === 'stamp' && s < 0.25) {
    const mag = (1 - s / 0.25) * 0.14;
    shakeX = sin(t * 95) * mag;
    shakeY = cos(t * 110) * mag;
  }

  const stops = plan.stops || {};
  const karanBase = {
    shirt: 0x6b7280, pants: 0x1f2937, skin: 0xe29f72,
    hair: 0x181622, hairStyle: 'wavy', backpack: true,
    blink, bob, talk: talkAmp, headTilt: sin(t * 2.2) * 0.06,
  };

  const st = curShot.scene;
  if (st === 'bike_chase' || st === 'bike_street_2' || st === 'bike_dusk' || st === 'golden_hour') {
    buildStreetProps(frameRoot);
    const zPos = mix(10, -14, p);
    const wheelSpin = t * 14;
    const bounce = abs(sin(t * 12)) * 0.035;
    buildMotorbike(frameRoot, [0, 0, zPos], PI, wheelSpin, bounce, sin(t * 2) * 0.03);
    buildCharacter(frameRoot, {
      ...karanBase,
      pos: [0, 0.56, zPos + 0.15], yaw: PI,
      expr: st === 'golden_hour' ? 'smile' : 'talk',
      armL: [-0.85, 0, 0.1], armR: [-0.85, 0, -0.1],
      legL: [-0.3, 0, 0.18], legR: [-0.3, 0, -0.18],
    });
    if (st === 'golden_hour') {
      // Front 3/4 golden hour shot
      cam.position.set(2.4, 2.2, zPos - 4.2);
      cam.lookAt(0, 1.5, zPos);
    } else {
      // Street-level chase shot behind bike
      cam.position.set(0.6 + sin(t) * 0.2, 2.35, zPos + 4.8);
      cam.lookAt(0, 1.4, zPos - 4.0);
    }
  } else if (st === 'karan_wave') {
    buildStreetProps(frameRoot);
    buildMotorbike(frameRoot, [1.05, 0, 0], PI * 0.85, 0, 0, 0.08);
    buildCharacter(frameRoot, {
      ...karanBase,
      pos: [-0.45, 0, 0.3], yaw: 0.12,
      expr: 'smile',
      armR: [-0.1, 0, -2.3 + sin(t * 10) * 0.35],
    });
    cam.position.set(0.1, 1.85, 5.2 + mix(0.4, -0.3, ease(p)));
    cam.lookAt(0.15, 1.4, 0);
  } else if (st.startsWith('stop1')) {
    buildShopScene(frameRoot, stops.stop1);
    buildCharacter(frameRoot, {
      pos: [0.3, 0, -1.2], yaw: 0.05, shirt: 0xf4f1de, skin: 0xd99364,
      hairStyle: 'short', mustache: true,
      expr: st === 'stop1_stamp' ? 'doubt' : 'talk',
      talk: st === 'stop1_intro' ? talkAmp : 0, blink, bob,
      armR: [-0.5, 0, -0.25],
    });
    buildCharacter(frameRoot, { ...karanBase, pos: [-1.25, 0, 1.1], yaw: 2.6, expr: 'neutral' });
    const push = st === 'stop1_intro' ? mix(4.7, 3.8, ease(p)) : 4.3;
    cam.position.set(-0.2 + shakeX, 2.05 + shakeY, push);
    cam.lookAt(0, 1.75, -1.2);
  } else if (st.startsWith('stop2')) {
    buildShopScene(frameRoot, stops.stop2);
    buildCharacter(frameRoot, {
      pos: [0.1, 0, -1.2], yaw: -0.1, shirt: 0x0f766e, skin: 0xe6ad85,
      hairStyle: 'ponytail',
      expr: st === 'stop2_stamp' ? 'doubt' : 'talk',
      talk: st === 'stop2_intro' ? talkAmp : 0, blink, bob,
      armL: [-0.7, 0.2, 0.2],
    });
    buildCharacter(frameRoot, { ...karanBase, pos: [-1.25, 0, 1.1], yaw: 2.55, expr: 'smile', armR: [-0.8, 0, -0.2] });
    cam.position.set(-0.2 + shakeX, 2.05 + shakeY, mix(4.6, 3.9, ease(p)));
    cam.lookAt(0.1, 1.75, -1.1);
  } else if (st.startsWith('stop3')) {
    buildShopScene(frameRoot, stops.stop3);
    const busy = st === 'stop3_intro';
    buildCharacter(frameRoot, {
      pos: [0.35, 0, -1.15],
      yaw: busy ? 0.65 : -0.1,
      shirt: 0x374151, skin: 0xcf875b, hairStyle: 'short', cap: true, apron: true,
      pose: 'stand',
      expr: st === 'stop3_win' ? 'smile' : st === 'stop3_alert' ? 'shock' : 'neutral',
      talk: st === 'stop3_win' ? talkAmp : 0, blink, bob,
      armL: st === 'stop3_win' ? [-0.4, 0, 1.2] : [-0.6, 0, 0.25],
      armR: busy ? [-0.9, 0.3, -0.2] : [0, 0, -0.15],
    });
    buildCharacter(frameRoot, { ...karanBase, pos: [-1.25, 0, 1.05], yaw: 2.5, expr: st === 'stop3_win' ? 'smile' : 'talk' });
    cam.position.set(-0.2, 2.05, mix(4.9, 4.1, ease(p)));
    cam.lookAt(0, 1.75, -1.1);
  } else if (st.startsWith('stop4')) {
    buildShopScene(frameRoot, stops.stop4);
    buildCharacter(frameRoot, {
      pos: [0.3, 0, -1.2], yaw: -0.08, shirt: 0x9b2226, skin: 0xdfa074,
      hairStyle: 'bun', glasses: true,
      expr: st === 'stop4_win' ? 'smile' : 'talk',
      talk: st === 'stop4_intro' ? talkAmp : 0, blink, bob,
      armR: st === 'stop4_win' ? [-0.2, 0, -1.4] : [-0.4, 0, -0.15],
    });
    buildCharacter(frameRoot, { ...karanBase, pos: [-1.15, 0, 1.05], yaw: 2.5, expr: 'smile' });
    cam.position.set(-0.2, 2.05, mix(4.8, 4.0, ease(p)));
    cam.lookAt(0, 1.75, -1.1);
  } else if (st === 'scoreboard') {
    // Upright 4 colored doors side-by-side (matching reference AAJ KA HISAAB framing)
    const doors = [
      { col: 0xe63946, name: 'SHAH TEXTILES' },
      { col: 0xf4a261, name: 'CARE CLINIC' },
      { col: 0x2ecc71, name: 'SALIM GARAGE' },
      { col: 0x2ecc71, name: 'BRIGHT COACHING' },
    ];
    addPart(frameRoot, GEOS.box, 0xf2e8cf, [0, -0.1, 0], [16, 0.2, 14], [0, 0, 0], false);
    addPart(frameRoot, GEOS.box, 0xe8c59e, [0, 3.0, -2.4], [16, 6.4, 0.4], [0, 0, 0], false);
    for (let i = 0; i < 4; i++) {
      const x = -3.3 + i * 2.2;
      // Door frame + colored door + gold handle + label above
      addPart(frameRoot, GEOS.round, 0xffffff, [x, 1.75, -2.08], [1.92, 3.45, 0.18]);
      addPart(frameRoot, GEOS.round, doors[i].col, [x, 1.72, -1.96], [1.72, 3.22, 0.18]);
      addPart(frameRoot, GEOS.sphere, 0xe8b04a, [x + 0.58, 1.65, -1.82], [0.18, 0.18, 0.18]);
      addLabelPlate(frameRoot, doors[i].name, 0x161a26, '#ffffff', [x, 3.85, -1.95], [1.95, 0.46, 0.14], 0);
    }
    cam.position.set(0, 2.65, 12.6);
    cam.lookAt(0, 1.85, -1.9);
  } else {
    // end_card background
    buildStreetProps(frameRoot);
    cam.position.set(0, 3, 8);
    cam.lookAt(0, 2, 0);
  }

  keyLight.position.set(8, 14, 10);
  keyLight.target.position.set(0, 1, 0);
  renderer.render(scene, cam);

  // Composite WebGL canvas onto 2D overlay canvas
  ctx.drawImage(renderer.domElement, 0, 0, W, H);
  if (curShot.overlay?.type === 'end_card') {
    drawOverlays(curShot, s, p, t);
  } else {
    drawOverlays(curShot, s, p, t);
    drawHUD(sIdx, curShot, t);
    drawCaptions(curShot, t);
  }

  return out.toDataURL('image/jpeg', 0.92).split(',')[1];
};
