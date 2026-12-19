// Electronics lab kit: analog oscilloscope, function generator, breadboard, probe cable, phosphor trace.
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { T, liveTex } from '../core/tex.js';
import { box, cyl, mesh, blobShadow, heightAO, decal } from '../core/geo.js';
import { RNG } from '../core/prng.js';

/**
 * Phosphor trace simulator. state: { sweepHz, sigHz, amp, mode: 'flat'|'free'|'trig', timeZoom, persist }
 * Returns liveTex whose update(t) paints a green phosphor screen with persistence + graticule.
 */
export function phosphor({ w = 128, h = 96, state }) {
  const S = state;
  const beamAt = (tt) => {
    // horizontal: sawtooth sweep (flyback blanked). Triggered mode restarts the sweep on a rising zero crossing.
    const f = S.sweepHz * (S.timeZoom || 1);
    let ph;
    // 'spot': the beam held still at one point (S.spotX/S.spotY in -1..1), for "wherever they hit, it glows"
    if (S.mode === 'spot') return { x: S.spotX || 0, y: S.spotY || 0, ph: 0 };
    if (S.mode === 'trig') { const per = 1 / S.sigHz, cycles = Math.max(1, Math.round(S.sigHz / f)); const span = per * cycles; ph = (tt % span) / span; }
    else ph = (tt * f) % 1;
    const x = ph * 2 - 1;
    const y = S.mode === 'flat' ? 0 : Math.sin(2 * Math.PI * S.sigHz * tt) * S.amp + (S.mode === 'flat' ? 0 : 0.12 * Math.sin(2 * Math.PI * S.sigHz * 3 * tt) * S.amp);
    return { x, y: y + (S.dc || 0), ph }; // S.dc: DC offset (volts knob); default 0 keeps v1 identical
  };
  const tex = liveTex(w, h, (c, W, H, t) => {
    c.fillStyle = '#031006'; c.fillRect(0, 0, W, H);
    c.fillStyle = '#0c2a14'; for (let i = 1; i < 10; i++) c.fillRect(Math.round(i * W / 10), 0, 1, H); for (let j = 1; j < 8; j++) c.fillRect(0, Math.round(j * H / 8), W, 1);
    c.fillStyle = '#16402a'; c.fillRect(W / 2, 0, 1, H); c.fillRect(0, H / 2, W, 1);
    const persist = S.persist ?? 0.12, dt = 1 / 2400, n = Math.floor(persist * 2400);
    let prev = null;
    for (let k = n; k >= 0; k--) {
      const b = beamAt(t - k * dt); const px = (b.x * 0.46 + 0.5) * W, py = (0.5 - b.y * 0.4) * H;
      if (prev && Math.abs(px - prev[0]) < W * 0.5) { const a = Math.exp(-k * dt / (persist * 0.45)); c.strokeStyle = `rgba(120,255,150,${a})`; c.lineWidth = 1.5; c.beginPath(); c.moveTo(prev[0], prev[1]); c.lineTo(px, py); c.stroke(); }
      prev = [px, py];
    }
    const b = beamAt(t); const bx = (b.x * 0.46 + 0.5) * W, by = (0.5 - b.y * 0.4) * H;
    // S.glow (0..1): phosphor bloom around the beam spot (default 0 = v1 look unchanged)
    if (S.glow > 0) { const r = 2 + S.glow * W * 0.22; const gr = c.createRadialGradient(bx, by, 0, bx, by, r); gr.addColorStop(0, 'rgba(200,255,210,0.95)'); gr.addColorStop(0.35, 'rgba(90,255,130,0.7)'); gr.addColorStop(1, 'rgba(40,200,90,0)'); c.fillStyle = gr; c.beginPath(); c.arc(bx, by, r, 0, 7); c.fill(); }
    c.fillStyle = '#e8ffe8'; c.fillRect(bx - 1, by - 1, 3, 3);
  });
  return { tex: tex.tex, update: tex.update, beamAt };
}

