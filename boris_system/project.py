"""Project scaffolding and Sculta + Boris 3D viral reel generator."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from boris_system import tools

RUNS_DIR = tools.ROOT / "runs" / "boris-3d"

TOON_VIRAL_SCRIPT = (
    "You open your laptop at eleven PM for one quick two-minute fix. "
    "Ten minutes later, you spot one tiny bug hiding in line forty-two. "
    "You fix that one, and somehow seventeen brand-new errors explode onto your screen. "
    "Your roommate Juno walks in for morning coffee, and you are still staring at the exact same chair. "
    "Then you delete one stray semicolon, everything works, and you swear never again. "
    "Until eleven PM tonight."
)

TOON_SCENE_JS = """// 3D Cartoon Viral Short: "The 11 PM Two-Minute Fix"
import { shot, loopShot } from '../engine.js';
const F = 1 / 30;

function officeDesk(S, mood, screenContent) {
  const P = S.place('home-office', { era: 'modern', mood });
  const desk = S.prop('desk', { at: [-.85, -.95], ry: .65 });
  const chair = S.prop('office_chair', { at: [.45, -.55], ry: -.35 });
  const mug = S.prop('mug', { on: desk, at: [-.6, -.85], fill: 'coffee' });
  const lamp = S.prop('desk_lamp', { on: desk, at: [-1.05, -1.1], lit: true });
  const mon = S.info('screen', {
    device: 'monitor', at: [-.95, .82, -1.1], ry: .75, w: .72,
    content: screenContent
  });
  return { P, desk, chair, mug, lamp, mon };
}

// ---- 1: you open your laptop at eleven PM ----
shot({ say: 'You open your', build(S) {
  const { chair, mon, mug } = officeDesk(S, 'warm', {
    bg: '#0f172a', fg: '#38bdf8', accent: '#22c55e', title: 'BUILD READY', big: '2 MIN FIX', ui: 'app'
  });
  const you = S.char('main', { at: [.45, -.55], ry: -.25, face: 'smug' });
  you.sit(chair, -10, { ry: -.25, pose: 'neutral' });
  you.blinks({ every: [1.8, 3.2], seed: 1 });

  const clk = S.info('clock', { at: [1.25, 2.05, -3.92], time: '11:02', style: 'wall', r: .28 });
  const tQuick = S.at('quick');
  you.gesture('thumbsUp', tQuick);
  you.face('happy', tQuick);
  you.look('camera', tQuick);
  S.camera('creep', { on: you, frame: 'mcu', yaw: 16, creep: .05, into: true });
  S.subject = you;
  S.sfx('pop', tQuick - 2 * F, { gain: -6 });
  return { you, clk, mon, mug };
} });

// ---- 2: ten minutes later, one tiny bug ----
shot({ say: 'Ten minutes later', trans: 'whip', build(S) {
  const { chair, mon } = officeDesk(S, 'warm', {
    bg: '#1e1b4b', fg: '#f8fafc', accent: '#f59e0b', title: 'LINE 42', big: '1 BUG', ui: 'error'
  });
  const you = S.char('main', { at: [.45, -.55], ry: -.35, face: 'thinking' });
  you.sit(chair, S.t0 - 1, { ry: -.35, pose: 'think' });

  const tSpot = S.at('spot'), tBug = S.at('bug');
  you.look(mon, S.t0);
  you.lids(.35, tSpot);
  you.face('skeptical', tSpot);
  you.gesture('chin', tBug);
  you.face('annoyed', tBug + 4 * F);

  S.camera('creep', { on: you, frame: 'cu', yaw: 18, creep: .06, into: true });
  S.subject = you;
  S.sfx('click', tBug - 2 * F, { gain: -5 });
  return { you, mon };
} });

