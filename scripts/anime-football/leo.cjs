'use strict'
const {
  W, H, g, imgs, ink, cream, warmGold,
  pos, pop, p, l, ell, box, line, grad, glow,
  goldenRays, speedLines, football, rnd, clamp, ease, mix,
  sin, cos, PI, TAU, atan2, hypot, abs, max, min, pow, exp, sqrt, floor, round,
} = require('./ink.cjs')

// Palette sampled directly from master_cast.jpg
const LEO_HOODIE = '#2967c9'
const LEO_HOODIE_SH = '#174088'
const LEO_HOODIE_HI = '#6ca7ff'
const LEO_PANTS = '#2b2d36'
const LEO_PANTS_SH = '#181a22'
const SKIN = '#f3bf96'
const SKIN_SH = '#cc8a63'
const HAIR = '#1f191d'
const HAIR_HI = '#4e3c42'
const SHOE = '#eceae6'
const SHOE_SH = '#b6b0a8'

/**
 * Draw a golden-hour indoor gym background from gym_goal_bg or a seamless vertical extension
 * of a 672x768 RIFE panel so the 1080x1920 frame is filled edge-to-edge with zero letterbox bars.
 */
function drawFullPanel(im, zoom = 1.0, panX = 0, panY = 0) {
  const scale = (W / im.width) * zoom
  const dw = im.width * scale
  const dh = im.height * scale
  const dx = (W - dw) * 0.5 + panX
  const dy = (H - dh) * 0.5 + panY

  // Top gym ceiling/window fill from top strip stretched/mirrored softly
  const topH = max(0, ceilPos(dy))
  if (topH > 0) {
    g.save()
    g.translate(dx, dy)
    g.scale(1, -1)
    g.drawImage(im, 0, 0, im.width, im.height * 0.28, 0, 0, dw, topH + 30)
    g.restore()
    const tg = grad(0, 0, 0, topH + 20, 'rgba(58,48,42,0.55)', 'rgba(255,212,140,0.08)', 'rgba(255,212,140,0)')
    box(0, 0, W, topH + 20, tg)
  }

  // Bottom reflective wooden court extension from bottom strip mirrored
  const botStart = dy + dh
  if (botStart < H) {
    const botH = H - botStart
    g.save()
    g.translate(dx, botStart + botH)
    g.scale(1, -1)
    g.drawImage(im, 0, im.height * 0.72, im.width, im.height * 0.28, 0, 0, dw, botH + 30)
    g.restore()
    const bgGrad = grad(0, botStart - 10, 0, H, 'rgba(218,144,62,0)', 'rgba(196,120,46,0.22)', 'rgba(92,50,24,0.45)')
    box(0, botStart - 10, W, botH + 10, bgGrad)
  }

  g.drawImage(im, dx, dy, dw, dh)
}
function ceilPos(v) { return v > 0 ? Math.ceil(v) : 0 }

/** Draw sunlit gym backdrop cleanly scaled to 1080x1920. */
function drawGymBackdrop(panX = 0, panY = 0, zoom = 1.05) {
  const bg = imgs.gym_goal_bg || imgs.arena_wide
  if (!bg) {
    box(0, 0, W, H, grad(0, 0, 0, H, '#3d3632', '#9d6b43', '#cf8642', '#7e4822'))
    return
  }
  const s = max(W / bg.width, H / bg.height) * zoom
  const dw = bg.width * s, dh = bg.height * s
  g.drawImage(bg, (W - dw) * 0.5 + panX, (H - dh) * 0.5 + panY, dw, dh)
}

