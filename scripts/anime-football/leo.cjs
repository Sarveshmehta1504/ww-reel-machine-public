'use strict'
const {
  W, H, g, imgs, ink, cream, warmGold,
  pos, pop, p, l, ell, box, line, grad, glow,
  goldenRays, speedLines, football, rnd, clamp, ease, mix,
  sin, cos, PI, TAU, atan2, hypot, abs, max, min, pow, exp, sqrt, floor, round,
} = require('./ink.cjs')

const SKIN = '#f3bf96'

/**
 * Draw a 672x768 RIFE+waifu2x cel frame filling 1080x1920 cleanly.
 * Extends ONLY the outermost 5% ceiling/floor edge strip so no characters or balls ever mirror.
 */
function drawFullPanel(im, zoom = 1.08, panX = 0, panY = 0) {
  const scale = (W / im.width) * zoom
  const dw = im.width * scale
  const dh = im.height * scale
  const dx = (W - dw) * 0.5 + panX
  const dy = (H - dh) * 0.5 + panY

  if (dy > 0) {
    const stripH = max(4, floor(im.height * 0.05))
    g.drawImage(im, 0, 0, im.width, stripH, dx, 0, dw, dy + 8)
    box(0, 0, W, dy + 8, grad(0, 0, 0, dy + 8, 'rgba(54,44,36,0.48)', 'rgba(255,212,140,0.08)', 'rgba(255,212,140,0)'))
  }
  const botStart = dy + dh
  if (botStart < H) {
    const botH = H - botStart
    const stripY = floor(im.height * 0.94)
    const stripH = max(4, im.height - stripY)
    g.drawImage(im, 0, stripY, im.width, stripH, dx, botStart - 8, dw, botH + 10)
    box(0, botStart - 8, W, botH + 10, grad(0, botStart - 8, 0, H, 'rgba(200,130,55,0)', 'rgba(175,105,40,0.22)', 'rgba(85,46,22,0.48)'))
  }
  g.drawImage(im, dx, dy, dw, dh)
}

/** Draw sunlit gym backdrop cleanly scaled to 1080x1920. */
function drawGymBackdrop(panX = 0, panY = 0, zoom = 1.06) {
  const bg = imgs.gym_goal_bg || imgs.arena_wide
  if (!bg) {
    box(0, 0, W, H, grad(0, 0, 0, H, '#3d3632', '#9d6b43', '#cf8642', '#7e4822'))
    return
  }
  const s = max(W / bg.width, H / bg.height) * zoom
  const dw = bg.width * s, dh = bg.height * s
  g.drawImage(bg, (W - dw) * 0.5 + panX, (H - dh) * 0.5 + panY, dw, dh)
}

/** Shot 4: Leo lunging forward to unleash power strike (6.083s - 7.333s) */
function drawLeoWindup(t, u) {
  const k = ease(u)
  const shakeX = u > 0.68 ? sin(t * 62) * 7 * (u - 0.68) : 0
  const shakeY = u > 0.68 ? cos(t * 54) * 6 * (u - 0.68) : 0
  drawGymBackdrop(-50 - 70 * k + shakeX, shakeY, 1.12 + 0.14 * k)
  goldenRays(t, 0.28)

  // Football sitting ready on the glowing court bottom-left
  const bx = 335, by = 1480
  ell(bx, by + 68, 86, 20, 'rgba(20,12,8,0.42)')
  football(bx, by, 72, t * 1.5)

  const leo = imgs.arena_leo_cut
  if (leo) {
    const lx = mix(690, 560, k) + shakeX
    const ly = mix(1110, 1140, k) + shakeY
    ell(lx - 40, 1495, 250, 32, 'rgba(20,12,8,0.38)')
    pos(lx, ly, mix(0.06, -0.05, k), 1.48 + 0.14 * k)
    g.drawImage(leo, -leo.width * 0.5, -leo.height * 0.5)
    pop()
  }

  if (u > 0.55) {
    speedLines(350, 1420, t, 65, '#ffe7a6', (u - 0.55) * 1.2, 240)
  }
}

