import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { FontLoader } from 'three/addons/loaders/FontLoader.js'
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js'
import fontData from 'three/examples/fonts/helvetiker_bold.typeface.json'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'

let r, c, canvas, logo, envData = { rms: [] }

const scene = new T.Scene()
const cam = new T.PerspectiveCamera(40, 9 / 16, 0.1, 120)
const font = new FontLoader().parse(fontData)

const clamp = (x) => Math.max(0, Math.min(1, x))
const ease = (x) => { const k = clamp(x); return k * k * (3 - 2 * k) }
const mix = (a, b, t) => a + (b - a) * clamp(t)

const group = (p, x = 0, y = 0, z = 0) => {
  const g = new T.Group()
  g.position.set(x, y, z)
  p.add(g)
  return g
}
const mat = (color, metal = 0.6, rough = 0.28, extra = {}) =>
  new T.MeshStandardMaterial({ color, metalness: metal, roughness: rough, ...extra })

function mesh(p, geo, m, x = 0, y = 0, z = 0) {
  const o = new T.Mesh(geo, m)
  o.position.set(x, y, z)
  p.add(o)
  return o
}

function box(p, w, h, d, b, m, x = 0, y = 0, z = 0) {
  return mesh(p, new RoundedBoxGeometry(w, h, d, 4, b), m, x, y, z)
}

function type3d(p, str, size, m, d, b) {
  const geo = new TextGeometry(str, {
    font, size, depth: d, curveSegments: 16,
    bevelThickness: b, bevelSize: b, bevelSegments: 5,
  })
  geo.center()
  return mesh(p, geo, m)
}

// Materials
const gold = mat(0xffb444, 0.80, 0.20)
const blue = mat(0x213473, 0.65, 0.26)
const slate = mat(0x18213f, 0.45, 0.38)
const darkBody = mat(0x0c1228, 0.35, 0.42)
const ink = mat(0x0e132b, 0.15, 0.45)
const ice = mat(0xe8f9ff, 0.30, 0.22)
const ceramic = mat(0x1b2952, 0.12, 0.35)
const coffeeMat = mat(0x3b1f12, 0.05, 0.15)
const neon = new T.MeshBasicMaterial({ color: 0x69ecff })

const brushedGold = gold.clone()
brushedGold.onBeforeCompile = (sh) => {
  sh.fragmentShader = sh.fragmentShader.replace(
    '#include <opaque_fragment>',
    `
    float stripe = sin(vViewPosition.y * 5.0 + vViewPosition.x * 1.2 + 2.0);
    outgoingLight *= 0.86 + 0.35 * stripe;
    outgoingLight += vec3(1.0, 0.77, 0.36) * pow(max(0.0, stripe), 5.0) * 0.67;
    #include <opaque_fragment>
    `
  )
}

// Desk Stage (Acts 1-3)
const deskStage = group(scene, 0, 0, 0)
const deskPlane = mesh(
  deskStage,
  new T.PlaneGeometry(24, 18),
  new T.MeshStandardMaterial({ color: 0x030714, metalness: 0.62, roughness: 0.28 }),
  0, -1.35, 0
)
deskPlane.rotation.x = -Math.PI / 2

// 3D Laptop with dynamic CanvasTexture
const laptop = group(deskStage, -1.15, -1.26, -0.65)
laptop.rotation.y = 0.28
box(laptop, 3.6, 0.14, 2.35, 0.05, slate, 0, 0, 0)
// Trackpad & subtle keyboard deck
box(laptop, 3.1, 0.03, 1.05, 0.01, darkBody, 0, 0.08, -0.25)
box(laptop, 0.95, 0.025, 0.65, 0.01, darkBody, 0, 0.08, 0.62)

const lid = group(laptop, 0, 0.07, -1.12)
lid.rotation.x = -0.24
box(lid, 3.6, 2.25, 0.11, 0.04, slate, 0, 1.12, 0)

