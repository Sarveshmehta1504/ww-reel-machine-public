"""Pure-code Zack D Films-style 3D viral reel using Sculta + Three.js + GSAP."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from boris_system import tools

RUNS_DIR = tools.ROOT / "runs" / "boris-3d"

ZACKD_SCRIPT_TEXT = (
    "Ninety percent of Instagram Reels die in the first three seconds. "
    "The moment someone swipes onto your video, a hidden timer starts inside their brain. "
    "If your first frame fails to open a curiosity gap, their thumb twitches and the algorithm drops your reel straight down the rejection chute. "
    "But when you trigger a pattern interrupt with fast three second cuts, neural pathways lock in and watch time spikes past one hundred percent. "
    "Save this and follow Web Wizard for daily viral breakdowns."
)

SCULTA_ALGORITHM_SCRIPT = """# Zack D Films-Style 3D Instagram Algorithm & Neural Core (Sculta-Pipe, Z-up -> Three.js Y-up)
m = 0.08
z_pin = 12
z_whl = 24
z_crn = 16
h = 0.14
cd1 = m * (z_pin + z_whl) / 2.0
cd2 = m * (z_pin + z_crn) / 2.0

# 1. Upright vertical smartphone chassis (tall along Z in Sculta = upright Y in Three.js)
_phone_outer = box(1.36, 0.14, 2.42, at=(0, 0.45, 0.0)) | bevel("vertical", 0.14, segs=3)
_phone_recess = box(1.20, 0.08, 2.24, at=(0, 0.39, 0.0)) | bevel("vertical", 0.08, segs=2)
phone_body = _phone_outer | cut(_phone_recess) | mat("slate_titanium", color=(0.11, 0.13, 0.18), metallic=0.88, roughness=0.25)

phone_screen = box(1.18, 0.04, 2.22, at=(0, 0.41, 0.0))
  | bevel("vertical", 0.07, segs=2)
  | mat("glow_screen", color=(0.06, 0.22, 0.42), metallic=0.1, roughness=0.15, emissive=(0.05, 0.38, 0.78), emissive_strength=1.2)

# 2. Central Neural / Brain Core floating in front of the glowing screen
brain_core = sphere(0.42, segs=32, at=(0, -0.15, 0.35))
  | mat("neural_core", color=(0.50, 0.24, 0.92), metallic=0.15, roughness=0.20, emissive=(0.38, 0.14, 0.95), emissive_strength=1.3)

neural_ring_a = torus(0.58, 0.036, segs=32)
  | rot(65, 20, 0)
  | move(0, -0.15, 0.35)
  | mat("cyan_synapse", color=(0.12, 0.82, 0.98), metallic=0.2, roughness=0.15, emissive=(0.10, 0.72, 0.98), emissive_strength=1.5)

neural_ring_b = torus(0.70, 0.028, segs=32)
  | rot(-55, -25, 15)
  | move(0, -0.15, 0.35)
  | mat("gold_dopamine", color=(0.98, 0.78, 0.18), metallic=0.35, roughness=0.18, emissive=(0.95, 0.62, 0.08), emissive_strength=1.3)

# 3. Interlocking Algorithm Gears (below the brain core, facing front)
gear_pinion = gear(z_pin, module=m, h=h, bore=0.14, z0=-h/2)
  | rot(90, 0, 0)
  | move(0, -0.22, -0.78)
  | mat("cyan_steel", color=(0.18, 0.78, 0.96), metallic=0.90, roughness=0.20)

gear_wheel = gear(z_whl, module=m, h=h, bore=0.20, z0=-h/2)
  | rot(0, 0, 180.0 / z_whl)
  | rot(90, 0, 0)
  | move(cd1, -0.22, -0.78)
  | mat("gold_alloy", color=(0.96, 0.72, 0.24), metallic=0.92, roughness=0.18)

