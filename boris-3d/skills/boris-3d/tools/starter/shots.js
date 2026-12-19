// Starter scene for the Boris 3D skill. Replace the scene, keep the contract:
//   window.FILM = { width, height, fps, duration }   and   window.renderAt(t)   (t in seconds)
// Everything on screen is a pure function of t. No clocks, no unseeded random numbers.
import * as THREE from 'three';

const q = new URLSearchParams(location.search);
const FILM = window.FILM = {
  width: +q.get('w') || __WIDTH__,
  height: +q.get('h') || __HEIGHT__,
  fps: +q.get('fps') || __FPS__,
  duration: __DURATION__,
};

// ---------- helpers ----------
export const clamp01 = (x) => Math.min(1, Math.max(0, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const ease = {
  inOut: (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2),
  out: (k) => 1 - Math.pow(1 - k, 3),
  back: (k) => { const c = 1.70158; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); },
};
// progress of t between a and b, clamped to 0..1
export const span = (t, a, b) => clamp01((t - a) / (b - a));
// seeded random numbers (mulberry32): const rnd = seeded(7); rnd() -> 0..1, same every run
export function seeded(seed) {
  let s = seed >>> 0;
  return () => { s += 0x6D2B79F5; let r = Math.imul(s ^ (s >>> 15), 1 | s);
    r ^= r + Math.imul(r ^ (r >>> 7), 61 | r); return ((r ^ (r >>> 14)) >>> 0) / 4294967296; };
}

// ---------- canvases ----------
const stage = document.getElementById('stage');
const canvas = document.getElementById('film');
const overlay = document.getElementById('overlay');
stage.style.width = FILM.width + 'px';
stage.style.height = FILM.height + 'px';
overlay.width = FILM.width; overlay.height = FILM.height;
const ctx = overlay.getContext('2d');

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(FILM.width, FILM.height, true);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

// ---------- scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color('#0b0b0e');
scene.fog = new THREE.Fog('#0b0b0e', 9, 22);

const camera = new THREE.PerspectiveCamera(35, FILM.width / FILM.height, 0.1, 100);

const key = new THREE.DirectionalLight('#fff1d6', 2.6);
key.position.set(4, 7, 5);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -6; key.shadow.camera.right = 6;
key.shadow.camera.top = 6; key.shadow.camera.bottom = -6;
scene.add(key);
const rim = new THREE.DirectionalLight('#8f87ff', 1.8);
rim.position.set(-5, 4, -6);
scene.add(rim);
scene.add(new THREE.HemisphereLight('#c9c2ff', '#1b1f5c', 0.55));

const floor = new THREE.Mesh(
  new THREE.CircleGeometry(12, 64),
  new THREE.MeshStandardMaterial({ color: '#1d1e23', roughness: 0.95 }));
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);

const hero = new THREE.Mesh(
  new THREE.IcosahedronGeometry(1, 0),
  new THREE.MeshStandardMaterial({ color: '#8f87ff', roughness: 0.35, metalness: 0.1, flatShading: true }));
hero.castShadow = true;
scene.add(hero);

const rnd = seeded(11);
const bits = [];
for (let i = 0; i < 24; i++) {
  const m = new THREE.Mesh(
    new THREE.BoxGeometry(0.18, 0.18, 0.18),
    new THREE.MeshStandardMaterial({ color: i % 5 === 0 ? '#d9a952' : '#c9c2ff', roughness: 0.6 }));
  m.userData = { a: rnd() * Math.PI * 2, r: 1.9 + rnd() * 1.6, y: 0.4 + rnd() * 2.4, s: 0.3 + rnd() * 0.6 };
  m.castShadow = true;
  bits.push(m); scene.add(m);
}

// ---------- captions (optional): captions.json made by the captions tool ----------
let captions = [];
FILM.ready = fetch('./captions.json').then((r) => (r.ok ? r.json() : [])).then((c) => { captions = c; }).catch(() => {});

function drawCaption(t) {
  ctx.clearRect(0, 0, FILM.width, FILM.height);
  const cap = captions.find((c) => t >= c.start && t < c.end);
  if (!cap) return;
  const size = Math.round(FILM.width * 0.074);
  ctx.font = `800 ${size}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
  ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round';
  const words = cap.words && cap.words.length ? cap.words : [{ w: cap.text, s: cap.start, e: cap.end }];
  const gap = size * 0.28;
  const widths = words.map((w) => ctx.measureText(w.w.toUpperCase()).width);
  let x = (FILM.width - (widths.reduce((a, b) => a + b, 0) + gap * (words.length - 1))) / 2;
  const y = FILM.height * 0.72;
  words.forEach((w, i) => {
    const pop = ease.back(span(t, w.s, w.s + 0.12));
    const spoken = t >= w.s;
    ctx.save();
    ctx.translate(x + widths[i] / 2, y);
    ctx.scale(lerp(0.86, 1, pop), lerp(0.86, 1, pop));
    ctx.lineWidth = size * 0.16; ctx.strokeStyle = '#0b0b0e';
    ctx.fillStyle = spoken ? '#ffffff' : 'rgba(255,255,255,0.45)';
    if (spoken && t < w.e) ctx.fillStyle = '#f2cf83';
    ctx.textAlign = 'center';
    ctx.strokeText(w.w.toUpperCase(), 0, 0);
    ctx.fillText(w.w.toUpperCase(), 0, 0);
    ctx.restore();
    x += widths[i] + gap;
  });
}

// ---------- the film ----------
window.renderAt = (t) => {
  const k = t / FILM.duration;
  hero.position.y = 1.25 + Math.sin(t * 1.4) * 0.12;
  hero.rotation.set(t * 0.5, t * 0.8, 0);
  const s = lerp(0.2, 1, ease.back(span(t, 0, 0.6)));
  hero.scale.setScalar(s);
  for (const m of bits) {
    const u = m.userData;
    const a = u.a + t * u.s;
    m.position.set(Math.cos(a) * u.r, u.y + Math.sin(t * 2 + u.a) * 0.15, Math.sin(a) * u.r);
    m.rotation.set(a, a * 1.3, 0);
  }
  // slow push-in with a small orbit: the camera always moves
  const ang = lerp(-0.35, 0.35, ease.inOut(k));
  const dist = lerp(9.5, 7.2, ease.inOut(k));
  camera.position.set(Math.sin(ang) * dist, 2.2, Math.cos(ang) * dist);
  camera.lookAt(0, 1.2, 0);
  renderer.render(scene, camera);
  drawCaption(t);
};