const lapCanvas = document.createElement('canvas')
lapCanvas.width = 640
lapCanvas.height = 400
const lctx = lapCanvas.getContext('2d')
const lapTex = new T.CanvasTexture(lapCanvas)
lapTex.colorSpace = T.SRGBColorSpace
mesh(
  lid,
  new T.PlaneGeometry(3.32, 1.98),
  new T.MeshBasicMaterial({ map: lapTex }),
  0, 1.13, 0.062
)

// 3D Smartphone with dynamic voice-wave CanvasTexture
const phone = group(deskStage, 1.85, -1.22, 0.55)
phone.rotation.set(-0.22, -0.45, 0.04)
box(phone, 1.18, 2.25, 0.12, 0.06, slate, 0, 1.12, 0)
box(phone, 1.10, 2.15, 0.03, 0.04, ink, 0, 1.12, 0.055)

const phCanvas = document.createElement('canvas')
phCanvas.width = 320
phCanvas.height = 620
const pctx = phCanvas.getContext('2d')
const phTex = new T.CanvasTexture(phCanvas)
phTex.colorSpace = T.SRGBColorSpace
mesh(
  phone,
  new T.PlaneGeometry(1.02, 2.02),
  new T.MeshBasicMaterial({ map: phTex }),
  0, 1.12, 0.075
)

// 3D Coffee Mug + Steam (tucked cleanly between laptop and phone)
const mug = group(deskStage, 0.55, -1.35, -0.95)
mesh(mug, new T.CylinderGeometry(0.36, 0.32, 0.78, 28), ceramic, 0, 0.39, 0)
mesh(mug, new T.CylinderGeometry(0.31, 0.31, 0.04, 24), coffeeMat, 0, 0.72, 0)
const handle = mesh(mug, new T.TorusGeometry(0.18, 0.045, 12, 24, Math.PI), ceramic, 0.35, 0.40, 0)
handle.rotation.z = -Math.PI / 2
const steamPuffs = Array.from({ length: 6 }, (_, i) => ({
  o: mesh(mug, new T.SphereGeometry(0.08 + i * 0.015, 10, 10), new T.MeshBasicMaterial({ color: 0xd9ecff, transparent: true, opacity: 0.18 })),
  off: i * 0.65,
}))

// Hero 3D "Go live" Mechanical Key & Cursor
const key = group(scene, 0, 0, 0)
const cap = group(key, 0, 0, 0)
const arrow = group(scene, 0, 0, 0)
box(key, 3.55, 1.94, 0.36, 0.17, blue, 0, 0, -0.60)
box(key, 3.48, 1.88, 0.08, 0.04, neon, 0, 0, -0.41)
box(key, 3.44, 1.84, 0.19, 0.09, ink, 0, 0, -0.32)
box(key, 2.60, 1.00, 0.80, 0.14, blue, 0, 0, 0.02)
box(cap, 3.25, 1.67, 0.64, 0.22, gold, 0, 0, 0.54)
const goLiveLabel = type3d(cap, 'Go live', 0.43, new T.MeshBasicMaterial({ color: 0x101633 }), 0.016, 0.004)
goLiveLabel.position.z = 0.865

const cursorShape = new T.Shape(
  [[0, 0], [0.06, -1.15], [0.36, -0.88], [0.62, -1.36], [0.84, -1.23], [0.56, -0.76], [0.96, -0.68]].map(
    (v) => new T.Vector2(...v)
  )
)
mesh(
  arrow,
  new T.ExtrudeGeometry(cursorShape, { depth: 0.13, bevelSize: 0.035, bevelThickness: 0.04, bevelSegments: 5 }),
  ice
)

// Act 4-5 Golden 2027 Digits & Confetti
const year = group(scene, 0, 0, 0)
const digits = [...'2027'].map((s) => type3d(year, s, 1.15, brushedGold, 0.30, 0.025))

let seed = 2027
const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647
const pi = Math.PI
const foil = Array.from({ length: 130 }, (_, i) => ({
  o: mesh(scene, new T.BoxGeometry(0.045, 0.14, 0.012), [ice, gold, blue, neon][i % 4]),
  x: R() * 9.6 - 4.8,
  y: R() * 14,
  z: R() * 6 - 4,
  v: R() * 1.9 + 1.0,
  a: R() * 6.28,
}))

