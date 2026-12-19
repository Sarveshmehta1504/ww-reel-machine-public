"""Pro Zack D Films-style 3D Reel: Nano Banana 3D keyframes + Sculta 3D PBR + Three.js + GSAP."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from boris_system import tools

RUNS_DIR = tools.ROOT / "runs" / "boris-3d"

SCRIPT_TEXT = (
    "Ninety-five million Instagram posts drop every day. "
    "When a buyer finally messages you at two AM, a five-minute timer starts inside their brain. "
    "Every minute you sleep, their dopamine fades and seventy-five percent of those leads vanish to your competitor. "
    "Now look inside a WhatsApp AI system. "
    "In under three seconds, an AI agent reads their intent, quotes your price, and books the call automatically. "
    "You wake up to booked revenue instead of missed leads. Follow Web Wizard and comment AUTO."
)

SCULTA_ACCENT_SCRIPT = """# Sculta 3D PBR orbital ring + interlocking mini-gears for 3D depth overlay
m = 0.045
z1 = 12
z2 = 18
cd = m * (z1 + z2) / 2.0

ring_outer = torus(0.88, 0.016, segs=32)
  | rot(72, 18, 0)
  | mat("cyan_rim", color=(0.22, 0.78, 0.98), metallic=0.85, roughness=0.18, emissive=(0.10, 0.55, 0.85), emissive_strength=0.9)

mini_pinion = gear(z1, module=m, h=0.06, bore=0.07, z0=-0.03)
  | rot(90, 0, 0)
  | move(0, 0, 0)
  | mat("gold_gear", color=(0.98, 0.78, 0.22), metallic=0.92, roughness=0.18)

mini_wheel = gear(z2, module=m, h=0.06, bore=0.10, z0=-0.03)
  | rot(0, 0, 180.0 / z2)
  | rot(90, 0, 0)
  | move(cd, 0, 0)
  | mat("cyan_gear", color=(0.20, 0.80, 0.96), metallic=0.90, roughness=0.20)
"""

INDEX_HTML = """<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Web Wizard - Zack D 3D (Sculta + Three.js + GSAP)</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 100%; height: 100%; overflow: hidden; background: #04070f; font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif; }
    canvas { display: block; width: 100%; height: 100%; }
    #vignette {
      position: fixed; inset: 0; pointer-events: none;
      background: radial-gradient(circle at center, transparent 52%, rgba(2,4,10,0.72) 100%);
    }
    #hud {
      position: fixed; inset: 0; pointer-events: none;
      display: flex; flex-direction: column; justify-content: space-between;
      padding: 84px 56px 175px 56px;
    }
    #top-row {
      display: flex; align-items: center; justify-content: space-between;
    }
    .badge {
      padding: 12px 24px; border-radius: 999px;
      background: rgba(8, 12, 24, 0.82);
      border: 1.5px solid rgba(56, 189, 248, 0.55);
      color: #f8fafc; font-size: 23px; font-weight: 800; letter-spacing: 0.08em;
      text-transform: uppercase;
      box-shadow: 0 10px 30px rgba(0,0,0,0.55);
    }
    .badge .y { color: #facc15; }
    .badge .r { color: #ef4444; }
    .badge .g { color: #22c55e; }
    #callout {
      margin-top: 26px;
      display: inline-block;
      padding: 16px 28px; border-radius: 20px;
      background: rgba(6, 10, 20, 0.78);
      border-left: 6px solid #facc15;
      box-shadow: 0 14px 36px rgba(0,0,0,0.65);
      max-width: 820px;
    }
    #callout .big {
      font-size: 56px; font-weight: 900; line-height: 1.04; color: #ffffff;
      letter-spacing: -0.02em;
    }
    #callout .sub {
      margin-top: 6px;
      font-size: 26px; font-weight: 700; color: #cbd5e1; letter-spacing: 0.04em;
      text-transform: uppercase;
    }
    #captions {
      text-align: center;
      display: flex; justify-content: center; align-items: center;
      min-height: 140px;
    }
    .cap-box {
      display: inline-block;
      padding: 18px 34px; border-radius: 22px;
      background: rgba(6, 9, 18, 0.86);
      border: 1px solid rgba(255, 255, 255, 0.16);
      box-shadow: 0 16px 44px rgba(0,0,0,0.72);
      font-size: 52px; font-weight: 900; line-height: 1.15;
      color: #ffffff; letter-spacing: -0.01em;
      text-transform: uppercase;
    }
    .cap-box .hl { color: #facc15; }
    #flash {
      position: fixed; inset: 0; pointer-events: none; background: #ffffff; opacity: 0;
    }
    #end-card {
      position: fixed; inset: 0; pointer-events: none;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      background: radial-gradient(circle at center, rgba(10,18,36,0.92), rgba(4,7,15,0.98));
      opacity: 0;
    }
    #end-card .brand {
      font-size: 76px; font-weight: 900; color: #ffffff; letter-spacing: 0.04em;
      margin-bottom: 14px;
    }
    #end-card .cta {
      padding: 18px 42px; border-radius: 18px;
      background: #facc15; color: #090d16;
      font-size: 36px; font-weight: 900; letter-spacing: 0.04em;
      margin-bottom: 20px;
      box-shadow: 0 12px 36px rgba(250, 204, 21, 0.35);
    }
    #end-card .sub {
      font-size: 28px; font-weight: 700; color: #38bdf8; letter-spacing: 0.10em;
      text-transform: uppercase;
    }
  </style>