/** Articulated cel-shaded leg for Leo */
function drawLeoLeg(hx, hy, kx, ky, ax, ay, footAng, back = false) {
  const col = back ? LEO_PANTS_SH : LEO_PANTS
  const ang1 = atan2(ky - hy, kx - hx) - PI / 2
  const len1 = hypot(kx - hx, ky - hy)
  pos(hx, hy, ang1)
  p(`M-44 -10 Q-48 ${len1 * 0.5} -34 ${len1 + 10} L34 ${len1 + 10} Q48 ${len1 * 0.5} 44 -10 Z`, col, ink, 3.5)
  p(`M-40 4 L-22 ${len1 * 0.5} L-30 ${len1 + 6} L-38 ${len1 + 6} Z`, LEO_PANTS_SH)
  pop()

  const ang2 = atan2(ay - ky, ax - kx) - PI / 2
  const len2 = hypot(ax - kx, ay - ky)
  pos(kx, ky, ang2)
  p(`M-34 -8 Q-36 ${len2 * 0.5} -22 ${len2 + 8} L22 ${len2 + 8} Q36 ${len2 * 0.5} 34 -8 Z`, col, ink, 3.5)
  if (!back) l(`M24 10 L18 ${len2 - 12}`, '#575b6d', 2.2)
  pop()

  // White indoor football sneaker
  pos(ax, ay, footAng)
  p('M-28 -18 L24 -16 Q38 -6 66 2 Q82 12 78 28 L-28 30 Q-38 14 -28 -18 Z', SHOE, ink, 3.5)
  p('M-30 16 L78 14 L76 28 L-28 29 Z', SHOE_SH, ink, 2)
  l('M16 -10 L48 4 M20 -2 L52 10', '#928c84', 2)
  pop()
}

/** Articulated cel-shaded arm for Leo */
function drawLeoArm(sx, sy, ex, ey, wx, wy, back = false) {
  const col = back ? LEO_HOODIE_SH : LEO_HOODIE
  const a1 = atan2(ey - sy, ex - sx) - PI / 2
  const l1 = hypot(ex - sx, ey - sy)
  pos(sx, sy, a1)
  p(`M-34 -8 Q-42 ${l1 * 0.5} -28 ${l1 + 8} L28 ${l1 + 8} Q40 ${l1 * 0.5} 34 -8 Z`, col, ink, 3.5)
  if (!back) p(`M18 0 L28 ${l1} L12 ${l1} L8 6 Z`, LEO_HOODIE_HI)
  pop()

  const a2 = atan2(wy - ey, wx - ex) - PI / 2
  const l2 = hypot(wx - ex, wy - ey)
  pos(ex, ey, a2)
  p(`M-28 -6 Q-32 ${l2 * 0.5} -22 ${l2} L22 ${l2} Q30 ${l2 * 0.5} 28 -6 Z`, col, ink, 3.5)
  pop()

  // Hand
  pos(wx, wy, a2)
  ell(0, 14, 22, 24, SKIN, ink, 3)
  ell(-6, 16, 10, 14, SKIN_SH)
  pop()
}