// Lights
for (const [x, y, z, color, p] of [
  [4, 6, 5, 0xffe6c0, 3.0],
  [-5, 1, 3, 0xb7dcff, 2.2],
  [0, -4, -2, 0xffb140, 2.8],
]) {
  const l = new T.DirectionalLight(color, p)
  l.position.set(x, y, z)
  scene.add(l)
}
const deskWarmLight = new T.PointLight(0xffb86b, 6.0, 10)
deskWarmLight.position.set(-0.5, 1.8, 1.2)
deskStage.add(deskWarmLight)

const phoneGlow = new T.PointLight(0x55d8ff, 3.2, 6)
phoneGlow.position.set(1.85, 0.2, 1.4)
deskStage.add(phoneGlow)

// Firework Bursts synced to sound.py BURSTS
const bursts = [
  [13.92, 540, 920, 740],
  [14.65, 140, 480, 390],
  [15.40, 900, 620, 360],
  [16.30, 130, 1180, 410],
  [17.25, 930, 1260, 340],
  [18.45, 880, 430, 350],
  [19.60, 220, 560, 370],
  [20.85, 860, 1050, 330],
  [22.25, 180, 840, 320],
  [23.80, 910, 540, 340],
].map(([t, x, y, s], i) => ({
  t, x, y, s,
  col: i % 3 === 1 ? '128,216,255' : '255,191,88',
  rays: Array.from({ length: 95 }, () => [R() * pi * 2, 0.3 + 0.7 * R(), R() * 5]),
}))

// Caption timeline aligned exactly to ElevenLabs mix.wav
const CAPTIONS = [
  [0.40, 2.05, 'ROHAN', '#87d8ff', '11:58 PM ho gaye...'],
  [2.05, 4.15, 'ROHAN', '#87d8ff', 'Shayad ye idea agle saal hi launch karein?'],
  [4.55, 5.45, 'ANANYA', '#ffd67a', 'Pagal hai kya?'],
  [5.45, 7.80, 'ANANYA', '#ffd67a', 'Poora saal isi din ka wait kiya tha!'],
  [7.80, 9.85, 'ANANYA', '#ffd67a', 'Aaj nahi, toh phir kabhi nahi!'],
  [10.25, 11.45, 'ROHAN', '#87d8ff', 'Baat toh sahi hai.'],
  [11.45, 13.55, 'ROHAN', '#87d8ff', 'Chalo... 3... 2... 1!'],
  [13.95, 15.15, 'ANANYA', '#ffd67a', 'Ho gaya LIVE!'],
  [15.15, 18.95, 'ANANYA', '#ffd67a', 'Iss saal aapka har sapna duniya ke saamne aaye.'],
  [19.35, 20.65, 'WEB WIZARD', '#ffffff', 'Web Wizard ki taraf se...'],
  [20.65, 22.85, 'WEB WIZARD', '#ffd67a', 'Happy New Year 2027!'],
]

