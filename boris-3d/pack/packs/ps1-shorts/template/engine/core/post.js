// PS1 post chain, all at INTERNAL resolution:
// scene -> [DOF] -> bloom -> grade -> vignette -> grain -> ordered dither + 5-bit quantize -> text overlay (alpha thresholded) -> fades
import * as THREE from 'three';

const FSQ_VERT = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

function fsq(frag, uniforms) {
  const m = new THREE.ShaderMaterial({ vertexShader: FSQ_VERT, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false });
  const s = new THREE.Scene(); const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; s.add(q);
  return { m, s, u: uniforms };
}

const BRIGHT = `uniform sampler2D tSrc; uniform float uThresh; uniform float uKnee; varying vec2 vUv;
void main(){ vec3 c = texture2D(tSrc, vUv).rgb; float l = max(c.r, max(c.g, c.b));
  float k = smoothstep(uThresh - uKnee, uThresh + uKnee, l); gl_FragColor = vec4(c * k, 1.0); }`;

const BLUR = `uniform sampler2D tSrc; uniform vec2 uDir; varying vec2 vUv;
void main(){ vec3 c = texture2D(tSrc, vUv).rgb * 0.227027;
  c += texture2D(tSrc, vUv + uDir * 1.3846).rgb * 0.316216; c += texture2D(tSrc, vUv - uDir * 1.3846).rgb * 0.316216;
  c += texture2D(tSrc, vUv + uDir * 3.2307).rgb * 0.070270; c += texture2D(tSrc, vUv - uDir * 3.2307).rgb * 0.070270;
  gl_FragColor = vec4(c, 1.0); }`;

const DOF = `uniform sampler2D tSrc; uniform sampler2D tDepth; uniform vec2 uTexel; uniform float uNear; uniform float uFar;
uniform float uFocus; uniform float uRange; uniform float uMax; varying vec2 vUv;
float lin(float d){ float z = d * 2.0 - 1.0; return (2.0 * uNear * uFar) / (uFar + uNear - z * (uFar - uNear)); }
void main(){
  float d = lin(texture2D(tDepth, vUv).r);
  float coc = clamp(abs(d - uFocus) / uRange, 0.0, 1.0) * uMax;
  vec3 acc = texture2D(tSrc, vUv).rgb; float w = 1.0;
  if (coc > 0.25) {
    for (int i = 0; i < 12; i++) {
      float a = float(i) * 2.39996; float r = sqrt(float(i) + 0.5) / sqrt(12.0) * coc;
      vec2 o = vec2(cos(a), sin(a)) * r * uTexel;
      float sd = lin(texture2D(tDepth, vUv + o).r);
      float sc = clamp(abs(sd - uFocus) / uRange, 0.0, 1.0) * uMax;
      float ww = (sd < d) ? smoothstep(0.0, 1.0, sc / max(coc,1e-3)) : 1.0; // prevent sharp fg bleeding onto blurred bg
      acc += texture2D(tSrc, vUv + o).rgb * ww; w += ww;
    }
  }
  gl_FragColor = vec4(acc / w, 1.0);
}`;