gear_crown = gear(z_crn, module=m, h=h, bore=0.16, z0=-h/2)
  | rot(0, 0, 180.0 / z_crn)
  | rot(90, 0, 0)
  | move(-cd2, -0.22, -0.78)
  | mat("violet_alloy", color=(0.66, 0.34, 0.96), metallic=0.88, roughness=0.22)

# 4. Red Rejection Chute (right) + Glowing Video Card (front)
reject_chute = box(0.62, 1.35, 0.10, at=(1.38, -0.35, -0.65))
  | rot(28, 0, -18)
  | bevel("top_rim", 0.02, segs=1)
  | mat("warning_red", color=(0.92, 0.16, 0.22), metallic=0.25, roughness=0.28, emissive=(0.55, 0.04, 0.08), emissive_strength=0.7)

video_card = box(0.42, 0.06, 0.68, at=(0, -0.72, 0.35))
  | bevel("vertical", 0.05, segs=2)
  | mat("reel_card", color=(0.98, 0.85, 0.22), metallic=0.2, roughness=0.18, emissive=(0.95, 0.68, 0.10), emissive_strength=1.2)

# 5. Viral Growth Meter Pillar (left, upright along Z)
meter_housing = box(0.28, 0.22, 1.65, at=(-1.35, -0.10, 0.10))
  | bevel("vertical", 0.04, segs=2)
  | mat("dark_housing", color=(0.10, 0.12, 0.17), metallic=0.80, roughness=0.35)

viral_bar = box(0.18, 0.24, 1.45, at=(-1.35, -0.10, 0.10))
  | bevel("vertical", 0.03, segs=1)
  | mat("viral_emerald", color=(0.12, 0.92, 0.48), metallic=0.15, roughness=0.15, emissive=(0.08, 0.88, 0.42), emissive_strength=1.4)
"""

INDEX_HTML = """<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Zack D Style - Sculta + Three.js + GSAP</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 100%; height: 100%; overflow: hidden; background: #050811; font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif; }
    canvas { display: block; width: 100%; height: 100%; }
    #hud {
      position: fixed; inset: 0; pointer-events: none;
      display: flex; flex-direction: column; justify-content: space-between;
      padding: 84px 60px 175px 60px;
    }
    #top-bar {
      display: flex; align-items: center; justify-content: space-between;
      opacity: 0; transform: translateY(-16px);
    }
    .pill {
      padding: 12px 24px; border-radius: 999px;
      background: rgba(10, 15, 28, 0.78);
      border: 1px solid rgba(56, 189, 248, 0.45);
      color: #f1f5f9; font-size: 22px; font-weight: 800; letter-spacing: 0.08em;
      text-transform: uppercase;
      box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    }
    .pill span { color: #facc15; }
    #timer-pill {
      border-color: rgba(239, 68, 68, 0.65);
      color: #fecaca;
    }
    #timer-pill span { color: #ef4444; }
    #hook-title {
      margin-top: 28px;
      font-size: 56px; line-height: 1.06; font-weight: 900; color: #ffffff;
      text-shadow: 0 10px 34px rgba(0,0,0,0.9);
      letter-spacing: -0.025em;
      max-width: 940px;
      opacity: 0;
    }
    #hook-title .accent { color: #facc15; }
    #hook-title .cyan { color: #38bdf8; }
    #hook-title .red { color: #ef4444; }
    #hook-title .green { color: #22c55e; }
    #captions {
      text-align: center;
      display: flex; justify-content: center; align-items: center;
      min-height: 150px;
    }
    .cap-box {
      display: inline-block;
      padding: 18px 34px; border-radius: 22px;
      background: rgba(7, 10, 18, 0.86);
      border: 1px solid rgba(255, 255, 255, 0.16);
      box-shadow: 0 16px 44px rgba(0,0,0,0.7);
      font-size: 52px; font-weight: 900; line-height: 1.15;
      color: #ffffff; letter-spacing: -0.01em;
      text-transform: uppercase;
    }
    .cap-box .hl { color: #facc15; }
    #end-card {
      position: fixed; inset: 0; pointer-events: none;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      background: radial-gradient(circle at center, rgba(12,20,38,0.90), rgba(5,8,17,0.98));
      opacity: 0;
    }
    #end-card .brand {
      font-size: 74px; font-weight: 900; color: #ffffff; letter-spacing: 0.04em;
      margin-bottom: 14px;
    }
    #end-card .cta {
      padding: 16px 38px; border-radius: 18px;
      background: #facc15; color: #0b0f19;
      font-size: 34px; font-weight: 900; letter-spacing: 0.04em;
      margin-bottom: 20px;
    }
    #end-card .sub {
      font-size: 28px; font-weight: 700; color: #38bdf8; letter-spacing: 0.10em;
      text-transform: uppercase;
    }
  </style>
