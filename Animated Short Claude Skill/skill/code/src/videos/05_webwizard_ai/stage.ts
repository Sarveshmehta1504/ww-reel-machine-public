import {TOTAL, shotAt, W, type V3} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};

export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, P: PersonP[] = [], K: CarP[] = [], Mt: MeterP[] = [];
  K.push({p: [6.75, 0, 9.45], ry: Math.PI, col: '#2f4f6a'}, {p: [-6.75, 0, 9.45], ry: Math.PI, col: '#a8443a'});
  switch (s.name) {
    case 'hook':
      P.push({who: 'gamer', p: [-0.4, 0, 7.4], ...seq(lf, [[0, 'phone', 'surprised'], [25, 'think', 'worried']]), gaze: 'cam'});
      P.push({who: 'boss', p: [0.9, 0, 7.7], act: 'idle', expr: 'smug'});
      break;
    case 'rival':
      P.push({who: 'gamer', p: [-0.4, 0, 7.4], act: 'idle', expr: 'worried'});
      P.push({who: 'boss', p: [0.9, 0, 7.7], ...seq(lf, [[0, 'point', 'smug'], [35, 'present', 'happy']]), gaze: [-0.4, 1.0, 7.4]});
      break;
    case 'mech':
      P.push({who: 'youngwoman', p: [0.15, 0, 7.25], ...seq(lf, [[0, 'present', 'happy'], [45, 'point', 'proud'], [W('mech', 'Web') || 60, 'present', 'happy']]), gaze: 'cam'});
      P.push({who: 'gamer', p: [-0.95, 0, 7.6], act: 'idle', expr: 'happy'});
      P.push({who: 'boss', p: [1.15, 0, 7.7], act: 'idle', expr: 'surprised'});
      break;
    case 'payoff':
      P.push({who: 'gamer', p: [-0.55, 0, 7.35], ...seq(lf, [[0, 'cheer', 'grin'], [40, 'wave', 'happy']]), gaze: 'cam'});
      P.push({who: 'youngwoman', p: [0.35, 0, 7.35], act: 'present', expr: 'proud', gaze: 'cam'});
      P.push({who: 'boss', p: [1.25, 0, 7.8], act: 'idle', expr: 'surprised'});
      break;
  }
  autoGaze(P, Mt);
  return {people: P, carts: [], extra: [], cars: K, meters: Mt, things: {}, clock: 9.5 + f / 30 / 120, nStoryCars: K.length};
}
