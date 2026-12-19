// ---------------------------------------------------------------------------------
// THE EDIT. Replace these demo shots with your own shot list.
// A shot = { start, whipIn?, whipOut?, build() -> { scene, camera, update(lt, t, dur) } }
//  - start: global time (s) where the shot begins; it lasts until the next shot's start
//  - update(lt) must be a PURE function of local time lt (frames render out of order
//    across parallel workers). It may return { fade, flash, blur, shutter }.
//  - whipOut/whipIn: ±1 adds a motion-blurred whip pan across the cut.
// ---------------------------------------------------------------------------------
import { THREE, pose, P, camKeys, handheld, range, ss, lerp, setLights, mesh, geo, mat } from './engine.js';
import { makeChar2, makeNPC, P2 } from './char2.js';
import { tex } from './assets.js';
import { V, wp, base, hallShot, floaters } from './shotkit.js';

export const DURATION = 9.0; // set to the narration length in seconds

const Hall = { start: 0, whipOut: 1, build() {
  const { scene, cam, h } = hallShot({ seed: 3, crowd: 0.6 });
  return { scene, camera: cam, update(lt) {
    h.light(V(0.5, 1, 1), { warm: ss(range(lt, 0.8, 2.0)) }); // cold -> warm lighting change
    h.update(lt);
    camKeys(cam, lt, [[0, [5.5, 2.8, 8.5], [0, 1.0, 0], 50], [3, [3.5, 2.2, 6.5], [0, 1.1, 0.5], 46]]);
  } };
} };

const CloseUp = { start: 3, whipIn: 1, build() {
  const { scene, cam } = base(34, 0x100808);
  const floor = mesh(geo.plane(10, 10), mat(0x402020), 0, 0, 0, scene); floor.rotation.x = -Math.PI / 2;
  const c = makeChar2({ female: true, top: 0xf0f0ee, tee: true, shortSleeve: true, pants: 0x4a6a9a, jeans: true, hairStyle: 'blonde', hair: 0xd8b060, skin: 0xf2c8a8, iris: '#3a6a8a', seed: 5 });
  scene.add(c.root);
  const hearts = []; for (let i = 0; i < 6; i++) hearts.push(mesh(geo.plane(0.12, 0.12), mat(0xffffff, { map: tex.heart(), unlit: true, side: THREE.DoubleSide }), 0, -9, 0, scene));
  const faces = ['neutral', 'confused', 'shock', 'happy', 'love'];
  return { scene, camera: cam, update(lt) {
    setLights({ amb: 0x3a3034, sky: 0x403438, dirs: [{ dir: [-0.3, -0.3, -1], col: 0xb09880 }], pts: [{ pos: [0.6, 1.8, 0.8], col: 0x904030, range: 2.2 }], fog: 0x100808, fogNear: 4, fogFar: 9 });
    pose(c, { ...P.idle(lt), ny: Math.sin(lt * 0.8) * 0.15 });
    c.setFace(faces[Math.min(faces.length - 1, Math.floor(lt / 0.65))], lt);
    floaters(hearts, lt, 2.4, V(0, 1.9, 0), { rad: 0.25, cam });
    camKeys(cam, lt, [[0, [0.1, 1.62, 1.3], [0, 1.58, 0], 34], [3, [0.05, 1.62, 0.9], [0, 1.6, 0], 32]]);
    handheld(cam, lt, 0.6);
  } };
} };

const Walk = { start: 6, build() {
  const { scene, cam, h } = hallShot({ seed: 5, crowd: 0.5 });
  const a = makeNPC(3), b = makeNPC(8); scene.add(a.root, b.root);
  return { scene, camera: cam, update(lt) {
    h.light(V(0, 1, 3), { warm: 1 }); h.update(lt);
    [a, b].forEach((c, i) => { c.root.position.set(3.2 - lt * 1.1 - i * 0.4, 0, 2.75 + i * 0.7); c.root.rotation.y = -Math.PI / 2; pose(c, P.walk(lt + i * 0.3, 1.0)); c.setFace(i ? 'happy' : 'smile', lt); });
    camKeys(cam, lt, [[0, [-3.2, 1.6, 3.1], [2, 1.3, 3.1], 46], [3, [-3.8, 1.6, 3.1], [0, 1.3, 3.1], 46]]);
    return { blur: 2, shutter: 0.03 };
  } };
} };

export const SCENES = [Hall, CloseUp, Walk].sort((a, b) => a.start - b.start);