/** Leo cel-shaded head matching master_cast.jpg */
function drawLeoHead(x, y, ang, expr = 'fierce', t = 0) {
  pos(x, y, ang)
  // Neck
  p('M-22 25 L22 25 L26 68 L-26 68 Z', SKIN_SH, ink, 3)
  // Face jaw
  p('M-54 -48 Q-58 24 -26 50 Q0 62 28 48 Q56 24 54 -48 Z', SKIN, ink, 3.5)
  p('M-52 -20 Q-48 28 -18 48 L-28 50 Q-54 24 -52 -20 Z', SKIN_SH)

  // Eyes
  const fierce = expr === 'fierce' || expr === 'dive'
  for (const s of [-1, 1]) {
    pos(s * 23, -6)
    const eyeH = expr === 'panic' ? 14 : fierce ? 9 : 11
    p(`M${-14 * s} -4 Q0 ${-eyeH} ${14 * s} -2 Q0 ${eyeH * 0.75} ${-14 * s} -4 Z`, '#ffffff', ink, 2.6)
    const px = expr === 'panic' ? 0 : s * 2
    const ir = expr === 'panic' ? 4.5 : 7.2
    ell(px, -2, ir, ir * 1.1, '#221a1e')
    ell(px - 2.5, -4.5, 2.4, 2.4, '#ffffff')
    // Eyebrow
    const bAng = fierce ? s * 0.25 : expr === 'panic' ? -s * 0.22 : s * 0.08
    pos(0, fierce ? -17 : -22, bAng)
    p('M-16 -3 Q0 -7 16 -2 L14 3 Q0 -2 -15 2 Z', HAIR)
    pop()
    pop()
  }
  // Nose & mouth
  l('M-2 2 L3 14 L-3 16', SKIN_SH, 2.4)
  if (fierce) {
    p('M-18 26 Q0 22 18 27 L16 36 Q0 34 -16 36 Z', '#ffffff', ink, 2.4)
    line(-14, 31, 14, 31, ink, 1.5)
  } else if (expr === 'panic') {
    ell(0, 32, 11, 13, '#5a1e24', ink, 2.6)
  } else {
    l('M-15 27 Q0 38 18 25', ink, 2.8)
  }

  // Messy wavy dark hair
  const w = sin(t * 9) * 5
  p(
    `M-62 -24 Q-74 -64 -42 -84 Q-12 -102 22 -88 Q62 -76 64 -26 ` +
    `Q54 -48 36 -42 Q26 -62 4 -44 Q-18 -64 -34 -38 Q-50 -46 -62 -24 Z`,
    HAIR, ink, 3.5
  )
  // Bang locks + wind spikes
  p(`M-44 -56 L-64 ${-14 + w} L-36 -32 L-22 ${-4 + w * 0.6} L-8 -34 L12 ${-6 + w * 0.5} L24 -36 L52 ${-12 - w} L46 -56 Z`, HAIR, ink, 2.5)
  p('M-34 -76 Q0 -88 32 -70 L18 -62 Q0 -74 -22 -64 Z', HAIR_HI)
  pop()
}

/** Shot 4: Leo planting foot and winding up power strike (6.08s - 7.33s) */
function drawLeoWindup(t, u) {
  drawGymBackdrop(-80 * u, 0, 1.12 + 0.08 * u)
  goldenRays(t, 0.25)

  const k = ease(u)
  const shakeX = u > 0.7 ? sin(t * 58) * 6 * (u - 0.7) : 0
  const shakeY = u > 0.7 ? cos(t * 52) * 5 * (u - 0.7) : 0
  pos(510 + shakeX, 1180 + shakeY, -0.08 * k, 1.38)

  // Shadow on wooden court
  ell(0, 315, 195, 28, 'rgba(20,12,8,0.42)')

  // Back planted left leg
  drawLeoLeg(-36, 30, -90, 165, -130, 305, -0.15, true)
  // Kicking right leg pulling far back!
  const kickAng = mix(0.2, -0.95, k)
  const kx = 40 - sin(kickAng) * 145
  const ky = 30 + cos(kickAng) * 135
  const ax = kx - sin(kickAng - 0.65) * 145
  const ay = ky + cos(kickAng - 0.65) * 135
  drawLeoLeg(34, 30, kx, ky, ax, ay, kickAng - 0.4, false)

  // Cobalt hoodie torso leaning into windup
  pos(0, 20, -0.18 * k)
  p('M-78 -195 Q0 -215 78 -195 L90 25 Q0 46 -88 25 Z', LEO_HOODIE, ink, 4)
  p('M-74 -185 L-22 -140 L-44 -40 L-82 22 Z', LEO_HOODIE_SH)
  p('M48 -188 L76 -185 L85 18 L52 10 Z', LEO_HOODIE_HI)
  // Hood collar & drawstrings
  p('M-64 -202 Q0 -168 64 -202 Q48 -230 0 -224 Q-48 -230 -64 -202 Z', LEO_HOODIE_SH, ink, 3.2)
  l(`M-16 -175 Q-24 -120 ${-28 - 10 * sin(t * 14)} -92`, '#dce8ff', 4)
  l(`M16 -175 Q22 -120 ${16 - 10 * cos(t * 12)} -95`, '#dce8ff', 4)
  pop()

  // Arms flung wide for balance
  drawLeoArm(-70, -155, -165, -95, -245, -135, true)
  drawLeoArm(68, -150, 165, -80, 235, -35, false)

  drawLeoHead(-12, -252, 0.12 - 0.1 * k, 'fierce', t)
  pop()

  // Football on the court ready to be obliterated
  const bx = 560, by = 1585
  ell(bx, by + 62, 74, 18, 'rgba(20,12,8,0.4)')
  football(bx, by, 68, t * 2.5)

  if (u > 0.65) {
    speedLines(560, 1500, t, 55, '#ffe7a6', (u - 0.65) * 1.4, 240)
  }
}

