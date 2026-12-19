// hello_ps1: the starter video. It touches every system once, so copy it when you start a new short.
//   - two sets (a dressed 90s office + a concept void), cut between with VO-anchored hard cuts (E.beats)
//   - the procedural cast (castMember: pose / face / look) and a mocap-driven GLB (glbCharacter + motion library)
//   - auto-framed cameras (E.camFor), a literal on-screen demo (a triangle snapping to a pixel grid)
//   - small yellow lowercase captions, a bigText pop, and a flash cut
// Timing comes from videos/hello_ps1/words.json (placeholder from tools/fake-words.mjs until a real VO is ingested).
import { office90s, voidSet, POSES } from '../_kit/v2kit.js';
import { seated } from '../../engine/assets/people.js';
import { glbCharacter } from '../../engine/assets/glbrig.js';
import { loadMotionLibrary } from '../../engine/core/motion.js';

const clamp01 = (x) => Math.max(0, Math.min(1, x));
const ease = (x) => { const k = clamp01(x); return k * k * (3 - 2 * k); };

export default {
  meta: { title: 'Hello PS1', fps: 30, res: [540, 960], snap: 1.5 },
  async build(E) {
    const { THREE, geo, text, G } = E;

    // ---------- set 1: the office (desk, CRT, console, hero seated typing)
    // the CRT shows a (static) game frame; pass a liveTex or E.rtt() texture instead for a live screen
    const game = E.T.draw('hello_game', 64, 48, (c, w, h) => { c.fillStyle = '#3a6ad8'; c.fillRect(0, 0, w, h); c.fillStyle = '#6a8a3a'; c.fillRect(0, 30, w, 18); c.fillStyle = '#8a7a6a'; c.beginPath(); c.moveTo(6, 30); c.lineTo(22, 10); c.lineTo(40, 30); c.fill(); c.fillStyle = '#e03a3a'; c.fillRect(44, 22, 6, 8); });
    const of = office90s(E, { screen: game });
    const H = of.hero, hu = H.userData;

    // ---------- set 2: concept void with the snap-grid demo and a mocap mannequin
    const V = voidSet(E, 'void', 'circuit');
    const cell = 0.25;
    const gridTex = E.T.draw('hello_grid', 64, 96, (c, w, h) => { c.clearRect(0, 0, w, h); c.fillStyle = 'rgba(160,255,230,0.9)'; for (let x = 0; x <= w; x += 8) c.fillRect(Math.min(x, w - 1), 0, 1, h); for (let y = 0; y <= h; y += 8) c.fillRect(0, Math.min(y, h - 1), w, 1); });
    const grid = geo.mesh(new THREE.PlaneGeometry(8 * cell, 12 * cell), { map: gridTex, lit: false, alphaTest: 0.5, emissive: 0x1a4a40, affine: 0 }, { y: 1.5, name: 'pixel_grid' }); grid.userData.noCollide = true; V.add(grid);
    // custom geometry MUST carry normal + uv attributes for the PS1 shader (F-044)
    const triG = new THREE.BufferGeometry();
    triG.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(9), 3));
    triG.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
    triG.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0.5, 1], 2));
    const tri = new THREE.Mesh(triG, E.ps1({ color: 0xff3a8a, emissive: 0x801040, side: THREE.DoubleSide, lit: false })); tri.name = 'triangle'; V.add(tri);
    const base = [[-0.7, 0.6], [0.8, 1.0], [0.05, 2.6]];
    const updTri = (t, snap) => {
      const a = triG.attributes.position;
      base.forEach(([x, y], i) => { let px = x + Math.sin(t * 1.3 + i * 2) * 0.22, py = y + Math.cos(t * 1.1 + i) * 0.18; if (snap) { px = Math.round(px / cell) * cell; py = Math.round(py / cell) * cell; } a.setXYZ(i, px, py, 0.01); });
      a.needsUpdate = true; triG.computeBoundingBox(); triG.computeBoundingSphere();
    };
    // the mannequin that ships inside the Quaternius UAL pack (CC0), driven by its own mocap through the retargeter
    const lib = await loadMotionLibrary('/assets/anim/quaternius_ual/UAL_Standard.glb');
    const M = await glbCharacter(E, V, { url: '/assets/anim/quaternius_ual/UAL_Standard.glb', height: 1.75, name: 'mannequin', lib }); V.add(M); const mu = M.userData;
    const vWalk = mu.speed('Walk_Loop');
    // a floor under the mannequin (V-FEET: grounded characters need a support surface), and a camera that travels
    // exactly as far as the walk does in its beat (beat length from the VO timing)
    const floor = geo.mesh(geo.box(14, 0.1, 4, { mpr: 0.5 }), { map: E.T.tiles('#4a6a70', '#3a5a60', '#1a2a30', 4) }, { y: -0.05, z: 0, name: 'void_floor' }); V.add(floor);
    const walkDur = E.words ? E.at('moved like a') - E.at('But then') : 3;
    const x1 = -1.3 + vWalk * walkDur;

    const capGroups = E.words ? text.makeCaptions(E.words, { maxWords: 4, maxChars: 20, pause: 0.25 }) : [];
    let snapOn = false;

    E.beats([
      // hook: frame 1 is already a composed, busy image (no fade-in)
      { at: 0, set: 'office', cam: E.camFor(H, 'MS', { az: 68, el: 12, move: 'push' }), subjects: [H], do: (lt, u, t) => hu.pose(seated(POSES.type)) },
      { at: 'his whole world', set: 'office', cam: E.camFor(of.crt, 'CU', { az: -55, el: 8, move: 'push' }), subjects: [of.crt], do: () => { hu.pose(seated(POSES.type)); G.uSnap.value = 4; } },
      { at: 'You see', set: 'office', cam: E.camFor(H, 'CU', { az: 60, el: 5, move: 'push' }), subjects: [H], do: (lt) => { hu.pose(seated(POSES.think)); hu.face('confused'); hu.look(0.3, 0.1); } },
      // the literal proof: floating vs snapped corners (would this frame look different if the claim were false? yes)
      { at: 'fractions of a', set: 'void', cam: { pos: [[0, 1.6, 4.6], [0, 1.6, 4.4]], look: [[0, 1.6, 0], [0, 1.6, 0]], fov: 50 }, subjects: [tri], do: (lt, u, t) => { snapOn = false; updTri(t, false); M.visible = false; } },
      { at: 'snapped to the', set: 'void', flash: 0.4, cam: { pos: [[0, 1.6, 3.7], [0, 1.6, 3.5]], look: [[0, 1.6, 0], [0, 1.6, 0]], fov: 50 }, subjects: [tri], do: (lt, u, t) => { snapOn = true; updTri(t, true); M.visible = false; } },
      // the turn: mocap walk, moving at the clip's measured speed so the feet don't skate
      { at: 'But then', set: 'void', cam: { pos: [[-1.3, 1.2, 3.6], [x1, 1.2, 3.6]], look: [[-1.3, 0.95, 0], [x1, 0.95, 0]], fov: 50, ease: 'linear' }, subjects: [M], do: (lt, u, t) => { tri.visible = false; grid.visible = false; M.position.set(-1.3 + lt * vWalk, 0, 0); M.rotation.y = Math.PI / 2; mu.play('Walk_Loop', lt); } },
      { at: 'moved like a', set: 'void', cam: E.camFor(M, 'FS', { az: 30, move: 'orbit', deg: 25 }), subjects: [M], do: (lt, u, t) => { tri.visible = false; grid.visible = false; M.position.set(0, 0, 0); M.rotation.y = 0; const w = ease(lt / 0.5); mu.play('Idle_Loop', t); mu.over({ RightArm: [-0.75, 0.7, 0.12], RightForeArm: [-0.1 + Math.sin(t * 5.5) * 0.55, 1, 0.12] }, w); mu.look(0.25, 0); } },
      // payoff: a literal gag (it WAS a real person: mocap), deadpan
      { at: 'because it was', set: 'office', cam: E.camFor(H, 'MCU', { az: 65, move: 'push' }), subjects: [H], do: () => { hu.pose(seated(POSES.shrug)); hu.face('smug'); } },
    ]);

    return {
      // update() resets shared state every frame BEFORE the beat's do() runs (docs: frame order)
      update(t) { G.uSnap.value = 1.5; tri.visible = true; grid.visible = true; M.visible = true; mu.reset(); hu.face('neutral'); hu.look(0, 0); },
      overlay(ctx, t, info) {
        text.captionsShort(ctx, capGroups, t, E.W, E.H);
        if (info.shot.set === 'void' && tri.visible) text.bigText(ctx, snapOn ? 'SNAP' : '0.37 px', E.W / 2, E.H * 0.16, { size: 60, color: snapOn ? '#ff3a8a' : '#6aff3a', appear: Math.min(1, info.lt / 0.25) });
        return true;
      },
    };
  },
};
