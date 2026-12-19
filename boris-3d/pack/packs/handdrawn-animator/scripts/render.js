// Frame renderer for a project folder.
//   node render.js png  <project> <t1,t2,...> [scale]          -> <project>/preview/f_<t>.png
//   node render.js seg  <project> <f0> <f1> <out.mp4> [scale]   -> encode frames [f0,f1)
// Project config comes from <project>/anim.json (see SKILL.md).
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const mode = process.argv[2], PROJ = path.resolve(process.argv[3]);
const CFG = Object.assign({ style: 'illustrated', captions: false, fps: 30, encoder: 'hevc_nvenc', crossfade: .45 }, JSON.parse(fs.readFileSync(path.join(PROJ, 'anim.json'), 'utf8')));
process.env.ANIM_LIB = path.join(__dirname, 'lib.js');
process.env.WORDS_JSON = path.join(PROJ, 'words.json');

const L = require('./lib'); const { W, H, PAL, INK, clamp, ease, hand, measure, createCanvas } = L;
const BG = require('./bg');
L.S.style = CFG.style;
const SCN = require(path.join(PROJ, 'scenes.js'));
const { SCENES, WORDS } = SCN;
const DUR = CFG.duration || SCN.DURATION || Math.ceil(WORDS[WORDS.length - 1].t1 + 1);
const FPS = CFG.fps, XF = CFG.crossfade;
const SC = +(mode === 'png' ? process.argv[5] || 1 : process.argv[7] || 2);

const main = createCanvas(W * SC, H * SC), mctx = main.getContext('2d');
const layers = [createCanvas(W * SC, H * SC), createCanvas(W * SC, H * SC)];
const paper = L.makePaper(SC);
const KINDS_CYCLE = ['cream', 'navy', 'peach', 'sky', 'wood', 'tile', 'map'];
const kindOf = a => {
  if (SCN.KIND) { let k = 'cream'; for (const [t, n] of SCN.KIND) if (a >= t - .01) k = n; return k; }
  return KINDS_CYCLE[Math.max(0, SCENES.findIndex(s => s.a === a)) % KINDS_CYCLE.length];
};

// ---- word-synced captions (optional) ----
const CH = []; { let cur = [];
  const flush = () => { if (cur.length) CH.push(cur); cur = []; };
  WORDS.forEach(w => { cur.push(w); const end = /[.?!]$/.test(w.w), comma = /[,;:]$/.test(w.w); if (end || (comma && cur.length >= 4) || cur.length >= 8) flush(); });
  flush();
  CH.forEach((c, i) => { c.a = c[0].t0 - .12; const nx = CH[i + 1] ? CH[i + 1][0].t0 - .12 : 1e9; c.b = Math.min(nx, c[c.length - 1].t1 + 1.0); });
}
function captions(ctx, t) {
  const c = CH.find(c => t >= c.a && t < c.b); if (!c) return;
  const size = 48, gap = 14;
  const ws = c.map(w => measure(ctx, w.w, size)); const tot = ws.reduce((a, b) => a + b, 0) + gap * (c.length - 1);
  let x = W / 2 - tot / 2; const y = 1012; const out = clamp((c.b - t) / .2);
  c.forEach((w, i) => {
    const a = clamp((t - w.t0 + .06) / .14);
    if (a > 0) { const active = t >= w.t0 && t < Math.max(w.t1, w.t0 + .15); hand(ctx, w.w, x, y + (1 - ease(a)) * 12, size, { align: 'left', alpha: a * out, col: active ? PAL.coral : L.S.ink, font: 'Ink', bold: true, wobble: .6 }); }
    x += ws[i] + gap;
  });
}

