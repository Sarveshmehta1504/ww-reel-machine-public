// Clip lab: 1 s per mocap clip on ANY rigged GLB humanoid, so you can see what retargets cleanly before using it.
//   node render/render.mjs stills _cliplab every1 --cols 6 --sheet 0.5
// Swap MODEL for your own character (e.g. a Meshy/Tripo/Mixamo export in assets/models/<name>/<name>.glb).
// The console prints the canonical bone map (check that every limb was found: F-077/F-078) and the clip speeds.
import { voidSet } from '../_kit/v2kit.js';
import { glbCharacter } from '../../engine/assets/glbrig.js';
import { loadMotionLibrary, mapBones } from '../../engine/core/motion.js';

const MODEL = '/assets/anim/quaternius_ual/UAL_Standard.glb';
const LIB = '/assets/anim/quaternius_ual/UAL_Standard.glb';
const CLIPS = ['A_TPose', 'Idle_Loop', 'Walk_Loop', 'Walk_Formal_Loop', 'Jog_Fwd_Loop', 'Sprint_Loop', 'Push_Loop', 'Punch_Jab', 'Crouch_Idle_Loop', 'Idle_Talking_Loop', 'Interact', 'Hit_Head', 'Sitting_Idle_Loop'];

export default {
  meta: { title: 'Clip Lab', fps: 30, res: [540, 960], snap: 1.5 },
  async build(E) {
    const { text, geo, T } = E;
    const lib = await loadMotionLibrary(LIB);
    const S = voidSet(E, 'lab', 'water');
    S.add(geo.mesh(geo.box(8, 0.1, 8, { mpr: 0.5 }), { map: T.tiles('#4a6a70', '#3a5a60', '#1a2a30', 4) }, { y: -0.05, name: 'lab_floor' }));
    const C = await glbCharacter(E, S, { url: MODEL, height: 1.75, name: 'subject', lib }); S.add(C); const cu = C.userData;
    console.log('BONES ' + JSON.stringify(Object.fromEntries(Object.entries(mapBones(C)).map(([k, v]) => [k, v.name]))));
    console.log('CLIPS ' + lib.names.join(', '));
    console.log('SPEEDS ' + JSON.stringify(Object.fromEntries(['Walk_Loop', 'Jog_Fwd_Loop', 'Sprint_Loop'].filter((k) => lib.clips[k]).map((k) => [k, +cu.speed(k).toFixed(2)]))));
    const cam = { pos: [[2.2, 1.35, 3.0], [2.2, 1.35, 3.0]], look: [[0, 0.95, 0], [0, 0.95, 0]], fov: 50 };
    const beats = CLIPS.filter((c) => lib.clips[c]).map((c, i) => ({ at: i, set: 'lab', name: c, cam, subjects: [C], allow: { crop: true, float: true }, do: (lt) => cu.play(c, 0.35 + lt) }));
    beats.push({ at: beats.length, set: 'lab', name: 'idle + wave layer', cam, subjects: [C], do: (lt, u, t) => { cu.play('Idle_Loop', lt); cu.over({ RightArm: [-0.75, 0.7, 0.12], RightForeArm: [-0.1 + Math.sin(t * 5.5) * 0.55, 1, 0.12] }, 1); } });
    beats.push({ at: beats.length, set: 'lab', name: 'idle + look left + lean', cam, subjects: [C], do: (lt) => { cu.play('Idle_Loop', lt); cu.look(0.8, 0.1); cu.lean(0.15, 0); } });
    E.beats(beats);
    return { duration: beats.length, update() { cu.reset(); }, overlay(ctx, t, info) { text.drawText(ctx, info.shot.name, 12, 12, { size: 24, color: '#fff', outline: '#000' }); return true; } };
  },
};
