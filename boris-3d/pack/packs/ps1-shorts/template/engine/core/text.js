// 2D overlay text at INTERNAL resolution. The composite shader thresholds alpha at 0.5 so
// canvas anti-aliasing disappears and glyphs come out as hard pixels, like PS1 bitmap fonts.
export const FONTS = {
  vt: 'VT323',            // tall terminal font. Best for captions & body text. Use sizes 16/20/24/32.
  px: 'Silkscreen',       // tiny caps pixel font. Labels/HUD. Sizes 8/16.
  arcade: 'Press Start 2P', // chunky 8x8. Titles only. Sizes 8/16.
  serif: 'Times New Roman', // "3:00 a.m." style timestamp / diegetic captions.
};

export async function loadFonts(base = '/node_modules/@fontsource') {
  const list = [
    ['VT323', `${base}/vt323/files/vt323-latin-400-normal.woff2`],
    ['Silkscreen', `${base}/silkscreen/files/silkscreen-latin-400-normal.woff2`],
    ['Press Start 2P', `${base}/press-start-2p/files/press-start-2p-latin-400-normal.woff2`],
  ];
  for (const [name, url] of list) { const f = new FontFace(name, `url(${url})`); await f.load(); document.fonts.add(f); }
  await document.fonts.ready;
}

/** Word-wrap into lines that fit maxW. */
export function wrap(ctx, text, maxW) {
  const words = text.split(/\s+/); const lines = []; let cur = '';
  for (const w of words) { const t = cur ? cur + ' ' + w : w; if (ctx.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; }
  if (cur) lines.push(cur); return lines;
}

/**
 * drawText(ctx, text, x, y, opts)
 * opts: font(key|css family), size, color, shadow (color|null), outline (color|null), align, baseline, maxW, lineH, alpha
 * Returns {w,h,lines}.
 */
export function drawText(ctx, text, x, y, o = {}) {
  const fam = FONTS[o.font || 'vt'] || o.font; const size = o.size || 16;
  ctx.save(); ctx.font = `${o.weight || ''} ${size}px "${fam}"`; ctx.textAlign = o.align || 'left'; ctx.textBaseline = o.baseline || 'top';
  if (o.spacing) ctx.letterSpacing = `${o.spacing}px`;
  const lines = o.maxW ? wrap(ctx, text, o.maxW) : String(text).split('\n'); const lh = o.lineH || Math.round(size * 0.95);
  let w = 0;
  lines.forEach((ln, i) => {
    const yy = Math.round(y + i * lh), xx = Math.round(x); w = Math.max(w, ctx.measureText(ln).width);
    if (o.outline) { ctx.fillStyle = o.outline; for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, 1], [-1, 1], [1, -1]]) ctx.fillText(ln, xx + dx, yy + dy); }
    if (o.shadow) { ctx.fillStyle = o.shadow; ctx.fillText(ln, xx + 1, yy + 1); if (size >= 24) ctx.fillText(ln, xx + 2, yy + 2); }
    ctx.fillStyle = o.color || '#fff'; ctx.fillText(ln, xx, yy);
  });
  ctx.restore();
  return { w, h: lines.length * lh, lines };
}

/**
 * Callout: label anchored to a 3D point with a 1px leader line. Returns false if the anchor is
 * behind the camera or off-screen (caller should not promise it). o: {dx,dy,size,color,line,appear(0..1)}
 */