</head>
<body>
  <div id="vignette"></div>
  <div id="hud">
    <div>
      <div id="top-row">
        <div class="badge" id="badge-left">95M <span class="y">DAILY POSTS</span></div>
        <div class="badge" id="badge-right">02:00 AM <span class="r">DM</span></div>
      </div>
      <div id="callout">
        <div class="big" id="callout-big">95M POSTS/DAY</div>
        <div class="sub" id="callout-sub">BUYER MESSAGES AT 2 AM</div>
      </div>
    </div>
    <div id="captions"></div>
  </div>
  <div id="flash"></div>
  <div id="end-card">
    <div class="brand">WEB WIZARD</div>
    <div class="cta">COMMENT "AUTO" FOR THE SYSTEM</div>
    <div class="sub">@web_wizard.in - WHATSAPP AI AGENT</div>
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
renderer.toneMappingExposure = 1.12;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x04070f);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(40, WIDTH / HEIGHT, 0.05, 100);
camera.position.set(0, 0, 5.0);

const keyLight = new THREE.DirectionalLight(0xfff4e8, 2.2);
keyLight.position.set(3, 5, 4);
scene.add(keyLight);

const cyanLight = new THREE.DirectionalLight(0x38bdf8, 2.0);
cyanLight.position.set(-4, 2, 2);
scene.add(cyanLight);

// Load all 6 Zack D 3D Keyframe Textures onto 3D Stage Planes
const texLoader = new THREE.TextureLoader();
const shotPaths = [
  './assets/shots/shot1.jpg',
  './assets/shots/shot2.jpg',
  './assets/shots/shot3.jpg',
  './assets/shots/shot4.jpg',
  './assets/shots/shot5.jpg',
  './assets/shots/shot6.jpg',
];

const planeGeo = new THREE.PlaneGeometry(3.25, 5.78, 24, 24);
const shotMeshes = [];
for (let i = 0; i < shotPaths.length; i++) {
  const tex = await texLoader.loadAsync(shotPaths[i]);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.minFilter = THREE.LinearFilter;
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: i === 0 ? 1 : 0 });
  const mesh = new THREE.Mesh(planeGeo, mat);
  mesh.position.set(0, 0, -0.5);
  scene.add(mesh);
  shotMeshes.push(mesh);
}

// Load Sculta 3D PBR Accent Rig (orbital ring + interlocking mini-gears in 3D foreground)
const gltfLoader = new GLTFLoader();
const gltf = await gltfLoader.loadAsync('./assets/accent_rig.glb');
const rig = gltf.scene;
scene.add(rig);

let ringOuter = null, miniPinion = null, miniWheel = null;
rig.traverse((obj) => {
  const n = (obj.name || '').toLowerCase();
  if (n.includes('ring_outer')) ringOuter = obj;
  else if (n.includes('mini_pinion')) miniPinion = obj;
  else if (n.includes('mini_wheel')) miniWheel = obj;
});