const COMPOSITE = `
uniform sampler2D tScene; uniform sampler2D tBloom; uniform sampler2D tOverlay; uniform vec2 uRes;
uniform float uBloom; uniform float uExposure; uniform float uContrast; uniform float uSat; uniform float uGamma;
uniform vec3 uLift; uniform vec3 uGain; uniform float uVignette; uniform float uGrain; uniform float uFrame;
uniform float uBits; uniform float uDither; uniform float uFade; uniform vec3 uFadeColor; uniform float uFlash;
uniform float uChroma; uniform float uLetterbox; uniform float uOverlayOn; uniform float uScan; uniform float uShoulder;
uniform sampler2D tPrev; uniform float uMix;
varying vec2 vUv;
float bayer(vec2 p){ ivec2 i = ivec2(mod(p, 4.0));
  int m[16] = int[16](0,8,2,10, 12,4,14,6, 3,11,1,9, 15,7,13,5); return float(m[i.y*4+i.x]) / 16.0 - 0.46875; }
float h12(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
void main(){
  vec2 uv = vUv; vec3 c;
  if (uChroma > 0.0) { vec2 o = (uv - 0.5) * uChroma / uRes * 2.0;
    c = vec3(texture2D(tScene, uv + o).r, texture2D(tScene, uv).g, texture2D(tScene, uv - o).b);
  } else c = texture2D(tScene, uv).rgb;
  if (uMix > 0.0) c = mix(c, texture2D(tPrev, uv).rgb, uMix);
  c += texture2D(tBloom, uv).rgb * uBloom * (1.0 - uMix);
  c *= uExposure;
  if (uShoulder > 0.0) { vec3 k = vec3(uShoulder); vec3 o = c - k; c = mix(c, k + (1.0 - k) * (1.0 - exp(-o / (1.0 - k))), step(k, c)); }
  c = uLift + c * (uGain - uLift);
  c = pow(max(c, 0.0), vec3(1.0 / uGamma));
  c = (c - 0.5) * uContrast + 0.5;
  float l = dot(c, vec3(0.299, 0.587, 0.114)); c = mix(vec3(l), c, uSat);
  vec2 q = uv - 0.5; q.x *= uRes.x / uRes.y; c *= 1.0 - uVignette * smoothstep(0.25, 0.95, dot(q, q) * 2.2);
  c += (h12(floor(uv * uRes) + uFrame * 17.13) - 0.5) * uGrain;
  if (uScan > 0.0) c *= 1.0 - uScan * step(0.5, fract(uv.y * uRes.y * 0.5));
  c = mix(c, uFadeColor, uFade); c += uFlash;
  // PS1-style ordered dither + quantize (default 5 bits/channel = 15-bit colour)
  float lv = pow(2.0, uBits) - 1.0;
  c = clamp(c + bayer(floor(uv * uRes)) * uDither / lv, 0.0, 1.0);
  c = floor(c * lv + 0.5) / lv;
  if (uOverlayOn > 0.5) { vec4 o = texture2D(tOverlay, uv); if (o.a > 0.5) c = o.rgb; }
  float lb = uLetterbox * 0.5; if (uv.y < lb || uv.y > 1.0 - lb) c = vec3(0.0);
  gl_FragColor = vec4(c, 1.0);
}`;

export const DEFAULT_POST = {
  exposure: 1, contrast: 1.05, saturation: 1.05, gamma: 1, lift: [0, 0, 0], gain: [1, 1, 1],
  bloom: 0.55, bloomThresh: 0.72, bloomKnee: 0.2, vignette: 0.35, grain: 0.035, bits: 5, dither: 1,
  fade: 0, fadeColor: [0, 0, 0], flash: 0, chroma: 0, letterbox: 0, scan: 0, shoulder: 0.72,
  dof: null, // { focus: metres, range: metres, max: px }
};

/**
 * v2 looks (docs/VISUAL_STANDARD.md §3): bright and readable, PS1 signature kept in geometry/texture/wobble,
 * NOT in darkness. v1 used vignette 0.45-0.6, grain 0.035, heavy bloom -> moody and murky (bad example).
 */
export const LOOKS = {
  day: { bloom: 0.22, bloomThresh: 0.86, bloomKnee: 0.1, vignette: 0.16, grain: 0.012, dither: 0.5, contrast: 1.06, saturation: 1.12, shoulder: 0.8, exposure: 1.0 },
  interior: { bloom: 0.28, bloomThresh: 0.82, bloomKnee: 0.12, vignette: 0.2, grain: 0.012, dither: 0.5, contrast: 1.06, saturation: 1.1, shoulder: 0.8, exposure: 1.02 },
  night: { bloom: 0.45, bloomThresh: 0.7, vignette: 0.25, grain: 0.015, dither: 0.55, contrast: 1.08, saturation: 1.1, shoulder: 0.78, exposure: 1.05 },
  void: { bloom: 0.35, bloomThresh: 0.78, vignette: 0.12, grain: 0.01, dither: 0.5, contrast: 1.05, saturation: 1.15, shoulder: 0.82 },
};

