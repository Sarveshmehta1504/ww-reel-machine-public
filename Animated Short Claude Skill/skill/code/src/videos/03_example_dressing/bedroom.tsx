// v11 bedroom detail pass: the bedroom shots were half empty carpet + bare walls. One-off, mostly round things
// (Rick's complexity comes from irregular shapes, not more boxes), and the room tells the time jump: 2013 teen mess vs 2026 grown-up.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon} from '../../engine/look/look';
import {ROOM} from './stage';
import {cv, tx, txt, ink, rnd, B, C, Q, ico, drawSpines} from './office';

const [RX, RZ] = [ROOM.x, ROOM.z];
const INKC = '#241726';
function drawCork(year: number) {   // corkboard: photos, ticket, notes (2026: a payslip + a sticky "GTA 6!!")
  const [c, g] = cv(320, 240), r = rnd(year); g.fillStyle = '#b8864e'; g.fillRect(0, 0, 320, 240); g.fillStyle = 'rgba(80,50,20,0.25)'; for (let i = 0; i < 300; i++) g.fillRect(r() * 320, r() * 240, 3, 3);
  const pin = (x: number, y: number, col: string) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); ink(g, 2); g.stroke(); };
  const card = (x: number, y: number, w: number, h: number, a: number, fill: string, draw?: () => void) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = fill; g.fillRect(-w / 2, -h / 2, w, h); ink(g, 3); g.strokeRect(-w / 2, -h / 2, w, h); draw?.(); g.restore(); pin(x, y - h / 2 + 8, '#c8432a'); };
  card(70, 80, 90, 70, -0.12, '#fbf7ec', () => { g.fillStyle = '#7fb6c8'; g.fillRect(-38, -28, 76, 46); g.fillStyle = '#f6b234'; g.beginPath(); g.arc(18, -12, 9, 0, 7); g.fill(); g.fillStyle = '#4f9a46'; g.fillRect(-38, 6, 76, 12); });
  card(180, 70, 100, 40, 0.08, '#f6b234', () => { g.fillStyle = INKC; g.fillRect(-40, -6, 60, 6); g.fillRect(-40, 6, 40, 5); });
  card(260, 120, 60, 60, -0.05, '#ffe066', () => txt(g, year === 2013 ? 'LVL 99' : 'GTA 6!!', 0, 2, 13, INKC));
  card(110, 175, 110, 60, 0.1, year === 2013 ? '#9fe0ff' : '#fbf7ec', () => { g.fillStyle = '#9a96a6'; for (let i = 0; i < 4; i++) g.fillRect(-45, -18 + i * 11, 80 - i * 12, 5); });
  card(230, 190, 80, 60, -0.15, '#fbf7ec', () => { g.fillStyle = '#c8a0ff'; g.fillRect(-32, -22, 64, 40); g.fillStyle = '#fbf7ec'; g.beginPath(); g.arc(0, -6, 10, 0, 7); g.fill(); });
  ink(g, 12); g.strokeStyle = '#6a4a2a'; g.strokeRect(0, 0, 320, 240); return tx(c);
}
function drawCase(seed: number) {   // game cases side-on: coloured spines with a stripe + label (no real titles)
  const [c, g] = cv(256, 64), r = rnd(seed + 40); let x = 0; const cols = ['#2c5aa0', '#c8432a', '#2f8a5a', '#1c1a22', '#f6b234', '#8a4a9a'];
  while (x < 256) { const w = 14 + r() * 8; g.fillStyle = cols[Math.floor(r() * cols.length)]; g.fillRect(x, 0, w, 64); g.fillStyle = '#fbf7ec'; g.fillRect(x + 3, 8, w - 6, 10); g.fillRect(x + 4, 40, w - 8, 3); ink(g, 2); g.strokeRect(x, 0, w, 64); x += w + 1; }
  return tx(c); }
