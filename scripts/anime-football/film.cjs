'use strict'
const fs = require('fs')
const path = require('path')
const { createCanvas } = require('@napi-rs/canvas')
const {
  W, H, out, g, imgs, load, ink,
  pos, pop, ell, box, grad, glow,
  goldenRays, speedLines, clamp, ease, mix,
  sin, cos, PI, exp, floor, round, min, max,
} = require('./ink.cjs')
const {
  drawFullPanel,
  drawLeoWindup,
  drawMangaImpact,
  drawLeoFollow,
  drawMayaShock,
  drawLeoPortrait,
  drawCrossbar,
  drawReboundDive,
  drawMayaGiggle,
} = require('./leo.cjs')

const cuts = require('./cuts.json')
const FPS = 24
const DUR = 22.0
const TOTAL_FRAMES = round(DUR * FPS)

const noise = fs.readFileSync(path.join(__dirname, 'studio', 'atmosphere.raw'))
const fog = createCanvas(90, 160)
const fg = fog.getContext('2d')
const vapor = fg.createImageData(90, 160)

function air(n) {
  const a = vapor.data
  const base = (n % TOTAL_FRAMES) * 14400
  for (let j = 0; j < 14400; j++) {
    const i = j * 4
    a[i] = 255
    a[i + 1] = 205
    a[i + 2] = 128
    a[i + 3] = max(0, noise[base + j] - 115) * 0.36
  }
  fg.putImageData(vapor, 0, 0)
  g.save()
  g.globalCompositeOperation = 'screen'
  g.drawImage(fog, 0, 0, W, H)
  g.restore()
}

function grade() {
  const r = g.createRadialGradient(W * 0.52, H * 0.44, 240, W * 0.5, H * 0.5, 1180)
  r.addColorStop(0, 'rgba(255,220,160,0)')
  r.addColorStop(0.7, 'rgba(40,18,8,0.08)')
  r.addColorStop(1, 'rgba(20,10,6,0.34)')
  box(0, 0, W, H, r)
}

function seqFrame(prefix, u) {
  const frames = []
  for (let i = 0; i <= 12; i++) {
    const k = `${prefix}-${String(i).padStart(2, '0')}`
    if (imgs[k]) frames.push(imgs[k])
  }
  if (!frames.length) return null
  return frames[min(frames.length - 1, round(clamp(u) * (frames.length - 1)))]
}

