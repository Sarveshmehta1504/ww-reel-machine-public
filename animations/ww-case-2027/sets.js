import { evidence } from './intro.js'
import { T, group, put, box, cyl, rod, ball, mesh, glow, shadow, batch, lit, texture, panel, rand, sin, cos, PI, tau, ease, cl, tube } from './world.js'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

const cream = '#ffe9bd', red = '#ba302b', teal = '#0c7572', night = '#141c37', honey = '#ffad27', wood = '#8c4b34', ink = '#201923', iv = '#fff0d5'
const light = lit('#fff2c0')
const brass = new T.MeshPhongMaterial({ color: 0xeba944, specular: 0xfff0c4, shininess: 48 })

function ring(p, x, y, z, r, d, col = brass) {
  return mesh(p, new T.TorusGeometry(r, d, 10, 48), col, x, y, z)
}

function star(p, x, y, z, r, m = light, k = 5) {
  const sh = new T.Shape()
  for (let i = 0; i < 2 * k; i++) {
    const a = (i * PI) / k
    const d = i % 2 ? r * 0.44 : r
    sh[i ? 'lineTo' : 'moveTo'](d * sin(a), d * cos(a))
  }
  sh.closePath()
  return mesh(p, new T.ExtrudeGeometry(sh, { depth: r * 0.09, bevelSegments: 2, bevelSize: r * 0.048, bevelThickness: r * 0.04 }), m, x, y, z)
}

function lamps(p, x, y, z, w, d, n) {
  let prev
  for (let i = 0; i <= n; i++) {
    const u = i / n
    const X = x + w * (u - 0.5)
    const Y = y - d * 4 * u * (1 - u)
    const q = [X, Y, z]
    if (prev) rod(p, prev, q, 0.014, night)
    rod(p, q, [X, Y - 0.09, z], 0.022, brass)
    ball(p, X, Y - 0.12, z, 0.06, 0.085, 0.06, i % 3 ? light : lit('#ff9b47'), 10)
    glow(p, X, Y - 0.12, z, 0.78, 0.78, '#ff9f3c', 0.48)
    prev = q
  }
}

function addSky(s) {
  s.background = texture(1080, 1920, (c, W, H) => {
    const g = c.createLinearGradient(0, 0, 0, H)
    ;['#040921', '#142557', '#4a3269', '#a65c72', '#261739'].forEach((v, i) => g.addColorStop([0, 0.32, 0.62, 0.85, 1][i], v))
    c.fillStyle = g
    c.fillRect(0, 0, W, H)
    for (let i = 1; i < 1200; i++) {
      const a = rand(i) * W
      const b = rand(i + 3000) * H
      const r = 0.6 + rand(i + 100) ** 7 * 2.1
      c.fillStyle = 'rgba(255,245,208,' + (0.22 + 0.7 * rand(i + 501)) + ')'
      c.beginPath()
      c.arc(a, b, r, 0, tau)
      c.fill()
    }
  })
  s.fog = new T.FogExp2('#352856', 0.016)
  s.add(new T.HemisphereLight(0xffefff, 0xd87f7c, 1.48))
  const sun = put(s, new T.DirectionalLight(0xffdbab, 2.25), -3.5, 6, 5.5)
  sun.castShadow = true
  sun.shadow.mapSize.set(1024, 1024)
  Object.assign(sun.shadow.camera, { left: -4, right: 4, bottom: -4, top: 4, near: 0.1, far: 20 })
  put(s, new T.DirectionalLight(0x8bdfff, 2.35), 4.5, 4.5, -3.5)
}