</head>
<body>
  <div id="hud">
    <div>
      <div id="top-bar">
        <div class="pill">ALGORITHM <span>3D</span></div>
        <div class="pill" id="timer-pill">HOOK WINDOW <span id="timer-val">03.0S</span></div>
      </div>
      <div id="hook-title"></div>
    </div>
    <div id="captions"></div>
  </div>
  <div id="end-card">
    <div class="brand">WEB WIZARD</div>
    <div class="cta">FOLLOW FOR DAILY BREAKDOWNS</div>
    <div class="sub">@web_wizard.in - SCULTA + THREE.JS + GSAP</div>
  </div>
  <script type="importmap">
    {
      "imports": {
        "three": "/__three/build/three.module.js",
        "three/addons/": "/__three/examples/jsm/",
        "gsap": "./vendor/gsap/index.js"
      }
    }
  </script>
  <script type="module" src="./shots.js"></script>
</body>
</html>
"""

SHOTS_JS = """import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import gsap from 'gsap';

const WIDTH = __WIDTH__;
const HEIGHT = __HEIGHT__;
const FPS = __FPS__;
const DURATION = __DURATION__;

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(WIDTH, HEIGHT, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.28;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050811);
scene.fog = new THREE.FogExp2(0x050811, 0.045);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(42, WIDTH / HEIGHT, 0.05, 100);
camera.position.set(0, 0.6, 5.2);

// Zack D Films dramatic studio lighting (warm key + vibrant cyan/magenta rim)
const keyLight = new THREE.DirectionalLight(0xfff4e8, 2.9);
keyLight.position.set(4, 6, 5);
keyLight.castShadow = true;
scene.add(keyLight);

const cyanRim = new THREE.DirectionalLight(0x38bdf8, 2.8);
cyanRim.position.set(-5, 3, -3);
scene.add(cyanRim);

const magentaRim = new THREE.PointLight(0xd946ef, 2.4, 14);
magentaRim.position.set(3.2, 1.5, -2.0);
scene.add(magentaRim);

const coreGlow = new THREE.PointLight(0x8b5cf6, 2.2, 8);
coreGlow.position.set(0, 0.4, 0.8);
scene.add(coreGlow);

// Subtle studio floor grid
const grid = new THREE.GridHelper(24, 48, 0x1e3a5f, 0x0b1322);
grid.position.y = -1.65;
scene.add(grid);

// Floating 3D micro-particles for depth
const pCount = 320;
const pGeo = new THREE.BufferGeometry();
const pPos = new Float32Array(pCount * 3);
for (let i = 0; i < pCount; i++) {
  pPos[i * 3] = ((Math.sin(i * 12.9898) * 43758.5453) % 1) * 10 - 5;
  pPos[i * 3 + 1] = (((Math.sin(i * 78.233) * 19341.123) % 1) + 1) % 1 * 7 - 2;
  pPos[i * 3 + 2] = ((Math.sin(i * 45.164) * 29831.7) % 1) * 10 - 5;
}
pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
const pMat = new THREE.PointsMaterial({ color: 0x38bdf8, size: 0.035, transparent: true, opacity: 0.65 });
const particles = new THREE.Points(pGeo, pMat);
scene.add(particles);