/** Shot 5: 3-frame PURE BLACK & WHITE MANGA INK IMPACT FLASH (7.333s - 7.458s) */
function drawMangaImpact(u, n) {
  box(0, 0, W, H, '#ffffff')
  const cx = 565, cy = 1120

  // Dense radial manga speed lines
  for (let i = 0; i < 160; i++) {
    const [a, b, c] = rnd[i % rnd.length]
    const ang = a * TAU + n * 0.08
    const r0 = 130 + b * 170
    const r1 = 1100 + c * 400
    const w = 3 + c * 15
    p(
      `M${cx + cos(ang) * r0} ${cy + sin(ang) * r0} ` +
      `L${cx + cos(ang - 0.012 * w) * r1} ${cy + sin(ang - 0.012 * w) * r1} ` +
      `L${cx + cos(ang + 0.012 * w) * r1} ${cy + sin(ang + 0.012 * w) * r1} Z`,
      '#0e0c14'
    )
  }

  // White jagged impact star burst at boot-ball collision
  let burst = ''
  for (let i = 0; i < 28; i++) {
    const ang = (i * TAU) / 28
    const rr = i % 2 === 0 ? 480 + 90 * sin(n * 3 + i) : 175
    burst += (i === 0 ? 'M' : 'L') + (cx + cos(ang) * rr).toFixed(1) + ' ' + (cy + sin(ang) * rr).toFixed(1)
  }
  p(burst + 'Z', '#ffffff', '#0e0c14', 8)

  // Stark B&W ink Leo kicking silhouette + hatching
  pos(440, 960, -0.28, 1.48)
  p('M-90 -240 L70 -220 L110 20 L-60 40 Z', '#0e0c14')
  p('M-55 -220 L40 -205 L55 -60 L-35 -55 Z', '#ffffff')
  // Ink fold hatching
  for (let j = 0; j < 9; j++) line(-45, -190 + j * 18, 35, -170 + j * 18, '#0e0c14', 4)
  // Kicking leg blasting into ball center
  p('M15 0 L155 65 L125 140 L-25 55 Z', '#0e0c14')
  p('M120 75 L220 105 L195 160 L95 120 Z', '#ffffff', '#0e0c14', 7)
  // Manga head
  ell(-15, -310, 62, 72, '#ffffff', '#0e0c14', 7)
  p('M-78 -330 Q0 -420 72 -325 L48 -305 L10 -335 L-35 -295 Z', '#0e0c14')
  pop()

  // Compressed manga-ink football right at the impact focal point!
  pos(cx + 85, cy - 30, -0.45, 0.72, 1.32)
  ell(0, 0, 92, 92, '#ffffff', '#0e0c14', 9)
  p('M-28 -25 L26 -30 L38 18 L0 42 L-36 16 Z', '#0e0c14')
  for (let k = 0; k < 12; k++) {
    const a = k * TAU / 12
    line(cos(a) * 105, sin(a) * 105, cos(a) * 185, sin(a) * 185, '#0e0c14', 6)
  }
  pop()
}

