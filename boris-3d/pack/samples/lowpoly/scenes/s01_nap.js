// Sample scene (scenes/s01_nap.js). Copy patterns, not content.
// Narration: "Dale works at his desk all day. Then he walks nine thousand steps at night."
import { shot, sfx } from '../engine.js';
import { HERO } from '../models.js';

// ---- 1: Dale types at his desk (library office set, seated mocap typing clip, a label callout) ----
shot({ say: 'Dale works at', set: 'office', build(S) {
  const dale = S.person({ ...HERO, name: 'Dale', face: 'neutral' });
  // sit on the set's own desk chair OBJECT (it centres him on the seat and faces him the chair's way, toward the desk);
  // height = this chair's seat top, so the typing hands land over the keyboard (not in the desk, arms clear of the armrests)
  const chair = S.scene.getObjectByName('chair desk');
  dale.sit(chair, { height: .43, at: S.t0, enter: false, clip: 'G_Typing_Seated_Loop' });
  dale.expr('thinking', S.at('desk'));
  S.callout('DALE', { on: dale, at: S.at('desk'), style: 'pixel' });
  S.camera('push', { on: dale, side: 80 });
  sfx('typing', S.t0 + .1);
  return { dale };
} });

// ---- 2: he walks the park at night, the number in a banner ----
shot({ say: 'Then he walks', set: 'park', trans: 'push-up', build(S) {
  S.light('night'); S.sky('night');
  const dale = S.person({ ...HERO, name: 'Dale', face: 'happy', at: [0, 0, 2.5], ry: Math.PI });
  dale.walk([[0, -4]], { at: S.t0, pace: 1.1 });   // walk() sets the speed from the clip's feet; pace = step rate (an easy stroll)
  S.callout('9,000', { at: S.at('nine'), style: 'banner' });
  S.camera('track', { on: dale, dist: 4.5, dir: 1 });
  sfx('pop', S.at('nine'));
  return { dale };
} });