function updateLaptopScreen(t) {
  lctx.fillStyle = '#070d1f'
  lctx.fillRect(0, 0, 640, 400)
  const g = lctx.createRadialGradient(320, 160, 20, 320, 200, 320)
  g.addColorStop(0, 'rgba(38, 86, 200, 0.42)')
  g.addColorStop(1, 'rgba(7, 13, 31, 0)')
  lctx.fillStyle = g
  lctx.fillRect(0, 0, 640, 400)

  // Header bar
  lctx.fillStyle = 'rgba(255,255,255,0.08)'
  lctx.fillRect(28, 26, 584, 42)
  lctx.fillStyle = '#87d8ff'
  lctx.font = 'bold 20px Avenir Next'
  lctx.textAlign = 'left'
  lctx.fillText('PROJECT LAUNCH // DRAFT', 46, 54)

  // Clock readout
  let clockStr = '11:58 PM'
  if (t >= 11.65 && t < 12.42) clockStr = '11:59:57'
  else if (t >= 12.42 && t < 13.18) clockStr = '11:59:58'
  else if (t >= 13.18 && t < 13.55) clockStr = '11:59:59'
  else if (t >= 13.55) clockStr = '12:00 AM'

  lctx.fillStyle = t >= 13.55 ? '#69ecff' : '#ffcf70'
  lctx.font = 'bold 74px Avenir Next'
  lctx.textAlign = 'center'
  lctx.fillText(clockStr, 320, 178)

  // Status pill
  lctx.fillStyle = t >= 13.55 ? 'rgba(40, 210, 140, 0.25)' : 'rgba(255, 190, 90, 0.16)'
  lctx.fillRect(150, 218, 340, 48)
  lctx.fillStyle = t >= 13.55 ? '#78ffba' : '#ffd584'
  lctx.font = '600 22px Avenir Next'
  lctx.fillText(t >= 13.55 ? 'STATUS: LIVE IN 2027' : 'READY TO LAUNCH (99%)', 320, 249)

  // Progress bar
  lctx.fillStyle = 'rgba(255,255,255,0.12)'
  lctx.fillRect(90, 304, 460, 16)
  const prog = t >= 13.55 ? 1.0 : 0.94 + 0.04 * Math.sin(t * 2)
  lctx.fillStyle = t >= 14.72 ? '#69ecff' : '#ffb84d'
  lctx.fillRect(90, 304, 460 * prog, 16)
  lapTex.needsUpdate = true
}

function updatePhoneScreen(t, voiceAmp) {
  pctx.fillStyle = '#081028'
  pctx.fillRect(0, 0, 320, 620)
  const g = pctx.createRadialGradient(160, 260, 10, 160, 260, 240)
  g.addColorStop(0, 'rgba(105, 236, 255, 0.28)')
  g.addColorStop(1, 'rgba(8, 16, 40, 0)')
  pctx.fillStyle = g
  pctx.fillRect(0, 0, 320, 620)

  // Avatar circle
  pctx.fillStyle = '#ffb444'
  pctx.beginPath()
  pctx.arc(160, 150, 52, 0, Math.PI * 2)
  pctx.fill()
  pctx.fillStyle = '#0b122b'
  pctx.font = 'bold 44px Avenir Next'
  pctx.textAlign = 'center'
  pctx.fillText('A', 160, 166)

  pctx.fillStyle = '#ffffff'
  pctx.font = 'bold 30px Avenir Next'
  pctx.fillText('ANANYA', 160, 245)
  pctx.fillStyle = '#87d8ff'
  pctx.font = '500 20px Avenir Next'
  pctx.fillText(t >= 4.4 && t <= 10.0 ? 'VOICE CALL - ACTIVE' : 'ONLINE', 160, 280)

  // Voice reactive bars
  const bars = 9
  for (let i = 0; i < bars; i++) {
    const wave = 0.25 + 0.75 * voiceAmp * (0.5 + 0.5 * Math.sin(t * 14 + i * 0.9))
    const bh = 22 + wave * 115
    const bx = 48 + i * 26
    const by = 430 - bh / 2
    pctx.fillStyle = i % 2 === 0 ? '#69ecff' : '#ffd67a'
    pctx.fillRect(bx, by, 14, bh)
  }
  phTex.needsUpdate = true
}

function glow(x, y, s, rgb, a) {
  if (a <= 0.002) return
  const g = c.createRadialGradient(x, y, 0, x, y, s)
  g.addColorStop(0, `rgba(${rgb},${clamp(a)})`)
  g.addColorStop(1, `rgba(${rgb},0)`)
  c.fillStyle = g
  c.fillRect(x - s, y - s, 2 * s, 2 * s)
}

function drawRoundedRect(x, y, w, h, rad) {
  c.beginPath()
  c.moveTo(x + rad, y)
  c.lineTo(x + w - rad, y)
  c.quadraticCurveTo(x + w, y, x + w, y + rad)
  c.lineTo(x + w, y + h - rad)
  c.quadraticCurveTo(x + w, y + h, x + w - rad, y + h)
  c.lineTo(x + rad, y + h)
  c.quadraticCurveTo(x, y + h, x, y + h - rad)
  c.lineTo(x, y + rad)
  c.quadraticCurveTo(x, y, x + rad, y)
  c.closePath()
}

