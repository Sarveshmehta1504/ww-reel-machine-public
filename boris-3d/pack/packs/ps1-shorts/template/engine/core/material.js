// PS1 material: vertex snapping, affine texture mapping, Gouraud (per-vertex) lighting,
// per-vertex linear fog, optional matcap "chrome" shine and vertex specular.
// All materials share the GLOBAL uniform objects below, so one light/fog update drives every mesh.
import * as THREE from 'three';

export const MAX_PT = 8;
export const MAX_DIR = 2;

export const G = {
  uRes: { value: new THREE.Vector2(360, 640) },
  uSnap: { value: 1.0 },            // 0 = off, 1 = snap to internal pixel grid, 2 = half-res grid (chunkier jitter)
  uTime: { value: 0 },
  uAmbient: { value: new THREE.Color(0.08, 0.08, 0.1) },
  uHemiSky: { value: new THREE.Color(0.15, 0.15, 0.18) },
  uHemiGround: { value: new THREE.Color(0.05, 0.05, 0.05) },
  uDirDir: { value: [new THREE.Vector3(0, -1, 0), new THREE.Vector3(0, -1, 0)] },
  uDirCol: { value: [new THREE.Color(0, 0, 0), new THREE.Color(0, 0, 0)] },
  uPtPos: { value: Array.from({ length: MAX_PT }, () => new THREE.Vector3()) },
  uPtCol: { value: Array.from({ length: MAX_PT }, () => new THREE.Color(0, 0, 0)) },
  uPtRange: { value: new Array(MAX_PT).fill(1) },
  uFogColor: { value: new THREE.Color(0, 0, 0) },
  uFogNear: { value: 10 },
  uFogFar: { value: 40 },
  uWrap: { value: 0.35 },           // half-lambert-ish wrap so Gouraud terminators aren't razor sharp
};

const vert = /* glsl */`
#define MAX_PT ${MAX_PT}
#define MAX_DIR ${MAX_DIR}
uniform vec2 uRes; uniform float uSnap;
uniform vec3 uAmbient; uniform vec3 uHemiSky; uniform vec3 uHemiGround;
uniform vec3 uDirDir[MAX_DIR]; uniform vec3 uDirCol[MAX_DIR];
uniform vec3 uPtPos[MAX_PT]; uniform vec3 uPtCol[MAX_PT]; uniform float uPtRange[MAX_PT];
uniform float uFogNear; uniform float uFogFar; uniform float uWrap;
uniform float uLit; uniform float uSpecPow; uniform float uSpecStr; uniform float uSnapMul;
uniform vec2 uUvScale; uniform vec2 uUvOffset; uniform float uLightMul;
#ifdef USE_VCOL
attribute vec3 color;
#endif
varying vec2 vUv; varying vec3 vUvA; varying vec3 vLight; varying vec3 vSpec; varying float vFog; varying vec3 vCol; varying vec2 vEnv;
#include <skinning_pars_vertex>
void main(){
  vec2 uvx = uv * uUvScale + uUvOffset;
  // InstancedMesh support (F-034): three defines USE_INSTANCING + instanceMatrix for ShaderMaterials too
  vec4 lp = vec4(position, 1.0); vec3 ln = normal;
#ifdef USE_INSTANCING
  lp = instanceMatrix * lp; ln = mat3(instanceMatrix) * ln;
#endif
  // SkinnedMesh support (imported rigged characters): three defines USE_SKINNING + bone texture for ShaderMaterials
#ifdef USE_SKINNING
  vec3 objectNormal = ln; vec3 transformed = lp.xyz;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  lp = vec4(transformed, 1.0); ln = objectNormal;
#endif
  vec4 wp = modelMatrix * lp;
  vec3 wn = normalize(transpose(inverse(mat3(modelMatrix))) * ln);
  vec4 vp = viewMatrix * wp;
  vec4 cp = projectionMatrix * vp;
  if (uSnap * uSnapMul > 0.0 && cp.w > 0.0) {
    vec2 g = uRes * 0.5 / (uSnap * uSnapMul);
    vec2 ndc = cp.xy / cp.w;
    ndc = floor(ndc * g + 0.5) / g;
    cp.xy = ndc * cp.w;
  }
  gl_Position = cp;
  vUv = uvx;
  vUvA = vec3(uvx * cp.w, cp.w);
  vec3 V = normalize(cameraPosition - wp.xyz);
  vec3 L = uAmbient + mix(uHemiGround, uHemiSky, wn.y * 0.5 + 0.5);
  vec3 S = vec3(0.0);
  for (int i = 0; i < MAX_DIR; i++) {
    vec3 ld = -normalize(uDirDir[i]);
    float d = max((dot(wn, ld) + uWrap) / (1.0 + uWrap), 0.0);
    L += uDirCol[i] * d;
    S += uDirCol[i] * pow(max(dot(wn, normalize(ld + V)), 0.0), uSpecPow) * step(0.0, dot(wn, ld));
  }
  for (int i = 0; i < MAX_PT; i++) {
    vec3 dl = uPtPos[i] - wp.xyz; float dist = max(length(dl), 1e-4); vec3 ld = dl / dist;
    float att = clamp(1.0 - dist / uPtRange[i], 0.0, 1.0); att *= att;
    float d = max((dot(wn, ld) + uWrap) / (1.0 + uWrap), 0.0);
    L += uPtCol[i] * d * att;
    S += uPtCol[i] * att * pow(max(dot(wn, normalize(ld + V)), 0.0), uSpecPow) * step(0.0, dot(wn, ld));
  }
  vLight = mix(vec3(1.0), L * uLightMul, uLit);
  vSpec = S * uSpecStr * uLit;
  vFog = clamp((-vp.z - uFogNear) / max(uFogFar - uFogNear, 1e-3), 0.0, 1.0);
#ifdef USE_VCOL
  vCol = color;
#else
  vCol = vec3(1.0);
#endif
  vec3 vn = normalize(mat3(viewMatrix) * wn);
  vEnv = vn.xy * 0.49 + 0.5;
}`;