function addSkyline(s, base = -1.6) {
  const p = group(s, 0, base, 0)
  for (let j = 0; j < 2; j++) {
    for (let i = -9; i <= 9; i++) {
      const n = 300 + j * 77 + i
      const H = 4.2 + rand(n) * 6.5 + j * 1.4
      const X = i * 2.45 + rand(n + 4)
      const Z = -7.5 - j * 5.8 - rand(n + 13)
      const Y = H
      const col = ['#141a37', '#20305a', '#2e3158', '#1c244b'][n % 4]
      box(p, X, Y - H / 2, Z, 2.14, H, 2, col)
      box(p, X, Y, Z, 2.24, 0.13, 2.2, night)
      if (n % 3 === 0) {
        cyl(p, X, Y + 0.7, Z, 0.036, 1.3, brass)
        ball(p, X, Y + 1.4, Z, 0.075, 0.075, 0.075, lit('#ff4550'))
      }
      for (let k = 0; k < 4; k++) {
        for (let l = 0; l < H / 0.62 - 1; l++) {
          const r = rand(n * 135 + k * 25 + l)
          if (r < 0.28) continue
          box(
            p,
            X - 0.73 + k * 0.48,
            Y - l * 0.62 - 0.47,
            Z + 1.009,
            0.28,
            0.34,
            0.018,
            lit(r > 0.83 ? '#fff4b1' : r > 0.65 ? '#ffab50' : r > 0.54 ? '#ff7066' : '#74b3df')
          )
        }
      }
    }
  }
  batch(p)
}

function pine(p, x, y, z, S) {
  const g = group(p, x, y, z)
  g.scale.setScalar(S)
  for (let i = 0; i < 3; i++) {
    cyl(g, 0, 0.79 + i * 0.58, 0, 0.018, 1.47, teal, 'y', 14, 0.84 - i * 0.14)
    cyl(g, 0, 0.31 + i * 0.58, 0, 0.57 - i * 0.12, 0.16, brass, 'y', 14, 0.64 - i * 0.12)
    for (let j = 0; j < 12; j++) {
      const a = (j * PI) / 6
      const r = 0.66 - i * 0.105
      ball(g, r * sin(a), 0.4 + i * 0.56, r * cos(a), 0.055, 0.066, 0.055, j % 3 ? light : red, 8)
    }
  }
  star(g, 0, 2.63, 0, 0.19)
  glow(g, 0, 2.62, 0, 1, 1, honey)
}

function cup(g, x, y, z, col) {
  rod(g, [x, y, z], [x, y + 0.19, z], 0.075, col, 16)
  ring(g, x + 0.095, y + 0.10, z, 0.062, 0.016, col)
  ball(g, x, y + 0.19, z, 0.082, 0.008, 0.082, '#37191b')
}

function plant(g, x, y, z) {
  rod(g, [x, y, z], [x, y + 0.25, z], 0.11, '#ba5335', 14)
  for (let n = 0; n < 9; n++) {
    ball(g, x + 0.12 * cos(n * 8), y + 0.37 + 0.04 * sin(n * 5), z + 0.11 * sin(n * 8), 0.06, 0.23, 0.055, ['#367c55', '#75ae4e', '#165e55'][n % 3], 10).rotation.z = -0.82 * cos(n * 8)
  }
}