// ---- 3: seventeen brand-new errors explode ----
shot({ say: 'You fix that', trans: 'flash', build(S) {
  const { chair, mon } = officeDesk(S, 'warm', {
    bg: '#450a0a', fg: '#fecaca', accent: '#ef4444', title: 'FATAL ERROR', big: '17 ERRORS', ui: 'error'
  });
  const you = S.char('main', { at: [.45, -.55], ry: -.2, face: 'shocked' });
  you.sit(chair, S.t0 - 1, { ry: -.2, pose: 'neutral' });

  const tSeventeen = S.at('seventeen'), tExplode = S.at('explode');
  const counter = S.info('led', {
    at: [.95, 1.55, -2.1], from: 1, to: 17, t0: tSeventeen - .35, t1: tExplode,
    style: 'seg', color: '#ef4444', header: 'ERRORS', headerColor: '#991b1b', mount: 'none'
  });

  you.jolt(tExplode, { face: 'panic', h: .32, arms: true, sweat: true });
  you.extra('stress', tExplode, S.t1, { anim: 'bob' });
  you.extra('sweat', tExplode + 3 * F, S.t1, { anim: 'fall' });
  S.fx('sparks', { at: [-.85, 1.0, -1.0], count: 40 });

  S.camera('creep', { on: you, frame: 'ms', yaw: 0, react: [{ at: tExplode, amt: .12 }], into: true });
  S.subject = you;
  S.sfx('thud', tExplode, { gain: -3 });
  S.sfx('swish', tSeventeen - 4 * F, { gain: -6 });
  return { you, mon, counter };
} });

// ---- 4: roommate Juno walks in for morning coffee ----
shot({ say: 'Your roommate Juno', trans: 'dissolve', build(S) {
  const { chair, mug } = officeDesk(S, 'day', {
    bg: '#450a0a', fg: '#fecaca', accent: '#ef4444', title: 'FATAL ERROR', big: '17 ERRORS', ui: 'error'
  });
  const you = S.char('main', { at: [.55, -.65], ry: -.4, face: 'crying' });
  you.sit(chair, S.t0 - 1, { ry: -.4, pose: 'facepalm' });
  you.extra('gloom', S.t0, S.t1, { anim: 'bob' });

  const juno = S.char('juno', { at: [-1.05, -.25], ry: 1.1, face: 'shocked' });
  const jMug = S.prop('mug', { at: [-1.05, .8, -.25], fill: 'coffee' });
  juno.hold(jMug, 'R', S.t0 - 1, S.t1);
  juno.walk([[-.5, -.45]], S.t0 - .25, { style: 'stroll', face: you, arms: 'carry' });

  const clk = S.info('clock', { at: [1.25, 2.05, -3.92], time: '7:45', style: 'wall', r: .28 });
  const tCoffee = S.at('coffee'), tChair = S.at('chair');
  juno.look(you, S.t0);
  juno.face('confused', tCoffee);
  you.gesture('facepalm', tChair);

  S.camera('creep', { on: [.05, 1.15, -.55], frame: 3.3, creep: .04, into: true });
  S.subject = juno;
  S.sfx('swish', tCoffee - 3 * F, { gain: -6 });
  return { you, juno, clk, mug, jMug };
} });

// ---- 5: delete one semicolon and swear never again ----
shot({ say: 'Then you delete', trans: 'dissolve', build(S) {
  const { chair, mon } = officeDesk(S, 'day', {
    bg: '#052e16', fg: '#dcfce7', accent: '#22c55e', title: 'ALL TESTS PASS', big: '0 ERRORS', ui: 'app'
  });
  const you = S.char('main', { at: [.45, -.55], ry: -.25, face: 'tired' });
  you.sit(chair, -10, { ry: -.25, pose: 'neutral' });

  const tWorks = S.at('works'), tNever = S.at('never');
  you.face('starstruck', tWorks);
  you.gesture('celebrate', tWorks);
  you.extra('sparkle', tWorks, tNever, { anim: 'fade' });
  you.face('sleepy', tNever);
  you.gesture('stop', tNever);

  S.camera('creep', { on: you, frame: 'mcu', yaw: 16, creep: .05, into: true });
  S.subject = you;
  S.sfx('ding', tWorks, { gain: -5 });
  return { you, mon };
} });