const frag = /* glsl */`
uniform sampler2D map; uniform float uHasMap;
uniform sampler2D emissiveMap; uniform float uHasEmMap;
uniform sampler2D envMap; uniform float uEnvStr;
uniform vec3 uColor; uniform vec3 uEmissive; uniform float uOpacity; uniform float uAlphaTest;
uniform float uAffine; uniform vec3 uFogColor; uniform float uFog; uniform float uEmFog;
varying vec2 vUv; varying vec3 vUvA; varying vec3 vLight; varying vec3 vSpec; varying float vFog; varying vec3 vCol; varying vec2 vEnv;
void main(){
  vec2 uv = mix(vUv, vUvA.xy / vUvA.z, uAffine);
  vec4 tex = uHasMap > 0.5 ? texture2D(map, uv) : vec4(1.0);
  float a = tex.a * uOpacity;
  if (a < uAlphaTest) discard;
  vec3 base = tex.rgb * uColor * vCol;
  vec3 c = base * vLight + vSpec;
  if (uEnvStr > 0.0) c += texture2D(envMap, vEnv).rgb * uEnvStr * mix(vec3(1.0), base, 0.5);
  vec3 em = uEmissive;
  if (uHasEmMap > 0.5) em *= texture2D(emissiveMap, uv).rgb;
  c += em;
  float f = vFog * uFog;
  c = mix(c, uFogColor, f * mix(1.0, 1.0 - uEmFog, step(0.001, dot(em, vec3(1.0)))));
  gl_FragColor = vec4(c, a);
}`;

let WHITE = null;
function white() {
  if (!WHITE) { WHITE = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); WHITE.needsUpdate = true; }
  return WHITE;
}

/**
 * ps1({ map, color, emissive, emissiveMap, vcol, lit, affine, alphaTest, transparent, opacity,
 *       env, envStr, spec, specPow, fog, side, uvScale, uvOffset, lightMul, depthWrite, blending })
 */
export function ps1(o = {}) {
  const u = {
    ...G,
    map: { value: o.map || white() }, uHasMap: { value: o.map ? 1 : 0 },
    emissiveMap: { value: o.emissiveMap || white() }, uHasEmMap: { value: o.emissiveMap ? 1 : 0 },
    envMap: { value: o.env || white() }, uEnvStr: { value: o.env ? (o.envStr ?? 0.5) : 0 },
    uColor: { value: new THREE.Color(o.color ?? 0xffffff) },
    uEmissive: { value: new THREE.Color(o.emissive ?? 0x000000) },
    uOpacity: { value: o.opacity ?? 1 },
    uAlphaTest: { value: o.alphaTest ?? (o.transparent ? 0.004 : 0.5) },
    uAffine: { value: o.affine ?? 0.7 },
    uFog: { value: o.fog === false ? 0 : (o.fogAmt ?? 1) },
    uEmFog: { value: o.emFog ?? 0.5 },   // emissive surfaces punch through fog a bit (signs, screens)
    uLit: { value: o.lit === false ? 0 : 1 },
    uSpecPow: { value: o.specPow ?? 24 },
    uSpecStr: { value: o.spec ?? 0 },
    uUvScale: { value: new THREE.Vector2(...(o.uvScale || [1, 1])) },
    uUvOffset: { value: new THREE.Vector2(...(o.uvOffset || [0, 0])) },
    uLightMul: { value: o.lightMul ?? 1 },
    uSnapMul: { value: o.snapMul ?? 1 },
  };
  const m = new THREE.ShaderMaterial({
    uniforms: u, vertexShader: vert, fragmentShader: frag,
    defines: o.vcol ? { USE_VCOL: '' } : {},
    transparent: !!o.transparent, side: o.side ?? THREE.FrontSide,
    depthWrite: o.depthWrite ?? !o.transparent,
    blending: o.blending ?? THREE.NormalBlending,
  });
  m.isPS1 = true;
  // ShaderMaterial.clone() deep-copies ALL uniforms, which severs the shared global light/fog/snap
  // uniforms -> clones freeze their lighting at clone time (F-037). Re-link G after cloning.
  m.clone = function () {
    const c = THREE.ShaderMaterial.prototype.clone.call(this);
    for (const k of Object.keys(G)) c.uniforms[k] = G[k];
    c.isPS1 = true; c.clone = m.clone;
    Object.defineProperty(c, 'color', { get: () => c.uniforms.uColor.value });
    Object.defineProperty(c, 'emissive', { get: () => c.uniforms.uEmissive.value });
    return c;
  };
  // convenience accessors
  Object.defineProperty(m, 'color', { get: () => u.uColor.value });
  Object.defineProperty(m, 'emissive', { get: () => u.uEmissive.value });
  Object.defineProperty(m, 'opacity2', { get: () => u.uOpacity.value, set: (v) => (u.uOpacity.value = v) });
  return m;
}