/** Shot 5: 3-frame PURE BLACK & WHITE MANGA INK IMPACT FLASH (7.333s - 7.458s) */
function drawMangaImpact(u, n) {
  box(0, 0, W, H, '#ffffff')
  const cx = 360, cy = 1320

  // Dense black radial manga speed lines
  for (let i = 0; i < 165; i++) {
    const [a, b, c] = rnd[i % rnd.length]
    const ang = a * TAU + n * 0.09
    const r0 = 120 + b * 170
    const r1 = 1250 + c * 420
    const w = 3.5 + c * 15
    p(
      `M${cx + cos(ang) * r0} ${cy + sin(ang) * r0} ` +
      `L${cx + cos(ang - 0.013 * w) * r1} ${cy + sin(ang - 0.013 * w) * r1} ` +
      `L${cx + cos(ang + 0.013 * w) * r1} ${cy + sin(ang + 0.013 * w) * r1} Z`,
      '#0e0c14'
    )
  }

  // White jagged explosion star burst at strike impact point
  let burst = ''
  for (let i = 0; i < 30; i++) {
    const ang = (i * TAU) / 30
    const rr = i % 2 === 0 ? 520 + 95 * sin(n * 3.5 + i) : 180
    burst += (i === 0 ? 'M' : 'L') + (cx + cos(ang) * rr).toFixed(1) + ' ' + (cy + sin(ang) * rr).toFixed(1)
  }
  p(burst + 'Z', '#ffffff', '#0e0c14', 9)

  // Stark B&W Manga Ink Leo cutout!
  const manga = imgs.manga_leo_ink
  if (manga) {
    pos(590, 1080, -0.06, 1.62)
    g.drawImage(manga, -manga.width * 0.5, -manga.height * 0.5)
    pop()
  }

  // Compressed manga-ink football blasting off the boot!
  pos(cx - 20, cy - 30, -0.5, 0.76, 1.32)
  ell(0, 0, 96, 96, '#ffffff', '#0e0c14', 10)
  p('M-30 -26 L26 -30 L38 18 L0 44 L-38 16 Z', '#0e0c14')
  for (let k = 0; k < 12; k++) {
    const a = (k * TAU) / 12
    line(cos(a) * 112, sin(a) * 112, cos(a) * 195, sin(a) * 195, '#0e0c14', 6)
  }
  pop()
}

/** Shot 6: Explosive colored anime follow-through (7.458s - 8.208s) */
function drawLeoFollow(t, u) {
  const k = ease(u)
  const jolt = exp(-u * 6) * sin(t * 70) * 18
  drawGymBackdrop(-110 - 80 * k, jolt, 1.18 + 0.08 * k)
  goldenRays(t, 0.34)
  speedLines(540, 840, t, 85, '#fff3c4', 0.45 * (1 - u * 0.45), 200)

  const leo = imgs.arena_leo_cut
  if (leo) {
    pos(585 - 25 * k, 1140 + jolt, -0.08 - 0.1 * k, 1.56)
    g.drawImage(leo, -leo.width * 0.5, -leo.height * 0.5)
    pop()
  }

  // Blazing football rocketing upward toward top-left / goal!
  const bx = mix(360, 140, k)
  const by = mix(1180, 170, k)
  glow(bx, by, 230, 230, '#ffae38', 0.72)
  football(bx, by, mix(78, 48, k), -t * 30, -1.79, 440, 1.16, 0.86)

  if (u < 0.7) {
    const rr = 95 + u * 560
    g.save()
    g.globalAlpha = (1 - u / 0.7) * 0.75
    ell(360, 1220, rr, rr * 0.55, null, '#fff4cf', 14 * (1 - u))
    g.restore()
  }
}

/** Shot 7: Maya shocked close-up as ball streaks past (8.208s - 9.00s) */
function drawMayaShock(t, u) {
  drawGymBackdrop(-80, -30, 1.25)
  goldenRays(t, 0.26)
  speedLines(540, 740, t, 80, '#ffffff', 0.38, 280)

  const maya = imgs.maya_stance_cut || imgs.maya_ref_cut
  if (maya) {
    const k = ease(u * 2.5)
    const shake = exp(-u * 5) * sin(t * 60) * 14
    // maya_stance_cut is 652x736, face center around (336, 181) -> local (+10, -187)
    pos(520 + shake, 1240, -0.03 * k, 2.7)
    g.drawImage(maya, -maya.width * 0.5, -maya.height * 0.5)
    // Shock lines right beside Maya's temple (+65, -210)
    line(68, -215, 96, -234, '#ffffff', 3.5)
    line(74, -196, 106, -200, '#ffffff', 3.5)
    pop()
  }

  // Blazing blurred football rocketing right past her cheek!
  if (u < 0.88) {
    const bf = clamp((u - 0.04) / 0.65)
    const bx = mix(1180, -140, bf)
    const by = mix(820, 560, bf)
    football(bx, by, 78, -t * 32, 0.22, 480, 1.2, 0.85, true)
  }
}