/** Shot 6: Explosive colored anime follow-through (7.458s - 8.208s) */
function drawLeoFollow(t, u) {
  const k = ease(u)
  const jolt = exp(-u * 6) * sin(t * 70) * 18
  drawGymBackdrop(-120 - 60 * k, jolt, 1.18)
  goldenRays(t, 0.34)
  speedLines(540, 860, t, 85, '#fff3c4', 0.48 * (1 - u * 0.5), 180)

  // Leo leaned dynamically backward in full follow-through kick
  pos(470 - 30 * k, 1270 + jolt, -0.35 - 0.12 * k, 1.42)
  ell(0, 290, 210, 26, 'rgba(20,12,8,0.4)')
  drawLeoLeg(-30, 30, -90, 160, -140, 290, -0.1, true)
  drawLeoLeg(35, 20, 155, -80, 235, -195, -0.85, false)
  pos(0, 10, -0.25)
  p('M-80 -195 Q0 -215 80 -195 L88 25 Q0 45 -86 25 Z', LEO_HOODIE, ink, 4)
  p('M-74 -180 L-20 -130 L-42 -30 L-80 20 Z', LEO_HOODIE_SH)
  pop()
  drawLeoArm(-65, -155, -170, -135, -245, -180, true)
  drawLeoArm(68, -150, 160, -195, 215, -255, false)
  drawLeoHead(-20, -255, -0.18, 'fierce', t)
  pop()

  // Blazing football rocketing upward toward top-right!
  const bx = mix(640, 920, k)
  const by = mix(980, 160, k)
  glow(bx, by, 210, 210, '#ffae38', 0.7)
  football(bx, by, mix(72, 46, k), -t * 28, -1.12, 420, 1.15, 0.88)

  // Shockwave ring expanding at strike origin
  if (u < 0.7) {
    const rr = 90 + u * 540
    g.save()
    g.globalAlpha = (1 - u / 0.7) * 0.75
    ell(620, 1040, rr, rr * 0.55, null, '#fff4cf', 14 * (1 - u))
    g.restore()
  }
}

/** Shot 7: Maya shocked close-up as ball streaks past (8.208s - 9.00s) */
function drawMayaShock(t, u) {
  drawGymBackdrop(-90, -40, 1.25)
  goldenRays(t, 0.25)
  speedLines(540, 760, t, 75, '#ffffff', 0.35, 280)

  const maya = imgs.maya_stance_cut || imgs.maya_ref_cut
  if (maya) {
    const k = ease(u * 2.5)
    const shake = exp(-u * 5) * sin(t * 60) * 14
    // Tight portrait crop on Maya upper torso & face
    pos(510 + shake, 1140, -0.04 * k, 2.35)
    g.drawImage(maya, -maya.width * 0.5, -maya.height * 0.42)
    // Shocked anime sweatdrop & wind-hair streaks overlay
    g.save()
    l('M-52 -150 Q-95 -125 -112 -90 M-48 -135 Q-90 -105 -118 -72', '#261e24', 3.5)
    // Little anime shock lines near temple
    line(62, -160, 88, -176, '#ffffff', 4)
    line(68, -142, 98, -146, '#ffffff', 4)
    g.restore()
    pop()
  }

  // Blazing blurred football rocketing right past her cheek!
  if (u < 0.85) {
    const bf = clamp((u - 0.05) / 0.65)
    const bx = mix(1180, -140, bf)
    const by = mix(860, 580, bf)
    football(bx, by, 76, -t * 32, 0.22, 460, 1.2, 0.85, true)
  }
}

