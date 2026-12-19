// 04 dantzig - the three 1939 interiors in the shared room box (6 m x 5 m, back wall z = RZ - 2.5, door gap in the right wall at z +0.5..+1.3):
//   Classroom (day): chalkboard with the two problems, UNSOLVED stamp that slams on; desks in rows; teacher's desk with a globe; tall windows.
//   Apartment (night): his desk under the moonlit window, banker's lamp, coffee cups (one per night), paper balls, the page with two ticks.
//   Office (day): the professor's desk under a tower of papers; bookcases; window; his pages sink into the pile over six weeks.
// Every object is one-off (03 lessons: repeated blocks read as copies). All art original.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon} from '../../engine/look/look';
import {drawClock, drawWood} from '../../engine/look/draw';
import {cl, type V3} from '../../engine/core/clock';
import {ROOM, DESKS, FDESK, ODESK, TOWER, type Stage} from './stage';
import {cv, tx, txt, ink, rnd, B, C, Q, ico, drawSpines} from './office';

const [RX, RZ] = [ROOM.x, ROOM.z];
const INKC = '#241726', RED = '#c8432a', CHALK = '#f2f0e4', FONT = '"Archivo Black", Impact, sans-serif';
const BZ = RZ - 2.47, LX = RX - 2.97, RW = RX + 2.97;

// ---------- drawn art ----------
/** chalk text with a slightly rough edge */
const chalk = (g: CanvasRenderingContext2D, t: string, x: number, y: number, px: number, col = CHALK, al: CanvasTextAlign = 'left') => {
  g.font = `${px}px ${FONT}`; g.textAlign = al; g.textBaseline = 'middle'; g.globalAlpha = 0.35; g.fillStyle = col; g.fillText(t, x + 2, y + 2); g.globalAlpha = 0.9; g.fillText(t, x, y); g.globalAlpha = 1; };
/** the chalkboard: two boxed problems (statistics-looking, invented), a date, and the red UNSOLVED stamp (s 0..1 slams in) */
function drawBoard(s: number) {
  const [c, g] = cv(1024, 600), r = rnd(9); g.fillStyle = '#2f4a3c'; g.fillRect(0, 0, 1024, 600);
  g.fillStyle = 'rgba(255,255,255,0.06)'; for (let i = 0; i < 26; i++) { g.beginPath(); g.ellipse(r() * 1024, r() * 600, 60 + r() * 120, 18 + r() * 30, r() * 3, 0, 7); g.fill(); }   // old erased smears
  chalk(g, 'OCT. 1939', 40, 34, 22); chalk(g, 'STATISTICS 201', 984, 34, 22, CHALK, 'right');
  const prob = (y: number, n: string, l1: string, l2: string) => { g.strokeStyle = CHALK; g.lineWidth = 5; g.globalAlpha = 0.85; g.strokeRect(60, y, 904, 240); g.globalAlpha = 1;
    chalk(g, n, 90, y + 42, 40, '#ffe08a'); chalk(g, l1, 100, y + 115, 50); chalk(g, l2, 100, y + 190, 50); };
  prob(70, 'PROBLEM 1', 'PROVE:  E[ t ]  ≤  α', 'FOR ALL  θ,  POWER → MAX ?');
  prob(330, 'PROBLEM 2', '∫ φ(x) f(x, θ) dx  =  α', 'FIND  φ*  ?');
  if (s > 0) { const k = Math.min(1, s), sc = 1 + 1.4 * Math.pow(1 - k, 2); g.save(); g.translate(512, 310); g.rotate(-0.16); g.scale(sc, sc); g.globalAlpha = Math.min(1, k * 2);
    g.strokeStyle = RED; g.lineWidth = 14; g.strokeRect(-380, -90, 760, 180); g.lineWidth = 6; g.strokeRect(-360, -70, 720, 140); txt(g, 'UNSOLVED', 0, 6, 128, RED); g.restore(); }
  return tx(c);
}
/** his notebook page on the classroom desk: HOMEWORK + the two problems copied; h 0..1 draws a red ring + "?" */
function drawNotebook(h: number) {
  const [c, g] = cv(256, 320); g.fillStyle = '#fbf7ec'; g.fillRect(0, 0, 256, 320); g.strokeStyle = '#a8c4e0'; g.lineWidth = 2; for (let y = 60; y < 320; y += 26) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); }
  g.strokeStyle = '#e8a0a0'; g.beginPath(); g.moveTo(34, 0); g.lineTo(34, 320); g.stroke(); txt(g, 'HOMEWORK', 140, 34, 30, INKC);
  g.fillStyle = '#4a4660'; const r = rnd(4); for (let i = 0; i < 8; i++) g.fillRect(44, 72 + i * 26, 60 + r() * 140, 6);
  if (h > 0) { g.strokeStyle = RED; g.lineWidth = 6; g.beginPath(); g.ellipse(140, 34, 112, 26, -0.04, -0.6, -0.6 + h * 6.5); g.stroke(); if (h >= 1) txt(g, '?', 236, 24, 44, RED); }
  return tx(c);
}
/** his page on the apartment desk: two worked answers; t 0..2 = ticks drawn in */
function drawPage(t: number) {
  const [c, g] = cv(256, 320), r = rnd(6); g.fillStyle = '#d8d0bc'; g.fillRect(0, 0, 256, 320); g.fillStyle = '#4a4660';
  for (let k = 0; k < 2; k++) { txt(g, k ? '2.' : '1.', 24, 36 + k * 150, 22, INKC); for (let i = 0; i < 4; i++) g.fillRect(44, 26 + k * 150 + i * 24, 50 + r() * 120, 5);
    g.strokeStyle = INKC; g.lineWidth = 3; g.strokeRect(44, 124 + k * 150 - 30, 130, 30); }
  for (let k = 0; k < 2; k++) { const p = cl(t - k); if (p <= 0) continue; g.strokeStyle = '#2f8a5a'; g.lineWidth = 12; g.lineCap = 'round'; g.beginPath();
    const x = 200, y = 108 + k * 150; g.moveTo(x - 22, y - 4); if (p < 0.4) g.lineTo(x - 22 + 14 * p / 0.4, y - 4 + 18 * p / 0.4); else { g.lineTo(x - 8, y + 14); g.lineTo(x - 8 + 36 * (p - 0.4) / 0.6, y + 14 - 52 * (p - 0.4) / 0.6); } g.stroke(); }
  return tx(c);
}
function drawWindowView(night: boolean) {   // campus outside: a sunny lawn + a bell tower and trees, or the same at night with stars
  const [c, g] = cv(256, 320), sk = g.createLinearGradient(0, 0, 0, 240), r = rnd(night ? 3 : 2);
  sk.addColorStop(0, night ? '#141a3a' : '#6fa6d8'); sk.addColorStop(1, night ? '#2a3466' : '#d8e8f0'); g.fillStyle = sk; g.fillRect(0, 0, 256, 320);
  if (night) { g.fillStyle = '#fbf3dc'; for (let i = 0; i < 40; i++) g.fillRect(r() * 256, r() * 200, 2, 2); }
  g.fillStyle = night ? '#1e2440' : '#d8c8a8'; g.fillRect(150, 60, 34, 200); g.beginPath(); g.moveTo(144, 64); g.lineTo(167, 20); g.lineTo(190, 64); g.closePath(); g.fill();   // bell tower
  g.fillStyle = night ? '#ffe08a' : '#3a3644'; g.fillRect(160, 90, 14, 18);
  g.fillStyle = night ? '#1a2a24' : '#4f9a46'; for (const [x, s] of [[40, 50], [90, 38], [230, 46]]) { g.beginPath(); g.arc(x, 236 - s * 0.4, s, 0, 7); g.fill(); }
  g.fillStyle = night ? '#1c2a1e' : '#6aaa4a'; g.fillRect(0, 240, 256, 80);
  ink(g, 14); g.strokeRect(0, 0, 256, 320); g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 320); g.moveTo(0, 160); g.lineTo(256, 160); g.stroke(); return tx(c); }
