// Retro FPS level for the noclip short: an ORIGINAL 90s-style stone corridor + room (our own brick/floor textures,
// no assets, names or layouts from any real game). Every wall is a SINGLE-SIDED 2 x 3 m panel, like the games the
// script describes: from behind it is invisible, and past its edge there is no floor, no ceiling, nothing.
import * as THREE from 'three';
import { LOOKS } from '../../engine/core/post.js';
import { hash2 } from '../../engine/core/prng.js';

export function gameTex(E) {
  const { T } = E;
  return {
    brick: T.draw('g_brick', 64, 64, (c, w, h) => {
      c.fillStyle = '#3a2a22'; c.fillRect(0, 0, w, h);
      for (let y = 0; y < h; y += 16) for (let x = ((y / 16) % 2) * 16; x < w + 16; x += 32) {
        const k = 0.8 + hash2(x, y) * 0.35; c.fillStyle = `rgb(${122 * k | 0},${92 * k | 0},${70 * k | 0})`; c.fillRect(x - 15, y + 1, 30, 14);
        c.fillStyle = `rgba(255,220,180,${0.12 * k})`; c.fillRect(x - 15, y + 1, 30, 2);
      }
      for (let i = 0; i < 60; i++) { c.fillStyle = 'rgba(20,10,5,0.35)'; c.fillRect((hash2(i, 5) * w) | 0, (hash2(i, 6) * h) | 0, 2, 1); }
    }),
    floor: T.tiles('#4a4038', '#3e3630', '#1e1a16', 2, 32, 31, 0.3),
    ceil: T.tiles('#3a3632', '#34302c', '#1a1816', 2, 32, 32, 0.2),
    metal: T.metal('#6a6e74', 33, 32, 0.2),
  };
}

/**
 * gameLevel(E, name) -> { S, panels[{m, c:Vector3, n:Vector3}], demo (free-standing panel), floorM, bounds }
 * Corridor x in [-1.5, 1.5], z from 2 to -14 (with a ceiling); room z in [-22, -14], x in [-5, 5] (open to a red sky).
 */
