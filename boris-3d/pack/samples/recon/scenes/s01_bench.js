// Example scene file (scenes/s01_bench.js). Copy patterns, not content.
// A small tabletop reconstruction built only from what the engine ships: the kit props (lib/props.js), the mannequin
// (figure('main'), lib/figures.js) and the overlays of engine.js. No map, terrain or downloaded model.
// Narration (example): "At nine forty, Ada Morrow set her mug down on the bench. Ten minutes later, it was gone."
// The look comes from project.json settings.theme: unset = the bright clay look, 'investigation' = the dark look.
import { shot, cue, tag, timecard, chapter, THREE } from '../engine.js';
import { figure } from '../lib/figures.js';
import { prop, place } from '../lib/props.js';
import { camera } from '../lib/camera.js';

const T_MUG = cue('mug', 1.9), T_GONE = cue('gone', 5.2);

// the set both shots share: a table with a few things on it (put down by place(), never by hand-made coordinates)
function bench(S) {
  const table = place(S, prop('table'), { at: [0, 0], face: [0, 3] });
  const mug = place(S, prop('mug'), { on: table, uv: [.38, .4] });
  place(S, prop('papers'), { on: table, uv: [.7, .55], yaw: -8 });
  place(S, prop('book'), { on: table, uv: [.15, .7], yaw: 12 });
  place(S, prop('table lamp'), { on: table, uv: [.88, .8] });
  return { table, mug };
}

// ---- 1. Ada at the bench ----
shot({ t0: 0, trans: 'cut', build(S) {
  S.studio({ near: .05, far: 60, area: 4 });
  const st = bench(S);
  st.ada = figure('main', { parent: S.scene, x: -.55, z: .85, ry: Math.PI * .85, name: 'Ada Morrow' });
  const C = camera(S);
  C.move('dollyIn', { subject: [st.ada, st.table], t0: 0, dur: 3.4, from: 'FS', to: 'MFS', angle: 'high', side: 30 });   // side: degrees round the subject
  S.subject = st.ada;
  S.collide = { bodies: () => [{ name: 'Ada', caps: st.ada.caps() }], solids: [] };
  S.over(chapter('Reconstruction', 'The mug on the bench', { t0: .2, t1: 2.6 }));
  S.over(timecard('9:40 AM', 'Workshop, ground floor', { t0: .4 }));
  S.over(tag(s => s.proj(st.mug.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, .1, 0))), 'THE MUG', 'left on the bench', { t0: T_MUG, line: true, dx: 120, dy: -170 }));
  S.tick(t => st.ada.act('point', { t }));
  return st;
} });

// ---- 2. ten minutes later: the empty spot ----
shot({ t0: cue('Ten', 3.6) - .04, trans: 'dip', build(S) {
  S.studio({ near: .05, far: 60, area: 4 });
  const st = bench(S);
  const spot = st.mug.getWorldPosition(new THREE.Vector3());   // where it stood
  st.mug.visible = false;                                  // gone: the spot on the bench is empty
  const C = camera(S);
  C.move('dollyIn', { subject: st.table, t0: S.t0, dur: 2.6, from: 'MS', to: 'MCU', angle: 'high' });
  S.over(timecard('9:50 AM', 'Ten minutes later', { t0: S.t0 + .2 }));
  S.over(tag(s => s.proj(spot), 'GONE', 'nothing left on the bench', { t0: T_GONE, line: true, dx: 140, dy: -190 }));
  return st;
} });
