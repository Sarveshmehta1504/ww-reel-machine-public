// Sample scene for the paper-editorial engine (9:16 editorial collage): a board, a halftone print of a subject built in
// code, a pin and tape, animated type that lands on its words, a marker annotation, a cut-the-curve transition.
// Narration: "In 1893, a lighthouse keeper logged every storm. Two hundred of them, by hand."
import { shot, cue, card, photo, words, tag, scribble, fmt, lerp, seg, easeOut, THREE } from '../engine.js';
import { pushpin, tape } from '../models.js';

// a lighthouse built from plain meshes: photo() renders it and prints it as a halftone sticker
function lighthouse(sub) {
  const { scene, THREE: T } = sub;
  const mat = c => new T.MeshStandardMaterial({ color: c, roughness: .7 });
  const tower = new T.Mesh(new T.CylinderGeometry(.55, .85, 3.6, 32), mat('#e8e2d6')); tower.position.y = 1.8;
  const band1 = new T.Mesh(new T.CylinderGeometry(.74, .79, .45, 32), mat('#7a2a22')); band1.position.y = 1.0;
  const band2 = new T.Mesh(new T.CylinderGeometry(.62, .67, .45, 32), mat('#7a2a22')); band2.position.y = 2.6;
  const lamp = new T.Mesh(new T.CylinderGeometry(.42, .42, .55, 24), mat('#9a8452')); lamp.position.y = 3.9;
  const rail = new T.Mesh(new T.CylinderGeometry(.75, .75, .12, 24), mat('#3b3a36')); rail.position.y = 3.6;
  const roof = new T.Mesh(new T.ConeGeometry(.7, .75, 24), mat('#3b3a36')); roof.position.y = 4.55;
  const rock = new T.Mesh(new T.CylinderGeometry(1.5, 1.9, .5, 9), mat('#6b665c')); rock.position.y = -.2;
  const g = new T.Group(); g.add(tower, band1, band2, rail, lamp, roof, rock); g.position.y = -2.1;   // centred on the origin
  scene.add(g);
}

// ---- 1: the keeper's lighthouse, pinned to the board ----
shot({ t0: 0, trans: 'cut', build(S) {
  S.board('cork'); S.light = 'desk';
  const st = {};
  st.sheet = card({ w: 6.6, h: 8.6, color: '#f3ecdc', torn: .6, seed: 4 });
  st.sheet.position.set(0, .3, .06); st.sheet.rotation.z = -.03; S.add(st.sheet, { in: 'none' });   // the hero is there on frame 1
  st.print = photo({ w: 4.4, h: 5.6, build: lighthouse, style: 'halftone', cell: 7, frame: true });
  st.print.position.set(0, 1.0, .14); st.print.rotation.z = .04; S.add(st.print, { in: 'none' });
  st.pin = pushpin(); st.pin.position.set(0, 4.15, .2); S.add(st.pin, { at: cue('lighthouse', 1.2), in: 'drop' });
  st.tape = tape(1.9, .5); st.tape.position.set(-3.0, 4.4, .22); st.tape.rotation.z = .7;      // over the sheet's corner
  S.add(st.tape, { at: cue('keeper', 1.65), in: 'drop' });
  st.year = words('1893', { size: 1.5, font: 'gothic', anim: 'odometer', at: cue('1893', .32), dur: .6 });
  st.year.position.set(0, -2.6, .2); S.add(st.year, { in: 'none' });
  st.line = words('every storm', { size: .8, font: 'serif', italic: true, anim: 'rise', at: cue('every', 2.25) - .1, dur: .25 });
  st.line.position.set(0, -3.6, .2); S.add(st.line, { in: 'none' });
  S.view = { zoom: 1.05, y: .1 }; S.drift = { zoom: .05, y: .1 };
  return st;
} });

// ---- 2: two hundred, by hand ----
shot({ t0: cue('two', 3.0) - .1, trans: 'slide-left', build(S) {
  S.board('grid'); S.light = 'desk';
  const st = {};
  const tTwo = cue('two', 3.0), tHand = cue('hand', 4.35);
  st.log = card({ w: 7.2, h: 5.0, color: '#fbf6ea', torn: .4, seed: 9 });
  st.log.position.set(0, .8, .08); S.add(st.log, { in: 'none' });
  st.count = words(t => fmt(Math.round(lerp(0, 200, easeOut(seg(t, tTwo - .35, tTwo + .35))))), { size: 2.6, font: 'mono' });
  st.count.position.set(0, 1.4, .2); S.add(st.count, { in: 'none' });
  st.unit = words('storms', { size: .7, font: 'serif', italic: true }); st.unit.position.set(0, -.25, .2); S.add(st.unit, { in: 'none' });
  st.ring = scribble('circle', { w: 4.8, h: 2.4, at: tTwo + .4, dur: .4 }); st.ring.position.set(0, 1.4, .22); S.add(st.ring, { in: 'none' });
  st.tag = tag('BY HAND', { style: 'tape', size: .6 }); st.tag.position.set(1.4, -2.6, .3); st.tag.rotation.z = -.08;
  S.add(st.tag, { at: tHand - .05, in: 'pop' });
  st.pin = pushpin(); st.pin.position.set(-3.1, 3.0, .2); S.add(st.pin, { in: 'none' });
  S.view = { zoom: 1.1, y: .2 }; S.drift = { zoom: .05, x: .08 };
  return st;
} });
