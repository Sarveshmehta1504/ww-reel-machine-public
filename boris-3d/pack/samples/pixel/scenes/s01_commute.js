// Sample scene (scenes/s01_commute.js). Copy patterns, not content.
// Narration: "In the city of Lumen, the average walk to work takes forty two minutes."
import { shot, cue, ease, text, stat, C } from '../engine.js';
import { citySet } from '../lib/sets.js';
import { camera } from '../lib/camera.js';
import { person2, pose, walkTo } from '../lib/anim.js';

// ---- 1: a commuter walks the sunset sidewalk, the number lands on the HUD ----
shot({ t0: 0, chapter: ['01', 'LUMEN  ·  THE COMMUTE'], build(S) {
  const set = citySet(S, { time: 'sunset', seed: 4 });                 // street kit + light preset (sky, fog, sun)
  const st = { set, p: person2({ ramp: 'teal', hairStyle: 'short' }) };
  S.scene.add(st.p);
  st.from = [-6, set.spots.sidewalk[2]]; st.to = [4, set.spots.sidewalk[2]];
  st.p.position.set(st.from[0], set.spots.sidewalk[1], st.from[1]);
  st.tCity = cue('Lumen', 0.9); st.tWalk = cue('walk to work', 2.1); st.t42 = cue('forty two', 3.2);
  st.hits = [st.tCity, st.t42];
  st.cam = camera(S);
  st.cam.move('follow', { subject: st.p, size: 'WS', side: -60, pitch: 3, t0: 0, dur: 5.5 });
  return st;
}, update(st, t, S) {
  walkTo(st.p, st.from, st.to, 0.3, 5.3, { t });                        // feet planted, idles before and after
  st.cam.update(t);                                                      // LAST: the camera reads the walker's position now
}, draw(st, t, S) {
  const a = ease((t - st.tCity) / .4), b = ease((t - st.t42) / .4);
  text('LUMEN', 18, 40, { size: 16, font: 'head', weight: 900, align: 'left', alpha: a });
  text('a city of long walks', 18, 54, { size: 7, col: C.yellow, align: 'left', alpha: a });
  stat(250, 132, '42', 'MIN', { size: 22, alpha: b, label: 'average walk to work' });
} });