// ---- 6: loop back to eleven PM tonight ----
loopShot({ say: 'Until eleven PM', trans: 'black' });
"""


def build_toon_viral_reel(slug: str = "late-night-fix", preview_only: bool = False) -> dict[str, object]:
    proj_dir = RUNS_DIR / slug
    if proj_dir.exists():
        shutil.rmtree(proj_dir)
    (proj_dir / "scenes").mkdir(parents=True, exist_ok=True)
    (proj_dir / "audio").mkdir(parents=True, exist_ok=True)
    (proj_dir / "out").mkdir(parents=True, exist_ok=True)

    # 1. Generate voiceover & measure exact duration
    script_file = proj_dir / "script.txt"
    script_file.write_text(TOON_VIRAL_SCRIPT, encoding="utf-8")
    voice_wav = proj_dir / "audio" / "voice.wav"
    tools.generate_voiceover(TOON_VIRAL_SCRIPT, voice_wav)

    vo_info = tools._run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(voice_wav),
    ])
    vo_dur = float(vo_info.stdout.strip())
    total_dur = round(vo_dur + 0.5, 2)

    # 2. Write toon project.json + scene file
    (proj_dir / "project.json").write_text(
        json.dumps({
            "engine": "toon",
            "title": "The 11 PM Two-Minute Fix",
            "scenes": ["s01_story"],
            "end": total_dur,
            "settings": {"format": "vertical", "look": "cinema"},
        }, indent=2) + "\n",
        encoding="utf-8",
    )
    (proj_dir / "scenes" / "s01_story.js").write_text(TOON_SCENE_JS, encoding="utf-8")

    # 3. Word-timed captions -> audio/timeline.json for toon engine S.at() & engine captions
    tools._run([
        "node", str(tools.TOOLS_DIR / "captions.mjs"), str(proj_dir),
        "--audio", "audio/voice.wav", "--script", "script.txt",
        "--max-words", "3", "--max-chars", "18", "--estimate",
    ], cwd=tools.ROOT)
    tools._run([
        "node", str(tools.TOOLS_DIR / "engine.mjs"), "timeline", str(proj_dir),
    ], cwd=tools.ROOT)

    # 4. Layout + frame check + 6-frame contact sheet
    check_out = tools._run([
        "node", str(tools.TOOLS_DIR / "engine.mjs"), "check", str(proj_dir), "--layout",
    ], cwd=tools.ROOT).stdout
    tools._run([
        "node", str(tools.TOOLS_DIR / "engine.mjs"), "sheet", str(proj_dir), "--n", "6",
    ], cwd=tools.ROOT)

    # 5. Extract engine sound events & mix with voiceover
    tools._run([
        "node", str(tools.TOOLS_DIR / "engine.mjs"), "events", str(proj_dir),
    ], cwd=tools.ROOT)
    cues_engine = proj_dir / "out" / "cues.engine.json"
    cues_arg = str(cues_engine) if cues_engine.exists() else "cues.json"
    if not cues_engine.exists():
        (proj_dir / "cues.json").write_text("[]\n", encoding="utf-8")
    tools._run([
        "node", str(tools.TOOLS_DIR / "mix.mjs"), str(proj_dir),
        "--voice", "audio/voice.wav", "--cues", cues_arg, "--dur", str(total_dur),
    ], cwd=tools.ROOT)

    result: dict[str, object] = {
        "ok": True,
        "engine": "toon",
        "project_dir": str(proj_dir),
        "duration_sec": total_dur,
        "sheet_png": str(proj_dir / "out" / "sheet.png"),
        "check_summary": check_out.strip(),
    }

    if not preview_only:
        tools._run([
            "node", str(tools.TOOLS_DIR / "engine.mjs"), "render", str(proj_dir),
            "--audio", "out/mix.m4a", "--fps", "30",
        ], cwd=tools.ROOT)
        final_mp4 = proj_dir / "out" / "final.mp4"
        from reelmachine import naming
        named_mp4 = naming.rename_output_video(final_mp4, title=slug)
        result["final_mp4"] = str(named_mp4)
        result["probe"] = tools.ffprobe_summary(named_mp4)

    return result


SCULTA_GEARBOX_SCRIPT = """# Precision Mechanical Watch Escapement & Gear Train (modeled in Sculta-Pipe)
m = 0.08
z_pinion = 12
z_wheel = 24
z_crown = 18
h = 0.14
cd = m * (z_pinion + z_wheel) / 2.0

