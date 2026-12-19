"""3D Storytelling Tech Reel for Web Wizard Restaurant CRM (modeled on 3D reference style)."""
from __future__ import annotations

import base64
import json
import pathlib

from . import project, tools


def build_restaurant_crm_project(
    slug: str = "web-wizard-restaurant-crm",
    *,
    accent_degrees: int = 208,
    logo_path: str | pathlib.Path | None = None,
    overwrite: bool = True,
) -> pathlib.Path:
    proj = project.init_project(
        slug,
        name="WEB WIZARD",
        edition="RESTAURANT CRM",
        title="RESTAURANT CRM",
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

    # Remove Royalty-specific scene modules
    for old_file in [
        "sculpture.js", "finish.js", "brocade.js", "halo.js",
        "cosmos.js", "nave.js", "crown.js", "wings.js", "footage.js", "geometry.js",
    ]:
        p = proj / "src" / old_file
        if p.exists():
            p.unlink()

    # Smooth, natural camera motion with zero UV wrapping artifacts
    (proj / "src" / "motion.js").write_text(
        """// Gentle cinematic camera breathing & micro-zooms (actual 3D camera moves in main.js)
export function lens(frame) {
  const z = 1.0 + 0.025 * Math.sin((frame / 1186) * Math.PI * 6);
  return {
    lA: [z, 0, 0, 0],
    lB: [z, 0, 0, 0],
    lC: [z, 0, 0, 0],
    os: 1.0,
  };
}
""",
        encoding="utf-8",
    )

    # 3D Pixar-style Studio Room + Owner & Web Wizard Mascot + Live 3D Tablet UI + Top Speech Bubbles
    (proj / "src" / "ww_restaurant_3d.js").write_text(
        f"""import {{T, scene, cam, group, mesh, sin, cos, PI, TAU, clamp, s}} from './core.js'

const LOGO_URI = {json.dumps(logo_data_uri)};
const logoImg = new Image();
logoImg.src = LOGO_URI;

// =========================================================
// 1. STUDIO ENVIRONMENT (Desk, Night City Window, Shelves, Lamp)
// =========================================================
const studio = group(scene);

// Warm lighting
const amb = new T.AmbientLight(0xffe9d2, 1.35);
const key = new T.DirectionalLight(0xfff2de, 2.4);
key.position.set(2.5, 4.5, 3.8);
const fill = new T.PointLight(0x4b7bff, 3.2, 14);
fill.position.set(-3.0, 2.2, 2.0);
const deskGlow = new T.PointLight(0xffaa44, 2.2, 8);
deskGlow.position.set(0, 1.6, 1.2);
studio.add(amb, key, fill, deskGlow);

// Back wall & side walls
const wallMat = new T.MeshStandardMaterial({{ color: 0x1c2138, roughness: 0.85 }});
const backWall = mesh(studio, new T.PlaneGeometry(14, 10), wallMat);
backWall.position.set(0, 2.5, -3.4);

// Night city window on back wall
const winFrame = mesh(studio, new T.BoxGeometry(3.2, 2.6, 0.14), new T.MeshStandardMaterial({{ color: 0x101424, roughness: 0.5 }}));
winFrame.position.set(-1.3, 2.2, -3.32);
const winSky = mesh(studio, new T.PlaneGeometry(2.9, 2.3), new T.MeshBasicMaterial({{ color: 0x0b1636 }}));
winSky.position.set(-1.3, 2.2, -3.24);

// City skyline buildings + lit windows inside window
for (let i = 0; i < 9; i++) {{
  const bh = 0.6 + (i % 4) * 0.38;
  const b = mesh(studio, new T.BoxGeometry(0.28, bh, 0.05), new T.MeshBasicMaterial({{ color: 0x060a18 }}));
  b.position.set(-2.5 + i * 0.3, 1.05 + bh / 2, -3.21);
  for (let wy = 0; wy < 3; wy++) {{
    const wLit = mesh(studio, new T.PlaneGeometry(0.06, 0.06), new T.MeshBasicMaterial({{ color: (i + wy) % 2 === 0 ? 0xffd166 : 0x56cfe1 }}));
    wLit.position.set(-2.5 + i * 0.3, 1.25 + wy * 0.22, -3.18);
  }}
}}

// Warm wooden desk
const deskMat = new T.MeshStandardMaterial({{ color: 0x8f5633, roughness: 0.55, metalness: 0.08 }});
const desk = mesh(studio, new T.BoxGeometry(7.2, 0.22, 3.4), deskMat);
desk.position.set(0, -0.11, 0.2);

// Cozy desk props: coffee mug, plant pot, menu stand
const mug = mesh(studio, new T.CylinderGeometry(0.11, 0.1, 0.22, 20), new T.MeshStandardMaterial({{ color: 0xf4f1ea, roughness: 0.3 }}));
mug.position.set(-1.45, 0.11, 0.75);
const pot = mesh(studio, new T.CylinderGeometry(0.16, 0.12, 0.24, 18), new T.MeshStandardMaterial({{ color: 0xc96f4b, roughness: 0.7 }}));
pot.position.set(1.55, 0.12, 0.45);
for (let l = 0; l < 5; l++) {{
  const leaf = mesh(studio, new T.SphereGeometry(0.11, 12, 10), new T.MeshStandardMaterial({{ color: 0x2e8b57, roughness: 0.5 }}));
  leaf.scale.set(0.6, 1.4, 0.3);
  const a = (l / 5) * TAU;
  leaf.position.set(1.55 + cos(a) * 0.11, 0.32, 0.45 + sin(a) * 0.11);
  leaf.rotation.z = cos(a) * 0.4;
}}

// =========================================================
// 2. CHARACTER 1: RESTAURANT OWNER (Left)
// =========================================================
const owner = group(studio);
owner.position.set(-0.85, 0.0, -0.45);
owner.rotation.y = 0.28;

const skinMat = new T.MeshStandardMaterial({{ color: 0xd99b72, roughness: 0.55 }});
const hoodieMat = new T.MeshStandardMaterial({{ color: 0x27304d, roughness: 0.7 }});
const hairMat = new T.MeshStandardMaterial({{ color: 0x1e1410, roughness: 0.8 }});
const goldMat = new T.MeshStandardMaterial({{ color: 0xf2c97d, roughness: 0.25, metalness: 0.85 }});

const oTorso = mesh(owner, new T.CylinderGeometry(0.32, 0.38, 0.85, 24), hoodieMat);
oTorso.position.y = 0.42;
const oHead = group(owner);
oHead.position.y = 1.12;
mesh(oHead, new T.SphereGeometry(0.33, 28, 24), skinMat);
const oHair = mesh(oHead, new T.SphereGeometry(0.34, 24, 18, 0, TAU, 0, PI * 0.55), hairMat);
oHair.position.y = 0.05;
oHair.rotation.x = -0.15;
// Beard
const oBeard = mesh(oHead, new T.SphereGeometry(0.31, 20, 16, 0, TAU, PI * 0.55, PI * 0.45), hairMat);
oBeard.position.set(0, -0.04, 0.04);
// Glasses
const glassRimMat = new T.MeshStandardMaterial({{ color: 0xf2c97d, metalness: 0.8, roughness: 0.2 }});
const gL = mesh(oHead, new T.TorusGeometry(0.085, 0.014, 12, 24), glassRimMat);
gL.position.set(-0.11, 0.04, 0.31);
const gR = mesh(oHead, new T.TorusGeometry(0.085, 0.014, 12, 24), glassRimMat);
gR.position.set(0.11, 0.04, 0.31);
const gBridge = mesh(oHead, new T.BoxGeometry(0.06, 0.014, 0.014), glassRimMat);
gBridge.position.set(0, 0.05, 0.31);
// Eyes
const eyeWhiteMat = new T.MeshBasicMaterial({{ color: 0xffffff }});
const pupilMat = new T.MeshBasicMaterial({{ color: 0x111111 }});
const oEyeL = mesh(oHead, new T.SphereGeometry(0.055, 16, 16), eyeWhiteMat);
oEyeL.position.set(-0.11, 0.04, 0.28);
const oEyeR = mesh(oHead, new T.SphereGeometry(0.055, 16, 16), eyeWhiteMat);
oEyeR.position.set(0.11, 0.04, 0.28);
mesh(oEyeL, new T.SphereGeometry(0.028, 12, 12), pupilMat).position.z = 0.04;
mesh(oEyeR, new T.SphereGeometry(0.028, 12, 12), pupilMat).position.z = 0.04;
// Mouth
const oMouth = mesh(oHead, new T.BoxGeometry(0.12, 0.035, 0.03), new T.MeshBasicMaterial({{ color: 0x5c231c }}));
oMouth.position.set(0, -0.11, 0.31);
// Right arm (gesturing)
const oArmR = group(owner);
oArmR.position.set(0.36, 0.65, 0.05);
const oArmMesh = mesh(oArmR, new T.CylinderGeometry(0.075, 0.065, 0.52, 16), hoodieMat);
oArmMesh.position.y = -0.22;
mesh(oArmR, new T.SphereGeometry(0.08, 14, 14), skinMat).position.y = -0.48;

// =========================================================
// 3. CHARACTER 2: WEB WIZARD AI MASCOT (Right)
// =========================================================
const wizard = group(studio);
wizard.position.set(0.82, 0.0, -0.35);
wizard.rotation.y = -0.32;

const wizBodyMat = new T.MeshStandardMaterial({{ color: 0x1e6bff, emissive: 0x092b80, emissiveIntensity: 0.45, roughness: 0.28, metalness: 0.15 }});
const wizAccentMat = new T.MeshStandardMaterial({{ color: 0xf2c97d, emissive: 0x6b4708, emissiveIntensity: 0.35, roughness: 0.25, metalness: 0.85 }});

const wBody = mesh(wizard, new T.CapsuleGeometry(0.34, 0.38, 16, 28), wizBodyMat);
wBody.position.y = 0.62;
// Glowing headphones
const hpBand = mesh(wizard, new T.TorusGeometry(0.37, 0.032, 14, 36, PI), wizAccentMat);
hpBand.position.y = 0.85;
const hpL = mesh(wizard, new T.CylinderGeometry(0.12, 0.12, 0.08, 20), wizAccentMat);
hpL.rotation.z = PI / 2;
hpL.position.set(-0.37, 0.82, 0);
const hpR = mesh(wizard, new T.CylinderGeometry(0.12, 0.12, 0.08, 20), wizAccentMat);
hpR.rotation.z = PI / 2;
hpR.position.set(0.37, 0.82, 0);

// Big expressive mascot eyes
const wEyeL = mesh(wizard, new T.SphereGeometry(0.085, 18, 18), eyeWhiteMat);
wEyeL.position.set(-0.12, 0.82, 0.29);
const wEyeR = mesh(wizard, new T.SphereGeometry(0.085, 18, 18), eyeWhiteMat);
wEyeR.position.set(0.12, 0.82, 0.29);
mesh(wEyeL, new T.SphereGeometry(0.044, 14, 14), pupilMat).position.z = 0.06;
mesh(wEyeR, new T.SphereGeometry(0.044, 14, 14), pupilMat).position.z = 0.06;
const wMouth = mesh(wizard, new T.SphereGeometry(0.065, 16, 12), new T.MeshBasicMaterial({{ color: 0x091638 }}));
wMouth.scale.set(1.4, 0.6, 0.5);
wMouth.position.set(0, 0.63, 0.32);

// Mascot arm pointing to tablet
const wArmL = group(wizard);
wArmL.position.set(-0.38, 0.55, 0.08);
const wArmMesh = mesh(wArmL, new T.CapsuleGeometry(0.065, 0.32, 12, 16), wizBodyMat);
wArmMesh.position.y = -0.18;

// =========================================================
// 4. 3D TABLET / POS DISPLAY ON DESK (Dynamic Canvas UI!)
// =========================================================
const tabletGroup = group(studio);
tabletGroup.position.set(0.0, 0.42, 0.55);
tabletGroup.rotation.x = -0.22;

const tabBezel = mesh(tabletGroup, new T.BoxGeometry(1.36, 0.86, 0.05), new T.MeshStandardMaterial({{ color: 0x111522, roughness: 0.25, metalness: 0.8 }}));
const tabStand = mesh(tabletGroup, new T.BoxGeometry(0.28, 0.45, 0.06), new T.MeshStandardMaterial({{ color: 0x22283a, metalness: 0.8 }}));
tabStand.position.set(0, -0.28, -0.08);
tabStand.rotation.x = 0.35;

const tabCanvas = document.createElement('canvas');
tabCanvas.width = 1280;
tabCanvas.height = 800;
const tabCtx = tabCanvas.getContext('2d');
const tabTex = new T.CanvasTexture(tabCanvas);
tabTex.colorSpace = T.SRGBColorSpace;
tabTex.anisotropy = 8;
const tabScreen = mesh(tabletGroup, new T.PlaneGeometry(1.26, 0.78), new T.MeshBasicMaterial({{ map: tabTex }}));
tabScreen.position.z = 0.028;

// =========================================================
// 5. TOP SPEECH BUBBLE HUD (Modeled on Reference 2!)
// =========================================================
const hudCanvas = document.createElement('canvas');
hudCanvas.width = 1080;
hudCanvas.height = 520;
const hudCtx = hudCanvas.getContext('2d');
const hudTex = new T.CanvasTexture(hudCanvas);
hudTex.colorSpace = T.SRGBColorSpace;
const hudMat = new T.MeshBasicMaterial({{ map: hudTex, transparent: true, depthTest: false, depthWrite: false }});
const hudMesh = new T.Mesh(new T.PlaneGeometry(1.0, 0.48), hudMat);
hudMesh.renderOrder = 90;
scene.add(hudMesh);

function roundRect(c, x, y, w, h, r) {{
  c.beginPath();
  c.moveTo(x + r, y);
  c.arcTo(x + w, y, x + w, y + h, r);
  c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r);
  c.arcTo(x, y, x + w, y, r);
  c.closePath();
}}

function drawTabletUI(beatIdx, u) {{
  const c = tabCtx, W = 1280, H = 800;
  c.clearRect(0, 0, W, H);

  if (beatIdx === 0) {{
    // Beat 1: Red rush-hour paper chaos POS alert
    c.fillStyle = '#180b12';
    c.fillRect(0, 0, W, H);
    c.fillStyle = '#ff2b4a';
    roundRect(c, 60, 50, W - 120, 110, 22); c.fill();
    c.fillStyle = '#ffffff';
    c.font = '800 50px -apple-system, sans-serif';
    c.fillText('RUSH HOUR ALERT · 8:15 PM', 100, 122);

    c.fillStyle = '#2a121d';
    roundRect(c, 60, 200, 550, 240, 24); c.fill();
    roundRect(c, 660, 200, 560, 240, 24); c.fill();
    c.fillStyle = '#ff6b81';
    c.font = '700 36px -apple-system, sans-serif';
    c.fillText('PENDING PAPER KOTs', 100, 265);
    c.fillText('MISSED ORDERS', 700, 265);
    c.fillStyle = '#ffffff';
    c.font = '900 110px -apple-system, sans-serif';
    c.fillText('18', 100, 390);
    c.fillText('₹14,200', 700, 390);

    c.fillStyle = '#331522';
    roundRect(c, 60, 480, W - 120, 250, 24); c.fill();
    c.fillStyle = '#ffb3c0';
    c.font = '700 44px -apple-system, sans-serif';
    c.fillText('• Table 7 waiting 25 mins for bill', 100, 565);
    c.fillText('• Zomato & Dine-in orders mixed up', 100, 645);
  }} else if (beatIdx === 1) {{
    // Beat 2: Crashing / Manual register failure
    c.fillStyle = '#f8f9fc';
    c.fillRect(0, 0, W, H);
    c.fillStyle = '#111827';
    c.font = '800 46px -apple-system, sans-serif';
    c.fillText('KITCHEN & BILLING STATUS', 70, 95);
    c.fillStyle = '#ef4444';
    c.font = '900 96px -apple-system, sans-serif';
    c.fillText('CRASHING', 70, 220);

    // Downward red chart
    c.strokeStyle = '#ef4444';
    c.lineWidth = 14;
    c.beginPath();
    c.moveTo(80, 320); c.lineTo(340, 380); c.lineTo(620, 490); c.lineTo(900, 560); c.lineTo(1180, 690);
    c.stroke();

    c.fillStyle = '#fee2e2';
    roundRect(c, 70, 590, 680, 130, 20); c.fill();
    c.fillStyle = '#b91c1c';
    c.font = '800 44px -apple-system, sans-serif';
    c.fillText('PAPER PARCHI = REVENUE LEAK', 110, 672);
  }} else if (beatIdx === 2) {{
    // Beat 3: Web Wizard Restaurant CRM Splash
    const grad = c.createLinearGradient(0, 0, W, H);
    grad.addColorStop(0, '#091536');
    grad.addColorStop(1, '#123685');
    c.fillStyle = grad;
    c.fillRect(0, 0, W, H);
    if (logoImg.complete && logoImg.naturalWidth > 0) {{
      const lw = 760, lh = lw * (logoImg.naturalHeight / logoImg.naturalWidth);
      c.drawImage(logoImg, (W - lw) / 2, 130, lw, lh);
    }}
    c.textAlign = 'center';
    c.fillStyle = '#f2d08a';
    c.font = '800 62px -apple-system, sans-serif';
    c.fillText('RESTAURANT CRM + POS', W / 2, 490);
    c.fillStyle = '#ffffff';
    roundRect(c, 240, 555, 800, 120, 60); c.fill();
    c.fillStyle = '#0b1e54';
    c.font = '800 48px -apple-system, sans-serif';
    c.fillText('1-TAP TABLE · KOT · BILLING SYNC', W / 2, 632);
    c.textAlign = 'left';
  }} else if (beatIdx === 3) {{
    // Beat 4: Live Table Map + Auto Kitchen KOT
    c.fillStyle = '#0d1424';
    c.fillRect(0, 0, W, H);
    c.fillStyle = '#f2d08a';
    c.font = '800 42px -apple-system, sans-serif';
    c.fillText('LIVE FLOOR & KITCHEN KOT', 60, 82);

    // 6 Table tiles
    const tables = ['T1 · ₹2,450', 'T2 · ₹1,890', 'T3 · FREE', 'T4 · ₹3,120', 'T5 · ₹940', 'T6 · ₹4,200'];
    for (let i = 0; i < 6; i++) {{
      const col = i % 3, row = Math.floor(i / 3);
      const x = 60 + col * 265, y = 130 + row * 185;
      c.fillStyle = i === 2 ? '#1e293b' : '#10b981';
      roundRect(c, x, y, 240, 155, 22); c.fill();
      c.fillStyle = '#ffffff';
      c.font = '800 34px -apple-system, sans-serif';
      c.fillText(tables[i], x + 22, y + 92);
    }}

    // Right KOT Ticket
    c.fillStyle = '#ffffff';
    roundRect(c, 875, 130, 345, 590, 22); c.fill();
    c.fillStyle = '#111827';
    c.font = '900 40px -apple-system, sans-serif';
    c.fillText('KOT #104 · T4', 905, 195);
    c.fillStyle = '#10b981';
    c.font = '700 32px -apple-system, sans-serif';
    c.fillText('AUTO-PRINTED 0.4s', 905, 248);
    c.fillStyle = '#374151';
    c.font = '600 32px -apple-system, sans-serif';
    c.fillText('2x Paneer Tikka', 905, 340);
    c.fillText('3x Butter Naan', 905, 400);
    c.fillText('1x Dal Makhani', 905, 460);
    c.fillStyle = '#0f766e';
    c.font = '800 36px -apple-system, sans-serif';
    c.fillText('GST BILL READY ✓', 905, 650);

    c.fillStyle = '#1e293b';
    roundRect(c, 60, 520, 775, 200, 22); c.fill();
    c.fillStyle = '#38bdf8';
    c.font = '800 44px -apple-system, sans-serif';
    c.fillText('QR MENU → KITCHEN → BILLING', 100, 605);
    c.fillStyle = '#ffffff';
    c.font = '600 34px -apple-system, sans-serif';
    c.fillText('Zero manual errors · Swiggy & Zomato synced', 100, 668);
  }} else if (beatIdx === 4) {{
    // Beat 5: WhatsApp Retention +38% Repeat Orders
    const grad = c.createLinearGradient(0, 0, W, H);
    grad.addColorStop(0, '#07241c');
    grad.addColorStop(1, '#0d1b38');
    c.fillStyle = grad;
    c.fillRect(0, 0, W, H);
    c.fillStyle = '#25d366';
    roundRect(c, 60, 55, 620, 90, 45); c.fill();
    c.fillStyle = '#052e16';
    c.font = '800 40px -apple-system, sans-serif';
    c.fillText('WHATSAPP AUTO-RETENTION', 98, 114);

    c.fillStyle = '#ffffff';
    c.font = '900 130px -apple-system, sans-serif';
    c.fillText('+38% REPEAT', 60, 310);
    c.fillStyle = '#f2d08a';
    c.font = '800 68px -apple-system, sans-serif';
    c.fillText('₹4.8L EXTRA MONTHLY REVENUE', 60, 415);

    // Rising green curve
    c.strokeStyle = '#25d366';
    c.lineWidth = 16;
    c.beginPath();
    c.moveTo(70, 700); c.lineTo(350, 640); c.lineTo(650, 560); c.lineTo(930, 460); c.lineTo(1200, 320);
    c.stroke();
  }} else {{
    // Beat 6: Closing Hero CTA with Web Wizard Logo
    const grad = c.createLinearGradient(0, 0, W, H);
    grad.addColorStop(0, '#09122b');
    grad.addColorStop(1, '#152e6e');
    c.fillStyle = grad;
    c.fillRect(0, 0, W, H);
    if (logoImg.complete && logoImg.naturalWidth > 0) {{
      const lw = 820, lh = lw * (logoImg.naturalHeight / logoImg.naturalWidth);
      c.drawImage(logoImg, (W - lw) / 2, 95, lw, lh);
    }}
    c.textAlign = 'center';
    c.fillStyle = '#f2d08a';
    c.font = '800 64px -apple-system, sans-serif';
    c.fillText('DM "CRM" FOR FREE DEMO', W / 2, 465);
    c.fillStyle = '#ffffff';
    c.font = '700 52px -apple-system, sans-serif';
    c.fillText('WEB-WIZARD.IN  ·  @WEB_WIZARD.IN', W / 2, 575);
    c.fillStyle = '#93c5fd';
    c.font = '700 46px -apple-system, sans-serif';
    c.fillText('+91 00000 00000', W / 2, 665);
    c.textAlign = 'left';
  }}
  tabTex.needsUpdate = true;
}}

function drawSpeechHUD(speaker, isWizard, line1, line2) {{
  const c = hudCtx, W = 1080, H = 520;
  c.clearRect(0, 0, W, H);

  // Top Web Wizard mini badge
  if (logoImg.complete && logoImg.naturalWidth > 0) {{
    const lw = 280, lh = lw * (logoImg.naturalHeight / logoImg.naturalWidth);
    c.drawImage(logoImg, (W - lw) / 2, 22, lw, lh);
  }}

  // Speech bubble card (like reference 2)
  c.shadowBlur = 26;
  c.shadowColor = 'rgba(0,0,0,0.45)';
  c.shadowOffsetY = 10;
  c.fillStyle = 'rgba(255, 255, 255, 0.96)';
  roundRect(c, 54, 128, W - 108, 250, 38);
  c.fill();
  c.shadowBlur = 0;

  // Speaker pill
  c.fillStyle = isWizard ? '#1e6bff' : '#e08e26';
  const pillW = isWizard ? 260 : 185;
  const pillX = isWizard ? W - 90 - pillW : 90;
  roundRect(c, pillX, 102, pillW, 56, 28);
  c.fill();

  c.fillStyle = '#ffffff';
  c.font = '800 30px -apple-system, sans-serif';
  c.textAlign = 'center';
  c.fillText(speaker, pillX + pillW / 2, 140);

  // Dialogue text
  c.fillStyle = '#0f172a';
  c.font = '800 46px -apple-system, sans-serif';
  c.textAlign = 'left';
  c.fillText(line1, 96, 235, W - 192);
  if (line2) {{
    c.fillText(line2, 96, 305, W - 192);
  }}

  hudTex.needsUpdate = true;
}}

const BEATS = [
  {{ start: 0, end: 170, speaker: 'OWNER', wiz: false, l1: '8 PM rush hour... 40 tables full,', l2: 'paper KOTs everywhere!' }},
  {{ start: 171, end: 350, speaker: 'OWNER', wiz: false, l1: 'Swiggy, Zomato, dine-in...', l2: 'our kitchen is crashing!' }},
  {{ start: 351, end: 560, speaker: 'WEB WIZARD', wiz: true, l1: 'Relax. Plug in Web Wizard', l2: 'Restaurant CRM.' }},
  {{ start: 561, end: 790, speaker: 'WEB WIZARD', wiz: true, l1: '1 tap: QR orders go straight', l2: 'to Kitchen KOT & GST bill.' }},
  {{ start: 791, end: 1000, speaker: 'WEB WIZARD', wiz: true, l1: 'Auto WhatsApp offers bring', l2: '38% repeat guests every month!' }},
  {{ start: 1001, end: 1185, speaker: 'OWNER', wiz: false, l1: 'Zero chaos. Switching tonight!', l2: 'DM "CRM" · web-wizard.in' }},
];

export function renderRestaurantScene(frame) {{
  studio.visible = true;
  hudMesh.visible = true;

  const beatIdx = BEATS.findIndex((b) => frame >= b.start && frame <= b.end);
  const idx = beatIdx === -1 ? 5 : beatIdx;
  const b = BEATS[idx];
  const u = clamp((frame - b.start) / Math.max(1, b.end - b.start));

  // Animate characters (breathing, mouth talking, blinking, arm gesture)
  const talk = Math.abs(sin(frame * 0.42));
  oHead.rotation.y = b.wiz ? 0.25 : 0.08 * sin(frame * 0.1);
  oMouth.scale.y = b.wiz ? 0.4 : (0.5 + 1.4 * talk);
  oArmR.rotation.x = b.wiz ? -0.15 : (-0.55 - 0.25 * sin(frame * 0.18));

  wizard.position.y = 0.04 * sin(frame * 0.08);
  wMouth.scale.y = b.wiz ? (0.5 + 1.6 * talk) : 0.45;
  wArmL.rotation.x = b.wiz ? (-0.75 + 0.2 * sin(frame * 0.2)) : -0.25;

  // Eye blink every ~140 frames
  const blink = (frame % 140) < 5 ? 0.1 : 1.0;
  oEyeL.scale.y = blink; oEyeR.scale.y = blink;
  wEyeL.scale.y = blink; wEyeR.scale.y = blink;

  // Multi-angle camera cuts matching Reference 2 (full 9:16 framing with zero edge clipping)!
  if (idx === 0) {{
    // Front medium shot: Owner + Mascot + Desk + Tablet + City Window
    cam.position.set(0.0, 1.42, 4.75 - u * 0.25);
    cam.lookAt(0.0, 0.62, 0.0);
  }} else if (idx === 1) {{
    // Angle on Owner + Crashing Tablet
    cam.position.set(-0.45 + u * 0.18, 1.32, 4.15);
    cam.lookAt(-0.18, 0.58, 0.15);
  }} else if (idx === 2) {{
    // Angle on Web Wizard Mascot + CRM Tablet
    cam.position.set(0.62 - u * 0.18, 1.32, 4.15);
    cam.lookAt(0.18, 0.58, 0.15);
  }} else if (idx === 3) {{
    // Close-up on 3D Tablet Live Table & KOT UI (100% of tablet visible!)
    cam.position.set(0.0, 1.15, 3.65 - u * 0.12);
    cam.lookAt(0.0, 0.44, 0.52);
  }} else if (idx === 4) {{
    // Mascot + WhatsApp Revenue Growth Tablet
    cam.position.set(0.45, 1.28, 4.05 - u * 0.15);
    cam.lookAt(0.12, 0.56, 0.2);
  }} else {{
    // Wide Hero Shot with Web Wizard Logo
    cam.position.set(0.0, 1.42, 4.45 + u * 0.25);
    cam.lookAt(0.0, 0.60, 0.1);
  }}

  drawTabletUI(idx, u);
  drawSpeechHUD(b.speaker, b.wiz, b.l1, b.l2);

  // Pin HUD cleanly in upper third of 9:16 camera view (visible width at d=1.25 is ~0.512)
  const dir = new T.Vector3();
  cam.getWorldDirection(dir);
  const up = new T.Vector3(0, 1, 0).applyQuaternion(cam.quaternion);
  hudMesh.position.copy(cam.position).addScaledVector(dir, 1.25).addScaledVector(up, 0.295);
  hudMesh.quaternion.copy(cam.quaternion);
  hudMesh.scale.setScalar(0.46);
}}
""",
        encoding="utf-8",
    )

    # Wire src/main.js
    (proj / "src" / "main.js").write_text(
        """import {scene, effects, render, time} from './core.js'
import {renderRestaurantScene} from './ww_restaurant_3d.js'

window.frameAt = (frame) => {
  const fx = effects();
  time.value = frame / 60;
  for (const child of scene.children) child.visible = false;
  renderRestaurantScene(frame);
  fx.bloom = 0.18;
  fx.grain = 0.015;
  fx.chrom = 0.35;
  render(fx, frame, 0);
};

window.ready = true;
""",
        encoding="utf-8",
    )

    return proj