export function callout(ctx, cam, world, label, W, H, o = {}) {
  const v = world.clone().project(cam);
  if (v.z > 1 || v.z < -1) return false;
  const x = (v.x * 0.5 + 0.5) * W, y = (0.5 - v.y * 0.5) * H;
  if (x < 0 || x > W || y < 0 || y > H) return false;
  const a = o.appear ?? 1; if (a <= 0) return true;
  const dx = o.dx ?? 30, dy = o.dy ?? -30; const lx = x + dx * Math.min(1, a * 2), ly = y + dy * Math.min(1, a * 2);
  ctx.save(); ctx.strokeStyle = o.line || '#ffe14a'; ctx.lineWidth = 1;
  ctx.fillStyle = o.line || '#ffe14a'; ctx.fillRect(Math.round(x) - 1, Math.round(y) - 1, 3, 3);
  // stepped leader (pixel-crisp): draw with 1px rects
  const steps = Math.max(Math.abs(lx - x), Math.abs(ly - y)) | 0;
  for (let i = 0; i <= steps; i++) ctx.fillRect(Math.round(x + (lx - x) * i / steps), Math.round(y + (ly - y) * i / steps), 1, 1);
  ctx.restore();
  if (a > 0.5) {
    const txt = label.slice(0, Math.ceil(label.length * Math.min(1, (a - 0.5) * 8))); // fast type-on: labels must be readable even in short VO-timed shots
    drawText(ctx, txt, lx + (dx >= 0 ? 3 : -3), ly - (o.size || 16) + 3, { size: o.size || 16, color: o.color || '#fff', outline: '#000', align: dx >= 0 ? 'left' : 'right' });
  }
  return true;
}

/**
 * v2 captions (docs/VISUAL_STANDARD.md §6): small, yellow, lowercase phrase of 1-4 words centred at 0.665 H,
 * crisp black outline, no box, no per-word highlight. Groups come from makeCaptions(words,{maxWords:4,maxChars:20}).
 */
export function captionsShort(ctx, groups, t, W, H, o = {}) {
  const i = groups.findIndex((g, k) => t >= g.t0 - 0.03 && t < (groups[k + 1] ? groups[k + 1].t0 - 0.03 : g.t1 + 0.35));
  if (i < 0) return;
  const g = groups[i]; const txt = g.words.map((w) => w.w).join(' ').replace(/[.,!?;:"“”]+/g, (m) => (/[?!]/.test(m) ? m.replace(/[^?!]/g, '') : '')).toLowerCase();
  const size = o.size || Math.round(W * 0.042), y = Math.round(H * (o.y ?? 0.665));
  ctx.save(); ctx.font = `bold ${size}px Arial, Helvetica, sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const x = Math.round(W / 2);
  ctx.fillStyle = '#000'; for (const [dx, dy] of [[-2, 0], [2, 0], [0, -2], [0, 2], [-1, -1], [1, 1], [-1, 1], [1, -1], [2, 2], [3, 3]]) ctx.fillText(txt, x + dx, y + dy);
  ctx.fillStyle = o.color || '#ffe52a'; ctx.fillText(txt, x, y);
  ctx.restore();
}

/** Big chunky overlay word/number ("124 DAYS") with thick outline + drop shadow; pops in with overshoot. */
export function bigText(ctx, str, x, y, { size = 64, color = '#6aff3a', appear = 1, rot = 0, outline = '#101010' } = {}) {
  if (appear <= 0) return; const s = appear < 1 ? 0.6 + 0.55 * Math.sin(appear * Math.PI * 0.75) / Math.sin(Math.PI * 0.75) : 1;
  // auto-fit (F-055): the pop-in scale PEAKS at 0.6 + 0.55/sin(0.75pi) ~= 1.38 mid-animation (not the 1.15 it settles
  // through at appear=1), so fit the string at that peak or wide overlays clip the frame edge on their first frames
  const PEAK = 0.6 + 0.55 / Math.sin(Math.PI * 0.75);
  ctx.font = `900 ${size}px "Arial Black", Impact, sans-serif`;
  const half = Math.min(x, ctx.canvas.width - x) * 0.96, need = (ctx.measureText(str).width + Math.max(4, size / 9)) * PEAK / 2;
  if (need > half) size = Math.floor(size * half / need);
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.font = `900 ${size}px "Arial Black", Impact, sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(0,0,0,0.9)'; ctx.fillText(str, 4, 5);
  ctx.lineJoin = 'round'; ctx.lineWidth = Math.max(4, size / 9); ctx.strokeStyle = outline; ctx.strokeText(str, 0, 0);
  ctx.fillStyle = color; ctx.fillText(str, 0, 0);
  ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.fillRect(-ctx.measureText(str).width / 2, -size * 0.32, ctx.measureText(str).width, size * 0.08);
  ctx.restore();
}

/** Typewriter reveal helper: chars visible for text starting at t0 at cps chars/sec. */
export function typed(str, t, t0, cps = 28) { return str.slice(0, Math.max(0, Math.floor((t - t0) * cps))); }

/** Solid box behind text (hard-edged). */
export function panel(ctx, x, y, w, h, { fill = 'rgba(0,0,0,1)', border = null } = {}) {
  ctx.save(); ctx.fillStyle = fill; ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
  if (border) { ctx.fillStyle = border; ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), 1); ctx.fillRect(Math.round(x), Math.round(y + h - 1), Math.round(w), 1); ctx.fillRect(Math.round(x), Math.round(y), 1, Math.round(h)); ctx.fillRect(Math.round(x + w - 1), Math.round(y), 1, Math.round(h)); }
  ctx.restore();
}