/** Bench oscilloscope (1970s-80s analog). Faces +Z. userData: screen mesh, knobs[], screenCenter. */
export function oscilloscope({ screen = null } = {}) {
  const g = new THREE.Group(); g.name = 'oscilloscope';
  const W = 0.36, H = 0.2, D = 0.42;
  g.add(mesh(heightAO(box(W, H, D, { base: true }), { y0: 0, y1: 0.06, min: 0.7 }), { map: T.metal('#4a5a52', 31, 32, 0.05), vcol: true, spec: 0.3 }, { name: 'scope_case' }));
  g.add(mesh(box(W - 0.01, H - 0.01, 0.012, { base: true }), { color: 0x2a2e2c }, { y: 0.005, z: D / 2, name: 'scope_panel' }));
  // CRT window (left) with bezel
  g.add(mesh(box(0.15, 0.125, 0.012), { color: 0x0a0c0a }, { x: -0.08, y: 0.105, z: D / 2 + 0.008, name: 'scope_bezel' }));
  const scr = mesh(new THREE.PlaneGeometry(0.13, 0.1), { map: screen, lit: false, emFog: 1, affine: 0 }, { x: -0.08, y: 0.105, z: D / 2 + 0.0145, name: 'scope_screen' });
  g.add(scr); g.userData.screen = scr;
  // knobs (right side): big TIME/DIV + VOLTS/DIV + small ones
  const knobs = [];
  const knob = (x, y, r, col, name) => { const k = new THREE.Group(); k.position.set(x, y, D / 2 + 0.006); k.name = name; k.add(mesh(cyl(r, r * 1.05, 0.018, 12).rotateX(Math.PI / 2), { color: col, spec: 0.4 }, { z: 0.009, name: 'knob_body' })); k.add(mesh(box(r * 0.25, r * 0.9, 0.004), { color: 0xe8e8e0 }, { y: r * 0.45, z: 0.019, name: 'knob_mark' })); g.add(k); knobs.push(k); return k; };
  knob(0.07, 0.14, 0.022, 0x1a1a1a, 'knob_time'); knob(0.13, 0.14, 0.018, 0x1a1a1a, 'knob_volts');
  knob(0.07, 0.07, 0.011, 0x8a2a2a, 'knob_trig'); knob(0.11, 0.07, 0.011, 0x2a2a2a, 'knob_pos'); knob(0.15, 0.07, 0.011, 0x2a2a2a, 'knob_int');
  const lab = T.draw('scopepanel', 64, 32, (c, w, h) => { c.fillStyle = '#2a2e2c'; c.fillRect(0, 0, w, h); c.fillStyle = '#c8d0c8'; c.font = '5px monospace'; c.fillText('TIME/DIV', 2, 8); c.fillText('VOLTS', 34, 8); c.fillText('TRIG', 2, 26); });
  g.add(mesh(new THREE.PlaneGeometry(0.15, 0.075), decal(ps1({ map: lab })), { x: 0.1, y: 0.12, z: D / 2 + 0.0065, name: 'scope_labels' }));
  // BNC inputs + power LED
  for (const x of [0.06, 0.1]) g.add(mesh(cyl(0.007, 0.007, 0.02, 8).rotateX(Math.PI / 2), { color: 0xc8c8c0, spec: 0.8, env: T.envSoftbox('studio'), envStr: 0.4 }, { x, y: 0.025, z: D / 2 + 0.01, name: 'bnc' }));
  g.add(mesh(box(0.008, 0.008, 0.004), { color: 0, emissive: 0xff3010 }, { x: 0.155, y: 0.025, z: D / 2 + 0.008, name: 'scope_led' }));
  // handle on top
  g.add(mesh(box(0.2, 0.015, 0.02), { color: 0x1a1a1a }, { y: H + 0.03, name: 'scope_handle' }));
  for (const s of [-1, 1]) g.add(mesh(box(0.015, 0.03, 0.02, { base: true }), { color: 0x1a1a1a }, { x: s * 0.095, y: H, name: 'scope_handle_post' }));
  g.add(blobShadow(W * 1.3, D * 1.2, { strength: 0.55, inner: 0.5 }));
  g.userData.knobs = knobs; g.userData.screenCenter = new THREE.Vector3(-0.08, 0.105, D / 2 + 0.03);
  return g;
}

/** Function generator with a 7-seg style frequency display. Faces +Z. */
export function functionGenerator({ display = null } = {}) {
  const g = new THREE.Group(); g.name = 'functionGenerator';
  const W = 0.26, H = 0.1, D = 0.28;
  g.add(mesh(box(W, H, D, { base: true }), { map: T.metal('#8a8a84', 5, 32, 0.05), spec: 0.3 }, { name: 'gen_case' }));
  g.add(mesh(box(W - 0.01, H - 0.01, 0.01, { base: true }), { color: 0x2a2a2a }, { y: 0.005, z: D / 2, name: 'gen_panel' }));
  g.add(mesh(new THREE.PlaneGeometry(0.09, 0.028), { map: display, lit: false }, { x: -0.06, y: 0.06, z: D / 2 + 0.006, name: 'gen_display' }));
  for (let i = 0; i < 3; i++) g.add(mesh(box(0.018, 0.012, 0.008), { color: [0x8a2a2a, 0x2a2a2a, 0x2a2a2a][i] }, { x: 0.02 + i * 0.024, y: 0.06, z: D / 2 + 0.006, name: 'gen_button' }));
  g.add(mesh(cyl(0.016, 0.016, 0.015, 12).rotateX(Math.PI / 2), { color: 0x1a1a1a }, { x: 0.09, y: 0.035, z: D / 2 + 0.008, name: 'gen_knob' }));
  g.add(mesh(cyl(0.007, 0.007, 0.02, 8).rotateX(Math.PI / 2), { color: 0xc8c8c0, spec: 0.8 }, { x: -0.07, y: 0.025, z: D / 2 + 0.01, name: 'bnc' }));
  g.add(blobShadow(W * 1.3, D * 1.2, { strength: 0.5, inner: 0.5 }));
  return g;
}

