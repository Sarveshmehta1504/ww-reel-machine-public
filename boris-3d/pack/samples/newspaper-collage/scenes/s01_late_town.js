// Example scene file (scenes/s01_late_town.js). Copy patterns, not content.
// The one picture (assets/img/watch.png) is drawn in code: any transparent PNG works as a cut-out.
// Narration (example): "In Brellow, every clock ran eleven minutes late. On purpose."
import { panel, shot, finale, cue } from '../engine.js';

export const P1 = panel(0, { bg: 'paper', title: 'The late town' });

// ---- 1: the watch, close ----
// frame: x -1.8 +- 6.1, y 0 +- 3.4 -> the watch (x -5.9..-2.1, y -2.0..2.9) and its label (y -2.8) sit whole inside it
shot({ at: 0, panel: P1, x: -1.8, y: 0, zoom: 1.3, drift: .03 });
P1.cutout('watch', { x: -4.0, y: .45, h: 4.9, rot: -4, at: 0 });
P1.label('Brellow', { x: -4.0, y: -2.65, size: .34, style: 'typewriter', at: cue('Brellow', .4) });

// ---- 2: the whole panel: the claim lands ----
// frame: the panel (x +- 8, y +- 4.5); then the finale pulls back to the front page
shot({ at: cue('every', 1.1), panel: P1, zoom: 1, drift: .03 });
P1.ransom('EVERY CLOCK', { x: 3.4, y: 2.5, size: .85, at: cue('every', 1.1), per: .05 });
P1.stamp('11', { x: 1.7, y: .55, size: 1.1, box: false, rot: 0, at: cue('eleven', 2.0) });   // a number: unboxed and level
const late = P1.script('minutes late', { x: 4.3, y: .55, size: .9, at: cue('minutes', 2.45), dur: .9 });
P1.mark({ type: 'underline', around: late, word: 'late', at: late.at + late.dur + .3, dur: .4 });
P1.label('on purpose.', { x: 3.4, y: -1.4, size: .36, at: cue('purpose', 4.1) });

finale({ at: 4.7, title: 'The Brellow Gazette', kicker: 'Clocks', dur: 1.2, loop: false });