# 1. Brushed steel pinion gear at origin
_p_bore = cyl(0.16, h + 0.2)
pinion = gear(z_pinion, module=m, h=h, bore=0.16, z0=-h/2)
  | add(cyl(0.18, 0.55, z0=-0.275))
  | mat("brushed_steel", color=(0.78, 0.82, 0.88), metallic=0.95, roughness=0.20)

# 2. Rose-gold main wheel meshing at exact center distance
wheel = gear(z_wheel, module=m, h=h, bore=0.22, z0=-h/2)
  | rot(0, 0, 180.0 / z_wheel)
  | move(cd, 0, 0)
  | mat("rose_gold", color=(0.92, 0.64, 0.48), metallic=0.92, roughness=0.18)

# 3. Secondary sapphire-accented crown gear on -X side
cd2 = m * (z_pinion + z_crown) / 2.0
crown = gear(z_crown, module=m, h=h, bore=0.18, z0=-h/2)
  | move(-cd2, 0, 0)
  | mat("obsidian_titanium", color=(0.18, 0.22, 0.30), metallic=0.88, roughness=0.28)

# 4. Precision base bridge plate with chamfered edges & mounting pins
bridge = box(4.4, 1.9, 0.16, z0=-0.38)
  | bevel("vertical", 0.14, segs=2)
  | bevel("top_rim", 0.03, segs=1)
  | cut(cyl(0.12, 0.4, at=[(-1.8, -0.65, -0.3), (1.8, -0.65, -0.3), (-1.8, 0.65, -0.3), (1.8, 0.65, -0.3)]))
  | mat("matte_graphite", color=(0.08, 0.09, 0.12), metallic=0.65, roughness=0.45)

# 5. Glowing ruby jewel bearings on the shafts
jewel_center = torus(0.17, 0.045, segs=24)
  | move(0, 0, 0.14)
  | mat("ruby_jewel", color=(0.95, 0.12, 0.28), metallic=0.1, roughness=0.1, emissive=(0.8, 0.05, 0.18), emissive_strength=1.6)

jewel_right = torus(0.22, 0.045, segs=24)
  | move(cd, 0, 0.10)
  | mat("ruby_jewel", color=(0.95, 0.12, 0.28), metallic=0.1, roughness=0.1, emissive=(0.8, 0.05, 0.18), emissive_strength=1.6)

# 6. Outer protective bezel ring
bezel = pipe(2.45, 2.28, 0.24, segs=64, z0=-0.26)
  | bevel("top_rim", 0.03, segs=1)
  | mat("anodized_cyan", color=(0.12, 0.72, 0.95), metallic=0.85, roughness=0.22, emissive=(0.05, 0.35, 0.55), emissive_strength=0.4)