function drawMap() {   // pull-down wall map (invented coastline)
  const [c, g] = cv(256, 200), r = rnd(12); g.fillStyle = '#9ac8d8'; g.fillRect(0, 0, 256, 200); g.fillStyle = '#e8d49a';
  for (const [x, y, s] of [[70, 80, 60], [180, 110, 56], [130, 170, 30]]) { g.beginPath(); for (let a = 0; a < 6.3; a += 0.45) { const q = s * (0.65 + 0.45 * r()); g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q * 0.7); } g.closePath(); g.fill(); ink(g, 3); g.stroke(); }
  ink(g, 8); g.strokeRect(0, 0, 256, 200); return tx(c); }
function drawPoster() {   // a "bell curve" teaching poster
  const [c, g] = cv(256, 320); g.fillStyle = '#f4ecd8'; g.fillRect(0, 0, 256, 320); txt(g, 'NORMAL', 128, 36, 30, INKC); txt(g, 'CURVE', 128, 70, 30, RED);
  ink(g, 6); g.beginPath(); for (let x = 20; x <= 236; x += 4) { const u = (x - 128) / 40; g.lineTo(x, 270 - 150 * Math.exp(-u * u / 2)); } g.stroke(); g.beginPath(); g.moveTo(16, 272); g.lineTo(240, 272); g.stroke();
  ink(g, 10); g.strokeRect(0, 0, 256, 320); return tx(c); }
function drawCalendar() {   // apartment wall calendar: OCTOBER 1939 with crossed-off days
  const [c, g] = cv(256, 320); g.fillStyle = '#fbf7ec'; g.fillRect(0, 0, 256, 320); g.fillStyle = '#2f6f73'; g.fillRect(0, 0, 256, 70); txt(g, 'OCT 1939', 128, 38, 32, '#fbf7ec');
  g.lineWidth = 2; g.strokeStyle = '#c9c4ba'; for (let i = 0; i < 5; i++) for (let j = 0; j < 7; j++) g.strokeRect(10 + j * 34, 84 + i * 44, 34, 44);
  g.strokeStyle = RED; g.lineWidth = 4; for (let d = 0; d < 11; d++) { const x = 10 + (d % 7) * 34, y = 84 + Math.floor(d / 7) * 44; g.beginPath(); g.moveTo(x + 6, y + 6); g.lineTo(x + 28, y + 38); g.moveTo(x + 28, y + 6); g.lineTo(x + 6, y + 38); g.stroke(); }
  ink(g, 8); g.strokeRect(0, 0, 256, 320); return tx(c); }
function drawDiplomas() {   // office: two framed certificates side by side
  const [c, g] = cv(320, 160); for (const x of [0, 168]) { g.fillStyle = '#fbf3dc'; g.fillRect(x, 0, 152, 160); g.strokeStyle = '#b8864e'; g.lineWidth = 6; g.strokeRect(x + 10, 10, 132, 140);
    g.fillStyle = '#9a96a6'; for (let i = 0; i < 4; i++) g.fillRect(x + 30, 46 + i * 18, 92 - i * 14, 5); g.fillStyle = RED; g.beginPath(); g.arc(x + 112, 126, 13, 0, 7); g.fill(); }
  return tx(c); }