function drawPizza() { const [c, g] = cv(128, 128); g.fillStyle = '#e8d4a8'; g.fillRect(0, 0, 128, 128); g.fillStyle = '#c8432a'; g.beginPath(); g.arc(64, 60, 34, 0, 7); g.fill();
  txt(g, 'PIZZA', 64, 60, 16, '#fbf7ec'); g.fillStyle = 'rgba(140,90,40,0.35)'; g.beginPath(); g.ellipse(96, 104, 18, 10, 0.4, 0, 7); g.fill(); ink(g, 5); g.strokeRect(2, 2, 124, 124); return tx(c); }
function drawDiploma() { const [c, g] = cv(256, 192); g.fillStyle = '#fbf3dc'; g.fillRect(0, 0, 256, 192); g.strokeStyle = '#b8864e'; g.lineWidth = 6; g.strokeRect(14, 14, 228, 164);
  txt(g, 'DIPLOMA', 128, 50, 26, INKC); g.fillStyle = '#9a96a6'; for (let i = 0; i < 3; i++) g.fillRect(50, 86 + i * 16, 156 - i * 30, 5); g.fillStyle = '#c8432a'; g.beginPath(); g.arc(196, 148, 16, 0, 7); g.fill(); return tx(c); }
function drawPennant() { const [c, g] = cv(256, 96); g.fillStyle = 'rgba(0,0,0,0)'; g.clearRect(0, 0, 256, 96); g.fillStyle = '#2c5aa0'; g.beginPath(); g.moveTo(0, 0); g.lineTo(256, 48); g.lineTo(0, 96); g.closePath(); g.fill(); ink(g, 4); g.stroke(); txt(g, 'GO TEAM', 90, 48, 22, '#ffe08a'); return tx(c); }
function drawRace() {   // poster behind the TV (original art): a racing car on a sunset road
  const [c, g] = cv(200, 280), sk = g.createLinearGradient(0, 0, 0, 200); sk.addColorStop(0, '#3a2f7a'); sk.addColorStop(1, '#e0607a'); g.fillStyle = sk; g.fillRect(0, 0, 200, 280);
  g.fillStyle = '#2a2630'; g.beginPath(); g.moveTo(0, 280); g.lineTo(80, 170); g.lineTo(120, 170); g.lineTo(200, 280); g.closePath(); g.fill(); g.fillStyle = '#ffe08a'; for (let y = 190; y < 280; y += 22) g.fillRect(97, y, 6, 12);
  g.fillStyle = '#e8483a'; g.fillRect(60, 220, 80, 26); g.fillRect(78, 206, 44, 16); ink(g, 4); g.strokeRect(60, 220, 80, 26); g.fillStyle = INKC; g.beginPath(); g.arc(76, 248, 9, 0, 7); g.arc(124, 248, 9, 0, 7); g.fill();
  txt(g, 'NIGHT RUN', 100, 40, 24, '#ffe08a'); ink(g, 10); g.strokeRect(0, 0, 200, 280); return tx(c); }
function drawAlarm() { const [c, g] = cv(128, 64); g.fillStyle = '#1c1a22'; g.fillRect(0, 0, 128, 64); txt(g, '03:12', 64, 33, 34, '#ff5a4a'); return tx(c); }