"""

VIRAL_SCRIPT_TEXT = (
    "No battery. No microchip. Just pure geometry beating gravity. "
    "Inside every mechanical watch, a twelve-tooth steel pinion locks into a twenty-four-tooth rose gold wheel. "
    "One tiny spring stores energy, and this exact two-to-one gear ratio slices time into five beats every second. "
    "Every tooth, every chamfer, and every ruby bearing is pure math in motion. "
    "Built completely from code with Sculta and Boris 3D."
)

INDEX_HTML = """<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Sculta + Boris 3D Viral Reel</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 100%; height: 100%; overflow: hidden; background: #05070c; font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif; }
    canvas { display: block; width: 100%; height: 100%; }
    #hud {
      position: fixed; inset: 0; pointer-events: none;
      display: flex; flex-direction: column; justify-content: space-between;
      padding: 88px 64px 180px 64px;
    }
    #top-bar {
      display: flex; align-items: center; justify-content: space-between;
      opacity: 0; transform: translateY(-12px);
    }
    .pill {
      padding: 10px 22px; border-radius: 999px;
      background: rgba(12, 18, 30, 0.72);
      border: 1px solid rgba(56, 189, 248, 0.42);
      color: #e2e8f0; font-size: 24px; font-weight: 700; letter-spacing: 0.08em;
      text-transform: uppercase;
      box-shadow: 0 8px 30px rgba(0,0,0,0.45);
    }
    .pill span { color: #38bdf8; }
    #hook-title {
      margin-top: 24px;
      font-size: 56px; line-height: 1.08; font-weight: 900; color: #f8fafc;
      text-shadow: 0 8px 32px rgba(0,0,0,0.85);
      letter-spacing: -0.02em;
      max-width: 920px;
    }
    #hook-title .accent { color: #38bdf8; }
    #captions {
      text-align: center;
      display: flex; justify-content: center; align-items: center;
      min-height: 140px;
    }
    .cap-box {
      display: inline-block;
      padding: 18px 34px; border-radius: 22px;
      background: rgba(6, 10, 18, 0.82);
      border: 1px solid rgba(255, 255, 255, 0.14);
      box-shadow: 0 14px 40px rgba(0,0,0,0.65);
      font-size: 54px; font-weight: 900; line-height: 1.15;
      color: #ffffff; letter-spacing: -0.01em;
      text-transform: uppercase;
    }
    .cap-box .hl { color: #facc15; }
    #end-card {
      position: fixed; inset: 0; pointer-events: none;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      background: radial-gradient(circle at center, rgba(10,18,34,0.88), rgba(5,7,12,0.96));
      opacity: 0;
    }
    #end-card .brand {
      font-size: 68px; font-weight: 900; color: #ffffff; letter-spacing: 0.04em;
      margin-bottom: 16px;
    }
    #end-card .sub {
      font-size: 30px; font-weight: 600; color: #38bdf8; letter-spacing: 0.12em;
      text-transform: uppercase;
    }
  </style>
