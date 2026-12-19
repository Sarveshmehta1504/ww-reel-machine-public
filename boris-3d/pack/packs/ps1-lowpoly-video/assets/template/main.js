import { THREE, OUT_W, OUT_H, RW, RH, disposeScene, clamp } from './engine.js';
import { resetCache } from './assets.js';
import { resetCache2 } from './assets2.js';
import { resetFab, resetBlob } from './char2.js';
import { SCENES, DURATION } from './scenes.js';
import { initCaptions, drawCaptions } from './captions.js';

const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(OUT_W, OUT_H, false);
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
const rt = new THREE.WebGLRenderTarget(RW, RH, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true });
rt.texture.colorSpace = THREE.NoColorSpace;
const acc = new THREE.WebGLRenderTarget(RW, RH, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false, type: THREE.HalfFloatType });
acc.texture.colorSpace = THREE.NoColorSpace;
renderer.autoClear = false;
const accMat = new THREE.ShaderMaterial({
  uniforms: { tDiffuse: { value: acc.texture }, uW: { value: 1 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uW; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(tDiffuse, vUv).rgb * uW, 1.0); }`,
  depthTest: false, depthWrite: false, transparent: true, blending: THREE.AdditiveBlending,
});
const accScene = new THREE.Scene(); accScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), accMat));

const postMat = new THREE.ShaderMaterial({
  uniforms: { tDiffuse: { value: rt.texture }, uRes: { value: new THREE.Vector2(RW, RH) }, uFade: { value: 0 }, uFlash: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform vec2 uRes; uniform float uFade; uniform float uFlash; varying vec2 vUv;
    float bayer(vec2 p){ int x = int(mod(p.x,4.0)); int y = int(mod(p.y,4.0)); int i = x + y*4;
      float m[16]; m[0]=0.;m[1]=8.;m[2]=2.;m[3]=10.;m[4]=12.;m[5]=4.;m[6]=14.;m[7]=6.;m[8]=3.;m[9]=11.;m[10]=1.;m[11]=9.;m[12]=15.;m[13]=7.;m[14]=13.;m[15]=5.;
      for(int k=0;k<16;k++){ if(k==i) return m[k]/16.0; } return 0.0; }
    void main(){
      vec2 px = floor(vUv * uRes);
      vec3 c = texture2D(tDiffuse, (px + 0.5) / uRes).rgb;
      c += (bayer(px) - 0.5) / 40.0;
      c = floor(clamp(c,0.0,1.0) * 31.0 + 0.5) / 31.0;
      c = mix(c, vec3(1.0), uFlash);
      c *= 1.0 - uFade;
      gl_FragColor = vec4(c, 1.0);
    }`,
  depthTest: false, depthWrite: false,
});
const postScene = new THREE.Scene();
postScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), postMat));
const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

let cur = { idx: -1, inst: null };
function sceneIndexAt(t) { let i = 0; while (i < SCENES.length - 1 && t >= SCENES[i + 1].start) i++; return i; }

window.renderAt = (t) => {
  const idx = sceneIndexAt(t);
  if (idx !== cur.idx) {
    if (cur.inst) { disposeScene(cur.inst.scene); }
    resetCache(); resetCache2(); resetFab(); resetBlob();
    const S = SCENES[idx];
    cur = { idx, inst: S.build() };
  }
  const S = SCENES[idx];
  const end = idx + 1 < SCENES.length ? SCENES[idx + 1].start : DURATION;
  const lt = t - S.start;
  const inst = cur.inst;
  const next = SCENES[idx + 1];
  const WH = 0.16;
  const q = new THREE.Quaternion(), pq = new THREE.Quaternion();
  const step = (tt) => {
    inst.update(tt, S.start + tt, end - S.start); inst.camera.updateMatrixWorld(true);
    const rr = inst.update(tt, S.start + tt, end - S.start) || {};
    // whip pans at cut boundaries
    let whip = 0;
    if (S.whipOut && end - S.start - tt < WH) { const u = 1 - (end - S.start - tt) / WH; whip = S.whipOut * u * u * 0.9; }
    if (S.whipIn && tt < WH) { const u = 1 - tt / WH; whip = -S.whipIn * u * u * 0.9; }
    if (whip) { inst.camera.rotateY(whip); inst.camera.updateMatrixWorld(true); }
    // billboards
    inst.scene.traverse((o) => { if (o.userData.bb && o.visible) { o.parent.getWorldQuaternion(pq); q.copy(pq).invert().multiply(inst.camera.quaternion); o.quaternion.copy(q); } });
    return { rr, whip };
  };
  let res = step(lt);
  const r = res.rr;
  const inWhip = (S.whipOut && end - t < WH) || (S.whipIn && lt < WH);
  const n = inWhip ? 8 : (r.blur ?? 1);
  const shutter = inWhip ? 1 / 30 : (r.shutter ?? 1 / 30);
  renderer.setRenderTarget(acc); renderer.setClearColor(0x000000, 1); renderer.clear();
  accMat.uniforms.uW.value = 1 / n;
  for (let k = n - 1; k >= 0; k--) {
    if (n > 1) step(Math.max(0, lt - shutter * k / n));
    renderer.setRenderTarget(rt);
    renderer.setClearColor(inst.scene.userData.clear ?? 0x000000, 1);
    renderer.clear();
    renderer.render(inst.scene, inst.camera);
    renderer.setRenderTarget(acc);
    renderer.render(accScene, postCam);
  }
  renderer.setRenderTarget(null); renderer.clear();
  let fade = r.fade ?? 0;
  if (t < 0.25) fade = Math.max(fade, 1 - t / 0.25);
  if (t > DURATION - 0.8) fade = Math.max(fade, clamp((t - (DURATION - 0.8)) / 0.7));
  postMat.uniforms.uFade.value = fade;
  postMat.uniforms.uFlash.value = r.flash ?? 0;
  renderer.render(postScene, postCam);
  drawCaptions(t);
  return idx;
};
window.DURATION = DURATION;
window.SCENE_STARTS = SCENES.map(s => s.start);

(async () => {
  await initCaptions();
  const gl = renderer.getContext();
  const dbg = gl.getExtension('WEBGL_debug_renderer_info');
  window.GPU = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : 'unknown';
  const q = new URLSearchParams(location.search);
  if (q.has('t')) window.renderAt(parseFloat(q.get('t')));
  if (q.has('play')) {
    const t0 = performance.now() - parseFloat(q.get('play') || 0) * 1000;
    const loop = () => { const t = (performance.now() - t0) / 1000; if (t < DURATION) { window.renderAt(t); requestAnimationFrame(loop); } };
    loop();
  }
  window.ready = true;
})();