function drawPaperEdge() {   // side of a paper stack: many thin sheets with a few coloured tabs
  const [c, g] = cv(128, 256), r = rnd(31); g.fillStyle = '#d8d0bc'; g.fillRect(0, 0, 128, 256);
  for (let y = 0; y < 256; y += 3 + r() * 3) { g.fillStyle = r() < 0.5 ? '#d8d2c4' : '#e8e2d4'; g.fillRect(r() * 6, y, 128, 1.5); if (r() < 0.06) { g.fillStyle = ['#c8432a', '#2c5aa0', '#f6b234'][Math.floor(r() * 3)]; g.fillRect(100 + r() * 20, y, 14, 4); } }
  const t = tx(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
/** v9 (RC compare: his rooms have BRIGHT patterned walls - tiles, wallpaper, panelling - with saturated accents; ours were dark flat paint):
 *  light upper walls with a printed pattern, painted wainscot below a rail, honey boards with grain + knots */
function drawSurface(kind: 'class' | 'flat' | 'office' | 'boards', rx: number, ry: number) {
  const [c, g] = cv(512, 512), r = rnd({class: 3, flat: 5, office: 7, boards: 11}[kind]);
  const L = (a: number, b: number, x: number, y: number) => { g.beginPath(); g.moveTo(a, b); g.lineTo(x, y); g.stroke(); };
  if (kind === 'class') {   // cream wallpaper with thin sage stripes; bottle-green panelled wainscot
    g.fillStyle = '#9fbb92'; g.fillRect(0, 0, 512, 512); g.fillStyle = 'rgba(60,100,70,0.3)'; for (let x = 0; x < 512; x += 32) g.fillRect(x, 0, 6, 330);
    g.fillStyle = 'rgba(255,255,255,0.25)'; for (let x = 16; x < 512; x += 32) g.fillRect(x, 0, 2, 330);
    g.fillStyle = '#2c5440'; g.fillRect(0, 330, 512, 182); g.strokeStyle = INKC; g.lineWidth = 5; L(0, 330, 512, 330); g.lineWidth = 3;
    for (const x of [16, 272]) { g.strokeRect(x, 352, 224, 140); g.fillStyle = 'rgba(255,255,255,0.08)'; g.fillRect(x + 4, 356, 216, 10); }
    g.fillStyle = '#5e3a22'; g.fillRect(0, 322, 512, 10); }
  if (kind === 'flat') {    // dusty-rose wallpaper with little cream flowers + diamond trellis; plum dado
    g.fillStyle = '#7e4c6e'; g.fillRect(0, 0, 512, 512); g.strokeStyle = 'rgba(80,40,60,0.22)'; g.lineWidth = 2;
    for (let k = -512; k < 512; k += 64) { L(k, 0, k + 360, 360); L(k + 360, 0, k, 360); }
    for (let y = 32; y < 340; y += 64) for (let x = 0; x < 512; x += 64) { const cx = x + ((y / 64) % 2 ? 32 : 0), cy = y;
      g.fillStyle = '#d9b8c4'; for (let a = 0; a < 5; a++) { g.beginPath(); g.arc(cx + 6 * Math.cos(a * 1.26), cy + 6 * Math.sin(a * 1.26), 4.5, 0, 7); g.fill(); } g.fillStyle = '#e0a63a'; g.beginPath(); g.arc(cx, cy, 3, 0, 7); g.fill(); }
    g.fillStyle = '#44243a'; g.fillRect(0, 350, 512, 162); g.strokeStyle = INKC; g.lineWidth = 5; L(0, 350, 512, 350); g.lineWidth = 3; for (let x = 0; x < 512; x += 128) L(x, 350, x, 512); }
  if (kind === 'office') {  // olive-cream damask above dark walnut panelling
    g.fillStyle = '#b08f52'; g.fillRect(0, 0, 512, 512); g.fillStyle = 'rgba(90,64,30,0.3)';
    for (let y = 40; y < 300; y += 80) for (let x = 0; x < 512; x += 80) { const cx = x + ((y / 80) % 2 ? 40 : 0); g.beginPath(); g.ellipse(cx, y, 10, 20, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(cx, y, 20, 8, 0, 0, 7); g.fill(); }
    g.fillStyle = '#5e3a22'; g.fillRect(0, 300, 512, 212); g.strokeStyle = INKC; g.lineWidth = 5; L(0, 300, 512, 300); g.lineWidth = 3;
    for (const x of [16, 272]) { g.strokeRect(x, 320, 224, 170); g.fillStyle = 'rgba(255,220,170,0.1)'; g.fillRect(x + 4, 324, 216, 8); } }
  if (kind === 'boards') {  // light honey planks, staggered seams, grain streaks, a few knots
    g.fillStyle = '#a8703c'; g.fillRect(0, 0, 512, 512);
    for (let y = 0; y < 512; y += 64) { g.fillStyle = ['#a8703c', '#9c6634', '#b07844', '#a26b38'][(y / 64) % 4]; g.fillRect(0, y, 512, 64);
      g.strokeStyle = 'rgba(120,70,30,0.35)'; g.lineWidth = 1.5; for (let i = 0; i < 5; i++) { const yy = y + 8 + r() * 48; g.beginPath(); g.moveTo(0, yy); g.bezierCurveTo(170, yy + 6 * (r() - 0.5), 340, yy + 6 * (r() - 0.5), 512, yy); g.stroke(); }
      if (r() < 0.6) { g.fillStyle = 'rgba(110,60,25,0.45)'; g.beginPath(); g.ellipse(r() * 512, y + 32, 7, 4, 0, 0, 7); g.fill(); } }
    g.strokeStyle = INKC; g.lineWidth = 4; for (let y = 0; y <= 512; y += 64) L(0, y, 512, y); for (let y = 0; y < 512; y += 64) L(((y / 64) % 2) * 256 + 100, y, ((y / 64) % 2) * 256 + 100, y + 64); }
  const t = tx(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); return t;
}
/** v9 light patch (RC: light visibly FALLS on things - sun shapes on floors, lamp pools): soft-edged white shape, drawn additively */
function drawPatch(kind: 'window' | 'pool') {
  const [c, g] = cv(256, 256);
  if (kind === 'pool') { const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.45, 'rgba(255,255,255,0.75)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); }
  else { g.filter = 'blur(5px)'; g.fillStyle = '#fff'; for (const [x, y] of [[20, 20], [134, 20], [20, 134], [134, 134]]) g.fillRect(x, y, 102, 102); }
  return tx(c);
}

function drawCork() {   // classroom bulletin board: cork, pinned notes, a timetable, a photo
  const [c, g] = cv(320, 220), r = rnd(21); g.fillStyle = '#c49a62'; g.fillRect(0, 0, 320, 220); g.fillStyle = 'rgba(90,60,30,0.25)'; for (let i = 0; i < 400; i++) g.fillRect(r() * 320, r() * 220, 2, 2);
  const note = (x: number, y: number, w: number, h: number, col: string, a: number, lines = 3) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = col; g.fillRect(-w / 2, -h / 2, w, h); g.fillStyle = 'rgba(40,30,50,0.6)';
    for (let i = 0; i < lines; i++) g.fillRect(-w / 2 + 8, -h / 2 + 14 + i * 12, w - 16 - r() * 20, 4); g.fillStyle = RED; g.beginPath(); g.arc(0, -h / 2 + 6, 5, 0, 7); g.fill(); g.restore(); };
  note(60, 60, 80, 70, '#fbf3dc', -0.08); note(160, 70, 90, 100, '#f4e27a', 0.05, 5); note(260, 60, 70, 70, '#9ac8e8', 0.1); note(80, 160, 100, 70, '#f4b8b0', 0.06); note(210, 165, 110, 66, '#fbf3dc', -0.05, 4);
  ink(g, 12); g.strokeRect(0, 0, 320, 220); return tx(c); }
function drawBunting() {   // pennant string over the board (transparent between flags)
  const [c, g] = cv(1024, 64), cols = ['#d4342a', '#f6b234', '#2c5aa0', '#4e9a5a', '#f4ecd8'];
  ink(g, 3); g.beginPath(); g.moveTo(0, 8); g.quadraticCurveTo(512, 22, 1024, 8); g.stroke();
  for (let i = 0; i < 16; i++) { const x = 16 + i * 64, y = 9 + 14 * Math.sin(Math.PI * x / 1024); g.beginPath(); g.moveTo(x, y); g.lineTo(x + 44, y); g.lineTo(x + 22, y + 48); g.closePath(); g.fillStyle = cols[i % 5]; g.fill(); ink(g, 3); g.stroke(); }
  return tx(c); }
function drawPhoto() {   // apartment: framed wedding photo, two ball heads
  const [c, g] = cv(160, 200); g.fillStyle = '#e8dcc0'; g.fillRect(0, 0, 160, 200); g.fillStyle = '#9ab0c0'; g.fillRect(14, 14, 132, 172);
  for (const [x, col, hc] of [[55, '#3d4a66', '#241726'], [105, '#f4ecd8', '#7a3a22']] as const) { g.fillStyle = col; g.fillRect(x - 22, 110, 44, 76); g.fillStyle = '#fdf9f6'; g.beginPath(); g.arc(x, 82, 24, 0, 7); g.fill(); ink(g, 3); g.stroke(); g.fillStyle = hc; g.beginPath(); g.arc(x, 72, 22, Math.PI, 0); g.fill(); }
  ink(g, 10); g.strokeRect(0, 0, 160, 200); return tx(c); }
function drawLandscape() {   // office painting: hills at sunset
  const [c, g] = cv(256, 180), sk = g.createLinearGradient(0, 0, 0, 120); sk.addColorStop(0, '#f2a65a'); sk.addColorStop(1, '#f7e2a8'); g.fillStyle = sk; g.fillRect(0, 0, 256, 180);
  g.fillStyle = '#fbf3dc'; g.beginPath(); g.arc(180, 70, 22, 0, 7); g.fill(); for (const [y, col] of [[110, '#7a9a5a'], [135, '#4e7a46'], [160, '#365a36']] as const) { g.fillStyle = col; g.beginPath(); g.moveTo(0, 180); for (let x = 0; x <= 256; x += 16) g.lineTo(x, y + 14 * Math.sin(x * 0.03 + y)); g.lineTo(256, 180); g.fill(); }
  ink(g, 10); g.strokeRect(0, 0, 256, 180); return tx(c); }

function drawCeiling() {   // warm plaster between dark beams (RC interiors: the ceiling is a lit warm surface, never sky-coloured)
  const [c, g] = cv(256, 256), gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#8a7c62'); gr.addColorStop(1, '#6e6250'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  g.fillStyle = '#3e2a1c'; for (let y = 0; y < 256; y += 128) g.fillRect(0, y, 256, 22); g.fillStyle = 'rgba(255,240,210,0.08)'; for (let y = 22; y < 256; y += 128) g.fillRect(0, y, 256, 6);
  const t = tx(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 8); return t; }

export const useCampus = () => useMemo(() => {
  const T = (o: THREE.MeshToonMaterialParameters) => lookToon(o), G = (o: THREE.MeshToonMaterialParameters) => lookToon(o, 1);   // G: glossy (toon specular)
  const A = (map: THREE.Texture, color: string) => new THREE.MeshBasicMaterial({map, color, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2});
  const wd = (col: string, o: any, rx = 1, ry = 1) => { const t = drawWood(col, o); t.repeat.set(rx, ry); return T({map: t}); };
  return {
    board: Array.from({length: 7}, (_, i) => T({map: drawBoard(i / 6)})), note: Array.from({length: 9}, (_, i) => T({map: drawNotebook(i / 8)})),
    page: Array.from({length: 13}, (_, i) => T({map: drawPage(i / 6)})), viewDay: T({map: drawWindowView(false)}), viewNight: new THREE.MeshBasicMaterial({map: drawWindowView(true)}),
    map: T({map: drawMap()}), poster: T({map: drawPoster()}), cal: T({map: drawCalendar()}), diplomas: T({map: drawDiplomas()}), clock: T({map: drawClock()}),
    spines: [3, 8, 11, 14].map((k) => T({map: drawSpines(k)})), paperEdge: T({map: drawPaperEdge()}),
    wallClass: T({map: drawSurface('class', 6, 1)}), wallFlat: T({map: drawSurface('flat', 6, 1)}), wallOffice: T({map: drawSurface('office', 6, 1)}),
    floor: T({map: drawSurface('boards', 6, 15)}), ceil: new THREE.MeshBasicMaterial({map: drawCeiling()}),   // v9: unlit - the sky fill lit it from below and it read as a blue haze
    sun: A(drawPatch('window'), '#fff1d6'),
    cork: T({map: drawCork()}), bunting: lookToon({map: drawBunting(), transparent: true, alphaTest: 0.5, side: THREE.DoubleSide}), photo: T({map: drawPhoto()}), landscape: T({map: drawLandscape()}), wicker: T({color: '#b8864e'}), leaf2: T({color: '#2f7a3a'}), shade: T({color: '#e8c87a'}), coat: T({color: '#4a5a7a'}), hat: T({color: '#3a2a26'}), lampPool: A(drawPatch('pool'), '#9a6a38'), dayPool: A(drawPatch('pool'), '#fff4e0'),
    oak: wd('#a8743e', {planks: 2, seed: 7}), walnut: wd('#5e3a22', {planks: 3, seed: 8}), frame: T({color: '#2a2630'}), iron: G({color: '#3a3644'}), brass: G({color: '#d6ac3c'}),
    paper: T({color: '#d8d0bc'}), cream: T({color: '#e2d4b0'}), green: T({color: '#2f6a4a'}), greenShade: T({color: '#2f8a5a'}), red: G({color: '#d4342a'}), blue: T({color: '#2c5aa0'}), yellow: T({color: '#f6b234'}),
    mug: [G({color: '#f4ecd8'}), G({color: '#c8642a'}), G({color: '#3d6ab0'})], coffee: G({color: '#3a2418'}), globe: G({color: '#3f8fc4'}), land: T({color: '#c8b45a'}),
    leaf: T({color: '#4f9a46'}), pot: T({color: '#d07a3a'}), rug: T({color: '#7a3a3a'}), rugRim: T({color: '#b8864e'}), curtain: T({color: '#8a4a3a'}), quilt: T({color: '#c8642a'}), sheet: T({color: '#f4ead6'}),
    bulb: new THREE.MeshBasicMaterial({color: new THREE.Color(1.6, 1.4, 0.9)}), doorDark: T({color: '#2a2230'}), chalkM: T({color: CHALK}),
  };
}, []);
type M = ReturnType<typeof useCampus>;
const sph = new THREE.SphereGeometry(1, 14, 10);

// ---------- shared shell ----------
const Shell: React.FC<{wall: THREE.Material; m: M}> = ({wall, m}) => (<group>
  <B m={m.floor} p={[RX, -0.05, RZ + 5]} s={[6.2, 0.1, 15.4]} />
  <B m={wall} p={[RX, 1.4, RZ - 2.55]} s={[6.2, 2.8, 0.1]} /><B m={wall} p={[RX, 1.4, RZ + 12.55]} s={[6.2, 2.8, 0.1]} />
  <B m={wall} p={[RX - 3.05, 1.4, RZ + 5]} s={[0.1, 2.8, 15.2]} />
  <B m={wall} p={[RX + 3.05, 1.4, RZ - 1.05]} s={[0.1, 2.8, 3.1]} /><B m={wall} p={[RX + 3.05, 1.4, RZ + 6.95]} s={[0.1, 2.8, 11.3]} /><B m={wall} p={[RX + 3.05, 2.45, RZ + 0.9]} s={[0.1, 0.7, 0.8]} />
  <B m={m.ceil} p={[RX, 2.85, RZ + 5]} s={[6.2, 0.1, 15.4]} />
  <B m={m.walnut} p={[RX, 0.06, BZ - 0.01]} s={[6.0, 0.12, 0.03]} /><B m={m.walnut} p={[LX - 0.01, 0.06, RZ + 5]} s={[0.03, 0.12, 15]} />
  {/* door frame in the right-wall gap */}
  {[0.5, 1.3].map((z) => <B key={z} m={m.walnut} p={[RW, 1.05, RZ + z]} s={[0.08, 2.1, 0.08]} />)}<B m={m.walnut} p={[RW, 2.12, RZ + 0.9]} s={[0.08, 0.08, 0.88]} />
</group>);
/** v9 light falling on a surface: additive patch (sun through a window, lamp pool) */
const Patch: React.FC<{mat: THREE.Material; p: V3; s: [number, number]; rz?: number}> = ({mat, p, s, rz = 0}) => <mesh geometry={pl1} material={mat} position={p} rotation={[-Math.PI / 2, 0, rz]} scale={[s[0], s[1], 1]} renderOrder={2} />;
const pl1 = new THREE.PlaneGeometry(1, 1);
const Plant: React.FC<{m: M; p: V3; k?: number}> = ({m, p, k = 1}) => (<group position={p} scale={[k, k, k]}><C m={m.pot} p={[0, 0.15, 0]} s={[0.13, 0.3, 0.13]} /><C m={m.coffee} p={[0, 0.3, 0]} s={[0.12, 0.01, 0.12]} />
  {[[0, 0.48, 0, 0.17], [-0.1, 0.4, 0.05, 0.12], [0.1, 0.42, -0.03, 0.13], [0.03, 0.6, 0.02, 0.11]].map(([x, y, z, r], i) => <mesh key={i} geometry={ico} material={i % 2 ? m.leaf : m.leaf2} position={[x, y, z]} scale={[r, r * 1.1, r]} castShadow />)}</group>);
const CoatRack: React.FC<{m: M; p: V3}> = ({m, p}) => (<group position={p}><C m={m.walnut} p={[0, 0.9, 0]} s={[0.025, 1.8, 0.025]} /><C m={m.walnut} p={[0, 0.03, 0]} s={[0.2, 0.05, 0.2]} />
  <B m={m.coat} p={[0.06, 1.25, 0.04]} s={[0.26, 0.6, 0.12]} r={[0, 0, -0.08]} /><C m={m.hat} p={[-0.05, 1.86, 0]} s={[0.13, 0.08, 0.13]} /><C m={m.hat} p={[-0.05, 1.82, 0]} s={[0.2, 0.012, 0.2]} /></group>);

const Win: React.FC<{m: M; p: V3; ry: number; view: THREE.Material; w?: number; h?: number}> = ({m, p, ry, view, w = 0.9, h = 1.15}) => (
  <group position={p} rotation={[0, ry, 0]}><B m={m.cream} p={[0, 0, -0.01]} s={[w + 0.1, h + 0.1, 0.04]} /><Q m={view} p={[0, 0, 0.012]} s={[w, h]} /><B m={m.cream} p={[0, -h / 2 - 0.04, 0.05]} s={[w + 0.14, 0.04, 0.12]} /></group>);
const Frame: React.FC<{m: M; mat: THREE.Material; p: V3; w: number; h: number; ry?: number}> = ({m, mat, p, w, h, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}><B m={m.frame} p={[0, 0, 0]} s={[w + 0.06, h + 0.06, 0.03]} /><Q m={mat} p={[0, 0, 0.017]} s={[w, h]} /></group>);
const Books: React.FC<{m: M; p: V3; ry?: number; k: number; rows?: number}> = ({m, p, ry = 0, k, rows = 4}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <B m={m.walnut} p={[0, rows * 0.23, -0.16]} s={[1.0, rows * 0.46 + 0.04, 0.04]} />
    {[-1, 1].map((s) => <B key={s} m={m.walnut} p={[s * 0.5, rows * 0.23, 0]} s={[0.04, rows * 0.46 + 0.04, 0.34]} />)}
    {Array.from({length: rows + 1}, (_, i) => <B key={i} m={m.walnut} p={[0, i * 0.46 + 0.02, 0]} s={[1.0, 0.04, 0.34]} />)}
    {Array.from({length: rows}, (_, i) => <Q key={i} m={m.spines[(k + i) % 4]} p={[0, 0.2 + i * 0.46, 0.12]} s={[0.94, 0.36]} />)}
  </group>);
/** an old wooden school desk with a slanted top and an attached seat (local: +z toward the room) */
/** FLOAT FIX: a chair under every seated cut-out (seat top 0.43 = rig SEAT_HIP 0.5 minus the body sack 0.075: the body rests ON the seat); seat + back sit mostly
 *  behind the cut-out plane (toward the desk) so the legs dangle in front of the seat edge */
const SeatChair: React.FC<{m: M; wood: THREE.Material; leg: THREE.Material}> = ({m, wood, leg}) => (<group position={[0, 0, -0.3]}>
  {/* v11: whole chair behind the cut-out plane (front edge -0.11 m) so a turned camera never puts the seat across the body */}
  <B m={wood} p={[0, 0.41, 0]} s={[0.5, 0.045, 0.38]} />
  {[[-0.21, -0.16], [0.21, -0.16], [-0.21, 0.16], [0.21, 0.16]].map(([x, z]) => <B key={x + '' + z} m={leg} p={[x, 0.195, z]} s={[0.03, 0.39, 0.03]} />)}
  {/* low backrest: stays under the desk top (0.74 m) when the chair is tucked in */}
  <B m={leg} p={[-0.21, 0.55, -0.17]} s={[0.03, 0.28, 0.03]} /><B m={leg} p={[0.21, 0.55, -0.17]} s={[0.03, 0.28, 0.03]} /><B m={wood} p={[0, 0.63, -0.17]} s={[0.5, 0.1, 0.03]} />
</group>);

const SchoolDesk: React.FC<{m: M; i: number; note?: THREE.Material}> = ({m, i, note}) => (<group>
  <B m={m.oak} p={[0, 0.74, 0]} s={[0.78, 0.04, 0.48]} r={[0.12, 0, 0]} /><B m={m.iron} p={[-0.34, 0.37, 0]} s={[0.04, 0.72, 0.4]} /><B m={m.iron} p={[0.34, 0.37, 0]} s={[0.04, 0.72, 0.4]} />
  <B m={m.walnut} p={[0, 0.62, -0.02]} s={[0.7, 0.14, 0.42]} />
  {note ? <Q m={note} p={[0.04, 0.775, 0.04]} s={[0.22, 0.28]} r={[-Math.PI / 2 + 0.12, 0, -0.1]} /> : <B m={[m.blue, m.red, m.yellow, m.green, m.paper, m.blue][i]} p={[-0.12 + (i % 3) * 0.1, 0.775, 0.02]} s={[0.22, 0.03, 0.28]} r={[0.12, 0.2 * (i - 2), 0]} />}
  {i % 2 === 0 && <C m={m.iron} p={[0.28, 0.79, -0.12]} s={[0.025, 0.04, 0.025]} />}
</group>);

// ---------- classroom ----------
export const Classroom: React.FC<{m: M; st: Stage}> = ({m, st}) => { const S = st.cls!;
  return (<group>
    <Shell wall={m.wallClass} m={m} />
    {/* chalkboard + tray + chalk + eraser */}
    <B m={m.walnut} p={[RX, 1.62, BZ]} s={[2.8, 1.66, 0.04]} /><Q m={m.board[Math.round(cl(S.stamp) * 6)]} p={[RX, 1.62, BZ + 0.022]} s={[2.66, 1.54]} />
    <B m={m.walnut} p={[RX, 0.8, BZ + 0.06]} s={[2.7, 0.04, 0.12]} /><B m={m.chalkM} p={[RX - 0.6, 0.83, BZ + 0.07]} s={[0.08, 0.02, 0.02]} /><B m={m.chalkM} p={[RX + 1.0, 0.83, BZ + 0.09]} s={[0.06, 0.02, 0.02]} r={[0, 0.5, 0]} />
    <B m={m.walnut} p={[RX + 0.3, 0.85, BZ + 0.07]} s={[0.18, 0.06, 0.07]} /><B m={m.cream} p={[RX + 0.3, 0.82, BZ + 0.07]} s={[0.18, 0.02, 0.07]} />
    {/* above the board: clock; side: pull-down map + bell-curve poster */}
    <group position={[RX + 2.45, 2.3, BZ + 0.01]}><C m={m.frame} p={[0, 0, 0]} s={[0.19, 0.04, 0.19]} r={[Math.PI / 2, 0, 0]} /><Q m={m.clock} p={[0, 0, 0.022]} s={[0.34, 0.34]} /></group>
    <Frame m={m} mat={m.map} p={[RX - 2.55, 1.7, BZ]} w={0.6} h={0.48} /><B m={m.walnut} p={[RX - 2.55, 1.98, BZ + 0.03]} s={[0.7, 0.05, 0.05]} />
    <Frame m={m} mat={m.poster} p={[RX + 2.5, 1.45, BZ]} w={0.5} h={0.62} />
    {/* left wall: two tall sunny windows; radiator under each */}
    {[-1.2, 0.9].map((z) => <group key={z}><Win m={m} p={[LX, 1.6, RZ + z]} ry={Math.PI / 2} view={m.viewDay} w={0.95} h={1.4} />
      <group position={[LX + 0.1, 0.38, RZ + z]}>{Array.from({length: 7}, (_, k) => <C key={k} m={m.iron} p={[0, 0, -0.3 + k * 0.1]} s={[0.04, 0.5, 0.04]} />)}</group></group>)}
    {/* v9: sun falls through both windows onto the floor (RC: light falls on things) + roller blinds half down */}
    {[-1.2, 0.9].map((z) => <group key={'sun' + z}><Patch mat={m.sun} p={[LX + 1.25, 0.008, RZ + z + 0.25]} s={[1.7, 1.05]} rz={0.18} />
      <B m={m.cream} p={[LX + 0.06, 2.2, RZ + z]} s={[0.05, 0.36, 0.98]} /><C m={m.walnut} p={[LX + 0.07, 2.4, RZ + z]} s={[0.03, 1.0, 0.03]} r={[Math.PI / 2, 0, 0]} /></group>)}
    <Plant m={m} p={[LX + 0.3, 0, RZ - 0.15]} k={1.3} />
    <group position={[RX - 0.62, 0, RZ - 1.15]}><C m={m.wicker} p={[0, 0.17, 0]} s={[0.15, 0.34, 0.15]} />{[0, 1].map((i) => <mesh key={i} geometry={ico} material={m.paper} position={[0.04 - i * 0.07, 0.36, 0.02 * i]} scale={[0.06, 0.055, 0.06]} />)}</group>
    <group position={[RW - 0.02, 1.5, RZ - 0.15]} rotation={[0, -Math.PI / 2, 0]}><B m={m.walnut} p={[0, 0, -0.01]} s={[1.0, 0.7, 0.03]} /><Q m={m.cork} p={[0, 0, 0.008]} s={[0.94, 0.64]} /></group>
    <Q m={m.bunting} p={[RX, 2.6, BZ + 0.03]} s={[5.6, 0.35]} />
    {/* teacher's desk front-left: books, globe, apple-red mug, papers */}
    <group position={[RX - 1.5, 0, RZ - 1.35]}><B m={m.walnut} p={[0, 0.74, 0]} s={[1.3, 0.06, 0.66]} /><B m={m.walnut} p={[-0.5, 0.36, 0]} s={[0.3, 0.72, 0.6]} /><B m={m.walnut} p={[0.5, 0.36, 0]} s={[0.3, 0.72, 0.6]} />
      <C m={m.brass} p={[0.42, 0.8, -0.1]} s={[0.06, 0.06, 0.06]} /><mesh geometry={sph} material={m.globe} position={[0.42, 1.0, -0.1]} scale={[0.15, 0.15, 0.15]} castShadow /><mesh geometry={sph} material={m.land} position={[0.48, 1.04, -0.02]} scale={[0.07, 0.06, 0.05]} />
      {[m.red, m.blue, m.green].map((mm, i) => <B key={i} m={mm} p={[-0.4, 0.79 + i * 0.05, -0.05]} s={[0.3 - i * 0.03, 0.05, 0.22]} r={[0, i * 0.2, 0]} />)}
      <C m={m.mug[1]} p={[0.05, 0.82, 0.12]} s={[0.045, 0.1, 0.045]} /><B m={m.paper} p={[-0.05, 0.775, 0.0]} s={[0.24, 0.01, 0.3]} r={[0, 0.3, 0]} />
      <mesh geometry={sph} material={m.red} position={[0.2, 0.82, 0.18]} scale={[0.045, 0.042, 0.045]} castShadow /><mesh geometry={ico} material={m.leaf} position={[0.21, 0.87, 0.18]} scale={[0.02, 0.01, 0.012]} /></group>
    {/* desks in rows (the 6th, front-right by the door, is his) */}
    {DESKS.map(([x, z], i) => <group key={i} position={[RX + x, 0, RZ + z]}><SchoolDesk m={m} i={i} note={i === 5 ? m.note[Math.round(cl(S.homework) * 8)] : undefined} /></group>)}
    {DESKS.map(([x, z], i) => <group key={'c' + i} position={[RX + x, 0, RZ + z + 0.5]}><SeatChair m={m} wood={m.oak} leg={m.iron} /></group>)}
    {/* right wall: coat hooks + umbrella stand by the door, bookcase */}
    <B m={m.walnut} p={[RW - 0.02, 1.7, RZ + 2.2]} s={[0.04, 0.08, 0.9]} />{[1.9, 2.2, 2.5].map((z, i) => <group key={z}><C m={m.brass} p={[RW - 0.07, 1.68, RZ + z]} s={[0.015, 0.1, 0.015]} r={[0, 0, Math.PI / 2]} />
      {i !== 1 && <B m={[m.curtain, m.blue, m.green][i]} p={[RW - 0.12, 1.35, RZ + z]} s={[0.08, 0.6, 0.3]} />}</group>)}
    <Books m={m} p={[RW - 0.2, 0, RZ - 1.4]} ry={-Math.PI / 2} k={0} rows={3} />
    {/* ceiling: two schoolhouse globe lights */}
    {[[-1.0, -0.6], [1.2, 0.9]].map(([x, z]) => <group key={x}><C m={m.iron} p={[RX + x, 2.6, RZ + z]} s={[0.01, 0.4, 0.01]} /><mesh geometry={sph} material={m.bulb} position={[RX + x, 2.35, RZ + z]} scale={[0.16, 0.18, 0.16]} /></group>)}
  </group>);
};

// ---------- apartment (night) ----------
const BALLS: V3[] = [[-0.25, 0.79, 0.1], [0.32, 0.79, 0.18], [-0.75, 0.05, 0.5], [0.9, 0.05, 0.35], [0.1, 0.05, 0.75], [-0.4, 0.05, 0.95], [0.6, 0.05, 1.0]];
export const Apartment: React.FC<{m: M; st: Stage}> = ({m, st}) => { const F = st.flat!, [dx, , dz] = FDESK;
  return (<group>
    <Shell wall={m.wallFlat} m={m} />
    {/* window behind his desk: the moon moves along with the nights */}
    <Win m={m} p={[dx, 1.75, BZ]} ry={0} view={m.viewNight} w={1.0} h={0.9} />
    <mesh geometry={sph} material={m.bulb} position={[dx - 0.3 + F.night * 0.15, 2.0 - F.night * 0.05, BZ - 0.02]} scale={[0.07, 0.07, 0.01]} />
    {[-0.62, 0.62].map((x) => <B key={x} m={m.curtain} p={[dx + x, 1.75, BZ + 0.06]} s={[0.18, 1.2, 0.05]} />)}
    {/* desk + chair (he sits behind it facing the room) */}
    <group position={[dx, 0, dz]}><B m={m.oak} p={[0, 0.74, 0]} s={[1.3, 0.05, 0.62]} />{[-0.6, 0.6].map((x) => <B key={x} m={m.oak} p={[x, 0.36, 0]} s={[0.06, 0.72, 0.56]} />)}<B m={m.walnut} p={[0.42, 0.45, 0]} s={[0.36, 0.5, 0.5]} />
      {/* banker's lamp: brass base + green shade + warm glow */}
      <group position={[-0.45, 0.77, -0.15]}><C m={m.brass} p={[0, 0.02, 0]} s={[0.08, 0.03, 0.06]} /><C m={m.brass} p={[0, 0.18, 0]} s={[0.012, 0.3, 0.012]} />
        <mesh geometry={new THREE.CylinderGeometry(0.06, 0.12, 0.08, 16, 1, true, 0, Math.PI)} material={m.greenShade} position={[0, 0.34, 0.03]} rotation={[0, Math.PI / 2, Math.PI / 2]} scale={[1, 2.2, 1]} />
        <mesh geometry={sph} material={m.bulb} position={[0, 0.31, 0.05]} scale={[0.05, 0.025, 0.05]} /></group>
      <pointLight position={[-0.45, 1.0, 0.05]} intensity={1.4 * F.lamp} distance={4} decay={1.4} color={'#ffd49a'} />
      {/* the page with the answers, a pencil, an ink bottle */}
      <Q m={m.page[Math.round(cl(F.ticks / 2) * 12)]} p={[0.05, 0.768, 0.08]} s={[0.24, 0.3]} r={[-Math.PI / 2, 0, 0.12 + Math.PI / 2]} />
      <C m={m.yellow} p={[0.24, 0.775, 0.16]} s={[0.008, 0.16, 0.008]} r={[Math.PI / 2, 0, 0.6]} /><C m={m.coffee} p={[-0.2, 0.8, -0.2]} s={[0.04, 0.07, 0.04]} />
      {/* coffee cups: one per night */}
      {[[0.3, -0.18], [0.5, -0.05], [0.18, -0.24]].slice(0, F.night).map(([x, z], i) => <group key={i}><C m={m.mug[i]} p={[x, 0.82, z]} s={[0.045, 0.1, 0.045]} /><C m={m.coffee} p={[x, 0.868, z]} s={[0.04, 0.005, 0.04]} /></group>)}
    </group>
    <group position={[dx, 0, dz + 0.55]}><SeatChair m={m} wood={m.walnut} leg={m.walnut} /></group>
    {/* v9: the banker's lamp throws a warm pool on the desk top and the floor in front (grows when he cracks it) */}
    <Patch mat={m.lampPool} p={[dx - 0.3, 0.772, dz + 0.02]} s={[1.0 * (0.8 + 0.2 * F.lamp), 0.55]} />
    <Patch mat={m.lampPool} p={[dx - 0.2, 0.008, dz + 0.95]} s={[2.4 * (0.75 + 0.25 * F.lamp), 1.5 * (0.75 + 0.25 * F.lamp)]} />
    <Frame m={m} mat={m.photo} p={[RX - 1.25, 1.6, BZ]} w={0.3} h={0.38} />
    <CoatRack m={m} p={[RX - 1.4, 0, BZ + 0.35]} />
    <group position={[RX - 2.65, 0, RZ + 1.1]}><C m={m.brass} p={[0, 0.75, 0]} s={[0.015, 1.5, 0.015]} /><C m={m.brass} p={[0, 0.02, 0]} s={[0.14, 0.03, 0.14]} /><C m={m.shade} p={[0, 1.5, 0]} s={[0.17, 0.2, 0.17]} /></group>
    <group position={[dx + 0.95, 0, dz + 0.35]}>{[m.blue, m.red, m.cream].map((mm, i) => <B key={i} m={mm} p={[0, 0.03 + i * 0.055, 0]} s={[0.3 - i * 0.03, 0.05, 0.22]} r={[0, i * 0.35, 0]} />)}</group>
    {/* paper balls on the desk + floor */}
    {BALLS.slice(0, Math.round(F.balls)).map(([x, y, z], i) => <mesh key={i} geometry={ico} material={m.paper} position={[dx + x, y + 0.05, dz + z]} scale={[0.06, 0.055, 0.06]} rotation={[i, i * 2, 0]} castShadow />)}
    {/* bedroom doorway back-left: dark opening, a warm sliver of bedside light */}
    <group position={[RX - 2.05, 0, BZ]}><B m={m.walnut} p={[-0.48, 1.05, 0.03]} s={[0.08, 2.1, 0.08]} /><B m={m.walnut} p={[0.48, 1.05, 0.03]} s={[0.08, 2.1, 0.08]} /><B m={m.walnut} p={[0, 2.12, 0.03]} s={[1.04, 0.08, 0.08]} />
      <Q m={m.doorDark} p={[0, 1.05, 0.015]} s={[0.88, 2.1]} /></group>
    {/* wall: calendar, framed photo, a shelf with books + plant */}
    <Frame m={m} mat={m.cal} p={[RX - 0.75, 1.65, BZ]} w={0.4} h={0.5} />
    <group position={[RX + 2.1, 1.45, BZ + 0.12]}><B m={m.walnut} p={[0, 0, 0]} s={[1.0, 0.035, 0.22]} />{[m.red, m.blue, m.yellow, m.green, m.paper].map((mm, i) => <B key={i} m={mm} p={[-0.4 + i * 0.07, 0.13, 0]} s={[0.06, 0.22 - (i % 2) * 0.04, 0.16]} />)}
      <C m={m.pot} p={[0.3, 0.07, 0]} s={[0.05, 0.1, 0.05]} /><mesh geometry={ico} material={m.leaf} position={[0.3, 0.17, 0]} scale={[0.08, 0.09, 0.08]} /></group>
    {/* left wall: armchair + floor lamp (off), radiator; floor: round rug */}
    <group position={[RX - 2.4, 0, RZ + 0.4]}><B m={m.curtain} p={[0, 0.25, 0]} s={[0.7, 0.4, 0.7]} /><B m={m.curtain} p={[-0.3, 0.6, 0]} s={[0.12, 0.7, 0.7]} />{[-1, 1].map((s) => <B key={s} m={m.curtain} p={[0, 0.5, s * 0.32]} s={[0.7, 0.2, 0.12]} />)}</group>
    <mesh geometry={new THREE.CircleGeometry(1, 40)} material={m.rugRim} position={[RX + 0.3, 0.003, RZ + 0.3]} rotation={[-Math.PI / 2, 0, 0]} scale={[1.2, 0.85, 1]} receiveShadow />
    <mesh geometry={new THREE.CircleGeometry(1, 40)} material={m.rug} position={[RX + 0.3, 0.005, RZ + 0.3]} rotation={[-Math.PI / 2, 0, 0]} scale={[1.1, 0.75, 1]} receiveShadow />
    <group position={[RW - 0.25, 0, RZ - 1.7]}><B m={m.iron} p={[0, 0.4, 0]} s={[0.12, 0.6, 0.8]} /></group>
  </group>);
};

// ---------- professor's office (day) ----------
export const Office: React.FC<{m: M; st: Stage}> = ({m, st}) => { const O = st.off!, [ox, , oz] = ODESK, tH = 0.42 + 0.22 * O.pile;
  return (<group>
    <Shell wall={m.wallOffice} m={m} />
    <Books m={m} p={[RX - 1.9, 0, BZ + 0.2]} k={1} /><Books m={m} p={[RX + 1.9, 0, BZ + 0.2]} k={2} />
    <Frame m={m} mat={m.diplomas} p={[RX, 2.0, BZ]} w={0.8} h={0.4} />
    <group position={[RX + 0.0, 2.45, BZ + 0.01]}><C m={m.frame} p={[0, 0, 0]} s={[0.16, 0.04, 0.16]} r={[Math.PI / 2, 0, 0]} /><Q m={m.clock} p={[0, 0, 0.022]} s={[0.28, 0.28]} /></group>
    <Win m={m} p={[LX, 1.6, RZ - 0.6]} ry={Math.PI / 2} view={m.viewDay} w={0.95} h={1.3} />
    {/* the desk: green leather top, drawer pedestals, lamp, pipe + ashtray, inkwell */}
    <group position={[ox, 0, oz]}><B m={m.walnut} p={[0, 0.72, 0]} s={[1.6, 0.06, 0.8]} /><B m={m.green} p={[0.1, 0.752, 0.02]} s={[0.9, 0.005, 0.5]} />
      {[-0.6, 0.6].map((x) => <B key={x} m={m.walnut} p={[x, 0.35, 0]} s={[0.38, 0.7, 0.74]} />)}
      <C m={m.brass} p={[0.6, 0.76, -0.2]} s={[0.07, 0.02, 0.07]} /><C m={m.brass} p={[0.6, 0.95, -0.2]} s={[0.01, 0.38, 0.01]} /><C m={m.greenShade} p={[0.6, 1.14, -0.12]} s={[0.1, 0.06, 0.1]} />
      <C m={m.iron} p={[0.35, 0.765, 0.15]} s={[0.07, 0.02, 0.07]} /><C m={m.walnut} p={[0.37, 0.79, 0.15]} s={[0.012, 0.012, 0.11]} r={[Math.PI / 2, 0, 0.4]} />
      <C m={m.frame} p={[0.15, 0.78, -0.25]} s={[0.035, 0.05, 0.035]} /></group>
    {/* the paper tower on the desk's left; his pages (cream, red tab) sink as new sheets pile on */}
    <group position={TOWER}><B m={m.paperEdge} p={[0, tH / 2, 0]} s={[0.34, tH, 0.42]} r={[0, 0.05, 0]} />
      {Array.from({length: 5}, (_, i) => <B key={i} m={m.paper} p={[(i % 2 ? 0.02 : -0.015), tH * (0.2 + i * 0.17), 0.01]} s={[0.36, 0.008, 0.44]} r={[0, 0.12 * (i - 2), 0]} />)}
      <group position={[0.02, 0.42 + 0.004 - 0.12 * O.sink, 0.02]}><B m={m.cream} p={[0, 0, 0]} s={[0.3, 0.012, 0.4]} r={[0, -0.15, 0]} /><B m={m.red} p={[0.15, 0.004, 0.12]} s={[0.04, 0.014, 0.08]} r={[0, -0.15, 0]} /></group>
      {Array.from({length: Math.round(O.pile * 8)}, (_, i) => <B key={'n' + i} m={i % 3 ? m.paper : m.cream} p={[(i % 2 ? 0.02 : -0.02), 0.43 + i * 0.027, (i % 3) * 0.01]} s={[0.35, 0.025, 0.43]} r={[0, 0.18 * Math.sin(i * 1.7), 0]} />)}</group>
    {/* v9: sun through the window, the desk lamp's pool, one-off dressing */}
    <Patch mat={m.sun} p={[LX + 1.25, 0.009, RZ - 0.35]} s={[1.7, 1.0]} rz={0.18} />
    <Patch mat={m.lampPool} p={[ox + 0.4, 0.757, oz - 0.05]} s={[0.9, 0.55]} />
    <Plant m={m} p={[RX - 2.65, 0, RZ - 2.1]} k={1.5} />
    <CoatRack m={m} p={[RW - 0.3, 0, RZ + 1.75]} />
    <Frame m={m} mat={m.landscape} p={[LX, 1.7, RZ + 1.0]} w={0.7} h={0.5} ry={Math.PI / 2} />
    <group position={[RX - 1.25, 0, RZ - 0.9]}><C m={m.walnut} p={[0, 0.35, 0]} s={[0.03, 0.7, 0.03]} /><C m={m.walnut} p={[0, 0.02, 0]} s={[0.2, 0.04, 0.2]} /><mesh geometry={sph} material={m.globe} position={[0, 0.88, 0]} scale={[0.2, 0.2, 0.2]} castShadow /><mesh geometry={sph} material={m.land} position={[0.07, 0.94, 0.11]} scale={[0.1, 0.08, 0.07]} /></group>
    {[[-0.3, 0.16], [0.0, 0.22], [0.3, 0.14]].map(([x, h], i) => <group key={i} position={[RX + 1.9 + x, 1.88, BZ + 0.2]}><C m={m.brass} p={[0, h / 2, 0]} s={[0.05, h, 0.05]} /><C m={m.walnut} p={[0, 0.02, 0]} s={[0.07, 0.04, 0.07]} /></group>)}
    {/* visitor chair, umbrella stand, filing cabinet, rug */}
    <group position={[RX + 0.9, 0, RZ - 0.45]}><B m={m.walnut} p={[0, 0.45, 0]} s={[0.46, 0.05, 0.44]} /><B m={m.walnut} p={[0, 0.75, 0.2]} s={[0.46, 0.55, 0.05]} />{[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => <B key={i} m={m.walnut} p={[a * 0.2, 0.22, b * 0.19]} s={[0.04, 0.45, 0.04]} />)}</group>
    <group position={[RW - 0.35, 0, RZ - 0.4]}><B m={m.iron} p={[0, 0.65, 0]} s={[0.5, 1.3, 0.5]} />{[0, 1, 2].map((k) => <B key={k} m={m.brass} p={[-0.26, 0.3 + k * 0.4, 0]} s={[0.02, 0.03, 0.12]} />)}<B m={m.paper} p={[0, 1.32, 0]} s={[0.3, 0.04, 0.38]} r={[0, 0.3, 0]} /></group>
    <mesh geometry={new THREE.PlaneGeometry(1, 1)} material={m.rug} position={[RX + 0.1, 0.004, RZ + 0.1]} rotation={[-Math.PI / 2, 0, 0]} scale={[2.6, 1.6, 1]} receiveShadow />
  </group>);
};
/** big dressing pieces for the gates (occlusion / walking) */
export const CAMPUS_SOLIDS: [number, number, number, number, number, number, string][] = [];
