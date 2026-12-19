// v7 office detail pass: Rick's sets read as "many different one-off objects" (repeated edge blocks RC 3.6 % vs ours 9.3 %,
// edge-map complexity RC 38.3 vs 31.3). So: every desk gets its own clutter, monitors/chairs are built from parts, walls get dressed.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon} from '../../engine/look/look';
import {drawClock} from '../../engine/look/draw';
import {ROOM} from './stage';
import type {V3} from '../../engine/core/clock';

const [RX, RZ] = [ROOM.x, ROOM.z];
const INKC = '#241726', FONT = '"Archivo Black", Impact, sans-serif';
export const cv = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };
export const tx = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
export const txt = (g: CanvasRenderingContext2D, t: string, x: number, y: number, px: number, col: string) => { g.fillStyle = col; g.font = `${px}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, x, y); };
export const ink = (g: CanvasRenderingContext2D, lw: number) => { g.strokeStyle = INKC; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round'; };
export const rnd = (s: number) => () => (s = (s * 16807) % 2147483647) / 2147483647;

// ---- drawn art (original, no logos) ----
function drawFrameArt(kind: number) {
  const [c, g] = cv(256, 320); ink(g, 6);
  if (kind === 0) {   // motivational poster: mountain + flag
    const sk = g.createLinearGradient(0, 0, 0, 240); sk.addColorStop(0, '#3a6ea8'); sk.addColorStop(1, '#f2b46a'); g.fillStyle = sk; g.fillRect(0, 0, 256, 320);
    g.fillStyle = '#4a4a6a'; g.beginPath(); g.moveTo(10, 240); g.lineTo(128, 60); g.lineTo(246, 240); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = '#f4f1ea'; g.beginPath(); g.moveTo(98, 106); g.lineTo(128, 60); g.lineTo(158, 106); g.lineTo(140, 98); g.lineTo(128, 112); g.lineTo(114, 96); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(128, 60); g.lineTo(128, 24); g.stroke(); g.fillStyle = '#c8432a'; g.fillRect(128, 24, 34, 20);
    g.fillStyle = '#1c1a22'; g.fillRect(0, 248, 256, 72); txt(g, 'TEAMWORK', 128, 280, 32, '#f6e7b4');
  } else if (kind === 1) {   // growth chart
    g.fillStyle = '#fbf7ec'; g.fillRect(0, 0, 256, 320); txt(g, 'Q2 GROWTH', 128, 36, 28, INKC);
    g.lineWidth = 2; g.strokeStyle = '#c9c4ba'; for (let y = 90; y < 300; y += 40) { g.beginPath(); g.moveTo(24, y); g.lineTo(236, y); g.stroke(); }
    ink(g, 8); g.strokeStyle = '#2f8a5a'; g.beginPath(); [[30, 270], [70, 240], [110, 252], [150, 180], [190, 150], [228, 92]].forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke();
    g.fillStyle = '#2f8a5a'; g.beginPath(); g.moveTo(236, 80); g.lineTo(212, 92); g.lineTo(232, 108); g.closePath(); g.fill();
  } else if (kind === 2) {   // employee of the month
    g.fillStyle = '#f6b234'; g.fillRect(0, 0, 256, 320); txt(g, 'EMPLOYEE', 128, 30, 26, INKC); txt(g, 'OF THE MONTH', 128, 60, 20, INKC);
    g.fillStyle = '#3d4a66'; g.beginPath(); g.moveTo(58, 300); g.quadraticCurveTo(128, 200, 198, 300); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = '#fbf7ec'; g.beginPath(); g.arc(128, 170, 62, 0, 7); g.fill(); g.stroke();
    g.fillStyle = INKC; g.beginPath(); g.arc(106, 166, 7, 0, 7); g.arc(150, 166, 7, 0, 7); g.fill(); g.beginPath(); g.arc(128, 188, 22, 0.2, Math.PI - 0.2); g.stroke();
    g.fillStyle = '#5a3a2a'; g.beginPath(); g.ellipse(128, 118, 58, 22, 0, Math.PI, 0); g.fill();
  } else {   // invented map with pins
    g.fillStyle = '#7fb6c8'; g.fillRect(0, 0, 256, 320); g.fillStyle = '#e8d49a'; const r = rnd(7);
    for (const [x, y, s] of [[70, 90, 50], [170, 120, 60], [110, 220, 55], [200, 250, 35]]) { g.beginPath(); for (let a = 0; a < 6.3; a += 0.5) { const q = s * (0.7 + 0.4 * r()); g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q * 0.8); } g.closePath(); g.fill(); ink(g, 4); g.stroke(); }
    for (const [x, y, col] of [[80, 92, '#c8432a'], [180, 110, '#2c3449'], [118, 226, '#c8432a'], [168, 140, '#f6b234']] as [number, number, string][]) { g.fillStyle = col; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); ink(g, 3); g.stroke(); }
    g.fillStyle = '#1c1a22'; g.fillRect(0, 280, 256, 40); txt(g, 'OUR CLIENTS', 128, 300, 22, '#f6e7b4');
  }
  return tx(c);
}
function drawBoard() {   // whiteboard: sprint plan, arrows, sticky notes
  const [c, g] = cv(512, 330); g.fillStyle = '#f7f7f2'; g.fillRect(0, 0, 512, 330); txt(g, 'SPRINT 42', 120, 40, 34, '#2c5aa0');
  ink(g, 5); g.strokeStyle = '#2c5aa0'; for (const [x, y] of [[40, 90], [200, 90], [360, 90]]) g.strokeRect(x, y, 120, 70);
  g.beginPath(); g.moveTo(160, 125); g.lineTo(200, 125); g.moveTo(320, 125); g.lineTo(360, 125); g.stroke();
  g.strokeStyle = '#c8432a'; g.beginPath(); for (let i = 0; i < 4; i++) { g.moveTo(50, 200 + i * 28); for (let x = 50; x < 260; x += 12) g.lineTo(x, 200 + i * 28 + ((x / 12) % 2 ? -5 : 4)); } g.stroke();
  g.strokeStyle = '#2f8a5a'; g.beginPath(); g.arc(380, 240, 50, 0.3, 5.9); g.stroke(); txt(g, 'LAUNCH?', 380, 240, 22, '#2f8a5a');
  for (const [x, y, col] of [[470, 30, '#ffe066'], [440, 120, '#ff9fb0'], [300, 280, '#9fe0ff'], [180, 280, '#ffe066']] as [number, number, string][]) { g.fillStyle = col; g.fillRect(x - 28, y - 22, 56, 50); g.fillStyle = 'rgba(36,23,38,0.6)'; g.fillRect(x - 20, y - 8, 40, 4); g.fillRect(x - 20, y + 4, 30, 4); }
  ink(g, 10); g.strokeRect(0, 0, 512, 330); return tx(c);
}
function drawKeys() { const [c, g] = cv(256, 96); g.fillStyle = '#2a2630'; g.fillRect(0, 0, 256, 96); g.fillStyle = '#5a5668';
  for (let r = 0; r < 4; r++) for (let k = 0; k < 14; k++) g.fillRect(6 + k * 17.5 + (r % 2) * 5, 8 + r * 21, 14, 16); g.fillRect(60, 8 + 4 * 21 - 8, 120, 12); return tx(c); }
function drawDrawers(n: number, base: string, knob: string) { const [c, g] = cv(128, 192), h = 176 / n; g.fillStyle = base; g.fillRect(0, 0, 128, 192); ink(g, 4);   // v7b: each pedestal its own (repeats read as copies)
  for (let i = 0; i < n; i++) { g.strokeRect(8, 8 + i * h, 112, h - 7); g.fillStyle = knob; if (n === 2) { g.beginPath(); g.arc(64, 8 + i * h + h / 2 - 4, 7, 0, 7); g.fill(); g.stroke(); } else { g.fillRect(44, 4 + i * h + h / 2 - 4, 40, 8); g.strokeRect(44, 4 + i * h + h / 2 - 4, 40, 8); } }
  g.fillStyle = '#fbf7ec'; g.fillRect(16, 14, 26, 10); return tx(c); }
function drawScreen(kind: number) {   // v7b: every monitor shows its own work (was: the same DOWNLOAD COMPLETE x5)
  const [c, g] = cv(256, 160), r = rnd(kind + 11);
  if (kind === 0) { g.fillStyle = '#dfe6dc'; g.fillRect(0, 0, 256, 160); g.fillStyle = '#2f8a5a'; g.fillRect(0, 0, 256, 18); g.strokeStyle = '#c4ccc4'; g.lineWidth = 1.5;   // spreadsheet
    for (let x = 0; x <= 256; x += 42) { g.beginPath(); g.moveTo(x, 18); g.lineTo(x, 160); g.stroke(); } for (let y = 18; y <= 160; y += 14) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); }
    for (let i = 0; i < 40; i++) { g.fillStyle = r() < 0.15 ? '#c8432a' : '#3a3644'; g.fillRect(6 + (i % 6) * 42, 22 + Math.floor(i / 6) * 14, 12 + r() * 22, 6); } g.fillStyle = 'rgba(246,178,52,0.5)'; g.fillRect(84, 60, 42, 14); }
  else if (kind === 1) { g.fillStyle = '#dde3ec'; g.fillRect(0, 0, 256, 160); g.fillStyle = '#2c5aa0'; g.fillRect(0, 0, 60, 160);   // inbox
    for (let i = 0; i < 9; i++) { g.fillStyle = i === 1 ? '#dde8f6' : '#ffffff'; g.fillRect(64, 6 + i * 17, 188, 15); g.fillStyle = i < 3 ? '#241726' : '#8a8698'; g.fillRect(70, 10 + i * 17, 40 + r() * 30, 5); g.fillRect(130, 10 + i * 17, 60 + r() * 50, 4); }
    g.fillStyle = '#fbf7ec'; for (let i = 0; i < 5; i++) g.fillRect(8, 14 + i * 20, 40, 6); }
  else if (kind === 2) { g.fillStyle = '#1e2030'; g.fillRect(0, 0, 256, 160); const cols = ['#ff7a8a', '#7ad0ff', '#ffd36a', '#9ae07a', '#c8a0ff'];   // code
    for (let i = 0; i < 13; i++) { let x = 10 + (i % 4 === 1 ? 14 : i % 4 === 2 ? 28 : 0); g.fillStyle = '#4a4e66'; g.fillRect(2, 8 + i * 11.5, 5, 5); for (let k = 0; k < 3; k++) { const w = 10 + r() * 40; g.fillStyle = cols[Math.floor(r() * 5)]; g.fillRect(x, 8 + i * 11.5, w, 5); x += w + 5; } } }
  else { g.fillStyle = '#eef0f6'; g.fillRect(0, 0, 256, 160); g.fillStyle = '#5a3a8a'; g.fillRect(0, 0, 256, 20);   // team chat
    for (let i = 0; i < 6; i++) { const me = i % 3 === 2, w = 70 + r() * 90; g.fillStyle = me ? '#5a3a8a' : '#ffffff'; g.fillRect(me ? 246 - w : 30, 28 + i * 22, w, 16); g.fillStyle = ['#f6b234', '#2f8a5a', '#c8432a'][i % 3]; if (!me) { g.beginPath(); g.arc(16, 36 + i * 22, 8, 0, 7); g.fill(); } } }
  return tx(c); }
function drawPaperTop() { const [c, g] = cv(128, 176); g.fillStyle = '#fbf7ec'; g.fillRect(0, 0, 128, 176); g.fillStyle = '#9a96a6';
  for (let i = 0; i < 11; i++) g.fillRect(14, 20 + i * 13, i % 4 === 3 ? 60 : 100, 4); g.fillStyle = '#c8432a'; g.fillRect(14, 8, 40, 6); return tx(c); }
function drawBlinds() {   // window: daytime city behind half-open blinds
  const [c, g] = cv(256, 288), sk = g.createLinearGradient(0, 0, 0, 288); sk.addColorStop(0, '#7fb2e0'); sk.addColorStop(1, '#d8e8f0'); g.fillStyle = sk; g.fillRect(0, 0, 256, 288);
  g.fillStyle = '#8a9ab0'; [[0, 120, 60], [55, 80, 50], [100, 150, 70], [165, 60, 45], [205, 110, 51]].forEach(([x, top, w]) => { g.fillRect(x, top, w, 288 - top); g.fillStyle = '#e8f0f6'; for (let y = top + 12; y < 280; y += 22) for (let k = 8; k < w - 8; k += 14) g.fillRect(x + k, y, 6, 9); g.fillStyle = '#8a9ab0'; });
  g.fillStyle = '#e6e2d6'; for (let y = 0; y < 150; y += 14) g.fillRect(0, y, 256, 10); ink(g, 2); g.strokeStyle = 'rgba(36,23,38,0.5)'; for (let y = 10; y < 150; y += 14) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); }
  ink(g, 14); g.strokeRect(0, 0, 256, 288); g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 288); g.stroke(); return tx(c); }
export function drawSpines(seed: number) {   // a shelf row of binders + boxes, side on
  const [c, g] = cv(512, 128), r = rnd(seed + 3); g.fillStyle = '#3a3040'; g.fillRect(0, 0, 512, 128); let x = 4;
  const cols = ['#c8432a', '#2c5aa0', '#2f8a5a', '#f6b234', '#3d4a66', '#e8e2d2', '#8a4a9a'];
  while (x < 500) { const w = 26 + r() * 30, h = 80 + r() * 44, col = cols[Math.floor(r() * cols.length)]; g.fillStyle = col; g.fillRect(x, 128 - h, w, h); ink(g, 3); g.strokeRect(x, 128 - h, w, h);
    g.fillStyle = '#fbf7ec'; g.fillRect(x + w * 0.2, 128 - h * 0.7, w * 0.6, h * 0.25); x += w + 2 + (r() < 0.15 ? 20 : 0); }
  return tx(c); }
function drawRug() {   // v7b: worn rug, one centre medallion + scattered motifs (the diamond row read as a repeat)
  const [c, g] = cv(512, 256), r = rnd(5); g.fillStyle = '#7a3a3a'; g.fillRect(0, 0, 512, 256); g.fillStyle = '#9a7a4e'; g.fillRect(18, 18, 476, 220); g.fillStyle = '#5a3a4a'; g.fillRect(34, 34, 444, 188);
  ink(g, 5); g.strokeStyle = '#9a7a4e'; g.beginPath(); g.ellipse(256, 128, 90, 56, 0, 0, 7); g.stroke(); g.beginPath(); g.ellipse(256, 128, 50, 30, 0, 0, 7); g.stroke(); g.fillStyle = '#9a7a4e'; g.beginPath(); g.arc(256, 128, 12, 0, 7); g.fill();
  for (let i = 0; i < 9; i++) { const x = 60 + r() * 390, y = 50 + r() * 156; if (Math.abs(x - 256) < 110 && Math.abs(y - 128) < 70) continue; g.lineWidth = 3; g.beginPath(); const s = 8 + r() * 12; g.moveTo(x - s, y); g.lineTo(x, y - s); g.lineTo(x + s, y); g.lineTo(x, y + s); g.closePath(); g.stroke(); }
  return tx(c); }   // v10: rug tan #c8a46a -> #9a7a4e and no worn light patch (both were new highlights under the lamps)
function drawGrille() { const [c, g] = cv(128, 64); g.fillStyle = '#c8ccd2'; g.fillRect(0, 0, 128, 64); ink(g, 3); for (let x = 10; x < 128; x += 10) { g.beginPath(); g.moveTo(x, 6); g.lineTo(x, 58); g.stroke(); } g.strokeRect(2, 2, 124, 60); return tx(c); }
function drawLightPanel() { const [c, g] = cv(128, 128); g.fillStyle = '#ffffff'; g.fillRect(0, 0, 128, 128); g.strokeStyle = '#c8ccd6'; g.lineWidth = 3; for (let k = 32; k < 128; k += 32) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k, 128); g.moveTo(0, k); g.lineTo(128, k); g.stroke(); } ink(g, 8); g.strokeRect(0, 0, 128, 128); return tx(c); }
function drawSocket() { const [c, g] = cv(64, 64); g.fillStyle = '#f2efe6'; g.fillRect(0, 0, 64, 64); ink(g, 4); g.strokeRect(2, 2, 60, 60); g.fillStyle = INKC; g.fillRect(20, 20, 6, 14); g.fillRect(38, 20, 6, 14); g.beginPath(); g.arc(32, 44, 4, 0, 7); g.fill(); return tx(c); }

export const useOffice = () => useMemo(() => {
  const T = (o: THREE.MeshToonMaterialParameters) => lookToon(o);
  return {
    frames: [0, 1, 2, 3].map((k) => T({map: drawFrameArt(k)})), board: T({map: drawBoard()}), keys: T({map: drawKeys()}),
    drawers: [[3, '#4a5468', '#c9ccd6'], [2, '#8a5a32', '#f6b234'], [3, '#6a7a6a', '#2a2630'], [2, '#4a5468', '#c8432a'], [4, '#7a6a5a', '#c9ccd6']].map(([n, b, k]) => T({map: drawDrawers(n as number, b as string, k as string)})),
    screens: [0, 1, 2, 3].map((k) => new THREE.MeshBasicMaterial({map: drawScreen(k), color: new THREE.Color(0.9, 0.9, 0.9)})   /* v9: 1.15 white screens lifted highlights */), paperTop: T({map: drawPaperTop()}),
    blinds: T({map: drawBlinds()}), spines: [0, 1, 2, 3].map((k) => T({map: drawSpines(k)})), rug: T({map: drawRug()}), grille: T({map: drawGrille()}), socket: T({map: drawSocket()}), clock: T({map: drawClock()}),
    light: new THREE.MeshBasicMaterial({map: drawLightPanel(), color: new THREE.Color(0.7, 0.7, 0.68)}),   // v7b: 1.25 lifted highlights 8.1 -> 9.3 %; v9: 0.85 -> 0.7
    paper: T({color: '#f4efe2'}), frame: T({color: '#2a2630'}), oak: T({color: '#8a5a32'}), grey: T({color: '#8e94a2'}), dark: T({color: '#3a3644'}), metal: T({color: '#b8bcc8'}),
    red: T({color: '#c8432a'}), blue: T({color: '#2c5aa0'}), green: T({color: '#2f8a5a'}), yellow: T({color: '#f6b234'}), sticky: T({color: '#ffe066'}), pink: T({color: '#ff9fb0'}),
    leaf: T({color: '#4f9a46'}), pot: T({color: '#d07a3a'}), water: T({color: '#7ec4e8'}), cooler: T({color: '#e8e6e0'}), coat: T({color: '#7a4a3a'}), cardboard: T({color: '#b88a56'}),
    led: new THREE.MeshBasicMaterial({color: new THREE.Color(0.3, 2.2, 0.8)}),
  };
}, []);
type M = ReturnType<typeof useOffice>;

export const box = new THREE.BoxGeometry(1, 1, 1), cyl = new THREE.CylinderGeometry(1, 1, 1, 16), cone = new THREE.CylinderGeometry(0.4, 1, 1, 16, 1, true), ico = new THREE.IcosahedronGeometry(1, 1),
  torus = new THREE.TorusGeometry(1, 0.12, 8, 20, Math.PI), plane = new THREE.PlaneGeometry(1, 1);
export const B: React.FC<{m: THREE.Material; p: V3; s: V3; r?: V3}> = ({m, p, s, r}) => <mesh geometry={box} material={m} position={p} scale={s} rotation={r} castShadow receiveShadow />;
export const C: React.FC<{m: THREE.Material; p: V3; s: V3; r?: V3; g?: THREE.BufferGeometry}> = ({m, p, s, r, g = cyl}) => <mesh geometry={g} material={m} position={p} scale={s} rotation={r} castShadow receiveShadow />;
export const Q: React.FC<{m: THREE.Material; p: V3; s: [number, number]; r?: V3}> = ({m, p, s, r}) => <mesh geometry={plane} material={m} position={p} scale={[s[0], s[1], 1]} rotation={r} />;
const TOP = 0.75;   // desk top surface

// ---- desk-top things (desk-local: x across, z toward the room) ----
type Item = ['papers' | 'pens' | 'lamp' | 'plant' | 'frame' | 'binders' | 'phone' | 'can' | 'headphones', number, number];
const Thing: React.FC<{m: M; it: Item; seed: number}> = ({m, it: [kind, x, z], seed}) => {
  const p = (y: number): V3 => [x, TOP + y, z];
  switch (kind) {
    case 'papers': return <group position={p(0)} rotation={[0, 0.15 - seed * 0.07, 0]}>{[0, 1, 2].map((i) => <B key={i} m={m.paper} p={[i * 0.01, 0.006 + i * 0.012, -i * 0.008]} s={[0.21, 0.01, 0.29]} r={[0, i * 0.08, 0]} />)}
      <Q m={m.paperTop} p={[0.02, 0.043, -0.016]} s={[0.2, 0.28]} r={[-Math.PI / 2, 0, 0.16]} /></group>;
    case 'pens': return <group position={p(0)}><C m={m.dark} p={[0, 0.05, 0]} s={[0.035, 0.1, 0.035]} />{[[m.red, 0.2], [m.blue, -0.15], [m.yellow, 0.05]].map(([mm, a], i) =>
      <C key={i} m={mm as THREE.Material} p={[Math.sin(a as number) * 0.02, 0.12, Math.cos(i * 2) * 0.01]} s={[0.006, 0.12, 0.006]} r={[0, 0, a as number]} />)}</group>;
    case 'lamp': return <group position={p(0)}><C m={m.dark} p={[0, 0.01, 0]} s={[0.07, 0.02, 0.07]} /><B m={m.dark} p={[0, 0.14, 0.03]} s={[0.02, 0.26, 0.02]} r={[0.25, 0, 0]} />
      <B m={m.dark} p={[0, 0.27, 0.12]} s={[0.02, 0.02, 0.2]} r={[-0.3, 0, 0]} /><C m={m.green} g={cone} p={[0, 0.22, 0.21]} s={[0.07, 0.08, 0.07]} /></group>;
    case 'plant': return <group position={p(0)}><C m={m.pot} p={[0, 0.05, 0]} s={[0.05, 0.1, 0.05]} /><C m={m.leaf} g={ico} p={[0, 0.14, 0]} s={[0.07, 0.08, 0.07]} /><C m={m.leaf} g={ico} p={[0.03, 0.19, 0.01]} s={[0.04, 0.05, 0.04]} /></group>;
    case 'frame': return <group position={p(0)} rotation={[0, -0.4 + seed * 0.2, 0]}><B m={m.frame} p={[0, 0.07, 0]} s={[0.12, 0.15, 0.015]} r={[-0.15, 0, 0]} /><Q m={m.frames[2]} p={[0, 0.07, 0.009]} s={[0.1, 0.12]} r={[-0.15, 0, 0]} /></group>;
    case 'binders': return <group position={p(0)}>{[m.red, m.blue, m.yellow].map((mm, i) => <B key={i} m={mm} p={[i * 0.065, 0.15, 0]} s={[0.06, 0.3, 0.24]} r={[0, 0, i === 2 ? -0.2 : 0]} />)}
      {[0, 1].map((i) => <Q key={i} m={m.paper} p={[i * 0.065, 0.2, 0.121]} s={[0.04, 0.08]} />)}</group>;
    case 'phone': return <group position={p(0)} rotation={[0, -0.3, 0]}><B m={m.dark} p={[0, 0.03, 0]} s={[0.18, 0.06, 0.16]} r={[0.2, 0, 0]} /><B m={m.dark} p={[-0.05, 0.075, -0.01]} s={[0.05, 0.035, 0.18]} />
      <B m={m.grey} p={[0.04, 0.065, 0.02]} s={[0.07, 0.005, 0.08]} r={[0.2, 0, 0]} /></group>;
    case 'can': return <group position={p(0)}><C m={m.red} p={[0, 0.06, 0]} s={[0.032, 0.12, 0.032]} /><C m={m.metal} p={[0, 0.122, 0]} s={[0.03, 0.006, 0.03]} /><C m={m.yellow} p={[0.07, 0.06, 0.03]} s={[0.032, 0.12, 0.032]} r={[0, 0, 1.4]} /></group>;
    case 'headphones': return <group position={p(0.03)} rotation={[-Math.PI / 2 + 0.2, 0, 0.5]}><C m={m.dark} g={torus} p={[0, 0, 0]} s={[0.09, 0.09, 0.09]} />
      <C m={m.red} p={[0.09, 0, 0]} s={[0.035, 0.03, 0.035]} r={[0, 0, Math.PI / 2]} /><C m={m.red} p={[-0.09, 0, 0]} s={[0.035, 0.03, 0.035]} r={[0, 0, Math.PI / 2]} /></group>;
  }
};
const CLUTTER: Item[][] = [
  [['papers', -0.36, 0.08], ['lamp', 0.42, -0.2], ['pens', 0.34, 0.16]],
  [['can', 0.38, 0.12], ['papers', 0.2, -0.05], ['frame', 0.45, -0.2]],        // his desk: low things only (never over his face)
  [['binders', -0.47, -0.12], ['phone', 0.36, 0.1], ['plant', 0.44, -0.2]],
  [['headphones', 0.33, 0.1], ['papers', -0.33, 0.08], ['plant', -0.44, -0.22]],
  [['lamp', -0.45, -0.18], ['papers', 0.34, 0.05], ['pens', -0.28, 0.16], ['frame', 0.46, -0.22]],
];

/** one desk's own parts + clutter (inside the desk group; i = desk index, his desk is 1) */
export const DeskKit: React.FC<{m: M; i: number; dl: THREE.Material}> = ({m, i, dl}) => {
  const his = i === 1;
  return (<group>
    {/* drawer pedestal facing the room */}
    {i !== 3 && <><B m={m.dark} p={[0.26, 0.36, 0]} s={[0.4, 0.66, 0.5]} /><Q m={m.drawers[i]} p={[0.26, 0.36, 0.252]} s={[0.38, 0.62]} /></>}
    {/* monitor (his faces him): bezel, back, neck, base, power LED, sticky note */}
    <group rotation={[0, his ? Math.PI : 0, 0]} position={[his ? -0.34 : 0, 0, 0]}>
      <B m={m.frame} p={[0, 1.02, -0.12]} s={[0.56, 0.36, 0.04]} /><Q m={i === 0 || his ? dl : m.screens[[0, 0, 1, 2, 3][i]]} p={[0, 1.025, -0.098]} s={[0.5, 0.3]} />
      <B m={m.dark} p={[0, 1.0, -0.165]} s={[0.36, 0.24, 0.06]} /><B m={m.dark} p={[0, 0.81, -0.17]} s={[0.05, 0.12, 0.04]} /><B m={m.dark} p={[0, 0.757, -0.15]} s={[0.24, 0.014, 0.16]} />
      <mesh geometry={box} material={m.led} position={[0.24, 0.853, -0.099]} scale={[0.012, 0.008, 0.004]} />
      {!his && <Q m={i % 2 ? m.pink : m.sticky} p={[-0.23, 1.15, -0.097]} s={[0.07, 0.07]} r={[0, 0, 0.12 * (i - 2)]} />}
      {/* keyboard + mouse on the user's side */}
      <B m={m.dark} p={[his ? -0.34 : 0, TOP + 0.009, 0.1]} s={[0.42, 0.018, 0.14]} /><Q m={m.keys} p={[his ? -0.34 : 0, TOP + 0.019, 0.1]} s={[0.41, 0.13]} r={[-Math.PI / 2, 0, 0]} />
      <B m={m.grey} p={[his ? -0.04 : 0.3, TOP + 0.012, 0.1]} s={[0.05, 0.024, 0.08]} />
    </group>
    {CLUTTER[i].map((it, k) => <Thing key={k} m={m} it={it} seed={i + k} />)}
    {i % 2 === 0 && <group position={[i === 2 ? 0.72 : -0.72, 0, 0.05]}><C m={m.dark} p={[0, 0.17, 0]} s={[0.13, 0.34, 0.13]} /><C m={m.paper} g={ico} p={[0.02, 0.33, 0.01]} s={[0.06, 0.05, 0.06]} /></group>}
  </group>);
};

/** office chair: 5-star base on wheels, gas column, seat, back, arms */
export const Chair: React.FC<{m: M; mat: THREE.Material}> = ({m, mat}) => (<group>
  {[0, 1, 2, 3, 4].map((k) => <group key={k} rotation={[0, k * 1.2566 + 0.3, 0]}><B m={m.dark} p={[0.13, 0.07, 0]} s={[0.26, 0.03, 0.04]} /><C m={m.dark} p={[0.25, 0.03, 0]} s={[0.03, 0.03, 0.03]} r={[Math.PI / 2, 0, 0]} /></group>)}
  <C m={m.metal} p={[0, 0.24, 0]} s={[0.025, 0.32, 0.025]} />
  <B m={mat} p={[0, 0.42, 0]} s={[0.46, 0.07, 0.44]} /><B m={mat} p={[0, 0.72, -0.21]} s={[0.44, 0.5, 0.07]} r={[-0.08, 0, 0]} /><B m={m.dark} p={[0, 0.5, -0.19]} s={[0.06, 0.16, 0.04]} />
  {[-1, 1].map((sx) => <group key={sx}><B m={m.dark} p={[sx * 0.25, 0.53, -0.03]} s={[0.03, 0.16, 0.03]} /><B m={m.dark} p={[sx * 0.25, 0.61, -0.03]} s={[0.05, 0.03, 0.28]} /></group>)}
</group>);

/** walls, ceiling and floor dressing (world coords) */
export const OfficeDress: React.FC<{m: M}> = ({m}) => {
  const BZ = RZ - 2.47, LX = RX - 2.97, RXW = RX + 2.97;   // just in front of the back / left / right walls
  const frame = (k: number, p: V3, w: number, h: number, ry = 0) => <group position={p} rotation={[0, ry, 0]}><B m={m.frame} p={[0, 0, 0]} s={[w + 0.07, h + 0.07, 0.03]} /><Q m={m.frames[k]} p={[0, 0, 0.017]} s={[w, h]} /></group>;
  return (<group>
    {/* back wall */}
    {frame(0, [RX - 2.35, 1.5, BZ], 0.5, 0.62)}{frame(3, [RX + 2.45, 1.7, BZ], 0.48, 0.6)}
    <group position={[RX - 1.05, 1.62, BZ + 0.01]}><C m={m.frame} p={[0, 0, 0]} s={[0.19, 0.04, 0.19]} r={[Math.PI / 2, 0, 0]} /><Q m={m.clock} p={[0, 0, 0.022]} s={[0.34, 0.34]} /></group>
    {[-1.2, 0.2, 1.5].map((x) => <Q key={x} m={m.socket} p={[RX + x, 0.32, BZ - 0.005]} s={[0.08, 0.08]} />)}
    <B m={m.oak} p={[RX, 0.06, BZ - 0.01]} s={[6.0, 0.12, 0.03]} />
    {/* left wall: window with blinds, the deadline sign (set.tsx), whiteboard, filing cabinet, boxes */}
    <group position={[LX, 1.55, RZ - 1.65]} rotation={[0, Math.PI / 2, 0]}><B m={m.paper} p={[0, 0, -0.01]} s={[0.98, 1.08, 0.04]} /><Q m={m.blinds} p={[0, 0, 0.012]} s={[0.9, 1.0]} /><B m={m.paper} p={[0, -0.55, 0.05]} s={[1.0, 0.04, 0.12]} /></group>
    <group position={[LX, 1.45, RZ + 1.25]} rotation={[0, Math.PI / 2, 0]}><B m={m.metal} p={[0, 0, -0.01]} s={[1.46, 0.96, 0.03]} /><Q m={m.board} p={[0, 0, 0.007]} s={[1.4, 0.9]} />
      <B m={m.metal} p={[0, -0.5, 0.04]} s={[1.2, 0.03, 0.08]} /><B m={m.red} p={[0.3, -0.48, 0.05]} s={[0.1, 0.02, 0.02]} /><B m={m.blue} p={[0.45, -0.48, 0.05]} s={[0.1, 0.02, 0.02]} /></group>
    <group position={[RX - 2.72, 0, RZ + 2.4]}><B m={m.grey} p={[0, 0.55, 0]} s={[0.5, 1.1, 0.48]} />{[0, 1, 2].map((k) => <group key={k}><B m={m.dark} p={[0.252, 0.25 + k * 0.33, 0]} s={[0.01, 0.28, 0.42]} /><B m={m.metal} p={[0.262, 0.33 + k * 0.33, 0]} s={[0.02, 0.03, 0.12]} /></group>)}
      <Thing m={m} it={['plant', 0, 0]} seed={0} /></group>
    <group position={[RX - 2.72, 0, RZ - 2.15]}><B m={m.cardboard} p={[0, 0.17, 0]} s={[0.42, 0.34, 0.36]} /><B m={m.cardboard} p={[0.03, 0.47, 0.02]} s={[0.36, 0.26, 0.3]} r={[0, 0.25, 0]} /><B m={m.paper} p={[0.03, 0.47, 0.18]} s={[0.16, 0.08, 0.005]} r={[0, 0.25, 0]} /></group>
    <B m={m.oak} p={[LX - 0.01, 0.06, RZ + 5]} s={[0.03, 0.12, 15]} />
    {/* right wall: bookcase of binders, door frame + switch, coat rack, water cooler */}
    <group position={[RX + 2.78, 0, RZ - 1.3]}>
      <B m={m.oak} p={[0, 0.95, 0.49]} s={[0.4, 1.9, 0.04]} /><B m={m.oak} p={[0, 0.95, -0.49]} s={[0.4, 1.9, 0.04]} /><B m={m.oak} p={[0.18, 0.95, 0]} s={[0.04, 1.9, 1.0]} />
      {[0.04, 0.5, 0.96, 1.42, 1.88].map((y) => <B key={y} m={m.oak} p={[0, y, 0]} s={[0.4, 0.04, 1.0]} />)}
      {[0, 1, 2, 3].map((k) => <Q key={k} m={m.spines[k]} p={[-0.12, 0.27 + k * 0.46, 0]} s={[0.94, 0.4]} r={[0, -Math.PI / 2, 0]} />)}
    </group>
    {[0.5, 1.3].map((z) => <B key={z} m={m.oak} p={[RXW, 1.05, RZ + z]} s={[0.08, 2.1, 0.08]} />)}<B m={m.oak} p={[RXW, 2.12, RZ + 0.9]} s={[0.08, 0.08, 0.88]} />
    <Q m={m.socket} p={[RXW - 0.01, 1.2, RZ + 0.25]} s={[0.08, 0.12]} r={[0, -Math.PI / 2, 0]} />
    <group position={[RX + 2.7, 0, RZ + 1.95]}><C m={m.dark} p={[0, 0.02, 0]} s={[0.2, 0.04, 0.2]} /><C m={m.dark} p={[0, 0.9, 0]} s={[0.025, 1.8, 0.025]} />
      {[0, 2.1, 4.2].map((a) => <B key={a} m={m.dark} p={[Math.cos(a) * 0.1, 1.72, Math.sin(a) * 0.1]} s={[0.16, 0.02, 0.02]} r={[0, -a, 0.4]} />)}
      <B m={m.coat} p={[0.12, 1.35, 0]} s={[0.08, 0.7, 0.36]} r={[0, 0, 0.05]} /><B m={m.red} p={[-0.06, 1.55, 0.1]} s={[0.03, 0.3, 0.1]} /></group>
    <group position={[RX + 2.7, 0, RZ + 2.7]}><B m={m.cooler} p={[0, 0.5, 0]} s={[0.32, 1.0, 0.32]} /><C m={m.water} p={[0, 1.22, 0]} s={[0.13, 0.44, 0.13]} /><B m={m.blue} p={[-0.165, 0.78, 0.06]} s={[0.02, 0.05, 0.04]} /><B m={m.red} p={[-0.165, 0.78, -0.06]} s={[0.02, 0.05, 0.04]} />
      <B m={m.dark} p={[-0.165, 0.62, 0]} s={[0.02, 0.02, 0.2]} /></group>
    <B m={m.oak} p={[RXW + 0.01, 0.06, RZ - 1.0]} s={[0.03, 0.12, 3.0]} />
    {/* ceiling: light panels + vents */}
    {[[-1.5, -1.3], [1.5, -1.3], [-1.5, 1.0], [1.5, 1.0], [0, 3.2]].map(([x, z]) => <group key={x + ',' + z}><B m={m.metal} p={[RX + x, 2.795, RZ + z]} s={[0.66, 0.02, 0.66]} /><Q m={m.light} p={[RX + x, 2.78, RZ + z]} s={[0.6, 0.6]} r={[Math.PI / 2, 0, 0]} /></group>)}
    {[[0, -0.2], [0, 2.0]].map(([x, z]) => <Q key={z} m={m.grille} p={[RX + x, 2.785, RZ + z]} s={[0.5, 0.25]} r={[Math.PI / 2, 0, 0]} />)}
    {/* floor: rug between the desk rows */}
    <Q m={m.rug} p={[RX + 0.1, 0.004, RZ + 0.25]} s={[3.0, 1.3]} r={[-Math.PI / 2, 0, 0]} />
  </group>);
};
/** big dressing pieces for the gates (occlusion / walking) */
export const OFFICE_SOLIDS: [number, number, number, number, number, number, string][] = [
  [RX + 2.58, RX + 2.98, 0, 1.9, RZ - 1.8, RZ - 0.8, 'office bookcase'], [RX - 2.97, RX - 2.47, 0, 1.1, RZ + 2.16, RZ + 2.64, 'office filing cabinet'],
  [RX + 2.54, RX + 2.86, 0, 1.44, RZ + 2.54, RZ + 2.86, 'office water cooler'], [RX - 2.93, RX - 2.51, 0, 0.6, RZ - 2.33, RZ - 1.97, 'office boxes'],
];