/** Shot 8 & Shot 10: Leo portrait smug grin -> frozen horror (9.00-10.00, 11.458-12.25) */
function drawLeoPortrait(kind, t, u) {
  drawGymBackdrop(60, -30, 1.28)
  goldenRays(t, kind === 'smug' ? 0.36 : 0.14)

  const leo = imgs.leo_ref_cut
  const k = ease(min(1, u * 3))
  const bob = kind === 'smug' ? sin(t * 7) * 6 : exp(-u * 6) * sin(t * 65) * 10
  if (leo) {
    // Tight portrait crop on Leo's upper body & head
    pos(540 + bob, 1490, 0, 2.55)
    g.drawImage(leo, -leo.width * 0.5, -leo.height * 0.45)

    // Expression overlay right over Leo's face region (relative to scaled leo_ref_cut)
    // Note: leo_ref_cut is 652x1496; face sits around x=0, y=-540 in image-local coords
    pos(-2, -535)
    if (kind === 'smug') {
      // Confident cocky grin & gleaming anime glint!
      p('M-22 24 Q0 42 26 22 Q10 34 -22 24 Z', '#ffffff', ink, 2.4)
      glow(24, -18, 22, 22, '#fff7c2', 0.85 * sin(u * PI))
    } else {
      // Comical horror freeze: wide white sclera, tiny shrinking pupils, open stunned mouth, sweatdrop!
      for (const s of [-1, 1]) {
        ell(s * 17, -14, 10, 11, '#ffffff', ink, 2.2)
        ell(s * 17, -13, 2.6, 2.6, '#141018')
      }
      ell(0, 31, 9, 12, '#4a1820', ink, 2.4)
      // Blue anime sweatdrop on temple
      p('M38 -36 Q46 -18 40 -10 Q32 -12 38 -36 Z', '#8fd8ff', ink, 2)
    }
    pop()

    if (kind === 'smug') {
      // Rising clenched fist beside shoulder!
      const fy = mix(140, -140, ease(min(1, u * 2.4)))
      pos(125, fy, -0.15)
      p('M-34 220 L-22 10 L36 14 L26 220 Z', LEO_HOODIE, ink, 3.2)
      p('M-26 -24 Q0 -40 28 -22 L32 16 Q0 24 -28 14 Z', SKIN, ink, 3)
      l('M-16 -12 L-16 6 M-2 -14 L-2 8 M12 -12 L12 6', SKIN_SH, 2.2)
      pop()
    }
    pop()
  }

  if (kind === 'smug') {
    glow(780, 520, 260, 260, '#ffd875', 0.45 * sin(u * PI))
  } else {
    // Vertical comedic dread lines at top of frame
    g.save()
    g.globalAlpha = 0.48
    for (let i = 0; i < 18; i++) {
      const lx = 120 + i * 50
      line(lx, 0, lx, 280 + (i % 3) * 90, '#1e283b', 4)
    }
    g.restore()
  }
}

/** Shot 9: Macro slow-mo suspense on the white goal crossbar (10.00s - 11.458s) */
function drawCrossbar(t, u) {
  // Golden-hour gym window backdrop softly out-of-focus
  drawGymBackdrop(40, -240, 1.4)
  box(0, 0, W, H, 'rgba(42,22,12,0.16)')
  goldenRays(t, 0.42)

  // Macro diagonal white steel futsal crossbar + taut net mesh
  const vib = exp(-u * 5.5) * sin(t * 52) * 14
  pos(0, vib)

  // Goal net strands hanging diagonally down-left
  g.save()
  g.strokeStyle = 'rgba(248,242,232,0.72)'
  g.lineWidth = 4.2
  for (let i = -4; i < 18; i++) {
    const x0 = i * 85
    const y0 = 1090 - x0 * 0.28
    line(x0, y0, x0 - 140, 1960, 'rgba(248,242,232,0.68)', 4)
    line(x0 - 200, y0 + 180 + i * 55, 1120, y0 + 80 + i * 55, 'rgba(248,242,232,0.55)', 3.5)
  }
  g.restore()

  // Thick cylindrical white metal crossbar stretching across frame at ~-16 deg slope
  const barPath = 'M-60 1120 L1140 780 L1140 875 L-60 1215 Z'
  p(barPath, grad(0, 860, 0, 1120, '#ffffff', '#e4dfd7', '#9f988f'), ink, 5)
  line(-60, 1134, 1140, 794, 'rgba(255,230,170,0.9)', 7)

  // Spinning, squashing, teetering football on the crossbar rim!
  // 0.0 -> 0.14: slams onto crossbar & squashes; 0.14 -> 0.85: wobbles precariously on top; 0.85 -> 1.0: tips toward Leo!
  const hitU = clamp(u / 0.16)
  const dropY = mix(-320, 0, ease(hitU))
  const squash = u < 0.16 ? sin(hitU * PI) * 0.25 : 0
  const teeterX = sin(u * 14) * 28 * (1 - u * 0.4) + (u > 0.82 ? ease((u - 0.82) / 0.18) * 75 : 0)
  const teeterY = abs(sin(u * 14)) * -12 - (u > 0.82 ? ease((u - 0.82) / 0.18) * 85 : 0)
  const bx = 545 + teeterX
  const by = 822 + dropY + teeterY

  // Contact shadow on crossbar top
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
  speedLines(540, 960, t, 60, '#ffffff', 0.28, 300)

  // Football bouncing back high & dropping rapidly on the right!
  const bx = mix(340, 790, k)
  const by = 420 + 680 * k * k - 240 * sin(k * PI)
  football(bx, by, 58, t * 18, atan2(by - 420, bx - 340), 210)

  // Leo launching horizontally in full-stretch dive toward the right!
  const lx = mix(220, 620, k)
  const ly = mix(1280, 1190, sin(k * PI)) + 260 * k * k
  ell(lx, 1560, 260, 26, 'rgba(20,12,8,0.35)')

  pos(lx, ly, mix(0.95, 1.48, k), 1.32)
  drawLeoLeg(-30, 30, -25, 150, -35, 275, 0.35, true)
  drawLeoLeg(25, 25, 45, 145, 55, 270, 0.45, false)
  p('M-74 -190 Q0 -210 74 -190 L82 28 Q0 46 -80 28 Z', LEO_HOODIE, ink, 4)
  p('M-70 -180 L-22 -135 L-38 -30 L-76 20 Z', LEO_HOODIE_SH)
  drawLeoArm(-60, -155, -55, -260, -45, -355, true)
  drawLeoArm(60, -155, 65, -270, 55, -370, false)
  drawLeoHead(0, -245, -0.35, 'dive', t)
  pop()
}

