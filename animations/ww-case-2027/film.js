import * as T from 'three'
import { pt, rand, sin, cos, PI, tau, cl, ease } from './world.js'
import { logoReady, logo, headerMark } from './branding.js'
import { buildScene } from './sets.js'
import boldUrl from './bold.woff2'
import sansUrl from './sans.woff2'

const ivory = '#fff4d3', warm = '#ffce78', paper = '#fffaed', ink = '#1a1126', gold = '#ffcc38', red = '#bf2140'
let r, c, out, cam, shade, vig, world, envData = { vikram: [], meera: [] }

// Smooth R12 Camera Cuts [startTime, fromPos, toPos, aimPos, fov, bank]
import LINES from './caps.json'
const V=(t,z=3)=>[t,[-.64,1.81,z],[-.82,1.71,z-.38],[-1.02,1.60,-.15],42,0]
const M=(t,z=3)=>[t,[.57,1.81,z],[.74,1.74,z-.37],[1.12,1.68,.03],42,0]
const phone=t=>[t,[-.09,1.72,3.05],[.06,1.62,2.76],[0,1.44,1],43,0]
const cuts=[
 [0,[-.32,1.88,10.52],[.19,1.73,10.32],[0,1.61,6],43,0],
 V(2.97,3.55),M(5.65),phone(7.48),M(8.87,2.58),V(10.55,2.58),
 M(12.72,3.35),[15.92,[.37,2.02,6.97],[0,1.93,6.36],[0,1.67,0],47,0],
 phone(17.72),V(20.18),M(23.12,2.75),
 [24.63,[0,2.4,6.2],[0,2.8,6.6],[0,2.7,-2],48,0],[31.1]]
function box(x, y, w, h, f, b = 0) {
  c.fillStyle = f
  c.beginPath()
  c.roundRect(x, y, w, h, b)
  c.fill()
}

function txt(t, x, y, size, col = paper, font = 'B', mx = 960, stroke = 0) {
  c.textAlign = 'center'
  c.font = `${size}px ${font}`
  c.textBaseline = 'middle'
  c.lineJoin = 'round'
  if (stroke) {
    c.strokeStyle = '#140b1f'
    c.lineWidth = stroke
    c.strokeText(t, x, y, mx)
  }
  c.fillStyle = col
  c.fillText(t, x, y, mx)
}

function topHook(tStr, alpha) {
  if (alpha <= 0.01) return
  c.save()
  c.globalAlpha = alpha
  const m = tStr.split('|')
  const h = m.length * 75 + 28
  box(100, 268, 880, h + 8, ink, 26)
  box(106, 272, 868, h - 4, paper, 22)
  m.forEach((s, j) => txt(s, 540, 310 + 76 * j, 74, j === 1 ? red : ink, 'B', 820))
  c.restore()
}

function radial(x, y, size, col) {
  const g = c.createRadialGradient(x, y, 0, x, y, size)
  g.addColorStop(0, col)
  g.addColorStop(1, col.slice(0, 7) + '00')
  c.fillStyle = g
  c.fillRect(x - size, y - size, size * 2, size * 2)
}

function glitter(t) {
  c.save()
  c.globalCompositeOperation = 'lighter'
  for (let i = 0; i < 120; i++) {
    const d = rand(i + 210)
    const x = ((rand(i + 700) * 1330 + 77 * t * d) % 1330) - 122
    const y = (((rand(i + 50) * 2200 + 2210 - t * (13 + 50 * d)) % 2200) + 2200) % 2200 - 110
    const k = (0.64 + 0.359 * sin(t * (1 + (i % 5)) + i)) * (0.45 + d * 0.55)
    const w = (1.8 + 4 * d) * k
    c.globalAlpha = k * 0.72
    if (i % 4 === 0) radial(x, y, 9 + w * 3, '#ffb04764')
    c.fillStyle = ivory
    c.beginPath()
    c.arc(x, y, w * 0.64, 0, tau)
    c.fill()
    if (i % 8 === 0) {
      c.beginPath()
      for (let j = 0; j < 8; j++) {
        const a = (j * PI) / 4
        const b = j % 2 ? 0.48 : 2.89
        c.lineTo(x + w * sin(a) * b, y + w * cos(a) * b * 1.27)
      }
      c.closePath()
      c.fill()
    }
  }
  c.restore()
}