// Load Sculta-generated watertight PBR GLB
const loader = new GLTFLoader();
const gltf = await loader.loadAsync('./assets/algorithm_engine.glb');
const assembly = gltf.scene;
scene.add(assembly);

function pivotCenter(obj) {
  if (!obj) return null;
  const box = new THREE.Box3().setFromObject(obj);
  const center = new THREE.Vector3();
  box.getCenter(center);
  obj.traverse((child) => {
    if (child.isMesh && child.geometry) {
      child.geometry.translate(-center.x, -center.y, -center.z);
    }
  });
  obj.position.add(center);
  return obj;
}

let brainCore = null, ringA = null, ringB = null;
let gearPinion = null, gearWheel = null, gearCrown = null;
let videoCard = null, viralBar = null, rejectChute = null;

assembly.traverse((obj) => {
  const n = (obj.name || '').toLowerCase();
  if (n.includes('brain_core')) brainCore = obj;
  else if (n.includes('neural_ring_a')) ringA = obj;
  else if (n.includes('neural_ring_b')) ringB = obj;
  else if (n.includes('gear_pinion')) gearPinion = obj;
  else if (n.includes('gear_wheel')) gearWheel = obj;
  else if (n.includes('gear_crown')) gearCrown = obj;
  else if (n.includes('video_card')) videoCard = obj;
  else if (n.includes('viral_bar')) viralBar = obj;
  else if (n.includes('reject_chute')) rejectChute = obj;
});

brainCore = pivotCenter(brainCore);
ringA = pivotCenter(ringA);
ringB = pivotCenter(ringB);
gearPinion = pivotCenter(gearPinion);
gearWheel = pivotCenter(gearWheel);
gearCrown = pivotCenter(gearCrown);
videoCard = pivotCenter(videoCard);
viralBar = pivotCenter(viralBar);

// Extra procedural 3D viral burst spheres (hearts/rockets proxy) for Beat 4 payoff
const burstGroup = new THREE.Group();
const burstMat = new THREE.MeshStandardMaterial({
  color: 0xfacc15, emissive: 0xf59e0b, emissiveIntensity: 1.4, roughness: 0.2, metalness: 0.4
});
const burstMat2 = new THREE.MeshStandardMaterial({
  color: 0x22c55e, emissive: 0x10b981, emissiveIntensity: 1.4, roughness: 0.2, metalness: 0.3
});
const bursts = [];
for (let i = 0; i < 18; i++) {
  const geo = i % 2 === 0 ? new THREE.OctahedronGeometry(0.08, 1) : new THREE.SphereGeometry(0.065, 16, 16);
  const mesh = new THREE.Mesh(geo, i % 2 === 0 ? burstMat : burstMat2);
  mesh.position.set(0, -0.2, 0);
  mesh.scale.setScalar(0.001);
  burstGroup.add(mesh);
  bursts.push({
    mesh,
    tx: Math.cos(i * 0.85) * (0.7 + (i % 3) * 0.45),
    ty: 0.4 + (i * 0.14),
    tz: Math.sin(i * 0.85) * 0.7,
  });
}
scene.add(burstGroup);

// GSAP Master Deterministic Timeline (paused, driven by tl.seek(t))
const camState = { px: 0, py: 0.9, pz: 5.4, lx: 0, ly: 0.0, lz: 0, fov: 44, shake: 0 };
const tl = gsap.timeline({ paused: true });

// Beat 1 (0 - 3.6s): Hook push-in toward glowing phone & brain core
tl.to(camState, { px: -0.6, py: 0.45, pz: 3.1, lx: 0, ly: 0.25, fov: 38, duration: 3.5, ease: 'power2.inOut' }, 0);
if (brainCore) {
  tl.to(brainCore.scale, { x: 1.18, y: 1.18, z: 1.18, duration: 1.2, yoyo: true, repeat: 2, ease: 'sine.inOut' }, 0.3);
}

