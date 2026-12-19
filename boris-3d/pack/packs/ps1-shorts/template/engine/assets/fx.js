// FX kit: animated "concept void" backgrounds (docs/VISUAL_STANDARD.md §5.2), micro-world particle clusters (§5.1),
// laser/beam, sparkle burst.
import * as THREE from 'three';
import { G, ps1 } from '../core/material.js';

const VOID_FRAG = `
uniform float uTime; uniform vec3 uA; uniform vec3 uB; uniform vec3 uC; uniform float uScale; uniform float uSpeed;
varying vec3 vDir;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ float v = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ v += a*n(p); p = p*2.03 + 7.1; a *= 0.5; } return v; }
void main(){
  vec3 d = normalize(vDir); vec2 p = vec2(atan(d.z, d.x) * 1.6, d.y * 2.2) * uScale; float t = uTime * uSpeed;
  vec2 q = vec2(fbm(p + vec2(0.0, t*0.35)), fbm(p + vec2(5.2, -t*0.3)));
  float f = fbm(p + 2.4*q + vec2(t*0.2, 0.0));
  float bands = 0.5 + 0.5*sin(f*12.0 + t*1.3);
  vec3 c = mix(uA, uB, smoothstep(0.25, 0.75, f)); c = mix(c, uC, pow(bands, 6.0) * 0.8);
  gl_FragColor = vec4(c, 1.0);
}`;

/** Big inverted sphere with an animated domain-warped liquid texture (flesh/goo/water/void). */
export function liquidVoid({ a = '#6a0a14', b = '#c8283a', c = '#ff9aa0', scale = 1.3, speed = 0.6, radius = 40 } = {}) {
  const m = new THREE.ShaderMaterial({
    uniforms: { uTime: G.uTime, uA: { value: new THREE.Color(a) }, uB: { value: new THREE.Color(b) }, uC: { value: new THREE.Color(c) }, uScale: { value: scale }, uSpeed: { value: speed } },
    vertexShader: `varying vec3 vDir; void main(){ vDir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: VOID_FRAG, side: THREE.BackSide, depthWrite: false,
  });
  const s = new THREE.Mesh(new THREE.SphereGeometry(radius, 32, 16), m); s.name = 'liquid_void'; s.userData.noCollide = true; s.renderOrder = -20;
  return s;
}
export const VOIDS = {
  flesh: { a: '#5a0810', b: '#b8202e', c: '#ff8a90' },
  goo: { a: '#0a3a0a', b: '#2a9a2a', c: '#b8ff7a' },
  water: { a: '#062a6a', b: '#1a6ad8', c: '#9ad8ff' },
  purple: { a: '#2a0a4a', b: '#8a2ac8', c: '#ff8aff' },
  circuit: { a: '#041a1a', b: '#0a6a6a', c: '#6affe8' },
  gold: { a: '#3a2206', b: '#c88a1a', c: '#fff08a' },
};

/** Cluster of "atoms"/"cells": instanced low-poly balls in N colours, gently jittering. */
export function particleCluster({ n = 60, spread = [1, 1, 1], r = 0.06, colors = ['#3a8aff', '#3ad86a', '#ffd23a'], seed = 1, emissive = 0.35 } = {}) {
  const g = new THREE.Group(); g.name = 'particles';
  let s = seed; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const per = Math.ceil(n / colors.length); const items = [];
  colors.forEach((col, ci) => {
    const inst = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(r, 0), ps1({ color: col, emissive: new THREE.Color(col).multiplyScalar(emissive), spec: 0.6 }), per);
    inst.userData.noCollide = true; g.add(inst);
    for (let i = 0; i < per; i++) items.push({ inst, i, p: new THREE.Vector3((rnd() - 0.5) * spread[0], (rnd() - 0.5) * spread[1], (rnd() - 0.5) * spread[2]), ph: rnd() * 6.28 });
  });
  const M = new THREE.Matrix4();
  g.userData.update = (t, amp = 0.012) => { for (const it of items) { M.makeTranslation(it.p.x + Math.sin(t * 9 + it.ph) * amp, it.p.y + Math.cos(t * 11 + it.ph) * amp, it.p.z + Math.sin(t * 7 + it.ph * 2) * amp); it.inst.setMatrixAt(it.i, M); } items.forEach((it) => (it.inst.instanceMatrix.needsUpdate = true)); };
  g.userData.update(0);
  return g;
}

/** Straight glowing beam from a to b (laser, electron beam). Returns mesh with userData.set(a,b). */
export function beam({ color = '#40ff60', r = 0.02 } = {}) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 6, 1, true), ps1({ color: 0, emissive: color, lit: false, emFog: 1 }));
  m.name = 'beam'; m.userData.noCollide = true;
  m.userData.set = (a, b) => { const A = new THREE.Vector3(...a), Bv = new THREE.Vector3(...b); const d = Bv.clone().sub(A); m.position.copy(A).addScaledVector(d, 0.5); m.scale.set(1, d.length(), 1); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); };
  return m;
}