/**
 * Word-synced captions from whisper words [{w,t0,t1}].
 * Groups words into short phrases (maxWords / pause-split), shows the active phrase, highlights the spoken word.
 */
export function makeCaptions(words, { maxWords = 4, maxChars = 22, pause = 0.35 } = {}) {
  const groups = []; let cur = [];
  for (let i = 0; i < words.length; i++) {
    const w = words[i], prev = words[i - 1];
    const text = cur.map((x) => x.w).join(' ');
    const brk = cur.length && (cur.length >= maxWords || (text + ' ' + w.w).length > maxChars || (prev && w.t0 - prev.t1 > pause) || /[.!?]$/.test(prev?.w || ''));
    if (brk) { groups.push(cur); cur = []; }
    cur.push(w);
  }
  if (cur.length) groups.push(cur);
  return groups.map((g) => ({ words: g, t0: g[0].t0, t1: g[g.length - 1].t1 }));
}

export function drawCaptions(ctx, groups, t, W, H, o = {}) {
  const g = groups.find((x, i) => t >= x.t0 - 0.05 && t < (groups[i + 1] ? Math.min(groups[i + 1].t0 - 0.05, x.t1 + 0.6) : x.t1 + 0.6));
  if (!g) return;
  const size = o.size || 24, y = o.y ?? Math.round(H * 0.70), fam = FONTS[o.font || 'vt'];
  ctx.save(); ctx.font = `${size}px "${fam}"`;
  const parts = g.words.map((w) => (o.upper ? w.w.toUpperCase() : w.w));
  const space = ctx.measureText(' ').width; const widths = parts.map((p) => ctx.measureText(p).width);
  const total = widths.reduce((a, b) => a + b, 0) + space * (parts.length - 1);
  let x = Math.round(W / 2 - total / 2);
  // solid subtitle box (F-038): outline alone fails over bright/busy backgrounds
  if (o.box !== false) { ctx.fillStyle = o.boxColor || '#000'; ctx.fillRect(x - 6, y - 1, Math.round(total) + 12, Math.round(size * 0.95) + 3); }
  parts.forEach((p, i) => {
    const w = g.words[i]; const active = t >= w.t0 - 0.03;
    const col = !active ? (o.dim || '#9a9a9a') : (t < w.t1 + 0.05 ? (o.hi || '#ffe14a') : (o.color || '#ffffff'));
    drawText(ctx, p, x, y, { font: o.font || 'vt', size, color: col, outline: o.outline ?? '#000', shadow: o.shadow ?? null });
    x += widths[i] + space;
  });
  ctx.restore();
}
