// Sample scene for the stickstory engine (16:9, letterboxed): silhouette people in a layered flat-vector set, hard cuts.
// Narration: "What if you could hear every thought? You walk into the kitchen. Your sister looks up, worried."
import { shot } from '../engine.js';
const F = 1 / 24;                       // one frame (the style animates on 1s at 24 fps)

// ---- 1: the question over the whole kitchen ----
shot({ say: 'What if you', build(S) {
  const P = S.place('kitchen', { mood: 'evening' });
  const pip = S.char('pip', { sit: 'chair1', face: 'neutral' });
  S.label('7:40 P.M. · HOME');
  S.pill('EVERY THOUGHT', { word: 'every' });
  S.camera('auto', P.cam.full);
  S.sfx('pop', S.at('every'), { gain: -6 });
  return { pip };
} });

// ---- 2: you walk in through the door ----
shot({ say: 'You walk into', build(S) {
  const P = S.place('kitchen', { mood: 'evening' });
  const pip = S.char('pip', { sit: 'chair1', face: 'neutral' });
  const you = S.char('main', { at: 'door', facing: 'right' });
  you.walk(pip, S.at('walk') - 6 * F, { style: 'brisk', face: 'right' });   // stops short of her
  S.camera('auto', P.cam.wide);
  S.sfx('door', S.t0 + 2 * F, { gain: -6 });
  return { you, pip };
} });

// ---- 3: Pip looks up, worried ----
shot({ say: 'Your sister', build(S) {
  S.place('kitchen', { mood: 'evening' });
  const pip = S.char('pip', { sit: 'chair1', face: 'neutral' });
  pip.look('down', S.t0);
  pip.look('up', S.at('looks') - 2 * F);
  pip.face('worried', S.at('worried'));                // the face swaps ON the word
  S.camera('static', { on: pip, frame: 'cu' });        // close-ups never move
  return { pip };
} });
