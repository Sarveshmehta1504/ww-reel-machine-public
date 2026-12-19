// Minimal scenes.js. Copy to <project>/scenes.js and replace the scenes with your own.
const L = require(process.env.ANIM_LIB || './lib');
const { PAL, clamp, lerp, ease, easeBack, appear, nz, rng, circlePts, stroke, wash, arrow, hand, underline, icon, drawStrokes } = L;
const WORDS = JSON.parse(require('fs').readFileSync(process.env.WORDS_JSON || 'words.json', 'utf8'));

// Time of the first spoken word matching `re` at/after `after` seconds.
function T(re, after = 0) {
  const w = WORDS.find(x => x.t0 >= after - .05 && re.test(x.w.replace(/[^\w']/g, '')));
  if (!w) throw new Error('word not found ' + re + ' after ' + after);
  return w.t0;
}

const SCENES = [];
const scene = (a, b, draw) => SCENES.push({ a, b, draw });

// Example: a title that writes on, then dots that gather into a ring as a word is spoken.
{
  const tTitle = WORDS[0].t0;
  const tJoin = WORDS[Math.min(WORDS.length - 1, 6)].t0;   // replace with T(/together/, 0) etc.
  const r = rng(1), N = 20, pts = Array.from({ length: N }, () => [lerp(300, 1600, r()), lerp(350, 850, r())]);
  scene(0, 10, (ctx, t) => {
    hand(ctx, 'Your Title', 960, 160, 110, { prog: appear(t, tTitle, .8), font: 'PrintB' });
    underline(ctx, 700, 700 + 520 * ease(appear(t, tTitle + .6, .5)), 230, { col: PAL.coral, w: 5 });
    const k = ease(appear(t, tJoin, 1.4));
    pts.forEach(([x, y], i) => {
      const a = i / N * Math.PI * 2 + t * .3;
      const px = lerp(x + nz(t + i, i, 0) * 30, 960 + Math.cos(a) * 220, k), py = lerp(y, 560 + Math.sin(a) * 220, k);
      const s = 18 * easeBack(appear(t, tTitle + i * .05, .4));
      if (s > 0) { wash(ctx, circlePts(px, py, s, 12), [PAL.coral, PAL.teal, PAL.ochre][i % 3], { seed: i }); stroke(ctx, circlePts(px, py, s, 12), { w: 2.2, seed: i }); }
    });
  });
}

SCENES.sort((a, b) => a.a - b.a);
for (let i = 0; i < SCENES.length - 1; i++) SCENES[i].b = SCENES[i + 1].a;
// Illustrated style backgrounds per scene start (optional): cream peach sky wood tile map navy
const KIND = [[0, 'navy']];
module.exports = { SCENES, WORDS, T, KIND, DURATION: 10 };