const ILL = CFG.style === 'illustrated';
function drawScene(sc, t, alpha, li) {
  const cv = layers[li], c = cv.getContext('2d');
  c.setTransform(1, 0, 0, 1, 0, 0);
  if (ILL) {
    const kind = kindOf(sc.a), K = BG.KINDS[kind]; L.S.ink = K.ink; L.S.dark = K.dark;
    c.drawImage(BG.staticBg(kind, Math.round(sc.a * 10), SC), 0, 0);
    c.setTransform(SC, 0, 0, SC, 0, 0); BG.construct(c, kind, Math.round(sc.a * 10), t);
  } else { c.clearRect(0, 0, cv.width, cv.height); L.S.ink = INK; L.S.dark = false; }
  // slow camera push-in across each scene
  const u = clamp((t - sc.a) / Math.max(1, sc.b - sc.a)), z = 1 + .025 * u;
  c.setTransform(SC * z, 0, 0, SC * z, (1 - z) * W / 2 * SC, (1 - z) * 480 * SC);
  sc.draw(c, t);
  mctx.globalAlpha = alpha; mctx.drawImage(cv, 0, 0); mctx.globalAlpha = 1;
}
function renderFrame(f) {
  const t = f / FPS; L.setFrame(f);
  mctx.setTransform(1, 0, 0, 1, 0, 0); mctx.globalCompositeOperation = 'source-over'; mctx.globalAlpha = 1;
  if (!ILL) { mctx.drawImage(paper, 0, 0); mctx.globalCompositeOperation = 'multiply'; }
  for (const s of SCENES.filter(s => t >= s.a && t < s.b + XF)) {
    const fin = s.a === 0 ? clamp(t / .3) : clamp((t - s.a) / XF);
    const fout = t >= s.b ? 1 - clamp((t - s.b) / XF) : 1;
    if (fout <= .01) continue;
    // illustrated: opaque backgrounds, incoming scene fades over the outgoing one
    const a = ILL ? (t >= s.b ? 1 : fin) : Math.min(fin, fout);
    if (a > .01) drawScene(s, t, a, (drawScene.n = (drawScene.n || 0) + 1) % 2);
  }
  mctx.setTransform(SC, 0, 0, SC, 0, 0);
  if (CFG.captions) captions(mctx, t);
  mctx.setTransform(1, 0, 0, 1, 0, 0); mctx.globalCompositeOperation = 'source-over';
  if (ILL) { mctx.globalAlpha = .5; BG.grainOverlay(mctx, SC, L.S.boil); mctx.globalAlpha = 1; }
  if (t > DUR - .8) { mctx.globalAlpha = clamp((t - (DUR - .8)) / .8); mctx.drawImage(paper, 0, 0); mctx.globalAlpha = 1; }
}

(async () => {
  if (mode === 'png') {
    const dir = path.join(PROJ, 'preview'); fs.mkdirSync(dir, { recursive: true });
    for (const ts of process.argv[4].split(',')) {
      const t0 = Date.now(); renderFrame(Math.round(+ts * FPS));
      fs.writeFileSync(path.join(dir, `f_${ts}.png`), main.toBuffer('image/png'));
      console.log(ts, Date.now() - t0 + 'ms');
    }
    return;
  }
  const f0 = +process.argv[4], f1 = +process.argv[5], out = process.argv[6];
  const enc = CFG.encoder === 'libx264' ? ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18'] :
    CFG.encoder === 'h264_nvenc' ? ['-c:v', 'h264_nvenc', '-preset', 'p5', '-rc', 'vbr', '-cq', '19', '-b:v', '40M'] :
    ['-c:v', 'hevc_nvenc', '-preset', 'p5', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '45M', '-maxrate', '80M', '-bufsize', '120M', '-tag:v', 'hvc1'];
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W * SC}x${H * SC}`, '-r', String(FPS), '-i', '-', ...enc, '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = f0; f < f1; f++) {
    renderFrame(f);
    if (!ff.stdin.write(main.data())) await new Promise(r => ff.stdin.once('drain', r));
    if ((f - f0) % 300 === 0) console.log(`[${path.basename(out)}] ${f - f0}/${f1 - f0}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.log(`[${path.basename(out)}] done in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
})();
