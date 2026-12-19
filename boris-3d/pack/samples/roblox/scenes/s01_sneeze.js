// Sample scene (scenes/s01_sneeze.js). Copy patterns, not content.
// Narration: "Every time Kip sneezes, his neighbour Bea finds a gold coin."
// The rbx engine is declarative: everything is declared up front (set, avatars, keys, cams) and evaluated at time t.
import { video, set, avatar, cam, captions, rel, head, shake, flash, build, hold, sfx } from '../engine.js';

video({ duration: 4.6 });
set('park');                                                     // one block world (grass, path along z, trees, benches)
// captions from our audio/timeline.json (phrases with words { w, s, e }) -> the engine's word list { word, start, end }
const TL = await (await fetch(new URL('../audio/timeline.json', import.meta.url))).json();
captions(null, { words: TL.flatMap(p => p.words).map(w => ({ word: w.w, start: w.s, end: w.e })) });

// ---- cast: two block people standing on the path, a few studs apart ----
const kip = avatar({ skin: '#f2c99b', shirt: { color: '#d12b2b', pattern: 'hoodie', sleeves: 'long' }, pants: { color: '#1d2a44', shoes: '#f4f4f4' },
  hair: 'messy', hairColor: '#4a2a14', face: 'classic_smile', pos: [-2.2, 0, 2], rotY: 15 });
const bea = avatar({ skin: '#7a4a2e', shirt: { color: '#2bb04a', pattern: 'stripes' }, pants: { color: '#2a2a2a' },
  hair: 'bun', hairColor: '#111', face: 'dion_smirk', pos: [2.2, 0, 2], rotY: -15 });

// ---- 1: Kip winds up and sneezes (new face every beat, a shake on the sneeze) ----
kip.at(0, { pose: 'idle', face: 'squint_frown' }).at(.9, { pose: 'armsUp', face: 'derp_o' }).at(1.45, { pose: 'idle', face: 'goofy_tongue' });
// close-up: look at the head itself (not below it) so the face sits mid-frame, under the caption band (top ~22 %)
cam(0, 1.75, { pos: rel(kip, [0, 4.6, 5.6]), look: head(kip, [0, .2, 0]), fov: 44 });
shake(.95, .35, .4); sfx(.95, 'impact/thud');

// ---- 2: a coin pops into Bea's hand, she grins (a two-shot of both) ----
const coin = build([{ cyl: [.55, .55, .14], color: '#f2c12e', rot: [90, 0, 0] }]);
hold(bea, coin, { hand: 'right', t0: 3.1 });
bea.at(1.75, { pose: 'idle', face: 'dion_smirk' }).at(3.1, { pose: 'holdUp', face: 'happy_derp' });
kip.at(3.1, { face: 'o_eyes' });
flash(3.1, .12); sfx(3.4, 'vine_boom');
cam(1.75, 4.6, { pos: [0, 4.6, 17], look: [0, 3.2, 2], fov: 50 });   // world points: both people in frame (9:16 is narrow)