export const useBedroom = () => useMemo(() => {
  const T = (o: THREE.MeshToonMaterialParameters) => lookToon(o);
  return {
    cork: {2013: T({map: drawCork(2013)}), 2026: T({map: drawCork(2026)})}, cases: [0, 1].map((k) => T({map: drawCase(k)})), books: T({map: drawSpines(7)}),
    pizza: T({map: drawPizza()}), race: T({map: drawRace()}), diploma: T({map: drawDiploma()}), pennant: T({map: drawPennant(), transparent: true, alphaTest: 0.5}), alarm: new THREE.MeshBasicMaterial({map: drawAlarm()}),
    bean: T({color: '#c8642a'}), rug: T({color: '#2a3a52'}), rugRim: T({color: '#7a5a3a'})   /* v12: teal/tan rug lit by TV + lamp became cyan/yellow highlights */, shirt: [T({color: '#e8483a'}), T({color: '#f6f1e4'}), T({color: '#3d6ab0'}), T({color: '#3a3a44'})],
    curtain: T({color: '#7a3a5a'}), shoe: T({color: '#f4f0e6'}), sole: T({color: '#c8432a'}), bag: T({color: '#3a3644'}), strap: T({color: '#c8a050'}), gold: T({color: '#e8b440'}),
    green: T({color: '#2f8a5a'}), can: T({color: '#2c5aa0'}), plush: T({color: '#a87a5a'}), shelf: T({color: '#6a4a32'}), pot: T({color: '#d07a3a'}), leaf: T({color: '#4f9a46'}),
    bulb: [new THREE.MeshBasicMaterial({color: new THREE.Color(1.6, 1.2, 0.6)}), new THREE.MeshBasicMaterial({color: new THREE.Color(1.4, 0.6, 0.8)}), new THREE.MeshBasicMaterial({color: new THREE.Color(0.6, 1.1, 1.5)})],
  };
}, []);
type N = ReturnType<typeof useBedroom>;
const disc = new THREE.CircleGeometry(1, 40), sph = new THREE.SphereGeometry(1, 16, 12);