// Beat 2 (3.6 - 10.5s): Macro pan to rejection chute & video card dropping down
tl.to(camState, { px: 1.6, py: 0.15, pz: 2.8, lx: 0.75, ly: -0.55, fov: 36, shake: 0.06, duration: 1.2, ease: 'expo.out' }, 3.6);
tl.to(camState, { shake: 0, duration: 0.5 }, 4.8);
if (videoCard) {
  tl.to(videoCard.position, { x: 1.25, y: -0.65, z: 0.45, duration: 1.8, ease: 'power2.in' }, 4.4);
  tl.to(videoCard.rotation, { z: -0.45, x: 0.3, duration: 1.8, ease: 'power2.in' }, 4.4);
  tl.to(videoCard.position, { x: 1.95, y: -1.45, z: 0.25, duration: 2.2, ease: 'power1.in' }, 6.4);
}
tl.to(camState, { px: 0.5, py: -0.45, pz: 2.5, lx: 0.2, ly: -0.62, fov: 34, duration: 2.5, ease: 'power2.inOut' }, 7.5);

// Beat 3 (10.5 - 16.5s): Pattern interrupt! Card snaps back & viral meter spikes
tl.to(camState, { px: -0.8, py: 0.35, pz: 3.0, lx: -0.35, ly: 0.2, fov: 40, shake: 0.09, duration: 0.9, ease: 'back.out(1.7)' }, 10.5);
tl.to(camState, { shake: 0, duration: 0.5 }, 11.4);
if (videoCard) {
  tl.to(videoCard.position, { x: 0, y: 0.35, z: 0.85, duration: 1.1, ease: 'back.out(1.9)' }, 10.6);
  tl.to(videoCard.rotation, { x: 0, y: 0.35, z: 0, duration: 1.1, ease: 'back.out(1.9)' }, 10.6);
}
if (viralBar) {
  tl.fromTo(viralBar.scale, { y: 0.15 }, { y: 1.25, duration: 2.4, ease: 'elastic.out(1, 0.5)' }, 11.2);
}

// Beat 4 (16.5s - end): Viral explosion pull-out & hero orbit
tl.to(camState, { px: 0.4, py: 0.7, pz: 4.8, lx: 0, ly: 0.1, fov: 46, duration: 3.5, ease: 'power3.inOut' }, 16.5);
bursts.forEach((b, idx) => {
  tl.to(b.mesh.scale, { x: 1, y: 1, z: 1, duration: 0.6, ease: 'back.out(2)' }, 15.8 + idx * 0.06);
  tl.to(b.mesh.position, { x: b.tx, y: b.ty, z: b.tz, duration: 2.2, ease: 'power2.out' }, 15.8 + idx * 0.06);
});

// Load captions
let captions = [];
try {
  const res = await fetch('./captions.json');
  captions = await res.json();
} catch {}

const topBar = document.getElementById('top-bar');
const hookTitle = document.getElementById('hook-title');
const capEl = document.getElementById('captions');
const endCard = document.getElementById('end-card');
const timerPill = document.getElementById('timer-pill');
const timerVal = document.getElementById('timer-val');

const clamp01 = (x) => Math.max(0, Math.min(1, x));