/** Breadboard with a few components (resistors, an IC, LED, jumper wires). Top at y≈0.01. */
export function breadboard({ seed = 3 } = {}) {
  const g = new THREE.Group(); g.name = 'breadboard'; const r = new RNG(seed);
  const holes = T.draw('bbholes', 64, 24, (c, w, h) => { c.fillStyle = '#e8e4d8'; c.fillRect(0, 0, w, h); c.fillStyle = '#6a6a64'; for (let y = 2; y < h - 1; y += 2) { if (y === 12) continue; for (let x = 1; x < w; x += 2) c.fillRect(x, y, 1, 1); } c.fillStyle = '#c83a3a'; c.fillRect(0, 0, w, 1); c.fillStyle = '#3a5ac8'; c.fillRect(0, h - 1, w, 1); });
  const b = mesh(box(0.165, 0.009, 0.055, { base: true }), { color: 0xe8e4d8 }, { name: 'bb_body' });
  const uv = b.geometry.attributes.uv, p = b.geometry.attributes.position, n = b.geometry.attributes.normal;
  for (let i = 0; i < uv.count; i++) if (n.getY(i) > 0.5) uv.setXY(i, p.getX(i) / 0.165 + 0.5, -p.getZ(i) / 0.055 + 0.5);
  b.material.uniforms.map.value = holes; b.material.uniforms.uHasMap.value = 1; g.add(b);
  const ic = mesh(box(0.025, 0.006, 0.01, { base: true }), { color: 0x151515 }, { x: -0.02, y: 0.009, name: 'bb_ic' }); g.add(ic);
  for (let i = 0; i < 3; i++) { const res = mesh(cyl(0.0022, 0.0022, 0.012, 6).rotateZ(Math.PI / 2), { color: 0xc8a878 }, { x: 0.03 + i * 0.012, y: 0.013, z: -0.01 + i * 0.008, name: 'bb_res' }); g.add(res); }
  g.add(mesh(new THREE.SphereGeometry(0.003, 6, 4), { color: 0, emissive: 0xff2020 }, { x: 0.06, y: 0.014, z: 0.012, name: 'bb_led' }));
  const wireCols = [0xc83a3a, 0x3a5ac8, 0x3ab86a, 0xd8c040];
  for (let i = 0; i < 5; i++) { const x0 = r.range(-0.07, 0.07), x1 = r.range(-0.07, 0.07); const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(x0, 0.009, r.range(-0.02, 0.02)), new THREE.Vector3((x0 + x1) / 2, 0.025, 0), new THREE.Vector3(x1, 0.009, r.range(-0.02, 0.02))); g.add(mesh(new THREE.TubeGeometry(curve, 8, 0.0012, 4), { color: wireCols[i % 4] }, { name: 'bb_wire' })); }
  g.add(blobShadow(0.22, 0.09, { strength: 0.45 }));
  return g;
}

/** Probe cable between two world points (sagging), with a probe tip at `to`. */
export function probeCable(from, to, { sag = 0.08, color = 0x1a1a1a } = {}) {
  const g = new THREE.Group(); g.name = 'probe';
  const a = new THREE.Vector3(...from), b = new THREE.Vector3(...to); const mid = a.clone().lerp(b, 0.5); mid.y -= sag;
  g.add(mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, mid, b), 20, 0.0025, 5), { color }, { name: 'probe_cable' }));
  g.add(mesh(cyl(0.004, 0.006, 0.05, 8), { color: 0x2a2a2a, spec: 0.3 }, { x: b.x, y: b.y, z: b.z, name: 'probe_body' }));
  g.add(mesh(cyl(0.0006, 0.0006, 0.012, 4), { color: 0xd8d8d0, spec: 0.9 }, { x: b.x, y: b.y - 0.012, z: b.z, name: 'probe_tip' }));
  return g;
}