export const BedroomDress: React.FC<{n: N; year: 2013 | 2026; ink: THREE.Material}> = ({n, year, ink: dark}) => {
  const BZ = RZ - 2.47, LX = RX - 2.97, RW = RX + 2.97, old = year === 2013;
  return (<group>
    {/* string lights along the top of the back wall (night room, warm dots) */}
    {Array.from({length: 23}, (_, i) => { const x = -2.8 + i * 0.25, y = 2.55 - 0.08 * Math.abs(Math.sin(i * 1.3)); return <mesh key={i} geometry={sph} material={n.bulb[i % 3]} position={[RX + x, y, BZ + 0.03]} scale={[0.03, 0.04, 0.03]} />; })}
    {/* corkboard between the poster and the calendar (right behind him in the 2026 shots) */}
    <group position={[RX - 0.55, 1.75, BZ]}><B m={n.shelf} p={[0, 0, 0]} s={[0.68, 0.52, 0.03]} /><Q m={n.cork[year]} p={[0, 0, 0.017]} s={[0.64, 0.48]} /></group>
    {/* wall shelf over the bed head: books, trophy (2013) or plant (2026), plush */}
    <group position={[RX - 1.35, 1.32, BZ + 0.12]}><B m={n.shelf} p={[0, 0, 0]} s={[0.9, 0.035, 0.22]} />
      <Q m={n.books} p={[-0.15, 0.12, 0.0]} s={[0.5, 0.22]} /><B m={dark} p={[-0.15, 0.12, -0.06]} s={[0.5, 0.22, 0.08]} />
      {old ? <group position={[0.28, 0.02, 0]}><C m={n.gold} p={[0, 0.02, 0]} s={[0.05, 0.03, 0.05]} /><C m={n.gold} p={[0, 0.08, 0]} s={[0.015, 0.1, 0.015]} /><C m={n.gold} p={[0, 0.17, 0]} s={[0.06, 0.08, 0.06]} g={new THREE.CylinderGeometry(1, 0.5, 1, 16)} /></group>
        : <group position={[0.28, 0.02, 0]}><C m={n.pot} p={[0, 0.05, 0]} s={[0.05, 0.1, 0.05]} /><C m={n.leaf} g={ico} p={[0, 0.15, 0]} s={[0.08, 0.09, 0.08]} /></group>}
    </group>
    {/* right wall over the TV: game-case shelf + figurine, controller dock */}
    <group position={[RW - 0.12, 1.62, RZ - 0.3]} rotation={[0, -Math.PI / 2, 0]}><B m={n.shelf} p={[0, 0, 0]} s={[1.0, 0.035, 0.24]} />
      <Q m={n.cases[0]} p={[-0.15, 0.1, 0.06]} s={[0.6, 0.17]} /><B m={dark} p={[-0.15, 0.1, -0.02]} s={[0.6, 0.17, 0.14]} />
      <group position={[0.32, 0.02, 0]}><mesh geometry={sph} material={n.green} position={[0, 0.07, 0]} scale={[0.05, 0.07, 0.05]} castShadow /><mesh geometry={sph} material={n.shoe} position={[0, 0.16, 0]} scale={[0.045, 0.045, 0.045]} castShadow /></group></group>
    {/* left wall: diploma (2026) or pennant (2013); low bookcase with games */}
    <group position={[LX, 1.75, RZ - 1.6]} rotation={[0, Math.PI / 2, 0]}>{old ? <Q m={n.pennant} p={[0, 0, 0.01]} s={[0.7, 0.26]} /> : <><B m={dark} p={[0, 0, 0]} s={[0.46, 0.36, 0.03]} /><Q m={n.diploma} p={[0, 0, 0.017]} s={[0.42, 0.32]} /></>}</group>
    <group position={[RX - 2.78, 0, RZ + 0.9]}><B m={n.shelf} p={[0, 0.45, 0]} s={[0.36, 0.9, 0.9]} />{[0.25, 0.62].map((y, k) => <Q key={y} m={k ? n.books : n.cases[1]} p={[0.181, y, 0]} s={[0.82, 0.3]} r={[0, Math.PI / 2, 0]} />)}</group>
    {/* window curtains: folds as a row of thin cylinders */}
    {[0.83, 1.97].map((x) => <group key={x}>{[0, 1, 2].map((k) => <C key={k} m={n.curtain} p={[RX + x + (k - 1) * 0.07, 1.45, BZ + 0.08 + (k % 2) * 0.03]} s={[0.05, 1.35, 0.05]} />)}</group>)}
    {/* nightstand top: alarm clock (03:12 - up all night) + cans or glasses */}
    <group position={[RX - 2.45, 0.6, RZ - 2.0]}><B m={dark} p={[0, 0.05, 0]} s={[0.14, 0.1, 0.07]} /><Q m={n.alarm} p={[0, 0.05, 0.036]} s={[0.12, 0.06]} />
      {old ? <><C m={n.can} p={[0.12, 0.06, 0.12]} s={[0.03, 0.12, 0.03]} /><C m={n.can} p={[0.2, 0.02, 0.08]} s={[0.03, 0.12, 0.03]} r={[0, 0, Math.PI / 2]} /></> : <B m={n.bag} p={[0.12, 0.02, 0.12]} s={[0.16, 0.04, 0.22]} r={[0, 0.3, 0]} />}</group>
    {/* floor: round rug, beanbag, clothes pile, sneakers, + pizza box / backpack (2013) or laptop bag (2026) */}
    <mesh geometry={disc} material={n.rugRim} position={[RX + 0.45, 0.003, RZ + 0.45]} rotation={[-Math.PI / 2, 0, 0]} scale={[1.0, 0.8, 1]} receiveShadow />
    <mesh geometry={disc} material={n.rug} position={[RX + 0.45, 0.005, RZ + 0.45]} rotation={[-Math.PI / 2, 0, 0]} scale={[0.9, 0.7, 1]} receiveShadow />
    <group position={[RX + 1.3, 0, RZ + 1.0]}><mesh geometry={sph} material={n.bean} position={[0, 0.2, 0]} scale={[0.42, 0.24, 0.4]} castShadow /><mesh geometry={sph} material={n.bean} position={[0, 0.36, -0.2]} scale={[0.34, 0.24, 0.16]} castShadow /></group>
    <group position={[RX - 2.25, 0, RZ + 0.15]}>{[[0, 0.07, 0, 0.26, 0.09, 0.2, 0], [0.12, 0.14, 0.05, 0.18, 0.08, 0.14, 1], [-0.1, 0.13, -0.06, 0.16, 0.07, 0.15, 2], [0.02, 0.2, 0, 0.13, 0.06, 0.12, old ? 3 : 1]].map(([x, y, z, a, b, c2, k], i) =>
      <mesh key={i} geometry={sph} material={n.shirt[k]} position={[x, y, z]} scale={[a, b, c2]} rotation={[0, i, 0.2 * i]} castShadow />)}</group>
    {[[0.85, 0.05, 0.3], [1.02, 0.18, -0.2]].map(([x, z, a], i) => <group key={i} position={[RX + x, 0, RZ + z]} rotation={[0, a, 0]}><B m={n.sole} p={[0, 0.02, 0]} s={[0.1, 0.04, 0.26]} /><mesh geometry={sph} material={n.shoe} position={[0, 0.07, 0.02]} scale={[0.05, 0.06, 0.12]} castShadow /></group>)}
    {old ? <><group position={[RX + 0.6, 0, RZ - 0.45]} rotation={[0, 0.4, 0]}><B m={n.pizza} p={[0, 0.025, 0]} s={[0.4, 0.05, 0.4]} /><Q m={n.pizza} p={[0, 0.052, 0]} s={[0.39, 0.39]} r={[-Math.PI / 2, 0, 0]} /></group>
        <group position={[RX - 1.95, 0, RZ + 0.55]} rotation={[0.2, 0.6, 0]}><mesh geometry={sph} material={n.can} position={[0, 0.18, 0]} scale={[0.18, 0.2, 0.11]} castShadow /><B m={n.strap} p={[0, 0.2, 0.1]} s={[0.05, 0.3, 0.02]} /></group></>
      : <group position={[RX - 1.95, 0, RZ + 0.55]} rotation={[0, 0.5, 0]}><B m={n.bag} p={[0, 0.16, 0]} s={[0.4, 0.3, 0.1]} /><C m={n.strap} p={[0, 0.36, 0]} s={[0.15, 0.15, 0.15]} r={[Math.PI / 2, 0, 0]} g={new THREE.TorusGeometry(1, 0.06, 6, 16, Math.PI)} /></group>}
    {/* plush toy on the bed corner (2013) */}
    {old && <group position={[RX - 0.35, 0.6, RZ - 2.15]}><mesh geometry={sph} material={n.plush} position={[0, 0.06, 0]} scale={[0.09, 0.08, 0.08]} /><mesh geometry={sph} material={n.plush} position={[0, 0.16, 0]} scale={[0.07, 0.07, 0.07]} />
      {[-1, 1].map((sx) => <mesh key={sx} geometry={sph} material={n.plush} position={[sx * 0.05, 0.22, 0]} scale={[0.025, 0.025, 0.02]} />)}</group>}
    {/* v12: around the TV (the ending shot's view): poster behind it, dresser-top game cases, can, figurine */}
    <Q m={n.race} p={[RX + 2.5, 1.62, BZ + 0.01]} s={[0.46, 0.64]} />
    <group position={[RX + 1.7, 0, RZ - 1.5]} rotation={[0, -1.0, 0]}>
      {[0, 1, 2].map((k) => <B key={k} m={[n.can, n.sole, n.green][k]} p={[-0.48, 0.715 + k * 0.022, 0.08]} s={[0.14, 0.02, 0.19]} r={[0, 0.15 * (k - 1), 0]} />)}
      <C m={n.can} p={[0.58, 0.76, 0.12]} s={[0.032, 0.12, 0.032]} />
      <group position={[-0.5, 0.78, -0.12]}><mesh geometry={sph} material={n.sole} position={[0, 0.05, 0]} scale={[0.04, 0.06, 0.04]} /><mesh geometry={sph} material={n.shoe} position={[0, 0.13, 0]} scale={[0.035, 0.035, 0.035]} /></group>
    </group>
    {/* round ceiling lamp */}
    <C m={n.shoe} p={[RX, 2.77, RZ]} s={[0.3, 0.05, 0.3]} />
  </group>);
};