function updateHud(t) {
  const topIn = clamp01((t - 0.1) / 0.35);
  topBar.style.opacity = String(topIn);
  topBar.style.transform = `translateY(${(1 - topIn) * -16}px)`;

  if (t < 3.6) {
    const rem = Math.max(0, 3.0 - t * 0.85).toFixed(1);
    timerVal.textContent = `0${rem}S`;
    hookTitle.innerHTML = '90% OF REELS DIE<br><span class="accent">IN 3 SECONDS.</span>';
    hookTitle.style.opacity = String(clamp01(t / 0.25) * (1 - clamp01((t - 3.1) / 0.45)));
  } else if (t < 10.5) {
    timerPill.innerHTML = 'RETENTION <span style="color:#ef4444">DROPPING</span>';
    hookTitle.innerHTML = 'NO CURIOSITY GAP?<br><span class="red">INSTANT REJECTION.</span>';
    hookTitle.style.opacity = String(clamp01((t - 3.6) / 0.35) * (1 - clamp01((t - 9.9) / 0.5)));
  } else if (t < 16.5) {
    timerPill.innerHTML = 'WATCH TIME <span style="color:#22c55e">118%</span>';
    hookTitle.innerHTML = '3-SECOND CUTS.<br><span class="green">BRAIN LOCKED IN.</span>';
    hookTitle.style.opacity = String(clamp01((t - 10.5) / 0.35) * (1 - clamp01((t - 16.0) / 0.45)));
  } else {
    timerPill.innerHTML = 'ALGORITHM <span style="color:#facc15">BOOSTING</span>';
    hookTitle.innerHTML = 'PURE CODE 3D.<br><span class="cyan">SCULTA + THREE.JS + GSAP</span>';
    hookTitle.style.opacity = String(clamp01((t - 16.5) / 0.35) * (1 - clamp01((t - (DURATION - 2.2)) / 0.5)));
  }

  const active = captions.find((c) => t >= c.start && t <= c.end);
  if (active && t < DURATION - 1.9) {
    const words = Array.isArray(active.words) && active.words.length
      ? active.words
      : String(active.text || '').split(/\\s+/).map((w) => ({ w, s: active.start, e: active.end }));
    const html = words.map((item) => (t >= item.s && t <= item.e) ? `<span class="hl">${item.w}</span>` : item.w).join(' ');
    capEl.innerHTML = `<div class="cap-box">${html}</div>`;
  } else {
    capEl.innerHTML = '';
  }

  const endFade = clamp01((t - (DURATION - 1.9)) / 0.55);
  endCard.style.opacity = String(endFade);
}

function renderAt(t) {
  tl.seek(Math.min(DURATION, Math.max(0, t)), false);

  // Continuous mechanical gear meshing & neural ring rotation
  const omega = t * 1.65;
  if (gearPinion) gearPinion.rotation.z = omega;
  if (gearWheel) gearWheel.rotation.z = -omega * (12 / 24);
  if (gearCrown) gearCrown.rotation.z = -omega * (12 / 16);
  if (ringA) { ringA.rotation.y = t * 0.9; ringA.rotation.x = t * 0.4; }
  if (ringB) { ringB.rotation.y = -t * 0.7; ringB.rotation.z = t * 0.5; }
  particles.rotation.y = t * 0.08;

  const sx = camState.shake ? Math.sin(t * 55) * camState.shake : 0;
  const sy = camState.shake ? Math.cos(t * 48) * camState.shake : 0;
  camera.fov = camState.fov;
  camera.updateProjectionMatrix();
  camera.position.set(camState.px + sx, camState.py + sy, camState.pz);
  camera.lookAt(camState.lx, camState.ly, camState.lz);

  updateHud(t);
  renderer.render(scene, camera);
}

