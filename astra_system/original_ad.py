"""100% Original 3D Web Wizard Marketing Ad generator for Astra 6.3 (zero Royalty assets)."""
from __future__ import annotations

import base64
import json
import pathlib

from . import project, tools


def build_original_ad_project(
    slug: str = "web-wizard-original",
    *,
    accent_degrees: int = 208,
    logo_path: str | pathlib.Path | None = None,
    overwrite: bool = True,
) -> pathlib.Path:
    proj = project.init_project(
        slug,
        name="WEB WIZARD",
        edition="2026",
        title="WEB WIZARD",
        accent_degrees=accent_degrees,
        overwrite=overwrite,
    )

    src_logo = pathlib.Path(logo_path) if logo_path else tools.DEFAULT_LOGO
    if not src_logo.exists():
        raise FileNotFoundError(f"Web Wizard logo not found at {src_logo}")

    ww_logo_png = proj / "assets" / "ww_logo.png"
    tools.prepare_transparent_logo(src_logo, ww_logo_png)
    logo_b64 = base64.b64encode(ww_logo_png.read_bytes()).decode("ascii")
    logo_data_uri = f"data:image/png;base64,{logo_b64}"

    # Remove Royalty-specific scene modules so this project is 100% original Web Wizard 3D
    for old_file in ["sculpture.js", "finish.js", "brocade.js", "halo.js", "cosmos.js", "nave.js", "crown.js", "wings.js", "footage.js", "geometry.js"]:
        p = proj / "src" / old_file
        if p.exists():
            p.unlink()

    # 1. Custom camera motion curves for the 6-shot Web Wizard sequence (frames 0..1185)
    (proj / "src" / "motion.js").write_text(
        """// Custom 6-shot camera curve for Web Wizard 3D Marketing Ad (1186 frames @ 60fps)
const shots = [
  // Shot 1 (0-190): Chaos -> whip-zoom into smartphone portal
  [[0, 1.04, 0, 0, -2], [30, 0.96, 1, -1, 1.5], [90, 1.02, -1, 1, -1], [155, 1.15, 0, 0, 4], [190, 1.85, 0, 0, 24]],
  // Shot 2 (191-390): Emerge into Web Wizard Digital Engine -> zoom into core ring
  [[191, 1.55, 0, 0, -18], [215, 0.98, 0, 0, 0], [285, 1.03, 1.5, -1, 2], [355, 1.14, 0, 0, -4], [390, 1.78, 0, 0, -22]],
  // Shot 3 (391-610): CRM + ERP Isometric Matrix -> zoom into data node
  [[391, 1.50, 0, 0, 18], [415, 0.96, 0, 0, 0], [500, 1.05, -1, 1, -2], [575, 1.16, 0, 0, 3], [610, 1.82, 0, 0, 25]],
  // Shot 4 (611-820): 24x7 AI & WhatsApp Neural Core -> punch through ring
  [[611, 1.52, 0, 0, -20], [635, 0.98, 0, 0, 0], [720, 1.04, 0, -1, 2], [785, 1.18, 0, 0, -3], [820, 1.88, 0, 0, -26]],
  // Shot 5 (821-1010): 3D Ads & Growth Hyper-Tunnel -> drop reveal
  [[821, 1.48, 0, 0, 22], [845, 0.95, 0, 0, 0], [920, 1.06, 0, 0, -4], [975, 1.18, 0, 0, 5], [1010, 1.72, 0, 0, 18]],
  // Shot 6 (1011-1185): Web Wizard Monument & Loop back to 0
  [[1011, 1.45, 0, 0, -14], [1040, 0.98, 0, 0, 0], [1125, 1.02, 0, 0, 1], [1165, 1.08, 0, 0, 0], [1185, 1.04, 0, 0, -2]],
];

const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.min(Math.max(x, a), b);
const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };

function sampleShot(keys, f) {
  if (f <= keys[0][0]) return keys[0];
  if (f >= keys[keys.length - 1][0]) return keys[keys.length - 1];
  for (let i = 1; i < keys.length; i++) {
    const [f1, z1, x1, y1, r1] = keys[i];
    if (f <= f1) {
      const [f0, z0, x0, y0, r0] = keys[i - 1];
      const t = smooth((f - f0) / (f1 - f0));
      const z = Math.exp(Math.log(z0) + (Math.log(z1) - Math.log(z0)) * t);
      return [
        f,
        z,
        x0 + (x1 - x0) * t,
        y0 + (y1 - y0) * t,
        r0 + (r1 - r0) * t,
      ];
    }
  }
  return keys[keys.length - 1];
}

function stateAt(frame, sh) {
  const f = clamp(frame, sh[0][0], sh[sh.length - 1][0]);
  const [, z, xp, yp, deg] = sampleShot(sh, f);
  return [z, xp / 100, yp / 100, (deg * TAU) / 360];
}

export function lens(frame) {
  const f = clamp(frame, 0, 1185);
  const sh = shots.find((k) => f >= k[0][0] && f <= k[k.length - 1][0]) || shots[0];
  return {
    lA: stateAt(f - 0.5, sh),
    lB: stateAt(f + 0.5, sh),
    lC: stateAt(f, sh),
    os: 1.16,
  };
}
""",
        encoding="utf-8",
    )

    # 2. Brand-new 3D scenes & procedural assets in src/ww_scenes.js
    (proj / "src" / "ww_scenes.js").write_text(
        """import {T, scene, cam, group, mesh, sin, cos, PI, TAU, rand} from './core.js'

// Shared luxury agency materials
const matObsidian = new T.MeshStandardMaterial({ color: 0x090d18, roughness: 0.32, metalness: 0.85 });
const matGold = new T.MeshStandardMaterial({ color: 0xf2c97d, emissive: 0x5c3c08, emissiveIntensity: 0.45, roughness: 0.2, metalness: 0.95 });
const matSapphire = new T.MeshStandardMaterial({ color: 0x1e6bff, emissive: 0x0d47ff, emissiveIntensity: 1.35, roughness: 0.15, metalness: 0.6 });
const matCyan = new T.MeshStandardMaterial({ color: 0x45d9ff, emissive: 0x1295ff, emissiveIntensity: 1.6, roughness: 0.12, metalness: 0.4 });
const matGlass = new T.MeshPhysicalMaterial({ color: 0x122244, emissive: 0x0a1c3d, emissiveIntensity: 0.6, roughness: 0.15, metalness: 0.25, transparent: true, opacity: 0.78 });
const matAlert = new T.MeshStandardMaterial({ color: 0xff2b4a, emissive: 0xd90f32, emissiveIntensity: 1.5, roughness: 0.25, metalness: 0.4 });
const matPaper = new T.MeshStandardMaterial({ color: 0xd9d4c7, roughness: 0.85, metalness: 0.05 });
const matWireBlue = new T.MeshBasicMaterial({ color: 0x3b8cff, wireframe: true, transparent: true, opacity: 0.32 });
const matWireGold = new T.MeshBasicMaterial({ color: 0xf2c97d, wireframe: true, transparent: true, opacity: 0.28 });

function addLights(root) {
  const amb = new T.AmbientLight(0x2b3c6b, 1.5);
  const key = new T.DirectionalLight(0xfff1d6, 3.2);
  key.position.set(2.5, 4, 4);
  const rim = new T.PointLight(0x1f75ff, 6.0, 18);
  rim.position.set(-2.5, -1.5, 2.5);
  const goldRim = new T.PointLight(0xf5b942, 4.5, 16);
  goldRim.position.set(2.2, 2.0, 1.5);
  root.add(amb, key, rim, goldRim);
}

function makePortalRing(parent, radius = 0.75, tube = 0.025) {
  const g = group(parent);
  const outer = mesh(g, new T.TorusGeometry(radius, tube, 24, 96), matGold);
  const inner = mesh(g, new T.TorusGeometry(radius * 0.84, tube * 0.75, 20, 96), matSapphire);
  const core = mesh(g, new T.TorusGeometry(radius * 0.66, tube * 0.5, 16, 72), matCyan);
  return { g, outer, inner, core };
}

function makeParticleField(parent, count, spread, colorHex, size = 0.025) {
  const geo = new T.BufferGeometry();
  const pos = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    pos[i * 3] = (rand() - 0.5) * spread;
    pos[i * 3 + 1] = (rand() - 0.5) * spread * 1.6;
    pos[i * 3 + 2] = (rand() - 0.5) * spread;
  }
  geo.setAttribute('position', new T.BufferAttribute(pos, 3));
  const mat = new T.PointsMaterial({ color: colorHex, size, transparent: true, opacity: 0.85, blending: T.AdditiveBlending });
  const pts = new T.Points(geo, mat);
  parent.add(pts);
  return pts;
}

// =========================================================
// SHOT 1 (0..190): THE CHAOS -> 3D Papers, 99+ Alerts, Phone Portal
// =========================================================
const gChaos = group(scene);
addLights(gChaos);
const chaosPapers = [];
for (let i = 0; i < 24; i++) {
  const p = mesh(gChaos, new T.BoxGeometry(0.32, 0.44, 0.008), i % 3 === 0 ? matAlert : matPaper);
  const ang = (i / 24) * TAU * 2;
  const r = 0.55 + (i % 4) * 0.25;
  p.userData = { ang, r, y0: (rand() - 0.5) * 2.2, z0: -0.5 - (i % 6) * 0.45, spd: 0.6 + rand() * 0.9 };
  chaosPapers.push(p);
}
const phoneGroup = group(gChaos);
mesh(phoneGroup, new T.BoxGeometry(0.95, 1.85, 0.07), matObsidian);
const phoneFrame = mesh(phoneGroup, new T.BoxGeometry(1.0, 1.9, 0.05), matGold);
phoneFrame.position.z = -0.015;
const phonePortal = makePortalRing(phoneGroup, 0.34, 0.018);
phonePortal.g.position.z = 0.06;
makeParticleField(gChaos, 140, 5.5, 0xff4466, 0.028);

export function shotChaos(u) {
  gChaos.visible = true;
  cam.position.set(0, 0, 3.2 - u * 1.4);
  for (const p of chaosPapers) {
    const a = p.userData.ang + u * p.userData.spd * 2.5;
    p.position.set(cos(a) * p.userData.r, p.userData.y0 + sin(u * 4 + a) * 0.22, p.userData.z0 + u * 0.9);
    p.rotation.set(u * 3 + a, a * 0.7, u * 2);
  }
  phoneGroup.position.set(0, 0.05, -0.4 + u * 1.15);
  phoneGroup.rotation.y = sin(u * PI) * 0.18;
  phonePortal.outer.rotation.z = u * 4;
  phonePortal.inner.rotation.z = -u * 5.5;
}

// =========================================================
// SHOT 2 (191..390): THE DIGITAL ENGINE -> Web Wizard Core & 3D Browser Cards
// =========================================================
const gEngine = group(scene);
addLights(gEngine);
const enginePortal = makePortalRing(gEngine, 0.85, 0.026);
const browserCards = [];
for (let i = 0; i < 6; i++) {
  const card = group(gEngine);
  mesh(card, new T.BoxGeometry(0.75, 1.05, 0.025), matGlass);
  const bar = mesh(card, new T.BoxGeometry(0.75, 0.1, 0.03), matGold);
  bar.position.y = 0.47;
  const hero = mesh(card, new T.BoxGeometry(0.62, 0.36, 0.032), matSapphire);
  hero.position.set(0, 0.16, 0.005);
  const btn = mesh(card, new T.BoxGeometry(0.35, 0.1, 0.035), matCyan);
  btn.position.set(0, -0.26, 0.01);
  card.userData = { idx: i };
  browserCards.push(card);
}
const engineWire = mesh(gEngine, new T.IcosahedronGeometry(2.6, 2), matWireBlue);
makeParticleField(gEngine, 180, 6.0, 0x45d9ff, 0.026);

export function shotEngine(u) {
  gEngine.visible = true;
  cam.position.set(0, 0, 3.1 - u * 0.9);
  enginePortal.outer.rotation.z = u * 3.5;
  enginePortal.inner.rotation.z = -u * 5.0;
  enginePortal.core.rotation.x = sin(u * PI) * 0.4;
  engineWire.rotation.y = u * 0.8;
  for (const c of browserCards) {
    const a = (c.userData.idx / 6) * TAU + u * 2.2;
    c.position.set(cos(a) * 1.28, sin(a * 2) * 0.28 + 0.1, sin(a) * 0.9 - 0.3);
    c.rotation.y = -a + PI / 2;
    c.rotation.x = sin(u * 3 + a) * 0.12;
  }
}

// =========================================================
// SHOT 3 (391..610): CRM + ERP MATRIX -> 3D Revenue Bars & Data Cubes
// =========================================================
const gMatrix = group(scene);
addLights(gMatrix);
const matrixGrid = group(gMatrix);
const gridFloor = mesh(matrixGrid, new T.PlaneGeometry(8, 8, 16, 16), matWireBlue);
gridFloor.rotation.x = -PI / 2;
gridFloor.position.y = -0.85;

const bars = [];
for (let x = -2; x <= 2; x++) {
  for (let z = -2; z <= 2; z++) {
    if (x === 0 && z === 0) continue;
    const h = 0.4 + ((Math.abs(x) + Math.abs(z)) * 0.25);
    const b = mesh(matrixGrid, new T.BoxGeometry(0.22, h, 0.22), (x + z) % 2 === 0 ? matGold : matSapphire);
    b.position.set(x * 0.46, -0.85 + h / 2, z * 0.46);
    b.userData = { baseH: h, phase: x * 0.7 + z * 0.9 };
    bars.push(b);
  }
}
const matrixRing = makePortalRing(gMatrix, 0.58, 0.022);
matrixRing.g.position.set(0, 0.32, 0.2);
makeParticleField(gMatrix, 160, 6.0, 0xf2c97d, 0.025);

export function shotMatrix(u) {
  gMatrix.visible = true;
  cam.position.set(0, 0.35 - u * 0.15, 3.25 - u * 1.1);
  matrixGrid.rotation.y = 0.45 + u * 0.9;
  matrixGrid.rotation.x = 0.22;
  for (const b of bars) {
    const scaleY = 0.55 + 0.75 * (0.5 + 0.5 * sin(u * 5 + b.userData.phase));
    b.scale.y = scaleY;
    b.position.y = -0.85 + (b.userData.baseH * scaleY) / 2;
  }
  matrixRing.outer.rotation.z = u * 4.5;
  matrixRing.inner.rotation.x = u * 2.5;
}

// =========================================================
// SHOT 4 (611..820): 24x7 AI & WHATSAPP BOTS -> Neural Core & Message Beams
// =========================================================
const gAI = group(scene);
addLights(gAI);
const aiCore = mesh(gAI, new T.IcosahedronGeometry(0.55, 1), matCyan);
const aiShell = mesh(gAI, new T.IcosahedronGeometry(0.76, 2), matWireGold);
const aiRing1 = mesh(gAI, new T.TorusGeometry(1.08, 0.018, 16, 80), matSapphire);
const aiRing2 = mesh(gAI, new T.TorusGeometry(1.32, 0.015, 16, 80), matGold);
const chatBubbles = [];
for (let i = 0; i < 10; i++) {
  const cb = mesh(gAI, new T.BoxGeometry(0.36, 0.2, 0.04), i % 2 === 0 ? matSapphire : matGold);
  cb.userData = { idx: i };
  chatBubbles.push(cb);
}
makeParticleField(gAI, 200, 6.0, 0x45d9ff, 0.03);

export function shotAI(u) {
  gAI.visible = true;
  cam.position.set(0, 0, 3.15 - u * 1.0);
  const pulse = 1 + 0.14 * sin(u * 14);
  aiCore.scale.setScalar(pulse);
  aiCore.rotation.set(u * 3, u * 4, 0);
  aiShell.rotation.set(-u * 2, u * 2.5, u);
  aiRing1.rotation.set(PI / 3 + u * 3, u * 2, 0);
  aiRing2.rotation.set(-PI / 4, u * 3.5, u * 1.5);
  for (const cb of chatBubbles) {
    const a = (cb.userData.idx / 10) * TAU + u * 3.0;
    const r = 1.05 + 0.22 * sin(u * 6 + a);
    cb.position.set(cos(a) * r, sin(a * 1.5) * 0.55, sin(a) * r);
    cb.lookAt(0, 0, 0);
  }
}

// =========================================================
// SHOT 5 (821..1010): 3D ADS & GROWTH HYPER-TUNNEL -> Light Rings & Play Prisms
// =========================================================
const gTunnel = group(scene);
addLights(gTunnel);
const tunnelRings = [];
for (let i = 0; i < 18; i++) {
  const tr = mesh(gTunnel, new T.TorusGeometry(0.95, 0.02, 14, 64), i % 2 === 0 ? matSapphire : matGold);
  tr.position.z = -i * 0.55;
  tr.userData = { z0: -i * 0.55, idx: i };
  tunnelRings.push(tr);
}
const playPrism = mesh(gTunnel, new T.ConeGeometry(0.34, 0.55, 3), matCyan);
playPrism.rotation.z = -PI / 2;
makeParticleField(gTunnel, 240, 7.0, 0xf2c97d, 0.032);

export function shotTunnel(u) {
  gTunnel.visible = true;
  cam.position.set(0, 0, 2.8);
  for (const tr of tunnelRings) {
    let z = ((tr.userData.z0 + u * 12) % 9.9);
    if (z > 1.8) z -= 9.9;
    tr.position.z = z;
    tr.rotation.z = u * 3 + tr.userData.idx * 0.3;
  }
  playPrism.position.set(0, 0.15, -0.5 + sin(u * PI) * 1.1);
  playPrism.rotation.x = u * 6;
}

// =========================================================
// SHOT 6 (1011..1185): THE MONUMENT & LOOP -> Web Wizard Emblem Studio
// =========================================================
const gFinale = group(scene);
addLights(gFinale);
const finalPortal = makePortalRing(gFinale, 0.92, 0.028);
finalPortal.g.position.set(0, 0.18, -0.2);
const finalWire = mesh(gFinale, new T.TorusKnotGeometry(1.55, 0.025, 120, 16), matWireGold);
finalWire.position.set(0, 0.18, -1.1);
makeParticleField(gFinale, 180, 5.5, 0x45d9ff, 0.025);

export function shotFinale(u) {
  gFinale.visible = true;
  cam.position.set(0, 0, 3.1 - u * 0.35);
  finalPortal.outer.rotation.z = u * 2.5;
  finalPortal.inner.rotation.z = -u * 3.8;
  finalPortal.core.rotation.z = u * 5.0;
  finalWire.rotation.set(u * 0.6, u * 1.2, 0);
}
""",
        encoding="utf-8",
    )

    # 3. Kinetic 3D copy + uploaded Web Wizard logo in src/ww_copy.js
    (proj / "src" / "ww_copy.js").write_text(
        f"""import {{T, scene, cam, s}} from './core.js'

const LOGO_URI = {json.dumps(logo_data_uri)};

function makeDynamicSheet(w, h, planeW, planeH, drawFn) {{
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  const tex = new T.CanvasTexture(canvas);
  tex.colorSpace = T.SRGBColorSpace;
  tex.anisotropy = 8;
  const draw = () => {{ drawFn(ctx, w, h); tex.needsUpdate = true; }};
  draw();
  const mat = new T.MeshBasicMaterial({{ map: tex, transparent: true, depthWrite: false, depthTest: false }});
  const m = new T.Mesh(new T.PlaneGeometry(planeW, planeH), mat);
  m.visible = false;
  scene.add(m);
  return {{ mesh: m, draw }};
}}

function drawCard(c, w, h, tag, l1, l2) {{
  c.clearRect(0, 0, w, h);
  c.textAlign = 'center';
  c.shadowBlur = 28;
  c.shadowColor = 'rgba(0,0,0,0.98)';
  c.shadowOffsetY = 6;
  c.font = '700 56px -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif';
  c.fillStyle = '#f2d08a';
  c.fillText(tag, w / 2, 160, 1600);
  c.font = '800 108px -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif';
  c.fillStyle = '#ffffff';
  c.fillText(l1, w / 2, 305, 1680);
  if (l2) c.fillText(l2, w / 2, 435, 1680);
}}

export function createCopyOverlays() {{
  const logoImg = new Image();

  const cards = [
    {{ start: 8, end: 182, tag: 'MANUAL DMs & REGISTERS', l1: 'STILL LOSING', l2: 'HOT LEADS?' }},
    {{ start: 196, end: 382, tag: 'WEB WIZARD BUILDS', l1: 'YOUR ENTIRE', l2: 'DIGITAL ENGINE' }},
    {{ start: 398, end: 602, tag: 'ZERO CHAOS', l1: 'CUSTOM CRM', l2: 'ERP & WEBSITES' }},
    {{ start: 618, end: 812, tag: 'INSTANT REPLIES', l1: '24x7 WHATSAPP', l2: '& AI CHATBOTS' }},
    {{ start: 828, end: 1002, tag: 'BUILT TO SCALE', l1: '3D ADS · SEO', l2: '& META GROWTH' }},
  ].map((b) => {{
    const sh = makeDynamicSheet(1800, 560, 1.0, 0.31, (c, w, h) => drawCard(c, w, h, b.tag, b.l1, b.l2));
    sh.mesh.material.color.setRGB(5.2, 5.0, 4.8);
    sh.mesh.renderOrder = 56;
    return {{ ...b, mesh: sh.mesh }};
  }});

  // Final Logo Monument Card (frames 1015-1182)
  const finale = makeDynamicSheet(1800, 960, 1.0, 0.533, (c, w, h) => {{
    c.clearRect(0, 0, w, h);
    c.textAlign = 'center';
    c.shadowBlur = 32;
    c.shadowColor = 'rgba(0,0,0,0.98)';
    c.shadowOffsetY = 8;
    if (logoImg.complete && logoImg.naturalWidth > 0) {{
      const targetW = 1480;
      const targetH = targetW * (logoImg.naturalHeight / logoImg.naturalWidth);
      c.drawImage(logoImg, (w - targetW) / 2, 70, targetW, targetH);
    }} else {{
      c.fillStyle = '#ffffff';
      c.font = '800 180px -apple-system, BlinkMacSystemFont, sans-serif';
      c.fillText('WEB WIZARD', w / 2, 290, 1600);
    }}
    c.fillStyle = 'rgba(242, 208, 138, 0.85)';
    c.fillRect(340, 465, 1120, 4);
    c.font = '800 92px -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif';
    c.fillStyle = '#f2d08a';
    c.fillText('ONE AGENCY. ZERO CHAOS.', w / 2, 595, 1580);
    c.font = '700 72px -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif';
    c.fillStyle = '#ffffff';
    c.fillText('DM "SCALE" · WEB-WIZARD.IN', w / 2, 720, 1580);
    c.font = '600 56px -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif';
    c.fillStyle = '#b9d6ff';
    c.fillText('@WEB_WIZARD.IN  ·  +91 00000 00000', w / 2, 825, 1580);
  }});
  finale.mesh.material.color.setRGB(5.4, 5.2, 5.0);
  finale.mesh.renderOrder = 57;

  // Persistent subtle top brand pill on shots 1-5
  const topLogo = makeDynamicSheet(1200, 260, 0.65, 0.14, (c, w, h) => {{
    c.clearRect(0, 0, w, h);
    if (logoImg.complete && logoImg.naturalWidth > 0) {{
      const targetW = 920;
      const targetH = targetW * (logoImg.naturalHeight / logoImg.naturalWidth);
      c.drawImage(logoImg, (w - targetW) / 2, (h - targetH) / 2, targetW, targetH);
    }}
  }});
  topLogo.mesh.material.color.setRGB(4.5, 4.4, 4.2);
  topLogo.mesh.renderOrder = 55;

  logoImg.onload = () => {{
    finale.draw();
    topLogo.draw();
  }};
  logoImg.src = LOGO_URI;

  return {{ cards, finale: finale.mesh, topLogo: topLogo.mesh }};
}}

export function updateCopyOverlays(ov, frame, fx) {{
  for (const b of ov.cards) {{
    if (frame >= b.start && frame <= b.end) {{
      b.mesh.visible = true;
      b.mesh.position.set(0, cam.position.y - 0.23, cam.position.z - 1.05);
      b.mesh.scale.setScalar(0.275 + 0.014 * s(b.start, b.end, frame));
      const fadeIn = s(b.start, b.start + 12, frame);
      const fadeOut = 1 - s(b.end - 12, b.end, frame);
      b.mesh.material.opacity = fadeIn * fadeOut;
      fx.lower = Math.max(fx.lower || 0, b.mesh.material.opacity * 0.75);
    }}
  }}

  if (frame >= 10 && frame <= 1005) {{
    ov.topLogo.visible = true;
    ov.topLogo.position.set(0, cam.position.y + 0.29, cam.position.z - 1.05);
    ov.topLogo.scale.setScalar(0.24);
    ov.topLogo.material.opacity = 0.92;
  }}

  if (frame >= 1015 && frame <= 1182) {{
    ov.finale.visible = true;
    ov.finale.position.set(0, cam.position.y - 0.14, cam.position.z - 1.05);
    ov.finale.scale.setScalar(0.28 + 0.015 * s(1015, 1100, frame));
    const fadeIn = s(1015, 1032, frame);
    const fadeOut = 1 - s(1170, 1182, frame);
    ov.finale.material.opacity = fadeIn * fadeOut;
    fx.lower = Math.max(fx.lower || 0, ov.finale.material.opacity * 0.85);
  }}
}}
""",
        encoding="utf-8",
    )

    # 4. Brand-new src/main.js orchestrating all 6 Web Wizard scenes
    (proj / "src" / "main.js").write_text(
        """import {scene, cam, effects, render, time} from './core.js'
import {shotChaos, shotEngine, shotMatrix, shotAI, shotTunnel, shotFinale} from './ww_scenes.js'
import {createCopyOverlays, updateCopyOverlays} from './ww_copy.js'

const overlays = createCopyOverlays();

window.frameAt = (frame) => {
  const fx = effects();
  time.value = frame / 60;
  for (const child of scene.children) child.visible = false;
  cam.position.set(0, 0, 3);
  cam.rotation.set(0, 0, 0);

  if (frame <= 190) {
    shotChaos(frame / 190);
  } else if (frame <= 390) {
    shotEngine((frame - 191) / 199);
    if (frame <= 194) fx.flash = 0.45;
  } else if (frame <= 610) {
    shotMatrix((frame - 391) / 219);
    if (frame <= 394) fx.flash = 0.4;
  } else if (frame <= 820) {
    shotAI((frame - 611) / 209);
    if (frame <= 614) fx.flash = 0.45;
  } else if (frame <= 1010) {
    shotTunnel((frame - 821) / 189);
    if (frame <= 824) fx.flash = 0.55;
  } else {
    shotFinale((frame - 1011) / 174);
    if (frame <= 1014) fx.flash = 0.5;
  }

  updateCopyOverlays(overlays, frame, fx);
  fx.bloom = 0.34;
  fx.grain = 0.032;
  render(fx, frame, 0);
};

window.ready = true;
""",
        encoding="utf-8",
    )

    return proj