function firework(t, x, y, R, col, n) {
  if (t < -0.6 || t > 2.46) return
  c.save()
  c.globalCompositeOperation = 'lighter'
  if (t < 0) {
    const Y = y + 1426 * (t * t - 0.35 * t)
    const X = x - 103 * t
    const g = c.createLinearGradient(X, Y, X, Y + 330)
    g.addColorStop(0, ivory)
    g.addColorStop(1, col + '00')
    c.fillStyle = g
    c.fillRect(X, Y, 5, 340)
    radial(X, Y, 55, col)
    c.restore()
    return
  }
  radial(x, y, 91 + R * t, col + Math.round(114 * Math.exp(-t * 3.8)).toString(16).padStart(2, '0'))
  if (t < 0.34) radial(x, y, 234 * (1 - t / 0.34), ivory)
  c.lineCap = 'round'
  for (let i = 0; i < 140; i++) {
    const a = i * 2.4 + 0.21 * rand(i + n)
    const v = R * Math.sqrt(1 - Math.pow(rand(i + n * 333), 2)) * (0.75 + 0.31 * rand(i + 73))
    const life = 1.23 + 1.18 * rand(i + 33)
    if (t > life) continue
    const k = 1 - t / life
    const dx = cos(a) * v
    const dy = sin(a) * v
    for (let j = 0; j < 4; j++) {
      const b = Math.max(0, t - 0.054 * j)
      const e = Math.max(0, b - 0.056)
      const B = 1 - Math.exp(-b * 2.3)
      const E = 1 - Math.exp(-e * 2.3)
      c.strokeStyle = j === 0 && i % 3 ? ivory : col
      c.lineWidth = (j ? 3.0 : 5.0) * (0.48 + 0.52 * k)
      c.globalAlpha = Math.min(1, 1.59 * k) * (0.84 + 0.16 * sin(26 * t + i)) * (1 - 0.222 * j)
      c.beginPath()
      c.moveTo(x + dx * B, y + dy * B + 95 * b * b)
      c.lineTo(x + dx * E, y + dy * E + 95 * e * e)
      c.stroke()
    }
  }
  c.restore()
}

function captions(t) {
  const l = LINES.find((item) => t >= item.start && t <= item.stop)
  if (!l) return
  const words = l.c.split(' ')
  const q = cl((t - l.speech) / Math.max(0.1, l.stop - l.speech))
  const n = Math.min(words.length - 1, Math.floor(q * words.length))
  const len = 20
  const j = Math.floor(n / len) * len
  const part = words.slice(j, j + len)
  const sz = 68
  c.font = sz + 'px B'
  const widths = part.map((w) => c.measureText(w).width)
  const total = widths.reduce((a, b) => a + b, 0) + 18 * (part.length - 1)
  const z = Math.min(1, 890 / total)

  c.save()
  c.translate(540, t<2.97?1515:1425)
  c.scale(z, z)

  let x = -total / 2
  part.forEach((w, b) => {
    txt(w, x + widths[b] * 0.5, 0, sz, n === j + b ? gold : 'white', 'B', 1400, 14)
    x += widths[b] + 18
  })
  c.restore()
}

function renderFinale(t, heroAlpha) {
  if (heroAlpha <= 0.01) return
  const h = t - 24.63
  for (const [i, [at, x, y, R, col]] of [
    [0.0, 473, 382, 480, '#ff912d'],
    [1.2, 956, 734, 410, '#ff5961'],
    [2.4, 80, 745, 344, '#53cbee'],
    [3.6, 689, 261, 419, '#ffc254'],
    [5.2, 252, 448, 412, '#ff5961'],
    [6.4, 930, 960, 430, '#ffae4a'],
    [7.6, 566, 304, 460, '#79caff'],
    [8.9, 170, 620, 420, '#ffb641'],
    [9.8, 860, 440, 450, '#ffbf47'],
  ].entries()) {
    firework(h - at, x, y, R, col, i + 1)
  }

  c.save()
  c.globalAlpha = heroAlpha
  radial(540, 820, 840, '#060b2de8')

  c.shadowColor = '#160b2c'
  c.shadowBlur = 16
  const u = ease((t - 24.78) / 0.7)
  c.textAlign = 'center'
  c.textBaseline = 'middle'
  c.fillStyle = ivory
  c.font = 'italic bold 146px "Snell Roundhand", Baskerville'
  c.fillText('Happy', 540, 405 + 45 * (1 - u), 760)
  c.font = 'italic bold 162px "Snell Roundhand", Baskerville'
  c.fillText('New Year', 540, 585 + 25 * (1 - u), 900)
  c.shadowBlur = 0

  // Sculpted 3D layered gold gradient 2027 (d=15 down to 0 step 3 hits d=0!)
  for (let i = 0; i < 4; i++) {
    const ku = ease((t - 24.93 - i * 0.08) * 1.9)
    const x = 224 + i * 211
    const y = 875 + 85 * (1 - ku)
    c.save()
    c.globalAlpha = heroAlpha * ku
    const g = c.createLinearGradient(0, y - 145, 0, y + 108)
    for (const [k, v] of [[0, '#ffce69'], [0.18, '#fffbcb'], [0.44, '#f4b341'], [0.54, '#ffeb9d'], [0.61, '#fff6d5'], [1, '#f7b64c']]) {
      g.addColorStop(k, v)
    }
    for (let d = 15; d >= 0; d -= 3) {
      c.font = 'bold 370px Baskerville'
      c.textAlign = 'center'
      c.textBaseline = 'middle'
      c.fillStyle = d ? (d > 6 ? '#60221b' : '#b06824') : g
      c.fillText('2027'[i], x + d * 0.36, y + d, 220)
    }
    c.restore()
  }

  c.shadowColor = '#050212'
  c.shadowBlur = 12
  const ctaAlpha = heroAlpha * ease((t - 24.83) / 0.6)
  c.globalAlpha = ctaAlpha
  logo(c,540,1195,765)
  c.restore()
}