export function gameLevel(E, name) {
  const { geo, ps1 } = E; const tx = gameTex(E);
  const S = E.set(name, { fog: { color: 0x3a0c08, near: 6, far: 26 }, background: 0x3a0c08, ambient: 0x3a2a22, hemi: { sky: 0x8a4a3a, ground: 0x2a1a12 }, post: { ...LOOKS.night, saturation: 1.1, exposure: 1.1 }, near: 0.03 });
  S.groundY = 0; S.wrap = 0.4;
  const wallM = ps1({ map: tx.brick, affine: 0.9 }), panels = [];
  const panel = (x, z, ry, w = 2, h = 3) => {
    const g = new THREE.PlaneGeometry(w, h, 1, 1); g.translate(0, h / 2, 0);
    const m = new THREE.Mesh(g, wallM); m.position.set(x, 0, z); m.rotation.y = ry; m.name = 'game_wall'; m.userData.shell = true; S.add(m);
    const n = new THREE.Vector3(Math.sin(ry), 0, Math.cos(ry)); panels.push({ m, c: new THREE.Vector3(x, h / 2, z), n }); return m;
  };
  for (let z = 1; z >= -13; z -= 2) { panel(-1.5, z, Math.PI / 2); panel(1.5, z, -Math.PI / 2); }       // corridor sides face inward
  panel(0, 2, Math.PI, 3);                                                                                // corridor start
  for (let x = -4; x <= 4; x += 2) panel(x, -22, 0);                                                      // room back
  for (let z = -15; z >= -21; z -= 2) { panel(-5, z, Math.PI / 2); panel(5, z, -Math.PI / 2); }         // room sides
  for (const x of [-3.25, 3.25]) panel(x, -14, Math.PI, 3.5);                                             // room front, either side of the corridor mouth
  const floorM = geo.mesh(geo.plane(3, 16, { mpr: 1.5, maxEdge: 3 }), { map: tx.floor, affine: 1.0 }, { z: -6, name: 'game_floor' }); floorM.userData.shell = true; S.add(floorM);
  const roomF = geo.mesh(geo.plane(10, 8, { mpr: 1.5, maxEdge: 5 }), { map: tx.floor, affine: 1.0 }, { z: -18, name: 'game_floor_room' }); roomF.userData.shell = true; S.add(roomF);
  const ceil = geo.mesh(geo.plane(3, 16, { mpr: 1.5, maxEdge: 3 }), { map: tx.ceil, affine: 1.0 }, { y: 3, z: -6, rx: Math.PI, name: 'game_ceiling' }); ceil.userData.shell = true; S.add(ceil);
  // the free-standing demo panel in the room (paper-thin, painted on one side)
  const demo = panel(0, -18.5, 0); demo.name = 'demo_wall';
  // torches + pickups (original props)
  for (const [x, z, ry] of [[-4.9, -17, Math.PI / 2], [4.9, -19, -Math.PI / 2], [-1.4, -4, Math.PI / 2], [1.4, -9, -Math.PI / 2]]) {
    const t = new THREE.Group(); t.position.set(x, 1.8, z); t.rotation.y = ry; S.add(t);
    t.add(geo.mesh(geo.box(0.12, 0.3, 0.12), { color: 0x2a1a10 }, { z: 0.08, name: 'sconce' }));
    const fl = geo.mesh(geo.box(0.1, 0.16, 0.1), { color: 0, emissive: 0xffa040, lit: false }, { y: 0.22, z: 0.08, name: 'flame' }); fl.userData.noCollide = true; t.add(fl);
    const wp = new THREE.Vector3(0, 0.2, 0.5).applyAxisAngle(new THREE.Vector3(0, 1, 0), ry).add(t.position); S.point(wp.toArray(), 0xffa050, 1.5, 6);
  }
  for (const [x, z, c] of [[0.6, -7, 0x3ac83a], [-3, -20, 0x3a6ae8], [3.4, -16, 0xe8c83a]]) { const b = geo.mesh(geo.box(0.3, 0.3, 0.3, { base: true }), { color: c, emissive: new THREE.Color(c).multiplyScalar(0.25).getHex(), spec: 0.4 }, { x, z, name: 'pickup' }); S.prop(b, { name: 'pickup' + x }); }
  S.point([0, 2.6, -18], 0xff8a60, 0.9, 9);
  return { S, panels, demo, tx, floors: [floorM, roomF], ceil };
}

/** Pixel-art first-person pistol + HUD bar (2D overlay, original drawing). bob 0..1 */
export function drawGun(ctx, W, H, t, { bob = 1, flash = false } = {}) {
  const s = 11, x0 = W / 2 - 8 * s + Math.sin(t * 6) * 8 * bob, y0 = H * 0.66 + Math.abs(Math.cos(t * 6)) * 10 * bob;
  const px = (x, y, w, h, c) => { ctx.fillStyle = c; ctx.fillRect(x0 + x * s, y0 + y * s, w * s, h * s); };
  if (flash) { px(6, -4, 4, 3, '#ffe86a'); px(7, -5, 2, 1, '#fff8c8'); }
  px(7, -1, 2, 1, '#6a6a74');                                   // front sight
  px(5, 0, 6, 4, '#3a3a42'); px(5, 0, 6, 1, '#5e5e68'); px(6, 1, 1, 2, '#2a2a30'); px(9, 1, 1, 2, '#2a2a30'); // slide + grip serrations
  px(4, 4, 8, 2, '#2a2a30');                                    // frame
  px(3, 6, 10, 7, '#c8906a'); px(3, 6, 10, 1, '#dca47e'); px(4, 8, 1, 4, '#a87050'); px(6, 8, 1, 4, '#a87050'); px(8, 8, 1, 4, '#a87050'); px(10, 8, 1, 4, '#a87050'); // hand + knuckles
  px(2, 5, 2, 4, '#c8906a');                                    // thumb
  px(2, 13, 12, 5, '#3a5a8a'); px(2, 13, 12, 1, '#4a6a9a');      // blue sleeve
  ctx.fillStyle = '#2a1a14'; ctx.fillRect(0, H * 0.9, W, H * 0.1); ctx.fillStyle = '#c83a2a'; ctx.font = 'bold 30px VT323, monospace'; ctx.fillText('HP 100', 24, H * 0.955); ctx.fillStyle = '#e8c83a'; ctx.fillText('AMMO 50', W - 140, H * 0.955);
}