export class Post {
  constructor(renderer, w, h) {
    this.r = renderer; this.w = w; this.h = h;
    const opt = { magFilter: THREE.NearestFilter, minFilter: THREE.NearestFilter, type: THREE.HalfFloatType };
    this.sceneRT = new THREE.WebGLRenderTarget(w, h, { ...opt, depthTexture: new THREE.DepthTexture(w, h) });
    this.dofRT = new THREE.WebGLRenderTarget(w, h, opt);
    const bw = Math.max(1, w >> 2), bh = Math.max(1, h >> 2), lin = { magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter, type: THREE.HalfFloatType };
    this.bA = new THREE.WebGLRenderTarget(bw, bh, lin); this.bB = new THREE.WebGLRenderTarget(bw, bh, lin);
    this.bright = fsq(BRIGHT, { tSrc: { value: null }, uThresh: { value: 0.7 }, uKnee: { value: 0.2 } });
    this.blur = fsq(BLUR, { tSrc: { value: null }, uDir: { value: new THREE.Vector2() } });
    this.dof = fsq(DOF, { tSrc: { value: null }, tDepth: { value: this.sceneRT.depthTexture }, uTexel: { value: new THREE.Vector2(1 / w, 1 / h) },
      uNear: { value: 0.05 }, uFar: { value: 100 }, uFocus: { value: 5 }, uRange: { value: 5 }, uMax: { value: 2 } });
    this.overlayCanvas = document.createElement('canvas'); this.overlayCanvas.width = w; this.overlayCanvas.height = h;
    this.octx = this.overlayCanvas.getContext('2d');
    this.overlayTex = new THREE.CanvasTexture(this.overlayCanvas);
    this.overlayTex.magFilter = this.overlayTex.minFilter = THREE.NearestFilter; this.overlayTex.generateMipmaps = false; this.overlayTex.colorSpace = THREE.NoColorSpace;
    this.comp = fsq(COMPOSITE, {
      tScene: { value: null }, tBloom: { value: this.bA.texture }, tOverlay: { value: this.overlayTex }, uRes: { value: new THREE.Vector2(w, h) },
      uBloom: { value: 0.5 }, uExposure: { value: 1 }, uContrast: { value: 1 }, uSat: { value: 1 }, uGamma: { value: 1 },
      uLift: { value: new THREE.Vector3() }, uGain: { value: new THREE.Vector3(1, 1, 1) }, uVignette: { value: 0.3 }, uGrain: { value: 0.03 },
      uFrame: { value: 0 }, uBits: { value: 5 }, uDither: { value: 1 }, uFade: { value: 0 }, uFadeColor: { value: new THREE.Vector3() },
      uFlash: { value: 0 }, uChroma: { value: 0 }, uLetterbox: { value: 0 }, uOverlayOn: { value: 1 }, uScan: { value: 0 }, uShoulder: { value: 0.72 },
      tPrev: { value: null }, uMix: { value: 0 },
    });
    this.prevRT = new THREE.WebGLRenderTarget(w, h, { ...opt, depthBuffer: true });
    this.comp.u.tPrev.value = this.prevRT.texture;
    this.cam = new THREE.Camera();
  }

  pass(p, target) { this.r.setRenderTarget(target); this.r.render(p.s, this.cam); }

  /** Raw scene render into prevRT (used as the outgoing image of a dissolve). */
  renderRaw(scene, camera) { this.r.setRenderTarget(this.prevRT); this.r.clear(); this.r.render(scene, camera); this.r.setRenderTarget(null); }

  render(scene, camera, P, frame, overlayUsed) {
    const r = this.r; P = { ...DEFAULT_POST, ...P };
    r.setRenderTarget(this.sceneRT); r.clear(); r.render(scene, camera);
    let src = this.sceneRT.texture;
    if (P.dof) {
      Object.assign(this.dof.u.uNear, { value: camera.near }); this.dof.u.uFar.value = camera.far;
      this.dof.u.uFocus.value = P.dof.focus; this.dof.u.uRange.value = P.dof.range; this.dof.u.uMax.value = P.dof.max ?? 2;
      this.dof.u.tSrc.value = src; this.pass(this.dof, this.dofRT); src = this.dofRT.texture;
    }
    // bloom
    this.bright.u.tSrc.value = src; this.bright.u.uThresh.value = P.bloomThresh; this.bright.u.uKnee.value = P.bloomKnee; this.pass(this.bright, this.bA);
    for (let i = 0; i < 2; i++) {
      this.blur.u.tSrc.value = this.bA.texture; this.blur.u.uDir.value.set(1 / this.bA.width, 0); this.pass(this.blur, this.bB);
      this.blur.u.tSrc.value = this.bB.texture; this.blur.u.uDir.value.set(0, 1 / this.bA.height); this.pass(this.blur, this.bA);
    }
    const u = this.comp.u;
    u.tScene.value = src; u.uBloom.value = P.bloom; u.uExposure.value = P.exposure; u.uContrast.value = P.contrast; u.uSat.value = P.saturation;
    u.uGamma.value = P.gamma; u.uLift.value.set(...P.lift); u.uGain.value.set(...P.gain); u.uVignette.value = P.vignette; u.uGrain.value = P.grain;
    u.uFrame.value = frame % 997; u.uBits.value = P.bits; u.uDither.value = P.dither; u.uFade.value = P.fade; u.uFadeColor.value.set(...P.fadeColor);
    u.uFlash.value = P.flash; u.uChroma.value = P.chroma; u.uLetterbox.value = P.letterbox; u.uScan.value = P.scan; u.uShoulder.value = P.shoulder; u.uMix.value = P.mix || 0;
    u.uOverlayOn.value = overlayUsed ? 1 : 0;
    if (overlayUsed) this.overlayTex.needsUpdate = true;
    this.pass(this.comp, null);
  }
}