function frame(n) {
  const t = n / FPS
  const idx = cuts.findLastIndex(c => t >= c[0])
  const start = cuts[idx][0]
  const key = cuts[idx][1]
  const end = cuts[idx + 1] ? cuts[idx + 1][0] : DUR
  const f0 = round(start * FPS)
  const f1 = round(end * FPS)
  const u = clamp((n - f0) / max(1, f1 - f0 - 1))

  g.save()
  g.lineCap = g.lineJoin = 'round'
  g.imageSmoothingQuality = 'high'
  box(0, 0, W, H, ink)

  switch (key) {
    case 'volley': {
      const im = seqFrame('volley', u)
      if (im) drawFullPanel(im, 1.03 + 0.1 * u, -15 * u, -25 * (1 - u))
      goldenRays(t, 0.28)
      if (u > 0.45) {
        const p = (u - 0.45) / 0.55
        glow(780, 740 + p * 220, 260, 260, '#ffd478', 0.5 * sin(p * PI))
        speedLines(540, 820, t, 50, '#fff7dc', 0.35 * sin(p * PI), 260)
      }
      break
    }
    case 'arena': {
      const im = imgs.arena_wide
      if (im) {
        const z = 1.04 + 0.1 * ease(u)
        const dw = W * z, dh = H * z
        const px = mix(-18, 22, ease(u))
        const py = mix(-12, 18, ease(u))
        g.drawImage(im, (W - dw) * 0.5 + px, (H - dh) * 0.5 + py, dw, dh)
      }
      goldenRays(t, 0.34)
      // Subtle animated glow on airborne football arc
      glow(mix(560, 710, u), mix(780, 850, u), 140, 140, '#fff2c2', 0.26)
      break
    }
    case 'stance': {
      const im = seqFrame('stance', u)
      if (im) drawFullPanel(im, 1.08 - 0.04 * ease(u), mix(18, -10, ease(u)), 0)
      goldenRays(t, 0.24)
      break
    }
    case 'windup':
      drawLeoWindup(t, u)
      break
    case 'impact':
      drawMangaImpact(u, n)
      g.restore()
      return // Pure stark B&W manga flash!
    case 'follow':
      drawLeoFollow(t, u)
      break
    case 'shock':
      drawMayaShock(t, u)
      break
    case 'smug':
      drawLeoPortrait('smug', t, u)
      break
    case 'crossbar':
      drawCrossbar(t, u)
      break
    case 'freeze':
      drawLeoPortrait('freeze', t, u)
      break
    case 'dive':
      drawReboundDive(t, u)
      break
    case 'defeat': {
      const im = seqFrame('defeat', u)
      const thump = u > 0.28 && u < 0.45 ? sin((u - 0.28) / 0.17 * PI) * 14 : 0
      if (im) drawFullPanel(im, 1.03 + 0.07 * ease(u), 0, thump)
      goldenRays(t, 0.22)
      break
    }
    case 'giggle':
      drawMayaGiggle(t, u)
      break
    case 'baby': {
      const im = seqFrame('baby', u)
      if (im) drawFullPanel(im, 1.02 + 0.1 * ease(u), mix(-12, 12, ease(u)), mix(15, -10, ease(u)))
      goldenRays(t, 0.34)
      if (u > 0.72) {
        glow(540, 820, 480, 480, '#ffd480', 0.22 * ((u - 0.72) / 0.28))
      }
      break
    }
  }

  air(n)
  grade()

  // Crisp 2-frame white flash right out of the manga impact cut
  if (t >= 7.458 && t < 7.56) {
    g.globalAlpha = 0.45 * exp(-(t - 7.458) * 28)
    box(0, 0, W, H, '#fffbe8')
  }
  // Smooth subtle fade-out at the very end (21.65 -> 22.00)
  if (t > 21.65) {
    g.globalAlpha = clamp((t - 21.65) / 0.35) * 0.85
    box(0, 0, W, H, '#0c0806')
  }
  g.restore()
}

async function main() {
  await load()
  if (process.argv[2] === 'proof') {
    let times = process.argv.slice(3).map(Number)
    if (!times.length) {
      times = cuts.map((c, i) => (c[0] + (cuts[i + 1] ? cuts[i + 1][0] : DUR)) * 0.5)
    }
    const w = 180, h = 320, cols = min(7, times.length)
    const rows = Math.ceil(times.length / cols)
    const sheet = createCanvas(cols * w, rows * h)
    const s = sheet.getContext('2d')
    box_clear(s, cols * w, rows * h)
    fs.mkdirSync(path.join(__dirname, 'proof'), { recursive: true })
    for (const [i, t] of times.entries()) {
      const fIdx = min(TOTAL_FRAMES - 1, max(0, round(t * FPS)))
      frame(fIdx)
      s.drawImage(out, (i % cols) * w, floor(i / cols) * h, w, h)
      fs.writeFileSync(path.join(__dirname, 'proof', `${t.toFixed(3)}.jpg`), out.encodeSync('jpeg', 93))
    }
    fs.writeFileSync(path.join(__dirname, 'proof', 'grid.jpg'), sheet.encodeSync('jpeg', 94))
    console.error('Wrote proof grid:', times.length, 'samples')
  } else {
    const a = Number(process.argv[2] || 0)
    const b = Number(process.argv[3] || TOTAL_FRAMES)
    for (let n = a; n < b; n++) {
      if (n % 48 === 0) console.error('Drawing frame', n, '/', TOTAL_FRAMES)
      frame(n)
      const buf = out.data()
      await new Promise((ok, fail) => process.stdout.write(buf, e => (e ? fail(e) : ok())))
    }
  }
}

function box_clear(ctx, w, h) {
  ctx.fillStyle = '#110f20'
  ctx.fillRect(0, 0, w, h)
}

main().catch(e => { console.error(e); process.exitCode = 1 })