/** Shot 13: Maya behind the futsal net giggling with hands over mouth (15.625s - 17.625s) */
function drawMayaGiggle(t, u) {
  drawGymBackdrop(80, -30, 1.24)
  goldenRays(t, 0.32)

  const maya = imgs.maya_stance_cut || imgs.maya_ref_cut
  const laughBounce = sin(t * 16) * 8 * ease(min(1, u * 3))
  if (maya) {
    pos(540, 1340 + laughBounce, 0, 2.25)
    g.drawImage(maya, -maya.width * 0.5, -maya.height * 0.45)

    // Happy squinting anime laugh eyes (^ ^) + warm rosy blush + hands raised over mouth!
    pos(0, -540)
    for (const s of [-1, 1]) {
      // Soft skin cover over serious eyes, then happy curved ^ ^ arcs
      ell(s * 17, -10, 14, 10, '#f7cbb2')
      l(`M${s * 17 - 10} -8 Q${s * 17} -20 ${s * 17 + 10} -8`, ink, 3.2)
      ell(s * 22, 6, 12, 6, 'rgba(245,110,105,0.45)')
    }
    pop()

    // Cream cable-knit sweater sleeves & hands covering her mouth!
    const raise = ease(min(1, u * 3.5))
    const hy = mix(110, -495, raise)
    for (const s of [-1, 1]) {
      pos(s * 42, hy, s * -0.25)
      p(`M${-36 * s} 260 L${-18 * s} 18 L${28 * s} 12 L${40 * s} 260 Z`, '#ede2d0', ink, 3.2)
      ell(0, 0, 26, 22, '#f7cbb2', ink, 2.8)
      pop()
    }
    pop()
  }

  // White futsal goal net in foreground/mid-level (matching DhgZospomSr!)
  g.save()
  g.strokeStyle = 'rgba(255,250,242,0.72)'
  g.lineWidth = 4
  for (let x = -40; x < W + 60; x += 64) line(x, 1260, x, H, 'rgba(255,250,242,0.65)', 3.5)
  for (let y = 1280; y < H; y += 64) line(0, y, W, y, 'rgba(255,250,242,0.65)', 3.5)
  p('M0 1235 L1080 1235 L1080 1285 L0 1285 Z', grad(0, 1235, 0, 1285, '#ffffff', '#e6e0d6', '#a89f96'), ink, 4)
  pop()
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