function pivotCenter(obj) {
  if (!obj) return null;
  const box = new THREE.Box3().setFromObject(obj);
  const center = new THREE.Vector3();
  box.getCenter(center);
  obj.traverse((c) => {
    if (c.isMesh && c.geometry) c.geometry.translate(-center.x, -center.y, -center.z);
  });
  obj.position.add(center);
  return obj;
}
ringOuter = pivotCenter(ringOuter);
miniPinion = pivotCenter(miniPinion);
miniWheel = pivotCenter(miniWheel);

// Position Sculta 3D gears cleanly in the lower-right foreground corner, ring around center
if (miniPinion) miniPinion.position.set(0.82, -1.08, 0.75);
if (miniWheel) miniWheel.position.set(1.36, -1.08, 0.75);
if (ringOuter) { ringOuter.position.set(0, 0.05, 0.35); ringOuter.scale.setScalar(1.35); }

// Floating 3D golden/cyan micro-particles in foreground depth
const pCount = 160;
const pGeo = new THREE.BufferGeometry();
const pPos = new Float32Array(pCount * 3);
for (let i = 0; i < pCount; i++) {
  pPos[i * 3] = ((Math.sin(i * 12.9898) * 43758.5453) % 1) * 4.5 - 2.25;
  pPos[i * 3 + 1] = (((Math.sin(i * 78.233) * 19341.123) % 1) + 1) % 1 * 6.5 - 3.25;
  pPos[i * 3 + 2] = ((Math.sin(i * 45.164) * 29831.7) % 1) * 1.4 + 0.1;
}
pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
const pMat = new THREE.PointsMaterial({ color: 0x38bdf8, size: 0.028, transparent: true, opacity: 0.6 });
const particles = new THREE.Points(pGeo, pMat);
scene.add(particles);

// GSAP Deterministic Master Timeline
const beatDur = (DURATION - 2.0) / 6.0;
const camState = { x: 0, y: 0, z: 4.85, rx: 0, ry: 0, fov: 40, shake: 0 };
const flashEl = document.getElementById('flash');
const tl = gsap.timeline({ paused: true });

const moves = [
  { x: 0.08, y: 0.06, z: 4.25, rx: 0.02, ry: -0.04, fov: 37 },  // Shot 1: slow push-in on 2 AM owner
  { x: -0.05, y: 0.12, z: 4.10, rx: -0.02, ry: 0.05, fov: 35 }, // Shot 2: macro push-in on brain timer
  { x: 0.14, y: -0.04, z: 4.35, rx: 0.01, ry: -0.05, fov: 38 }, // Shot 3: pan across frustrated buyer
  { x: 0.0, y: 0.05, z: 4.05, rx: -0.02, ry: 0.04, fov: 35 },   // Shot 4: macro zoom into WhatsApp AI core
  { x: -0.10, y: 0.08, z: 4.20, rx: 0.02, ry: -0.04, fov: 37 }, // Shot 5: calendar + quote pop-out
  { x: 0.0, y: 0.0, z: 4.65, rx: 0.0, ry: 0.02, fov: 40 },      // Shot 6: confident owner pull-out
];

for (let i = 0; i < 6; i++) {
  const t0 = i * beatDur;
  const mv = moves[i];
  if (i > 0) {
    // Quick crossfade + impact flash + subtle camera punch
    tl.to(shotMeshes[i - 1].material, { opacity: 0, duration: 0.25, ease: 'power1.out' }, t0);
    tl.to(shotMeshes[i].material, { opacity: 1, duration: 0.25, ease: 'power1.in' }, t0);
    tl.fromTo(flashEl, { opacity: 0.28 }, { opacity: 0, duration: 0.28, ease: 'power2.out' }, t0);
    tl.fromTo(camState, { shake: 0.045 }, { shake: 0, duration: 0.35, ease: 'power2.out' }, t0);
  }
  tl.fromTo(camState,
    { x: -mv.x * 0.6, y: -mv.y * 0.6, z: 4.85, rx: 0, ry: -mv.ry * 0.8, fov: 40 },
    { x: mv.x, y: mv.y, z: mv.z, rx: mv.rx, ry: mv.ry, fov: mv.fov, duration: beatDur - 0.1, ease: 'power1.inOut' },
    t0
  );
}

