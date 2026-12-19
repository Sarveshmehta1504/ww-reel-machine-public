// Small helpers shared by shots. Import what you need in scenes.js.
import { THREE, mat, mesh, grp, box, geo, newCam, rng } from './engine.js';
import { T2, hallSet, halo } from './assets2.js';

export const V = (x, y, z) => new THREE.Vector3(x, y, z);
/** world position of any Object3D (e.g. a character hand, to attach props) */
export const wp = (o) => { o.updateWorldMatrix(true, false); return new THREE.Vector3().setFromMatrixPosition(o.matrixWorld); };
/** new scene + camera; clear = background colour */
export function base(fov = 45, clear = 0) { const scene = new THREE.Scene(); scene.userData.clear = clear; return { scene, cam: newCam(fov) }; }
/** a shot inside the procedural casino hall (see assets2.hallSet for options) */
export function hallShot(o = {}) { const { scene, cam } = base(o.fov ?? 45); const h = hallSet(scene, o); return { scene, cam, h }; }

/** rising/orbiting sprites (hearts, sparkles, notes, question marks). Pure function of time. */
export function floaters(items, lt, t0, c, o = {}) {
  const r = rng(o.seed ?? 1);
  items.forEach((m, i) => {
    const ph = r() * 6.28, sp = 0.6 + r() * 0.6, rad = (o.rad ?? 0.4) * (0.5 + r() * 0.8), life = o.life ?? 1.4;
    let p = (lt - t0 - i * (o.every ?? 0.12)) / life; if (o.loop && p > 0) p %= 1;
    if (p < 0 || p > 1) { m.visible = false; return; } m.visible = true;
    const a = ph + p * 1.5; m.position.set(c.x + Math.cos(a) * rad, c.y + p * (o.rise ?? 0.8) * sp, c.z + Math.sin(a) * rad);
    m.scale.setScalar(Math.max(0.01, Math.sin(Math.min(1, p * 4) * Math.PI / 2) * (1 - Math.max(0, p - 0.8) * 5) * (o.scale ?? 1)));
    if (o.cam) m.quaternion.copy(o.cam.quaternion);
  });
}
/** standalone forearm + hand for insert shots (hand holding a lighter, placing a bill...) */
export function armProp(parent, skin = 0xf2c8a8, sleeve = null) {
  const g = grp(parent); const ms = mat(skin);
  mesh(geo.cyl(0.04, 0.034, 0.34, 6), sleeve ? mat(sleeve) : ms, 0, 0.17, 0, g);
  const hand = grp(g, 0, 0.36, 0);
  box(hand, 0.075, 0.08, 0.03, ms, 0, 0.02, 0);
  const fingers = [];
  for (let f = 0; f < 4; f++) { const fg = grp(hand, -0.027 + f * 0.018, 0.06, 0); box(fg, 0.015, 0.055, 0.018, ms, 0, 0.025, 0); fingers.push(fg); }
  const th = box(hand, 0.018, 0.045, 0.018, ms, 0.042, 0.02, 0.018); th.rotation.z = -0.5;
  return { g, hand, fingers };
}
/** soft smoke/steam puffs rising from a point. call .update(t, srcVec3, on0..1) every frame */
export function smoke(parent, n = 10, col = 0xa8a8b0) {
  const items = []; for (let i = 0; i < n; i++) { const m = mesh(geo.plane(0.12, 0.12), mat(col, { map: T2.glow(), blend: true, unlit: true, opacity: 0.5, fogAmt: 0.2 }), 0, -9, 0, parent); m.userData.bb = true; items.push(m); }
  return { items, update(t, src, on = 1) { items.forEach((m, i) => { const r = rng(i * 7 + 3); const life = 1.6 + r() * 0.8; const p = ((t + i * life / n) % life) / life; m.visible = on > 0; m.position.set(src.x + Math.sin(p * 4 + i) * 0.04 * p + r() * 0.05 * p, src.y + p * 0.55, src.z + Math.cos(p * 3 + i) * 0.04 * p); m.scale.setScalar(0.4 + p * 2.2); m.material.uniforms.uOpacity.value = 0.45 * Math.sin(Math.min(1, p * 3) * Math.PI / 2) * (1 - p) * on; }); } };
}
export { halo };