/** Shot 8 & Shot 10: Leo portrait smug grin -> frozen horror (9.00-10.00, 11.458-12.25) */
function drawLeoPortrait(kind, t, u) {
  drawGymBackdrop(60, -30, 1.28)
  goldenRays(t, kind === 'smug' ? 0.38 : 0.14)

  const leo = imgs.leo_ref_cut
  const bob = kind === 'smug' ? sin(t * 7) * 5 : exp(-u * 6) * sin(t * 65) * 9
  if (leo) {
    // leo_ref_cut is 652x1496 -> center is (326, 748)
    // Eyes at (301, 224) & (343, 224) -> local (-25, -524) & (+17, -524)
    // Mouth at (322, 276) -> local (-4, -472)
    const sc = kind === 'smug' ? 2.6 + 0.08 * ease(u) : 2.65
    pos(550 + bob, 1980, 0, sc)
    g.drawImage(leo, -leo.width * 0.5, -leo.height * 0.5)

    if (kind === 'smug') {
      // Mask subtle neutral mouth line, then draw confident toothy anime grin at (-4, -472)
      ell(-4, -472, 24, 10, SKIN)
      p('M-22 -477 Q-4 -457 15 -478 Q-3 -469 -22 -477 Z', '#ffffff', ink, 2.2)
      glow(17, -524, 24, 24, '#fff8c4', 0.85 * sin(u * PI))
    } else {
      // Comical horror freeze: clean skin cover over original eyes/mouth, wide shocked sclera + tiny pupils + sweatdrop
      for (const ex of [-25, 17]) {
        ell(ex, -524, 17, 15, SKIN)
        ell(ex, -524, 12, 13, '#ffffff', ink, 2.3)
        ell(ex, -523, 2.8, 2.8, '#141018')
      }
      ell(-4, -472, 22, 14, SKIN)
      ell(-4, -470, 9, 12, '#4a1820', ink, 2.4)
      p('M38 -546 Q46 -528 40 -520 Q32 -522 38 -546 Z', '#8fd8ff', ink, 2)
    }
    pop()
  }

  if (kind === 'smug') {
    glow(780, 480, 300, 300, '#ffd875', 0.42 * sin(u * PI))
  } else {
    g.save()
    g.globalAlpha = 0.45
    for (let i = 0; i < 18; i++) {
      const lx = 110 + i * 50
      line(lx, 0, lx, 260 + (i % 3) * 85, '#1e283b', 4.5)
    }
    g.restore()
  }
}

/** Shot 9: Macro slow-mo suspense on the white goal crossbar (10.00s - 11.458s) */
function drawCrossbar(t, u) {
  // Shallow-DOF golden-hour sunset windows backdrop (NO second goal!)
  const bg = imgs.window_bokeh_bg || imgs.arena_wide
  if (bg) {
    const s = max(W / bg.width, H / bg.height) * (1.06 + 0.05 * u)
    g.drawImage(bg, (W - bg.width * s) * 0.5, (H - bg.height * s) * 0.5, bg.width * s, bg.height * s)
  }
  box(0, 0, W, H, 'rgba(38,20,10,0.14)')
  goldenRays(t, 0.45)

  const vib = exp(-u * 5.5) * sin(t * 52) * 14
  pos(0, vib)

  // Taut white futsal goal net strands hanging cleanly below crossbar
  g.save()
  for (let i = -4; i < 18; i++) {
    const x0 = i * 85
    const y0 = 1090 - x0 * 0.28
    line(x0, y0, x0 - 140, 1960, 'rgba(252,248,240,0.72)', 4.2)
    line(x0 - 200, y0 + 180 + i * 55, 1120, y0 + 80 + i * 55, 'rgba(252,248,240,0.58)', 3.8)
  }
  g.restore()

  // Crisp cylindrical white steel crossbar
  p('M-60 1120 L1140 780 L1140 875 L-60 1215 Z', grad(0, 860, 0, 1120, '#ffffff', '#e4dfd7', '#9f988f'), ink, 5)
  line(-60, 1134, 1140, 794, 'rgba(255,230,170,0.9)', 7)

  // Football hitting & teetering precariously on the top rim
  const hitU = clamp(u / 0.16)
  const dropY = mix(-320, 0, ease(hitU))
  const squash = u < 0.16 ? sin(hitU * PI) * 0.25 : 0
  const teeterX = sin(u * 14) * 28 * (1 - u * 0.4) + (u > 0.82 ? ease((u - 0.82) / 0.18) * 75 : 0)
  const teeterY = abs(sin(u * 14)) * -12 - (u > 0.82 ? ease((u - 0.82) / 0.18) * 85 : 0)
  const bx = 545 + teeterX
  const by = 822 + dropY + teeterY

  ell(bx, 938, 95 * (1 - squash * 0.3), 16, 'rgba(20,12,8,0.35)')
  football(bx, by, 132, u * 4.5 + sin(u * 14) * 0.45, null, 0, 1 + squash, 1 - squash)

  if (u < 0.24) {
    glow(545, 920, 260, 160, '#fff7cc', (1 - u / 0.24) * 0.75)
  }
  pop()
}

