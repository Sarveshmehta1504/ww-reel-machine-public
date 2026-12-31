'use strict'
const { createCanvas, Path2D, loadImage } = require('@napi-rs/canvas')
const fs = require('fs')
const path = require('path')

const { sin, cos, PI, atan2, hypot, abs, max, min, pow, exp, sqrt, floor, round } = Math
const TAU = 2 * PI
const clamp = (x, a = 0, b = 1) => max(a, min(b, x))
const ease = x => { const u = clamp(x); return u * u * (3 - 2 * u) }
const mix = (a, b, f) => a + (b - a) * f

const W = 1080, H = 1920
const out = createCanvas(W, H)
const g = out.getContext('2d')

const ink = '#1a1520'
const warmGold = '#ffbe5c'
const cream = '#fff1d0'
const skyWarm = '#ffe7b3'

let seed = 4219
function rand() { seed = (Math.imul(1664525, seed) + 1013904223) >>> 0; return seed / 4294967296 }
const rnd = Array.from({ length: 600 }, () => [rand(), rand(), rand(), rand(), rand()])

const pos = (x, y, r = 0, sx = 1, sy = sx) => { g.save(); g.translate(x, y); g.rotate(r); g.scale(sx, sy) }
const pop = () => g.restore()

function paint(d, f, s, w = 2) {
  const path2 = typeof d === 'string' ? new Path2D(d) : d
  if (f) { g.fillStyle = f; g.fill(path2) }
  if (s && w > 0) { g.strokeStyle = s; g.lineWidth = w; g.stroke(path2) }
}
const p = (d, f, s, w) => paint(d, f, s, w)
const l = (d, c = ink, w = 2) => paint(d, null, c, w)
function ell(x, y, rx, ry, c, s, w = 2) {
  const d = new Path2D()
  d.ellipse(x, y, max(0.1, rx), max(0.1, ry), 0, 0, TAU)
  paint(d, c, s, w)
}
function box(x, y, w, h, c) { g.fillStyle = c; g.fillRect(x, y, w, h) }
function line(x1, y1, x2, y2, c, w = 2) {
  g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke()
}
function grad(x1, y1, x2, y2, ...cols) {
  const q = g.createLinearGradient(x1, y1, x2, y2)
  cols.forEach((c, i) => q.addColorStop(i / max(1, cols.length - 1), c))
  return q
}
function glow(x, y, rx, ry, c, alpha = 1) {
  pos(x, y, 0, rx, ry)
  g.globalCompositeOperation = 'screen'
  g.globalAlpha *= clamp(alpha)
  const r = g.createRadialGradient(0, 0, 0, 0, 0, 1)
  r.addColorStop(0, c)
  r.addColorStop(0.28, c + '88')
  r.addColorStop(1, c + '00')
  box(-1, -1, 2, 2, r)
  pop()
}

function goldenRays(t, alpha = 0.28) {
  g.save()
  g.globalCompositeOperation = 'screen'
  for (let i = 0; i < 6; i++) {
    const x0 = 560 + i * 140 + sin(t * 0.6 + i) * 18
    const w0 = 70 + (i % 3) * 45
    const gr = grad(x0, 0, x0 - 720, 1400, `rgba(255,214,138,${alpha})`, `rgba(255,180,82,${alpha * 0.45})`, 'rgba(255,180,82,0)')
    p(`M${x0} -40 L${x0 + w0} -40 L${x0 - 760 + w0 * 1.9} 1680 L${x0 - 760} 1680 Z`, gr)
  }
  for (let i = 0; i < 55; i++) {
    const [a, b, c, d] = rnd[i]
    const x = (a * 1200 - t * (18 + 25 * c)) % 1200 - 60
    const y = (b * 1980 - t * (12 + 22 * d) + sin(t * 1.7 + a * 19) * 16) % 1980 - 30
    const r = 1.6 + 3.4 * c
    g.globalAlpha = (0.35 + 0.45 * sin(t * 3 + i)) * alpha * 2.2
    ell(x < 0 ? x + 1200 : x, y < 0 ? y + 1980 : y, r, r, '#ffe9b8')
  }
  g.restore()
}