// R12 studio.js articulated toy_3d puppet rig (rounded-box head, expressive mouth/teeth, curls, lapels/buttons, fingers, shoes)
function actor(p, kind, x, y, z, turn, scale = 1) {
  const cfg = {
    vikram: { skin: '#d7905d', coat: '#921433', locks: '#221626', wide: 0.94, tall: 1.0, eye: 0.96, female: false, glasses: true },
    meera: { skin: '#f3b286', coat: '#af8657', locks: '#25182c', wide: 0.92, tall: 1.0, eye: 1.02, female: true, glasses: false },
  }[kind]

  const q = group(p, x, y, z)
  q.rotation.y = turn
  q.scale.setScalar(scale)
  const body = group(q, 0, 0.78, 0)
  const head = group(body, 0, 0.91, 0)
  head.scale.set(cfg.wide, cfg.tall, 1)

  const eyes = [], arms = []
  for (const j of [-1, 1]) {
    const l = group(q, j * 0.12, 0.82, 0)
    rod(l, [0, 0, 0], [0, -0.73, 0], 0.118, '#212636')
    box(l, 0, -0.75, 0.047, 0.19, 0.14, 0.31, ink, 0.05)

    const a = group(body, j * 0.245, 0.44, 0)
    const el = group(a, 0, -0.345, 0)
    arms.push([a, el])
    ball(a, 0, 0, 0, 0.11, 0.11, 0.11, cfg.coat)
    rod(a, [0, 0, 0], [0, -0.355, 0], 0.105, cfg.coat)
    ball(el, 0, 0, 0, 0.08, 0.08, 0.08, cfg.coat)
    rod(el, [0, 0, 0], [0, -0.285, 0], 0.08, cfg.coat)
    rod(el, [0, -0.27, 0], [0, -0.295, 0], 0.072, iv)
    ball(el, 0, -0.37, 0, 0.079, 0.104, 0.06, cfg.skin)
    ball(el, -j * 0.058, -0.362, 0.035, 0.034, 0.062, 0.036, cfg.skin)
    for (let i = -1; i <= 1; i++) ball(el, 0.039 * i, -0.445, 0.006, 0.025, 0.044, 0.037, cfg.skin, 10)

    ball(head, j * 0.30, -0.015, 0, 0.06, 0.088, 0.06, cfg.skin)
    if (cfg.female) ring(head, j * 0.32, -0.109, 0.023, 0.037, 0.008)
  }

  // Torso, collar lapels, buttons
  rod(body, [0, -0.05, 0], [0, 0.446, 0], cfg.female ? 0.19 : 0.248, cfg.coat, 24, 0.282)
  ball(body, 0, 0.428, 0, 0.295, 0.111, 0.277, cfg.coat)
  rod(body, [0, 0.446, 0], [0, 0.694, 0], 0.107, cfg.skin)
  for (const j of [-1, 1]) box(body, j * 0.081, 0.451, 0.256, 0.129, 0.16, 0.033, iv, 0.014).rotation.z = j * 0.45
  for (let i = 0; i < 4; i++) ball(body, 0, 0.331 - i * 0.085, 0.28 - i * 0.006, 0.016, 0.016, 0.016, brass, 10)

  // Meera necklace pearls / Vikram apron strap accents
  if (cfg.female) {
    for (let n = 0; n < 15; n++) {
      const ph = n * 0.21
      ball(body, 0.195 * cos(ph), 0.52 - 0.14 * sin(ph), 0.215 + 0.07 * sin(ph), 0.018, 0.018, 0.018, iv, 8)
    }
  }

  // Head + sculpted chin + nose + rosy cheeks
  box(head, 0, 0.018, 0, 0.652, 0.67, 0.562, cfg.skin, 0.133)
  ball(head, 0, -0.114, 0.045, 0.26, 0.229, 0.242, cfg.skin)
  ball(head, 0, -0.053, 0.322, 0.048, 0.057, 0.056, cfg.skin)

  for (const j of [-1, 1]) {
    const e = group(head, j * 0.117, 0.015, 0.286)
    ball(e, 0, 0, 0, 0.074 * cfg.eye, 0.078 * cfg.eye, 0.041, '#fff6e5')
    const pupil = group(e, 0, 0, 0.039)
    ball(pupil, 0, 0, 0, 0.039 * cfg.eye, 0.05 * cfg.eye, 0.018, '#321b1a')
    ball(pupil, 0, 0, 0.014, 0.024 * cfg.eye, 0.039 * cfg.eye, 0.011, ink)
    ball(pupil, -0.011, 0.016, 0.024, 0.01, 0.01, 0.008, lit('#ffffff'), 8)
    const brow = ball(head, j * 0.116, 0.118, 0.295, 0.087, 0.022, 0.026, cfg.locks, 12)
    eyes.push({ j, e, pupil, brow })

    if (cfg.glasses) {
      ring(head, j * 0.119, 0.013, 0.331, 0.108, 0.012, ink)
      box(head, 0, 0.018, 0.331, 0.044, 0.016, 0.012, ink)
    }
    ball(head, j * 0.185, -0.081, 0.235, 0.046, 0.024, 0.015, '#e77762', 10)
    if (cfg.female) {
      for (let n = 0; n < 3; n++) rod(head, [j * (0.155 + n * 0.012), 0.069 - n * 0.008, 0.303], [j * (0.189 + n * 0.01), 0.091 - n * 0.007, 0.303], 0.004, ink, 6)
    }
  }

  // Expressive mouth (dark interior + pink tongue + upper teeth)
  const mouth = group(head, 0, -0.171, 0.287)
  ball(mouth, 0, 0, 0, 0.073, 0.046, 0.018, '#4a1520', 12)
  ball(mouth, 0, -0.02, 0.013, 0.051, 0.019, 0.009, '#ed6468', 10)
  ball(mouth, 0, 0.02, 0.013, 0.061, 0.014, 0.009, iv, 10)

  // Hair cap + stylized locks
  box(head, 0, 0.255, -0.061, 0.692, 0.363, 0.534, cfg.locks, 0.095)
  if (cfg.female) {
    for (const j of [-1, 1]) {
      for (let i = 0; i < 6; i++) ball(head, j * (0.305 + 0.03 * sin(i)), 0.21 - i * 0.10, -0.04, 0.115, 0.145, 0.185, cfg.locks, 12)
    }
    for (let i = 0; i < 10; i++) ball(head, (i - 4.5) * 0.05, 0.286 + 0.038 * cos(i), 0.164, 0.11, 0.14, 0.095, cfg.locks, 12).rotation.z = 0.5
  } else {
    for (let i = 0; i < 11; i++) {
      const n = (i - 5) * 0.05
      ball(head, n, 0.275 + 0.045 * cos(n * 7), 0.147, 0.092, 0.11, 0.11, cfg.locks, 12).rotation.z = 0.65
    }
  }

  if(cfg.female){
    cyl(head,0,.43,0,.416,.155,'#bc9259','y',40,.38)
    cyl(head,0,.37,0,.39,.064,night,'y',40)
    ball(head,0,.34,.29,.345,.026,.23,night)
    star(head,0,.437,.42,.068,brass)
    for(const j of [-1,1])box(body,j*.235,.538,0,.16,.034,.18,night,.01)
    box(body,.126,.316,.245,.15,.052,.033,night,.004)
  }else for(const j of [-1,1])ball(head,j*.059,-.108,.316,.073,.027,.03,ink).rotation.z=-j*.24
  // Optional tablet in Meera's right hand
  if (false) {
    const [, rEl] = arms[1]
    const tab = group(rEl, 0, -0.46, 0.16)
    tab.rotation.x = -0.4
    box(tab, 0, 0, 0, 0.44, 0.58, 0.04, night, 0.02)
    box(tab, 0, 0, 0.022, 0.38, 0.50, 0.008, lit('#69ecff'))
  }

  function animate({ t, talkAmp = 0, blinkPhase = 0, lookX = 0, lookY = 0, browMood = 0, lArm = [0.1, 0, 0.2], rArm = [0.1, 0, -0.2], lEl = [-0.6, 0, 0], rEl = [-0.6, 0, 0], lean = 0 }) {
    body.rotation.x = lean
    body.position.y = 0.78 + 0.018 * sin(t * 2.4 + blinkPhase)
    head.rotation.y = lookX * 0.42
    head.rotation.x = -lookY * 0.25 + 0.025 * sin(t * 2.2)
    head.rotation.z = 0.03 * sin(t * 1.4 + blinkPhase)

    mouth.scale.set(1 + talkAmp * 0.2, 0.55 + talkAmp * 1.65, 1)

    const cyc = (t + blinkPhase) % 3.3
    const blink = cyc < 0.15 ? sin((cyc / 0.15) * PI) : 0
    eyes.forEach(({ j, e, pupil, brow }) => {
      e.scale.y = 1 - 0.88 * blink
      pupil.position.x = lookX * 0.022
      pupil.position.y = lookY * 0.018
      brow.position.y = 0.118 + browMood * 0.028
      brow.rotation.z = j * browMood * 0.18
    })

    arms[0][0].rotation.set(...lArm)
    arms[1][0].rotation.set(...rArm)
    arms[0][1].rotation.set(...lEl)
    arms[1][1].rotation.set(...rEl)
  }

  return { root: q, head, body, animate }
}