function drawCaption(t) {
  const active = CAPTIONS.find(([s, e]) => t >= s && t <= e)
  if (!active) return
  const [s, e, spk, col, text] = active
  const fadeIn = ease((t - s) / 0.16)
  const fadeOut = ease((e - t) / 0.16)
  const alpha = Math.min(fadeIn, fadeOut)
  if (alpha <= 0.01) return

  c.save()
  c.globalAlpha = alpha
  c.font = '600 37px Avenir Next'
  // Wrap cleanly if > 32 chars
  const words = text.split(' ')
  const lines = []
  let cur = ''
  for (const w of words) {
    if ((cur + ' ' + w).trim().length > 30 && cur) {
      lines.push(cur.trim())
      cur = w
    } else {
      cur = (cur + ' ' + w).trim()
    }
  }
  if (cur) lines.push(cur.trim())

  const boxW = 860
  const boxH = 54 + lines.length * 48
  const bx = 540 - boxW / 2
  const by = 1480 - boxH / 2

  c.fillStyle = 'rgba(4, 9, 28, 0.78)'
  drawRoundedRect(bx, by, boxW, boxH, 26)
  c.fill()
  c.strokeStyle = 'rgba(135, 216, 255, 0.25)'
  c.lineWidth = 2
  c.stroke()

  c.textAlign = 'center'
  c.fillStyle = col
  c.font = '700 22px Avenir Next'
  c.fillText(spk, 540, by + 34)

  c.fillStyle = '#ffffff'
  c.font = '600 37px Avenir Next'
  lines.forEach((ln, idx) => {
    c.fillText(ln, 540, by + 80 + idx * 46)
  })
  c.restore()
}

window.init = async (w, envelope) => {
  envData = envelope || { rms: [] }
  r = new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true })
  r.setSize(w, (w * 16) / 9)
  scene.environment = new T.PMREMGenerator(r).fromScene(new RoomEnvironment()).texture
  canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = (w * 16) / 9
  c = canvas.getContext('2d')
  c.scale(w / 1080, w / 1080)
  logo = new Image()
  logo.src = '/maps/logo.png'
  await logo.decode()
}

function line(str, y, fontStr, color, a) {
  if (a <= 0.01) return
  c.save()
  c.globalAlpha = clamp(a)
  c.fillStyle = color
  c.font = fontStr
  c.textAlign = 'center'
  c.fillText(str, 540, y)
  c.restore()
}

