import { FONT, OUT_W, OUT_H } from './engine.js';

// ---- caption style (edit to taste) -------------------------------------------------
export const CAPTIONS = {
  enabled: true,
  position: 'bottom',   // 'bottom' | 'middle' | 'top'
  margin: 150,          // px from the edge for bottom/top
  px: 8,                // size of one font pixel at 1080p (glyph = 5x7 px -> 40x56 at 8)
  outline: 5,           // thick black outline, px
  shadow: [3, 7],       // drop shadow offset
  maxWords: 3,          // 2-3 words on screen at once
  maxChars: 15,         // break earlier if the line gets long
  gapBreak: 0.35,       // break the chunk at pauses longer than this (s)
  spoken: '#ffe23a',    // colour of the word being said right now
  said: '#ffffff',
  upcoming: '#b8b8b8',
};
// -------------------------------------------------------------------------------------

const cv = document.getElementById('cap');
const ctx = cv.getContext('2d');
let chunks = [];

export async function initCaptions() {
  let words = [];
  try { words = await (await fetch('./words_clean.json')).json(); } catch (e) { console.warn('no words_clean.json - captions off'); }
  const clean = words.map(w => ({ ...w, t: w.w.toUpperCase().replace(/[.,;:"]/g, '') })).filter(w => w.t.length);
  let cur = [];
  const flush = () => { if (cur.length) chunks.push({ words: cur }); cur = []; };
  for (let i = 0; i < clean.length; i++) {
    const w = clean[i], nx = clean[i + 1];
    cur.push(w);
    const chars = cur.map(x => x.t).join(' ').length;
    const punct = /[.,!?;:]$/.test(w.w);
    const nextChars = nx ? chars + 1 + nx.t.length : 0;
    const gap = nx ? nx.s - w.e : 9;
    if (cur.length >= CAPTIONS.maxWords || punct || !nx || nextChars > CAPTIONS.maxChars || gap > CAPTIONS.gapBreak || (cur.length === 2 && chars >= CAPTIONS.maxChars - 4)) flush();
  }
  for (let i = 0; i < chunks.length; i++) {
    const c = chunks[i], n = chunks[i + 1];
    c.s = c.words[0].s - 0.02;
    const lastEnd = c.words[c.words.length - 1].e;
    c.e = n ? (n.words[0].s - lastEnd < 0.7 ? n.words[0].s - 0.02 : lastEnd + 0.3) : lastEnd + 0.6;
    c.text = c.words.map(w => w.t).join(' ');
  }
  window.CHUNKS = chunks;
  window.WORDS = words;
}

function glyphRects(str, S) {
  const rects = []; let x = 0;
  for (const ch of str) { const g = FONT[ch] || FONT['?']; for (let r = 0; r < 7; r++) for (let c = 0; c < 5; c++) if (g[r][c]) rects.push([x + c * S, r * S]); x += 6 * S; }
  return { rects, w: x - S };
}

export function drawCaptions(t) {
  ctx.clearRect(0, 0, OUT_W, OUT_H);
  if (!CAPTIONS.enabled) return;
  const c = chunks.find(c => t >= c.s && t < c.e);
  if (!c) return;
  const S = CAPTIONS.px, OUT = CAPTIONS.outline;
  const age = t - c.s;
  const bounce = age < 0.1 ? Math.round((1 - age / 0.1) * 3) * 4 : 0; // tiny pop-in
  const parts = []; let total = 0;
  c.words.forEach((w, i) => { const g = glyphRects(w.t, S); parts.push({ g, w, x: total }); total += g.w + (i < c.words.length - 1 ? 6 * S : 0); });
  const h = 7 * S;
  const baseY = CAPTIONS.position === 'middle' ? OUT_H / 2 - h / 2 : CAPTIONS.position === 'top' ? CAPTIONS.margin : OUT_H - CAPTIONS.margin - h;
  const ox = Math.round((OUT_W - total) / 2), oy = Math.round(baseY) - bounce;
  ctx.fillStyle = '#000';
  for (const p of parts) for (const [x, y] of p.g.rects) {
    ctx.fillRect(ox + p.x + x - OUT, oy + y - OUT, S + OUT * 2, S + OUT * 2);
    ctx.fillRect(ox + p.x + x - OUT + CAPTIONS.shadow[0], oy + y - OUT + CAPTIONS.shadow[1], S + OUT * 2, S + OUT * 2);
  }
  for (const p of parts) {
    const started = t >= p.w.s - 0.02, speaking = started && t < p.w.e + 0.05;
    ctx.fillStyle = speaking ? CAPTIONS.spoken : started ? CAPTIONS.said : CAPTIONS.upcoming;
    for (const [x, y] of p.g.rects) ctx.fillRect(ox + p.x + x, oy + y, S, S);
  }
}