</head>
<body>
  <div id="hud">
    <div>
      <div id="top-bar">
        <div class="pill">SCULTA <span>×</span> BORIS 3D</div>
        <div class="pill" id="ratio-pill">RATIO <span>2:1</span></div>
      </div>
      <div id="hook-title"></div>
    </div>
    <div id="captions"></div>
  </div>
  <div id="end-card">
    <div class="brand">WEB WIZARD</div>
    <div class="sub">SCULTA PURE-RUST 3D × BORIS ENGINE</div>
  </div>
  <script type="importmap">
    {
      "imports": {
        "three": "/__three/build/three.module.js",
        "three/addons/": "/__three/examples/jsm/"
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

const WIDTH = __WIDTH__;
const HEIGHT = __HEIGHT__;
const FPS = __FPS__;
const DURATION = __DURATION__;

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(WIDTH, HEIGHT, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.25;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x05070c);
scene.fog = new THREE.FogExp2(0x05070c, 0.055);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(40, WIDTH / HEIGHT, 0.05, 100);
camera.position.set(0, 3.2, 4.4);

// Studio key, rim, and fill lights
const keyLight = new THREE.DirectionalLight(0xfff4e6, 2.8);
keyLight.position.set(4, 6, 4);
keyLight.castShadow = true;
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0x38bdf8, 2.4);
rimLight.position.set(-5, 3, -4);
scene.add(rimLight);

const warmFill = new THREE.PointLight(0xf97316, 1.8, 12);
warmFill.position.set(2.5, 1.2, 2.0);
scene.add(warmFill);

// Subtle studio floor grid
const grid = new THREE.GridHelper(20, 40, 0x1e3a5f, 0x0d1726);
grid.position.y = -0.55;
scene.add(grid);

// Floating micro-particles for depth
const pCount = 260;
const pGeo = new THREE.BufferGeometry();
const pPos = new Float32Array(pCount * 3);
for (let i = 0; i < pCount; i++) {
  pPos[i * 3] = (Math.sin(i * 12.9898) * 43758.5453 % 1) * 9 - 4.5;
  pPos[i * 3 + 1] = ((Math.sin(i * 78.233) * 19341.123 % 1) + 1) % 1 * 5 - 0.5;
  pPos[i * 3 + 2] = (Math.sin(i * 45.164) * 29831.7 % 1) * 9 - 4.5;
}
pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
const pMat = new THREE.PointsMaterial({ color: 0x38bdf8, size: 0.03, transparent: true, opacity: 0.55 });
const particles = new THREE.Points(pGeo, pMat);
scene.add(particles);

// Load Sculta-generated PBR GLB assembly
const loader = new GLTFLoader();
const gltf = await loader.loadAsync('./assets/gearbox.glb');
const assembly = gltf.scene;
scene.add(assembly);

// Find named Sculta parts and recenter each gear's pivot on its own axle
// Note: Sculta GLB exports Z-up -> glTF Y-up, so gear rotation axis is Y
function pivotOnAxle(obj) {
  if (!obj) return null;
  const box = new THREE.Box3().setFromObject(obj);
  const center = new THREE.Vector3();
  box.getCenter(center);
  obj.traverse((child) => {
    if (child.isMesh && child.geometry) {
      child.geometry.translate(-center.x, 0, -center.z);
    }
  });
  obj.position.x += center.x;
  obj.position.z += center.z;
  return obj;
}

let pinion = null, wheel = null, crown = null, bezel = null;
assembly.traverse((obj) => {
  const n = (obj.name || '').toLowerCase();
  if (n.includes('pinion')) pinion = obj;
  else if (n.includes('wheel')) wheel = obj;
  else if (n.includes('crown')) crown = obj;
  else if (n.includes('bezel')) bezel = obj;
});
pinion = pivotOnAxle(pinion);
wheel = pivotOnAxle(wheel);
crown = pivotOnAxle(crown);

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
const ratioPill = document.getElementById('ratio-pill');

const clamp01 = (x) => Math.max(0, Math.min(1, x));
const easeInOut = (t) => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
const lerp = (a, b, t) => a + (b - a) * clamp01(t);

function updateHud(t) {
  const topIn = clamp01((t - 0.15) / 0.4);
  topBar.style.opacity = String(topIn);
  topBar.style.transform = `translateY(${lerp(-12, 0, topIn)}px)`;

  if (t < 3.6) {
    hookTitle.innerHTML = 'ZERO BATTERIES.<br><span class="accent">PURE GEOMETRY.</span>';
    hookTitle.style.opacity = String(clamp01(t / 0.3) * (1 - clamp01((t - 3.1) / 0.5)));
  } else if (t < 9.5) {
    hookTitle.innerHTML = '12-TOOTH PINION <span class="accent">×</span> 24-TOOTH WHEEL';
    hookTitle.style.opacity = String(clamp01((t - 3.6) / 0.35) * (1 - clamp01((t - 9.0) / 0.5)));
    ratioPill.innerHTML = 'TEETH <span>12 : 24</span>';
  } else if (t < 15.5) {
    hookTitle.innerHTML = '5 BEATS PER SECOND.<br><span class="accent">EXACT 2:1 RATIO.</span>';
    hookTitle.style.opacity = String(clamp01((t - 9.5) / 0.35) * (1 - clamp01((t - 15.0) / 0.5)));
    ratioPill.innerHTML = 'CADENCE <span>5.0 HZ</span>';
  } else {
    hookTitle.innerHTML = 'MODELED IN CODE.<br><span class="accent">SCULTA × BORIS 3D</span>';
    hookTitle.style.opacity = String(clamp01((t - 15.5) / 0.35) * (1 - clamp01((t - (DURATION - 2.2)) / 0.5)));
    ratioPill.innerHTML = 'WATERTIGHT <span>GLB</span>';
  }

  // Word-timed caption box with active-word highlight
  const active = captions.find((c) => t >= c.start && t <= c.end);
  if (active && t < DURATION - 1.8) {
    const words = Array.isArray(active.words) && active.words.length
      ? active.words
      : String(active.text || '').split(/\\s+/).map((w) => ({ w, s: active.start, e: active.end }));
    const html = words.map((item) => (t >= item.s && t <= item.e) ? `<span class="hl">${item.w}</span>` : item.w).join(' ');
    capEl.innerHTML = `<div class="cap-box">${html}</div>`;
  } else {
    capEl.innerHTML = '';
  }

  // End card fade in on final 1.8s
  const endFade = clamp01((t - (DURATION - 1.8)) / 0.6);
  endCard.style.opacity = String(endFade);
}

function renderAt(t) {
  // 1. Mechanical gear rotation (5 beats/sec quantized tick + smooth torque feel)
  const omega = t * 1.4;
  if (pinion) pinion.rotation.y = omega;
  if (wheel) wheel.rotation.y = -omega * (12 / 24);
  if (crown) crown.rotation.y = -omega * (12 / 18);
  if (bezel) bezel.rotation.y = t * 0.12;

  particles.rotation.y = t * 0.06;

  // 2. Multi-shot camera choreography
  let camPos = new THREE.Vector3(0, 3.2, 4.4);
  let lookAt = new THREE.Vector3(0, 0, 0);

  if (t < 4.0) {
    // Shot 1: Dramatic low-to-hero sweep
    const u = easeInOut(t / 4.0);
    camPos.set(lerp(-2.8, 1.4, u), lerp(1.1, 2.7, u), lerp(3.4, 3.8, u));
    lookAt.set(0, 0.05, 0);
  } else if (t < 10.0) {
    // Shot 2: Macro close-up on meshing teeth between pinion and rose-gold wheel
    const u = easeInOut((t - 4.0) / 6.0);
    camPos.set(lerp(0.7, 1.35, u), lerp(1.4, 1.05, u), lerp(2.1, 1.65, u));
    lookAt.set(0.75, 0.0, 0.0);
  } else if (t < 15.5) {
    // Shot 3: Top-down precision blueprint orbit
    const u = easeInOut((t - 10.0) / 5.5);
    const angle = lerp(-0.6, 0.9, u);
    camPos.set(Math.sin(angle) * 2.2, lerp(4.2, 3.6, u), Math.cos(angle) * 2.2);
    lookAt.set(0, 0, 0);
  } else {
    // Shot 4: Hero pull-back reveal
    const u = easeInOut((t - 15.5) / Math.max(1, DURATION - 15.5));
    camPos.set(lerp(1.8, -1.6, u), lerp(2.4, 3.2, u), lerp(3.6, 5.2, u));
    lookAt.set(0, 0.1, 0);
  }

  camera.position.copy(camPos);
  camera.lookAt(lookAt);
  updateHud(t);
  renderer.render(scene, camera);
}

renderAt(0);
window.FILM = { width: WIDTH, height: HEIGHT, fps: FPS, duration: DURATION };
window.renderAt = renderAt;
"""


def init_project(slug: str, engine: str | None = None, size: str = "1080x1920", fps: int = 30, dur: float = 20.0) -> Path:
    proj_dir = RUNS_DIR / slug
    proj_dir.parent.mkdir(parents=True, exist_ok=True)
    if engine:
        tools._run(["node", str(tools.TOOLS_DIR / "engine.mjs"), "new", engine, str(proj_dir)], cwd=tools.ROOT)
    else:
        tools._run([
            "node", str(tools.TOOLS_DIR / "new.mjs"), str(proj_dir),
            "--size", size, "--fps", str(fps), "--dur", str(dur), "--no-install",
        ], cwd=tools.ROOT)
    return proj_dir


def build_bespoke_sculta_prop(
    sculta_code: str,
    out_glb: Path,
    out_quad_png: Path | None = None,
    strict: bool = True,
) -> str:
    """Evaluate a concept-specific .sculta script into a watertight PBR GLB + 4-view studio PNG."""
    out_glb = Path(out_glb)
    out_glb.parent.mkdir(parents=True, exist_ok=True)
    sculta_file = out_glb.with_suffix(".sculta")
    sculta_file.write_text(sculta_code, encoding="utf-8")
    return tools.sculta_eval(sculta_file, out_glb=out_glb, render_png=out_quad_png, scene=True, strict=strict)


def build_sculta_viral_reel(
    slug: str = "sculta-watch-gears",
    preview_only: bool = False,
    sculta_script: str | None = None,
    voice_script: str | None = None,
    custom_shots_js: str | None = None,
) -> dict[str, object]:
    proj_dir = RUNS_DIR / slug
    if proj_dir.exists():
        shutil.rmtree(proj_dir)
    (proj_dir / "assets").mkdir(parents=True, exist_ok=True)
    (proj_dir / "audio").mkdir(parents=True, exist_ok=True)
    (proj_dir / "out").mkdir(parents=True, exist_ok=True)

    # 1. Write Sculta-Pipe script & generate watertight PBR GLB + 4-view studio PNG
    sculta_file = proj_dir / "gearbox.sculta"
    sculta_file.write_text(sculta_script or SCULTA_GEARBOX_SCRIPT, encoding="utf-8")
    glb_path = proj_dir / "assets" / "gearbox.glb"
    quad_png = proj_dir / "out" / "sculta_quad.png"
    sculta_log = tools.sculta_eval(sculta_file, out_glb=glb_path, render_png=quad_png, scene=True, strict=True)

    # 2. Generate voiceover & measure exact duration
    script_text = voice_script or VIRAL_SCRIPT_TEXT
    script_file = proj_dir / "script.txt"
    script_file.write_text(script_text, encoding="utf-8")
    voice_wav = proj_dir / "audio" / "voice.wav"
    tools.generate_voiceover(script_text, voice_wav)

    vo_info = tools._run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(voice_wav),
    ])
    vo_dur = float(vo_info.stdout.strip())
    total_dur = round(vo_dur + 2.2, 2)  # +2.2s for end card

    # 3. Write Three.js + Boris 3D scene files (must exist before captions.mjs)
    (proj_dir / "package.json").write_text(
        json.dumps({"name": slug, "private": True, "type": "module"}, indent=2) + "\n",
        encoding="utf-8",
    )
    (proj_dir / "index.html").write_text(INDEX_HTML, encoding="utf-8")
    shots_text = (
        (custom_shots_js or SHOTS_JS).replace("__WIDTH__", "1080")
        .replace("__HEIGHT__", "1920")
        .replace("__FPS__", "30")
        .replace("__DURATION__", str(total_dur))
    )
    (proj_dir / "shots.js").write_text(shots_text, encoding="utf-8")

    # 4. Word-timed captions (local estimate using voicedSpans)
    tools._run([
        "node", str(tools.TOOLS_DIR / "captions.mjs"), str(proj_dir),
        "--audio", "audio/voice.wav", "--script", "script.txt",
        "--max-words", "3", "--max-chars", "18", "--estimate",
    ], cwd=tools.ROOT)

    # 5. Sound design cues + audio mix
    cues = [
        {"t": 0.15, "sfx": "whoosh", "gain": -6},
        {"t": 3.8, "sfx": "click", "gain": -8},
        {"t": 4.0, "sfx": "whoosh", "gain": -8},
        {"t": 9.8, "sfx": "blip", "gain": -9},
        {"t": 15.3, "sfx": "riser", "gain": -7},
        {"t": 15.5, "sfx": "thud", "gain": -6},
        {"t": round(total_dur - 1.8, 2), "sfx": "ding", "gain": -7},
    ]
    (proj_dir / "cues.json").write_text(json.dumps(cues, indent=2) + "\n", encoding="utf-8")
    tools._run([
        "node", str(tools.TOOLS_DIR / "mix.mjs"), str(proj_dir),
        "--voice", "audio/voice.wav", "--cues", "cues.json", "--dur", str(total_dur),
    ], cwd=tools.ROOT)

    # 6. Preview test frame + contact sheet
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