window.paint = (t) => {
  const frameIdx = Math.min(Math.max(0, Math.round(t * 30)), Math.max(0, (envData.rms?.length || 1) - 1))
  const voiceAmp = envData.rms?.[frameIdx] || 0

  updateLaptopScreen(t)
  updatePhoneScreen(t, voiceAmp)

  // Steam animation
  steamPuffs.forEach(({ o, off }) => {
    const cy = ((t * 0.55 + off) % 1.8)
    o.position.set(0.08 * Math.sin(t * 2 + off), 0.85 + cy * 0.7, 0.06 * Math.cos(t * 1.8 + off))
    o.scale.setScalar(0.6 + cy * 0.55)
    o.material.opacity = 0.20 * (1 - cy / 1.8)
  })

  // Transitions across Acts
  const toShot2 = ease((t - 4.15) / 0.75)
  const toShot3 = ease((t - 9.95) / 0.75)
  const press = ease((t - 13.50) / 0.14) - ease((t - 13.68) / 0.22)
  const toSky = ease((t - 13.72) / 0.65)
  const toEndCard = ease((t - 22.70) / 0.75)

  // Desk vs Sky visibility
  deskStage.visible = toSky < 0.99
  deskStage.position.y = -toSky * 5.2
  deskStage.rotation.x = toSky * 0.18

  // Camera path across the 5 shots
  let cx = mix(-1.22, 1.55, toShot2)
  let cy = mix(0.75, 0.55, toShot2)
  let cz = mix(7.45, 5.85, toShot2)
  let lx = mix(-1.28, 1.68, toShot2)
  let ly = mix(0.02, 0.15, toShot2)
  let lz = mix(-0.60, 0.35, toShot2)

  // Shot 3: focus on Go live key
  cx = mix(cx, 0.0, toShot3)
  cy = mix(cy, 0.25, toShot3)
  cz = mix(cz, 10.0, toShot3)
  lx = mix(lx, 0.0, toShot3)
  ly = mix(ly, -0.25, toShot3)
  lz = mix(lz, 0.0, toShot3)

  // Subtle dolly in Shot 1 & Shot 3 anticipation
  if (t < 4.15) {
    cz -= 0.45 * ease(t / 4.1)
  } else if (t >= 10.1 && t < 13.72) {
    cz -= 0.55 * ease((t - 10.1) / 3.4)
  }

  // Shot 4-5: sky framing for 2027
  cx = mix(cx, 0.0, toSky)
  cy = mix(cy, 0.0, toSky)
  cz = mix(cz, 10.9, toSky)
  lx = mix(lx, 0.0, toSky)
  ly = mix(ly, 0.0, toSky)
  lz = mix(lz, 0.0, toSky)

  cam.position.set(cx, cy, cz)
  cam.lookAt(lx, ly, lz)

  // Go live key placement: subtle foreground accent on desk in Shots 1-2, centered hero in Shot 3, exits on Shot 4
  const keyDeskX = 0.25
  const keyDeskY = -1.16
  const keyDeskZ = 1.45
  const keyScaleDesk = 0.24
  const keyScaleHero = 1.00

  key.position.set(
    mix(keyDeskX, 0.0, toShot3),
    mix(keyDeskY, -0.45 + 0.08 * Math.sin(t * 2), toShot3) - toSky * 4.5,
    mix(keyDeskZ, 0.0, toShot3)
  )
  key.rotation.set(
    mix(-1.15, -0.52 + 0.14 * Math.sin(t), toShot3),
    mix(0.32, 0.40 - 0.18 * clamp((t - 10.1) / 3.3), toShot3),
    mix(-0.08, -0.18 + 0.05 * Math.sin(t * 1.5), toShot3)
  )
  key.scale.setScalar(mix(keyScaleDesk, keyScaleHero, toShot3) * (1 - toSky))
  key.visible = toSky < 0.98
  cap.position.z = -0.42 * press

  // 3D Cursor enters during Shot 3
  const arrowIn = ease((t - 10.65) / 1.55)
  arrow.visible = toShot3 > 0.15 && toSky < 0.95
  arrow.position.set(
    2.95 - 2.40 * arrowIn,
    -2.95 + 2.38 * arrowIn - 0.15 * press,
    2.05 - 0.45 * press
  )
  arrow.scale.setScalar(0.76 * toShot3 * (1 - toSky))
  arrow.rotation.z = 0.10 * Math.sin(t * 3)

  // Golden 3D 2027 Digits
  year.visible = t >= 13.72
  year.position.y = mix(0.0, -0.15, toEndCard)
  year.rotation.y = 0.22 * Math.sin((t - 14.3) * 1.15)
  year.rotation.x = 0.08 * Math.cos(t * 1.6)
  year.scale.setScalar(mix(1.0, 0.94, toEndCard) * (1 + 0.03 * Math.sin(t * 2)))
  digits.forEach((o, i) => {
    const k = ease((t - 13.80 - i * 0.095) / 0.52)
    o.position.set((i - 1.5) * 0.96, -5.0 * (1 - k), 0)
    o.rotation.x = (k - 1) * pi
    o.visible = k > 0.005
  })

  // Metallic Confetti Foil (subtle star dust in Acts 1-3, vibrant celebration in Acts 4-5)
  foil.forEach(({ o, x, y, z, v, a }) => {
    o.position.set(x + 0.35 * Math.sin(a + t), 6.5 - ((y + t * v) % 13.5), z)
    o.rotation.set(a + t * v, a + t * 2.5, t)
    const sFoil = mix(0.18, 0.95, toSky) * (1 - 0.25 * toEndCard)
    o.scale.setScalar(sFoil)
  })

  r.render(scene, cam)

  // 2D Compositor Canvas (Sky, Stars, Fireworks, 3D Render, Typography, Captions, Official Logo)
  c.fillStyle = '#03071b'
  c.fillRect(0, 0, 1080, 1920)
  glow(490, 940, 980, '22,66,171', 0.85)
  glow(720, 1090, 520, '68,27,158', 0.56)

  for (let i = 0; i < 180; i++) {
    glow(
      540 + 537 * Math.sin(i * 78),
      950 + 940 * Math.cos(i * 31),
      2 + (i % 5),
      '203,224,255',
      0.45 + 0.35 * Math.sin(i + t * 3)
    )
  }

  // Additive Fireworks in Act 4-5
  c.globalCompositeOperation = 'lighter'
  for (const { t: start, x, y, s, col, rays } of bursts) {
    const h = t - start
    if (h < 0 || h > 1.8) continue
    glow(x, y, s * 0.75, col, 0.75 * Math.exp(-h * 5))
    for (const [a, v, q] of rays) {
      for (let j = 0; j < 9; j++) {
        const f = Math.max(0, h - j * 0.019)
        const rad = s * v * (1 - Math.exp(-f * 2.45))
        const X = x + Math.sin(a) * rad
        const Y = y + Math.cos(a) * rad + 78 * f * f
        glow(X, Y, j ? 6 : 12, col, (1 - j / 10) * (1 - h / 1.8) * (0.7 + 0.3 * Math.cos(q + 16 * h)))
      }
    }
  }
  c.globalCompositeOperation = 'source-over'

  // Composite WebGL 3D Scene
  c.drawImage(r.domElement, 0, 0, 1080, 1920)

  // Editorial Headlines
  c.shadowBlur = 16
  c.shadowColor = '#020720'

  // Shot 1-3 Top Hook (0.0s - 13.5s)
  const hookAlpha = 1 - ease((t - 13.35) / 0.35)
  if (hookAlpha > 0.01) {
    line('Dec 31  -  11:58 PM', 292, '600 32px Avenir Next', '#87d8ff', hookAlpha)
    line('To the friend who said,', 356, '500 46px Avenir Next', '#ffffff', hookAlpha)
    line('"Let\'s build it."', 436, 'italic 80px Baskerville', '#ffdf9c', hookAlpha)
  }

  // Shot 4-5 Reveal Copy (14.1s - 26.0s)
  const revealAlpha = ease((t - 14.15) / 0.55)
  if (revealAlpha > 0.01) {
    line('Happy New Year', mix(650, 625, toEndCard), 'italic 104px Baskerville', '#fff8e5', revealAlpha)
    const ideaAlpha = ease((t - 15.10) / 0.45)
    line('May your big idea', mix(1235, 1185, toEndCard), '500 54px Avenir Next', '#ffffff', ideaAlpha)
    line('go live this year.', mix(1306, 1256, toEndCard), '600 58px Avenir Next', '#ffda8d', ease((t - 15.55) / 0.40))
  }

  // End Card CTA (22.7s - 26.0s)
  if (toEndCard > 0.01) {
    line('BUILD  -  LAUNCH  -  GROW', 1370, '600 32px Avenir Next', '#87d8ff', toEndCard)
    line('@web_wizard.in', 1435, '500 30px Avenir Next', '#d7e6ff', toEndCard)
  }
  c.shadowBlur = 0

  // Midnight Key-Press Golden Flash
  glow(540, 958, 1450, '255,233,188', Math.exp(-(((t - 13.78) / 0.14) ** 2)))

  // Synced Story Dialogue Captions
  drawCaption(t)

  // Official Web Wizard Brand Logo (preserves 100% pixels + TM from tm_logo.png)
  const logoW = mix(360, 460, toEndCard)
  const logoH = logoW * (270 / 1020)
  const logoX = 540 - logoW / 2
  const logoY = mix(155, 225, toEndCard)
  glow(540, logoY + logoH / 2, logoW * 0.65, '2,7,23', 0.68)
  c.drawImage(logo, 30, 410, 1020, 270, logoX, logoY, logoW, logoH)

  return canvas.toDataURL('image/jpeg', 0.96).split(',')[1]
}