// Load captions
let captions = [];
try {
  const res = await fetch('./captions.json');
  captions = await res.json();
} catch {}

const badgeL = document.getElementById('badge-left');
const badgeR = document.getElementById('badge-right');
const callout = document.getElementById('callout');
const cBig = document.getElementById('callout-big');
const cSub = document.getElementById('callout-sub');
const capEl = document.getElementById('captions');
const endCard = document.getElementById('end-card');
const clamp01 = (x) => Math.max(0, Math.min(1, x));

function updateHud(t) {
  const idx = Math.min(5, Math.floor(t / beatDur));
  const localT = t - idx * beatDur;
  const fade = clamp01(localT / 0.25) * (1 - clamp01((localT - (beatDur - 0.35)) / 0.35));
  callout.style.opacity = String(t < DURATION - 2.0 ? fade : 0);

  if (idx === 0) {
    badgeL.innerHTML = '95M <span class="y">DAILY POSTS</span>';
    badgeR.innerHTML = '02:00 AM <span class="r">DM</span>';
    cBig.textContent = '95M POSTS / DAY';
    cSub.textContent = 'BUYER MESSAGES YOU AT 2 AM';
    callout.style.borderLeftColor = '#facc15';
  } else if (idx === 1) {
    const secs = Math.max(0, 300 - Math.floor(localT * 45));
    badgeL.innerHTML = 'BRAIN <span class="r">TIMER</span>';
    badgeR.innerHTML = `WINDOW <span class="r">${secs}S</span>`;
    cBig.textContent = '5-MIN COUNTDOWN';
    cSub.textContent = 'DOPAMINE FADES EVERY SECOND';
    callout.style.borderLeftColor = '#ef4444';
  } else if (idx === 2) {
    const pct = Math.min(75, Math.round((localT / Math.max(1, beatDur * 0.65)) * 75));
    badgeL.innerHTML = 'LEADS <span class="r">LOST</span>';
    badgeR.innerHTML = `DROP-OFF <span class="r">${pct}%</span>`;
    cBig.textContent = `${pct}% LEADS LOST`;
    cSub.textContent = 'BUYERS LEAVE FOR COMPETITORS';
    callout.style.borderLeftColor = '#ef4444';
  } else if (idx === 3) {
    badgeL.innerHTML = 'WHATSAPP <span class="g">AI AGENT</span>';
    badgeR.innerHTML = 'REPLY <span class="g">&lt; 3 SEC</span>';
    cBig.textContent = '24/7 AI NEURAL CORE';
    cSub.textContent = 'READS INTENT IN UNDER 3 SECONDS';
    callout.style.borderLeftColor = '#22c55e';
  } else if (idx === 4) {
    badgeL.innerHTML = 'AUTO <span class="g">BOOKED</span>';
    badgeR.innerHTML = 'CALLS <span class="y">3X</span>';
    cBig.textContent = 'QUOTED & BOOKED';
    cSub.textContent = 'ZERO MANUAL TYPING NEEDED';
    callout.style.borderLeftColor = '#22c55e';
  } else {
    badgeL.innerHTML = 'WEB <span class="y">WIZARD</span>';
    badgeR.innerHTML = 'REVENUE <span class="g">24/7</span>';
    cBig.textContent = 'WAKE UP TO SALES';
    cSub.textContent = 'BUILT FOR @WEB_WIZARD.IN';
    callout.style.borderLeftColor = '#facc15';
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

  const endFade = clamp01((t - (DURATION - 1.9)) / 0.5);
  endCard.style.opacity = String(endFade);
}

function renderAt(t) {
  tl.seek(Math.min(DURATION, Math.max(0, t)), false);

  const idx = Math.min(5, Math.floor(t / beatDur));
  rig.visible = (idx === 3 || idx === 4) && t < DURATION - 2.0;

  const omega = t * 1.9;
  if (miniPinion) miniPinion.rotation.z = omega;
  if (miniWheel) miniWheel.rotation.z = -omega * (12 / 18);
  if (ringOuter) {
    ringOuter.rotation.y = t * 0.45;
    ringOuter.rotation.z = Math.sin(t * 0.7) * 0.12;
  }
  particles.rotation.y = t * 0.05;

  const sx = camState.shake ? Math.sin(t * 60) * camState.shake : 0;
  const sy = camState.shake ? Math.cos(t * 52) * camState.shake : 0;
  camera.fov = camState.fov;
  camera.updateProjectionMatrix();
  camera.position.set(camState.x + sx, camState.y + sy, camState.z);
  camera.rotation.set(camState.rx, camState.ry, 0);

  updateHud(t);
  renderer.render(scene, camera);
}

renderAt(0);
window.FILM = { width: WIDTH, height: HEIGHT, fps: FPS, duration: DURATION };
window.renderAt = renderAt;
"""


def build_zackd_pro_reel(slug: str = "zackd-ww-2am-pro", preview_only: bool = False) -> dict[str, object]:
    proj_dir = RUNS_DIR / slug
    (proj_dir / "assets" / "shots").mkdir(parents=True, exist_ok=True)
    (proj_dir / "audio").mkdir(parents=True, exist_ok=True)
    (proj_dir / "out").mkdir(parents=True, exist_ok=True)

    # Copy local GSAP ESM
    gsap_src = Path.home() / ".boris-3d" / "node_modules" / "gsap"
    gsap_dst = proj_dir / "vendor" / "gsap"
    if gsap_src.exists():
        shutil.copytree(gsap_src, gsap_dst, dirs_exist_ok=True)

    # 1. Sculta 3D PBR accent rig
    sculta_file = proj_dir / "accent_rig.sculta"
    sculta_file.write_text(SCULTA_ACCENT_SCRIPT, encoding="utf-8")
    glb_path = proj_dir / "assets" / "accent_rig.glb"
    quad_png = proj_dir / "out" / "sculta_quad.png"
    sculta_log = tools.sculta_eval(sculta_file, out_glb=glb_path, render_png=quad_png, scene=True, strict=True)

    # 2. Voiceover
    script_file = proj_dir / "script.txt"
    script_file.write_text(SCRIPT_TEXT, encoding="utf-8")
    voice_wav = proj_dir / "audio" / "voice.wav"
    tools.generate_voiceover(SCRIPT_TEXT, voice_wav, voice="en-US-AndrewNeural", provider="edge")

    vo_info = tools._run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(voice_wav),
    ])
    vo_dur = float(vo_info.stdout.strip())
    total_dur = round(vo_dur + 2.0, 2)

    # 3. Three.js + GSAP files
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

    # 4. Captions
    tools._run([
        "node", str(tools.TOOLS_DIR / "captions.mjs"), str(proj_dir),
        "--audio", "audio/voice.wav", "--script", "script.txt",
        "--max-words", "3", "--max-chars", "18", "--estimate",
    ], cwd=tools.ROOT)

    # 5. SFX cues + audio mix
    beat = (total_dur - 2.0) / 6.0
    cues = [
        {"t": 0.15, "sfx": "whoosh", "gain": -6},
        {"t": round(beat * 1, 2), "sfx": "thud", "gain": -5},
        {"t": round(beat * 2, 2), "sfx": "click", "gain": -6},
        {"t": round(beat * 3, 2), "sfx": "riser", "gain": -6},
        {"t": round(beat * 4, 2), "sfx": "blip", "gain": -7},
        {"t": round(beat * 5, 2), "sfx": "whoosh", "gain": -6},
        {"t": round(total_dur - 1.9, 2), "sfx": "ding", "gain": -6},
    ]
    (proj_dir / "cues.json").write_text(json.dumps(cues, indent=2) + "\n", encoding="utf-8")
    tools._run([
        "node", str(tools.TOOLS_DIR / "mix.mjs"), str(proj_dir),
        "--voice", "audio/voice.wav", "--cues", "cues.json", "--dur", str(total_dur),
    ], cwd=tools.ROOT)

    # 6. Preview
    tools._run([
        "node", str(tools.TOOLS_DIR / "preview.mjs"), str(proj_dir),
        "--t", "1.5",
    ], cwd=tools.ROOT)

    result: dict[str, object] = {
        "ok": True,
        "project_dir": str(proj_dir),
        "glb": str(glb_path),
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


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="zackd-ww-2am-pro")
    ap.add_argument("--preview-only", action="store_true")
    a = ap.parse_args()
    print(json.dumps(build_zackd_pro_reel(a.slug, a.preview_only), indent=2))
