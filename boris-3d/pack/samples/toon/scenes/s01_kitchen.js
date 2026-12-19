// Sample scene for the toon engine (3D cartoon shorts, 9:16).
// Narration: "You walk into the kitchen and spot the mess. Your roommate Juno just shrugs."
import { shot } from '../engine.js';
const F = 1 / 30;                       // one frame

// a dressed kitchen: back wall at z = -4, 12+ props in three depth layers, practicals that glow, dust in the light
function kitchen(S) {
  S.room({ w: 7, d: 6, h: 3, wall: '#e9d8b4', wallKind: 'wallpaper', floorKind: 'tiles', floor: '#d9cbb0' });
  S.light('interior');
  const K = {};
  K.counter = S.prop('kitchen_counter', { at: [-1.6, -3.68], w: 1.8 });
  K.stove = S.prop('stove', { at: [.05, -3.67], lit: true });
  K.fridge = S.prop('fridge', { at: [1.25, -3.64] });
  S.prop('window', { at: [-1.6, -3.99], mount: 1.2, view: 'day' });
  S.prop('wall_clock', { at: [.05, -3.97], mount: 2.25, time: '7:45' });
  S.prop('wall_cabinet', { at: [-2.2, -3.99], w: .9 });
  S.prop('pendant_lamp', { at: [-.4, -1.6], ceiling: 3 });
  S.prop('toaster', { on: K.counter, at: [-2.2, -3.7] });
  S.prop('cereal_box', { on: K.counter, at: [-1.05, -3.75], ry: .3 });
  S.prop('kettle', { on: K.stove, at: [.15, -3.6] });
  K.table = S.prop('dining_table', { at: [-.2, -1.7], w: 1.3 });
  S.prop('chair', { at: [-.2, -2.35] });
  S.prop('fruit_bowl', { on: K.table, at: [-.4, -1.75] });
  S.prop('mug', { on: K.table, at: [.15, -1.55], fill: 'coffee' });
  S.prop('potted_plant', { at: [2.9, -3.6], kind: 'leafy' });
  S.prop('rug', { at: [-.2, -1.5], shape: 'round', w: 2.4 });
  K.mess = S.prop('pizza_box', { at: [1.3, -1.2], open: .8, ry: -.4 });
  S.prop('bowl', { at: [1.75, -.9], fill: 'cereal' });
  S.prop('trash_can', { at: [2.6, -2.9] });
  S.fx('dust', { at: [-.4, 1.6, -2], area: [4, 2.4, 3], count: 60 });
  return K;
}

// ---- 1: you walk into the kitchen and spot the mess ----
shot({ say: 'You walk into', build(S) {
  const K = kitchen(S);
  const you = S.char('main', { at: [-2.6, -.2], ry: Math.PI / 2, face: 'happy' });
  you.walk([[-.9, -.5]], S.t0 - .3, { style: 'brisk', face: 'camera' });     // mid-stride on the first frame
  const tSpot = S.at('spot'), tMess = S.at('mess');
  you.headTo(K.mess, tSpot);                                                 // the head turns on "spot"
  you.look(K.mess, tSpot - 2 * F);                                           // the pupils lead by 2 frames
  you.face('shocked', tMess);                                                // the face swaps on the stressed word
  you.gesture('head', tMess);                                                // both hands on the head
  S.camera('creep', { on: you, frame: 'ms', yaw: 15, react: [{ at: tMess + 5 * F, amt: .1 }], into: true });
  S.sfx('swish', tMess - 4 * F, { gain: -4 });
  return { you, mess: K.mess };
} });

// ---- 2: Juno just shrugs ----
shot({ say: 'Your roommate Juno', build(S) {
  const K = kitchen(S);
  const juno = S.char('juno', { at: [.55, -.85], ry: -.7, face: 'smug' });       // beside her pizza box, 3/4 to the lens
  const you = S.char('main', { at: [-.65, -.45], ry: .8, face: 'shocked' });     // staggered in depth, turned toward her
  const tJuno = S.at('Juno'), tShrug = S.at('shrugs');
  you.look(juno, tJuno - 5 * F);                                             // the pupils go to her on her name
  juno.look(you, S.t0);
  juno.gesture('shrug', tShrug);
  juno.face('whistle', tShrug);
  you.face('annoyed', tShrug + 6 * F);
  S.camera('creep', { on: [-.05, 1.2, -.65], frame: 3.4, creep: .03, into: true });     // a two-shot: a point between them, 3.4 m tall
  S.subject = juno;
  S.sfx('swish', tShrug - 4 * F, { gain: -6 });
  return { juno, you, mess: K.mess };
} });