/** Shot 11: Wide rebound & Leo desperate goalkeeper dive (12.25s - 13.667s) */
function drawReboundDive(t, u) {
  const k = ease(u)
  drawGymBackdrop(-180 * k, 40 * k, 1.1)
  goldenRays(t, 0.24)
  speedLines(540, 960, t, 65, '#ffffff', 0.32, 300)

  // Football bouncing high off crossbar and dropping on the right!
  const bx = mix(340, 810, k)
  const by = 400 + 680 * k * k - 240 * sin(k * PI)
  football(bx, by, 60, t * 18, atan2(by - 400, bx - 340), 220)

  // Full-body Nano Banana Leo flipped & rotated horizontally in mid-air dive!
  const leo = imgs.arena_leo_cut
  if (leo) {
    const lx = mix(230, 620, k)
    const ly = mix(1190, 1080, sin(k * PI)) + 160 * k * k
    ell(lx, 1520, 260, 28, 'rgba(20,12,8,0.35)')
    pos(lx, ly, mix(0.62, 0.92, k), -1.36, 1.36)
    g.drawImage(leo, -leo.width * 0.5, -leo.height * 0.5)
    pop()
  }
}

/** Shot 13: Maya behind the futsal net giggling warmly (15.625s - 17.625s) */
function drawMayaGiggle(t, u) {
  drawGymBackdrop(70, -20, 1.25)
  goldenRays(t, 0.32)

  const maya = imgs.maya_ref_cut
  const laughBounce = sin(t * 16) * 7 * ease(min(1, u * 3))
  if (maya) {
    // maya_ref_cut is 652x1496 -> center (326, 748)
    // Eyes at (324, 294) & (368, 294) -> local (-2, -454) & (+42, -454)
    // Mouth at (346, 344) -> local (+20, -404)
    pos(495, 1840 + laughBounce, 0, 2.65)
    g.drawImage(maya, -maya.width * 0.5, -maya.height * 0.5)

    // Happy squinting anime laugh eyes (^ ^) + rosy cheek blush + joyful open smile!
    for (const ex of [-2, 42]) {
      ell(ex, -454, 22, 16, '#f6ccb2')
      l(`M${ex - 11} -451 Q${ex} -465 ${ex + 11} -451`, ink, 3.2)
      ell(ex + (ex < 10 ? -6 : 6), -432, 12, 6, 'rgba(245,105,100,0.48)')
    }
    ell(20, -404, 20, 11, '#f6ccb2')
    p('M8 -408 Q20 -391 32 -408 Q20 -403 8 -408 Z', '#d96e6e', ink, 2.2)
    pop()
  }

  // White futsal goal net in foreground/mid-level
  g.save()
  for (let x = -40; x < W + 60; x += 64) line(x, 1260, x, H, 'rgba(255,250,242,0.66)', 3.6)
  for (let y = 1280; y < H; y += 64) line(0, y, W, y, 'rgba(255,250,242,0.66)', 3.6)
  p('M0 1235 L1080 1235 L1080 1285 L0 1285 Z', grad(0, 1235, 0, 1285, '#ffffff', '#e6e0d6', '#a89f96'), ink, 4)
  g.restore()
}

module.exports = {
  drawFullPanel,
  drawGymBackdrop,
  drawLeoWindup,
  drawMangaImpact,
  drawLeoFollow,
  drawMayaShock,
  drawLeoPortrait,
  drawCrossbar,
  drawReboundDive,
  drawMayaGiggle,
}