renderAt(0);
window.FILM = { width: WIDTH, height: HEIGHT, fps: FPS, duration: DURATION };
window.renderAt = renderAt;
"""


def build_zackd_sculta_reel(slug: str = "zackd-algorithm-3d", preview_only: bool = False) -> dict[str, object]:
    proj_dir = RUNS_DIR / slug
    if proj_dir.exists():
        shutil.rmtree(proj_dir)
    (proj_dir / "assets").mkdir(parents=True, exist_ok=True)
    (proj_dir / "audio").mkdir(parents=True, exist_ok=True)
    (proj_dir / "out").mkdir(parents=True, exist_ok=True)

    # Copy local GSAP ESM into proj_dir/vendor/gsap
    gsap_src = Path.home() / ".boris-3d" / "node_modules" / "gsap"
    gsap_dst = proj_dir / "vendor" / "gsap"
    if gsap_src.exists():
        shutil.copytree(gsap_src, gsap_dst, dirs_exist_ok=True)

    # 1. Compile Sculta-Pipe 3D model -> watertight PBR GLB + 4-view studio PNG
    sculta_file = proj_dir / "algorithm_engine.sculta"
    sculta_file.write_text(SCULTA_ALGORITHM_SCRIPT, encoding="utf-8")
    glb_path = proj_dir / "assets" / "algorithm_engine.glb"
    quad_png = proj_dir / "out" / "sculta_quad.png"
    sculta_log = tools.sculta_eval(sculta_file, out_glb=glb_path, render_png=quad_png, scene=True, strict=True)

    # 2. Synthesize narration & measure exact duration
    script_file = proj_dir / "script.txt"
    script_file.write_text(ZACKD_SCRIPT_TEXT, encoding="utf-8")
    voice_wav = proj_dir / "audio" / "voice.wav"
    tools.generate_voiceover(ZACKD_SCRIPT_TEXT, voice_wav, voice="en-US-AndrewNeural", provider="edge")

    vo_info = tools._run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(voice_wav),
    ])
    vo_dur = float(vo_info.stdout.strip())
    total_dur = round(vo_dur + 2.2, 2)

    # 3. Write Three.js + GSAP scene files
    (proj_dir / "package.json").write_text(
        json.dumps({"name": slug, "private": True, "type": "module"}, indent=2) + "\n",
        encoding="utf-8",
    )
    (proj_dir / "index.html").write_text(INDEX_HTML, encoding="utf-8")
    shots_text = (
        SHOTS_JS.replace("__WIDTH__", "1080")
        .replace("__HEIGHT__", "1920")
        .replace("__FPS__", "30")
        .replace("__DURATION__", str(total_dur))
    )
    (proj_dir / "shots.js").write_text(shots_text, encoding="utf-8")

    # 4. Word-timed captions
    tools._run([
        "node", str(tools.TOOLS_DIR / "captions.mjs"), str(proj_dir),
        "--audio", "audio/voice.wav", "--script", "script.txt",
        "--max-words", "3", "--max-chars", "18", "--estimate",
    ], cwd=tools.ROOT)

    # 5. SFX cues + audio mix
    cues = [
        {"t": 0.15, "sfx": "whoosh", "gain": -6},
        {"t": 3.6, "sfx": "thud", "gain": -5},
        {"t": 6.4, "sfx": "click", "gain": -7},
        {"t": 10.5, "sfx": "riser", "gain": -6},
        {"t": 11.2, "sfx": "blip", "gain": -7},
        {"t": 16.5, "sfx": "whoosh", "gain": -6},
        {"t": round(total_dur - 1.9, 2), "sfx": "ding", "gain": -7},
    ]
    (proj_dir / "cues.json").write_text(json.dumps(cues, indent=2) + "\n", encoding="utf-8")
    tools._run([
        "node", str(tools.TOOLS_DIR / "mix.mjs"), str(proj_dir),
        "--voice", "audio/voice.wav", "--cues", "cues.json", "--dur", str(total_dur),
    ], cwd=tools.ROOT)

    # 6. Preview test frame
    tools._run([
        "node", str(tools.TOOLS_DIR / "preview.mjs"), str(proj_dir),
        "--t", "1.5",
    ], cwd=tools.ROOT)

    result: dict[str, object] = {
        "ok": True,
        "project_dir": str(proj_dir),
        "glb": str(glb_path),
        "sculta_quad_png": str(quad_png),
        "sculta_log": sculta_log.strip(),
        "duration_sec": total_dur,
        "preview_png": str(proj_dir / "out" / "preview_1.50.png"),
    }

    if not preview_only:
        tools._run([
            "node", str(tools.TOOLS_DIR / "render.mjs"), str(proj_dir),
            "--audio", "out/mix.m4a", "--fps", "30",
        ], cwd=tools.ROOT)
        final_mp4 = proj_dir / "out" / "final.mp4"
        from reelmachine import naming
        named_mp4 = naming.rename_output_video(final_mp4, title=slug)
        result["final_mp4"] = str(named_mp4)
        result["probe"] = tools.ffprobe_summary(named_mp4)

    return result