window.init = async (w, envelope) => {
  envData = envelope || { vikram: [], meera: [] }
  await logoReady()
  for (const [name, url] of [['B', boldUrl], ['S', sansUrl]]) {
    document.fonts.add(await new FontFace(name, 'url(' + url + ')').load())
  }

  r = new T.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' })
  r.setSize(w, Math.round((w * 16) / 9))
  r.shadowMap.enabled = true
  r.shadowMap.type = T.PCFShadowMap

  cam = new T.PerspectiveCamera(44, 9 / 16, 0.035, 110)
  out = document.createElement('canvas')
  out.width = w
  out.height = Math.round((w * 16) / 9)
  c = out.getContext('2d', { alpha: false })
  c.scale(w / 1080, out.height / 1920)

  shade = c.createLinearGradient(0, 0, 0, 1920)
  for (const [x, a] of [[0, '88'], [0.20, '08'], [0.50, '00'], [0.64, '00'], [0.80, 'c4'], [1, 'ee']]) {
    shade.addColorStop(x, '#06051f' + a)
  }
  vig = c.createRadialGradient(540, 883, 278, 540, 913, 1172)
  vig.addColorStop(0, '#10032100')
  vig.addColorStop(1, '#0a031a92')

  world = buildScene()
}

window.paint = (t) => {
  const fi = Math.min(Math.max(0, Math.round(t * 30)), Math.max(0, (envData.vikram?.length || 1) - 1))
  const vAmp = envData.vikram?.[fi] || 0
  const mAmp = envData.meera?.[fi] || 0

  const unifyAmt = ease((t - 10.6) / 3.8)
  const automatedAmt = ease((t - 15.6) / 0.5)
  const coreVis = ease((t - 4.7) / 0.8)
  const heroAlpha = ease((t - 24.63) / 0.9)

  world.update(t, vAmp, mAmp, unifyAmt, automatedAmt, coreVis, heroAlpha)

  // R12 Camera Cut Interpolation
  const idx = cuts.findLastIndex((q) => q[0] <= t)
  const [start, from, to, aim, fov, bank] = cuts[idx]
  const h = t - start
  const u = cl(h / (cuts[idx + 1][0] - start))
  const pos = 0.42 * u + 0.58 * ease(u)

  cam.position.copy(pt(...from).lerp(pt(...to), pos))
  cam.fov = fov
  cam.lookAt(pt(...aim))
  cam.rotateZ(bank * (1 - u) + 0.007 * sin(t * 1.2))
  cam.updateProjectionMatrix()
  r.render(world.s, cam)

  c.drawImage(r.domElement, 0, 0, 1080, 1920)
  for (const g of [vig, shade]) {
    c.fillStyle = g
    c.fillRect(0, 0, 1080, 1920)
  }
  glitter(t)

  // Act 4 window fireworks
  if (t >= 15.85 && heroAlpha < 0.95) {
    const fw = t - 15.85
    for (const [j, [at, x, y]] of [[0.0, 220, 420], [0.7, 840, 350], [1.4, 520, 290], [2.2, 160, 520], [3.0, 890, 460]].entries()) {
      firework(fw - at, x, y, 360, j % 2 ? '#ff9856' : '#5fc2ff', j + 10)
    }
  }

  // Opening Hook Card (Acts 1-2)
  if(t<2.97) topHook('12 BAJNE SE PEHLE|Rs. 50,000 GAYAB?',1)
  else if(t<5.65)topHook('31 DEC   /   11:59 PM|THE MISSING ORDER',1)
  else if(t>15.92&&t<17.72)topHook('1 JAN 2027|12:00 AM',1)
  else if(t>23.15&&t<24.63){
    c.save();c.translate(540,352);c.rotate(-.09);c.scale(.9,.9)
    box(-310,-64,620,128,'#a51028',12);txt('CASE CLOSED',0,0,86);c.restore()
  }
  // Finale 2027 Typography + Large Brand Mark
  renderFinale(t, heroAlpha)

  // Top Header Web Wizard Logo (with TM) visible through Acts 1-4 (fades smoothly as large hero mark takes over in Act 5)
  if (heroAlpha < 0.98) {
    c.save()
    c.globalAlpha = 1 - ease((t-24.96)/.45)
    box(246,76,588,174,"#090c21db",38);headerMark(c, 540, 165, 500)
    c.restore()
  }

  // Word-by-word gold-highlighted captions
  if(t<24.63)captions(t)

  return out.toDataURL('image/jpeg', 0.94).split(',')[1]
}