function speedLines(cx, cy, t, count = 90, color = '#ffffff', alpha = 0.65, innerR = 160) {
  g.save()
  g.globalAlpha *= alpha
  for (let i = 0; i < count; i++) {
    const [a, b, c] = rnd[i % rnd.length]
    const ang = a * TAU + sin(t * 9 + i) * 0.015
    const r0 = innerR + b * 240 + ((t * 1800 + i * 47) % 180)
    const r1 = r0 + 220 + c * 780
    const w = 1.5 + c * 6.5
    p(
      `M${cx + cos(ang) * r0} ${cy + sin(ang) * r0} ` +
      `L${cx + cos(ang - 0.008 * w) * r1} ${cy + sin(ang - 0.008 * w) * r1} ` +
      `L${cx + cos(ang + 0.008 * w) * r1} ${cy + sin(ang + 0.008 * w) * r1} Z`,
      color
    )
  }
  g.restore()
}

function football(x, y, r, rot = 0, streakAng = null, streakLen = 0, sx = 1, sy = 1, blur = false) {
  if (streakAng !== null && streakLen > 5) {
    pos(x, y, streakAng)
    const sg = grad(0, -r * 0.9, -streakLen, 0, 'rgba(255,248,225,0.72)', 'rgba(255,214,132,0.28)', 'rgba(255,214,132,0)')
    p(`M0 ${-r * 0.92} Q${-streakLen * 0.45} ${-r * 0.52} ${-streakLen} 0 Q${-streakLen * 0.45} ${r * 0.52} 0 ${r * 0.92} Z`, sg)
    for (let k = -2; k <= 2; k++) {
      const yy = k * r * 0.34
      line(-r * 0.4, yy, -streakLen * (0.55 + 0.1 * (2 - abs(k))), yy * 0.35, 'rgba(255,252,235,0.58)', 2.4)
    }
    pop()
  }
  pos(x, y, rot, sx, sy)
  if (blur) g.globalAlpha *= 0.85
  // Shadow/base sphere
  const sphere = g.createRadialGradient(-r * 0.28, -r * 0.3, r * 0.1, 0, 0, r)
  sphere.addColorStop(0, '#ffffff')
  sphere.addColorStop(0.62, '#ede6d8')
  sphere.addColorStop(1, '#9f8f82')
  ell(0, 0, r, r, sphere, ink, max(2.2, r * 0.065))

  // Clip inside sphere for crisp pentagon panels
  g.save()
  const clipP = new Path2D()
  clipP.ellipse(0, 0, r * 0.97, r * 0.97, 0, 0, TAU)
  g.clip(clipP)

  // Center pentagon + 5 surrounding partial pentagons
  function poly(cx, cy, rad, n, ang0, fill) {
    let d = ''
    for (let i = 0; i < n; i++) {
      const a = ang0 + (i * TAU) / n
      d += (i === 0 ? 'M' : 'L') + (cx + cos(a) * rad).toFixed(1) + ' ' + (cy + sin(a) * rad).toFixed(1)
    }
    p(d + 'Z', fill, ink, max(1.4, r * 0.04))
  }
  poly(0, 0, r * 0.34, 5, -PI / 2, '#221d28')
  for (let i = 0; i < 5; i++) {
    const a = -PI / 2 + (i * TAU) / 5
    const vx = cos(a) * r * 0.34, vy = sin(a) * r * 0.34
    const ex = cos(a) * r * 0.72, ey = sin(a) * r * 0.72
    line(vx, vy, ex, ey, ink, max(1.4, r * 0.038))
    poly(cos(a) * r * 0.88, sin(a) * r * 0.88, r * 0.29, 5, a + PI, '#221d28')
  }
  // Golden rim highlight
  const rim = new Path2D()
  rim.arc(0, 0, r * 0.88, -2.5, -0.4)
  paint(rim, null, 'rgba(255,220,145,0.75)', max(2, r * 0.07))
  g.restore()
  pop()
}

const imgs = {}
async function load() {
  const studioDir = path.join(__dirname, 'studio')
  if (!fs.existsSync(studioDir)) return
  for (const f of fs.readdirSync(studioDir)) {
    if (/\.(png|jpe?g|webp)$/i.test(f)) {
      const key = f.replace(/\.(png|jpe?g|webp)$/i, '')
      imgs[key] = await loadImage(path.join(studioDir, f))
    }
  }
}

module.exports = {
  W, H, out, g, imgs, load, ink, warmGold, cream, skyWarm,
  pos, pop, p, l, ell, box, line, grad, glow,
  goldenRays, speedLines, football, rnd, clamp, ease, mix,
  sin, cos, PI, TAU, atan2, hypot, abs, max, min, pow, exp, sqrt, floor, round,
}