function labelCube(title, bg, accent) {
  const tex = texture(256, 256, (ctx) => {
    ctx.fillStyle = bg
    ctx.fillRect(0, 0, 256, 256)
    ctx.strokeStyle = accent
    ctx.lineWidth = 14
    ctx.strokeRect(12, 12, 232, 232)
    ctx.fillStyle = '#ffffff'
    ctx.font = 'bold 42px B, Arial'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText(title, 128, 128)
  })
  const faceMat = new T.MeshBasicMaterial({ map: tex })
  const sideMat = new T.MeshStandardMaterial({ color: 0x162040, metalness: 0.45, roughness: 0.35 })
  return new T.Mesh(
    new RoundedBoxGeometry(0.62, 0.62, 0.62, 2, 0.06),
    [sideMat, sideMat, sideMat, sideMat, faceMat, sideMat]
  )
}

export function buildScene() {
  const s = new T.Scene()
  addSky(s)
  addSkyline(s, -1.6)

  const intro=evidence(s)
  const stage = group(s, 0, 0, 0)

  // Warm Storefront Floor, Counter & Awning
  const floor = mesh(stage, new T.PlaneGeometry(24, 20), '#1b223a', 0, -0.02, 0)
  floor.rotation.x = -PI / 2
  floor.receiveShadow = true

  // Counter with brass edge & wood front
  box(stage, 0, 0.46, 0.72, 6.2, 0.92, 1.35, wood, 0.04)
  box(stage, 0, 0.94, 0.72, 6.35, 0.08, 1.45, brass, 0.03)
  shadow(stage, -1.1, -0.25, 1.6, 1.2, 0.01)
  shadow(stage, 1.25, -0.1, 1.6, 1.2, 0.01)

  for(const j of [-1,1]){
    box(stage,j*2.13,2,-1.28,3.15,5,.12,'#a7d3b5')
    box(stage,j*2.13,.75,-1.18,3.15,1.52,.12,'#126253')
    box(stage,j*2.13,1.52,-1.14,3.15,.057,.14,wood)
    box(stage,j*1.85,2.13,-1.15,.7,.85,.04,wood)
    box(stage,j*1.85,2.13,-1.12,.65,.8,.025,cream)
    for(let n=0;n<7;n++)box(stage,j*1.85,2.3-n*.069,-1.1,.49-.05*(n%3),.015,.01,wood)
    for(let n=0;n<4;n++)box(stage,j*.51,1.01+n*.057,.52,.45,.055,.42,n%2?red:cream,.008).rotation.y=.07*n
  }
  box(stage,0,.985,.75,5.84,.01,1.34,'#125e53')
  // Back Shop Window Pillars + Striped Awning + Fairy Lamps
  box(stage, -3.4, 2.3, -1.4, 1.1, 4.8, 0.35, '#19223f', 0.04)
  box(stage, 3.4, 2.3, -1.4, 1.1, 4.8, 0.35, '#19223f', 0.04)
  for (let i = -5; i <= 5; i++) {
    box(stage, i * 0.56, 3.45, -1.1, 0.55, 0.35, 0.75, i % 2 ? cream : red, 0.03)
  }
  lamps(stage, 0, 3.25, -0.65, 5.6, 0.28, 10)

  // Decorative Pines flanking outside for Act 4-5 New Year vibe
  pine(stage, -2.55, 0, -1.8, 0.68)
  pine(stage, 2.55, 0, -1.8, 0.68)

  // Counter Props: Coffee cup, plant, teetering parchi stacks, buzzing WhatsApp phone
  cup(stage, 0.15, 0.98, 0.95, cream)
  plant(stage, 2.25, 0.98, 0.72)

  const parchiGroup = group(stage, -1.95, 0.98, 0.78)
  const parchiStacks = []
  for (let st = 0; st < 3; st++) {
    const g = group(parchiGroup, (st - 1) * 0.44, 0, (st % 2) * 0.16)
    for (let k = 0; k < 10; k++) {
      const sh = box(g, 0, 0.02 + k * 0.036, 0, 0.38, 0.032, 0.28, k % 3 === 0 ? '#ffe4b5' : iv, 0.005)
      sh.rotation.y = sin(k * 1.9 + st) * 0.24
    }
    parchiStacks.push(g)
  }

  // Dynamic WhatsApp Phone Stand
  const phoneGroup = group(stage, 0, 0.99, 1.05)
  phoneGroup.rotation.set(-0.13, 0.0, 0)
  box(phoneGroup, 0, 0.44, 0, 0.48, 0.88, 0.05, night, 0.03)
  const phCanvas = document.createElement('canvas')
  phCanvas.width = 256
  phCanvas.height = 480
  const pctx = phCanvas.getContext('2d')
  const phTex = new T.CanvasTexture(phCanvas)
  phTex.colorSpace = T.SRGBColorSpace
  mesh(phoneGroup, new T.PlaneGeometry(0.41, 0.78), new T.MeshBasicMaterial({ map: phTex }), 0, 0.44, 0.03)

  // Glowing Wall Clock
  const clkCanvas = document.createElement('canvas')
  clkCanvas.width = 320
  clkCanvas.height = 128
  const cctx = clkCanvas.getContext('2d')
  const clkTex = new T.CanvasTexture(clkCanvas)
  clkTex.colorSpace = T.SRGBColorSpace
  const clockGroup = group(stage, 0, 2.75, -1.15)
  box(clockGroup, 0, 0, 0, 1.55, 0.62, 0.12, night, 0.04)
  mesh(clockGroup, new T.PlaneGeometry(1.42, 0.50), new T.MeshBasicMaterial({ map: clkTex }), 0, 0, 0.07)

  // Articulated R12 Cast
  const vikram = actor(stage, 'vikram', -1.05, 0.0, -0.30, 0.28, 1.02)
  const meera = actor(stage, 'meera', 1.15, 0.0, -0.10, -0.42, 1.0)

  // R12 Cutaway 4-Module Web Wizard Growth Core
  const coreGroup = group(stage, 0.12, 2.02, 0.65)
  const specs = [
    ['WEBSITE', '#172554', '#69ecff', [-1.45, 0.82, 0.2], [-0.46, 0.36, 0]],
    ['AI BOT', '#1e1b4b', '#ffd67a', [1.45, 0.78, -0.1], [0.46, 0.36, 0]],
    ['CRM', '#0f2942', '#5ff5c7', [-1.28, -0.24, 0.3], [-0.46, -0.36, 0]],
    ['ADS', '#2a163b', '#ff8fb1', [1.32, -0.20, 0.3], [0.46, -0.36, 0]],
  ]
  const modules = specs.map(([name, bg, acc, chaosPos, lockPos], idx) => {
    const cube = labelCube(name, bg, acc)
    coreGroup.add(cube)
    return { cube, chaosPos, lockPos, idx }
  })
  const ring1 = ring(coreGroup, 0, 0, -0.38, 0.78, 0.036, brass)
  const ring2 = ring(coreGroup, 0, 0, -0.38, 0.96, 0.024, lit('#69ecff'))
  const coreGem = mesh(coreGroup, new T.OctahedronGeometry(0.22, 0), brass, 0, 0, -0.35)

  function update(t, vAmp, mAmp, unifyAmt, automatedAmt, coreVis, heroFade) {
    clockGroup.visible=t>=15.92&&t<17.72; intro(t)
    // Wall clock
    cctx.fillStyle = '#090e24'
    cctx.fillRect(0, 0, 320, 128)
    let timeStr = '11:59 PM'
    if (t >= 9.6 && t < 15.8) timeStr = '11:59 PM'
    else if (t >= 15.8) timeStr = '12:00 AM'
    cctx.fillStyle = automatedAmt > 0.5 ? '#69ecff' : '#ffd27a'
    cctx.font = 'bold 54px B, Arial'
    cctx.textAlign = 'center'
    cctx.textBaseline = 'middle'
    cctx.fillText(timeStr, 160, 66)
    clkTex.needsUpdate = true

    // Phone screen
    pctx.fillStyle = automatedAmt > 0.5 ? '#061f2c' : '#260a14'
    pctx.fillRect(0, 0, 256, 480)
    pctx.fillStyle = automatedAmt > 0.5 ? '#5ff5c7' : '#ff6b7a'
    pctx.font = 'bold 28px B, Arial'
    pctx.textAlign = 'center'
    pctx.fillText(t>16?'AI CHATBOT':'WHATSAPP', 128, 95)
    pctx.fillStyle = '#ffffff'
    pctx.font = 'bold 56px Arial'
    pctx.fillText('₹50,000', 128, 225)
    pctx.fillStyle = automatedAmt > 0.5 ? '#87d8ff' : '#ffd4d9'
    pctx.font = 'bold 24px B, Arial'
    pctx.fillText(t>19.32?'CONFIRMED':t>17.75?'REPLIED':'NO REPLY', 128, 290)
    phTex.needsUpdate = true

    const chaosAmt = 1 - unifyAmt
    phoneGroup.rotation.z = chaosAmt * 0.019 * sin(t * 42)
    parchiStacks.forEach((st, idx) => {
      const s0 = Math.max(0.001, 1 - automatedAmt * 0.99)
      st.scale.setScalar(s0)
      st.visible = automatedAmt < 0.97
      st.rotation.z = chaosAmt * 0.04 * sin(t * 6 + idx)
    })

    // Cutaway Core (shrinks smoothly away once automatedAmt hits 1 in Act 4 so 12:00 AM clock shines)
    const coreKeep = 1 - Math.max(0, (t - 15.7) / 0.7)
    coreGroup.visible = false && coreKeep > 0.02 && heroFade < 0.98
    coreGroup.scale.setScalar(Math.max(0.001, coreVis * 0.82 * Math.max(0, coreKeep) * (1 - heroFade)))
    modules.forEach(({ cube, chaosPos, lockPos, idx }) => {
      cube.position.set(
        chaosPos[0] * (1 - unifyAmt) + lockPos[0] * unifyAmt + sin(t * 2.5 + idx * 1.7) * 0.18 * (1 - unifyAmt),
        chaosPos[1] * (1 - unifyAmt) + lockPos[1] * unifyAmt + cos(t * 3.0 + idx * 1.3) * 0.16 * (1 - unifyAmt),
        chaosPos[2] * (1 - unifyAmt) + lockPos[2] * unifyAmt
      )
      cube.rotation.set(
        (1 - unifyAmt) * sin(t * 2.2 + idx) * 0.65,
        (1 - unifyAmt) * cos(t * 1.8 + idx) * 0.75,
        (1 - unifyAmt) * sin(t * 2.5 + idx) * 0.45
      )
    })
    ring1.visible = ring2.visible = coreGem.visible = unifyAmt > 0.14
    ring1.scale.setScalar(Math.max(0.001, unifyAmt))
    ring2.scale.setScalar(Math.max(0.001, unifyAmt))
    coreGem.scale.setScalar(Math.max(0.001, unifyAmt))
    ring1.rotation.set(t * 1.4, t * 1.1, 0.3)
    ring2.rotation.set(-t * 1.2, 0.6, t * 1.6)
    coreGem.rotation.y = t * 2.4

    // Animate Vikram & Meera
    vikram.animate({
      t,
      talkAmp: vAmp,
      blinkPhase: 0.4,
      lookX: (0.38+0.2*sin(t*3)) * (1 - automatedAmt) + 0.15 * automatedAmt,
      lookY: -0.15 * (1 - automatedAmt) + 0.12 * automatedAmt,
      browMood: -0.6 * (1 - automatedAmt) + 0.5 * automatedAmt,
      lean: 0.055 * (1 - automatedAmt),
      lArm: [automatedAmt ? 1.4 : .65+.45*sin(t*5)+.16*vAmp, 0, automatedAmt ? 0.5 : 0.25],
      rArm: [automatedAmt ? -1.1 : -0.55, 0, automatedAmt ? -0.5 : -0.22],
      lEl: [automatedAmt ? .8 : .75, 0, 0],
      rEl: [automatedAmt ? -0.4 : -0.85, 0, 0],
    })
    meera.animate({
      t,
      talkAmp: mAmp,
      blinkPhase: 1.9,
      lookX: -0.17 + .21*sin(t*3),
      lookY: 0.08,
      browMood: 0.35,
      lean: -.02+.09*mAmp,
      lArm: [-0.25 + 0.46 * sin(t * 4), 0, 0.22],
      rArm: [0.93+.42*sin(4*t)+.14*mAmp, 0, -0.22],
      lEl: [-0.55, 0, 0],
      rEl: [0.65, 0, 0],
    })

    // Drop shop stage smoothly out when Hero 2027 End Sky opens
    stage.position.y = -heroFade * 6.5
    stage.visible = heroFade < 0.96
  }

  return { s, update }
}
