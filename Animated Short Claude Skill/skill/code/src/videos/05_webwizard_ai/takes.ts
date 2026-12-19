import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';

export const PROPS: Props = {};
export const TAKES: Take[] = [
  {name: 'hook', why: 'low push-in on panicked founder looking at lost leads', keys: [
    K(R.hook, 'gamer', 'MCU', -18, -6, 42, {push: 1.07}),
  ]},
  {name: 'rival', why: 'arc to two-shot as agency boss mocks and points', keys: [
    K(R.rival, ['gamer', 'boss'], 'FS', 18, 6, 44, {push: 1.04}),
    K(R.rival + 1.2, 'boss', 'MS', 14, 4, 40, {move: 'arc', lead: 0.25, dur: 0.7, push: 1.05}),
  ]},
  {name: 'mech', why: 'cut to Web Wizard specialist explaining the 10-second leak', keys: [
    K(R.mech, 'youngwoman', 'MS', -14, 4, 40, {push: 1.06}),
    K(T('mech', 'Web') || R.mech + 2.5, 'youngwoman', 'MCU', 12, 2, 38, {move: 'arc', lead: 0.2, dur: 0.7, push: 1.06}),
  ]},
  {name: 'payoff', why: 'high angle wide reveal of hero cheering and rival shocked', keys: [
    K(R.payoff, ['gamer', 'youngwoman'], 'FS', 16, 16, 44, {push: 1.05}),
  ]},
];
export const KICKS: Kick[] = [
  {t: R.mech + 0.1, a: 1, z: 0.025},
  {t: R.payoff + 0.1, a: 1.2, z: 0.03},
];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
