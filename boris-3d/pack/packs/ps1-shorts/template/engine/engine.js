// PS1 engine runtime (browser). Loads a video module, builds its sets and shots, renders
// deterministic frames, and exposes hooks used by the headless renderer (render/render.mjs).
import * as THREE from 'three';
import { G, ps1 } from './core/material.js';
import { Post, DEFAULT_POST } from './core/post.js';
import { Set } from './core/set.js';
import { Director, EASE, moves, Path } from './core/camera.js';
import { T, toTex, paint, canvas } from './core/tex.js';
import * as geo from './core/geo.js';
import * as text from './core/text.js';
import * as prng from './core/prng.js';
import { validateSet, validateSample, validateCuts } from './core/validate.js';
import { frameFor, cam as camFrame } from './core/frame.js';

THREE.ColorManagement.enabled = false;

export class Engine {
  constructor() { this.sets = {}; this.director = new Director(); this.frame = 0; }

  async init(videoUrl, { canvasEl = null, res = null } = {}) {
    await text.loadFonts();
    const mod = await import(videoUrl);
    this.video = mod.default; const meta = this.video.meta || {};
    this.fps = meta.fps || 30; [this.W, this.H] = res || meta.res || [360, 640];
    G.uRes.value.set(this.W, this.H); G.uSnap.value = meta.snap ?? 1;
    const cv = canvasEl || document.createElement('canvas'); cv.width = this.W; cv.height = this.H;
    this.canvas = cv;
    this.renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(1); this.renderer.setSize(this.W, this.H, false);
    this.renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
    this.post = new Post(this.renderer, this.W, this.H);
    this.cam = new THREE.PerspectiveCamera(50, this.W / this.H, 0.05, 120);
    const base = videoUrl.replace(/[^/]+$/, '');
    this.base = base;
    try { const r = await fetch(base + 'words.json'); if (r.ok) this.words = await r.json(); } catch (e) { /* no words yet */ }
    const E = this.api();
    this.hooks = (await this.video.build(E)) || {};
    this.duration = this.hooks.duration ?? meta.duration ?? this.director.duration;
    this.frames = Math.round(this.duration * this.fps);
    // compile all sets up-front so first frames aren't stalls
    for (const s of Object.values(this.sets)) { s.apply(this.cam, 0); this.renderer.compile(s.scene, this.cam); }
    return { W: this.W, H: this.H, fps: this.fps, duration: this.duration, frames: this.frames, title: meta.title || '', audio: meta.audio || null, cues: this.hooks.audio || null, shots: this.director.shots.map((s) => ({ name: s.name, t0: s.t0, t1: s.t1, set: s.set })) };
  }

  api() {
    const self = this;
    const E = {
      THREE, ps1, T, toTex, paint, canvas, geo, text, prng, EASE, moves, Path, G,
      get W() { return self.W; }, get H() { return self.H; }, get fps() { return self.fps; },
      words: this.words || null, director: this.director, cam: this.cam, base: this.base,
      /** Time (s) the VO starts saying `phrase` (nth occurrence). Falls back to `fallback` if no words.json. */
      at: (phrase, fallback = 0, nth = 0) => {
        const W = this.words; if (!W) return fallback;
        const norm = (s) => s.toLowerCase().replace(/[^a-z0-9']/g, '');
        const q = phrase.split(/\s+/).map(norm).filter(Boolean); let hit = -1;
        for (let i = 0; i + q.length <= W.length; i++) if (q.every((w, k) => norm(W[i + k].w) === w)) { if (nth-- === 0) { hit = i; break; } }
        if (hit < 0) throw new Error(`VO phrase not found: "${phrase}"`);
        return W[hit].t0;
      },
      /** Re-time all shots so shot i starts when the VO says anchors[i] (anchor 0 = t 0). No-op without VO. */
      retime: (anchors, { lead = 0.15, tail = 1.6 } = {}) => {
        if (!this.words) return false; const S = this.director.shots;
        if (anchors.length !== S.length) throw new Error(`retime: ${anchors.length} anchors for ${S.length} shots`);
        const ts = anchors.map((a, i) => (i === 0 ? 0 : E.at(a) - lead));
        S.forEach((s, i) => { s.t0 = ts[i]; s.t1 = i + 1 < S.length ? ts[i + 1] : E.voEnd() + tail; });
        return true;
      },
      /**
       * Render-to-texture: live view of another set on a screen. cam(t) -> {pos:[..], look:[..], fov}.
       * Lighting of the source set is applied for its pass, then the main set's lighting is restored.
       * active(t, shot) -> bool lets you skip the pass when no screen showing it is on camera.
       */
      rtt: ({ set, w = 128, h = 96, cam, active = null }) => {
        const rt = new THREE.WebGLRenderTarget(w, h, { magFilter: THREE.NearestFilter, minFilter: THREE.NearestFilter });
        rt.texture.colorSpace = THREE.NoColorSpace;
        const job = { set, rt, cam, active, camera: new THREE.PerspectiveCamera(50, w / h, 0.05, 200) };
        (this.rtts ||= []).push(job); return { texture: rt.texture, job };
      },
      shotNamed: (prefix) => this.director.shots.find((s) => s.name.startsWith(prefix)),
      /** Auto-framing helpers (engine/core/frame.js): E.frame(obj,'CU',{az}) / E.camFor(obj,'MS',{move:'push'}) */
      frame: frameFor, camFor: camFrame,
      /**
       * VO-anchored beats (v2 editing model, docs/VISUAL_STANDARD.md §1). Each beat becomes one shot that starts
       * exactly when the narrator says `at` (hard cut `lead` s before the word onset) and ends at the next beat.
       * beat: { at:'phrase'|seconds, nth, set, cam:{pos,look,fov}, name, do(lt,u,t,info), cut:'hard'|'dissolve', xf, flash,
       *         subjects, allow, clearance, near, shake, post, ease }
       */
      beats: (list, { lead = 0.05, tail = 0.45, minDur = 0.35 } = {}) => {
        list.forEach((b, i) => { if (!this.sets[b.set]) throw new Error(`beat ${i} "${b.at}": unknown set "${b.set}" (have: ${Object.keys(this.sets).join(', ')})`); });
        const ts = list.map((b, i) => (i === 0 ? 0 : typeof b.at === 'number' ? b.at : (this.words ? E.at(b.at, 0, b.nth || 0) - lead : i * 2.5)));
        for (let i = 1; i < ts.length; i++) if (ts[i] < ts[i - 1] + minDur) throw new Error(`beat ${i} "${list[i].at}" starts ${(ts[i] - ts[i - 1]).toFixed(2)}s after the previous beat (order or duplicate phrase?)`);
        const end = (this.words ? E.voEnd() : ts.at(-1) + 3) + tail;
        return list.map((b, i) => E.shot({
          name: b.name || `b${String(i).padStart(2, '0')} ${typeof b.at === 'string' ? b.at : ''}`.trim(), set: b.set, t0: ts[i], t1: i + 1 < list.length ? ts[i + 1] : end,
          ...b.cam, ease: b.ease || b.cam?.ease || 'inOutSine', subjects: b.subjects || [], allow: b.allow, clearance: b.clearance, near: b.near,
          shake: b.shake === undefined ? { amp: 0.002, rot: 0.06, freq: 0.3 } : b.shake, post: b.post, cut: b.cut || 'hard', xf: b.xf, flash: b.flash, beat: b, minDur: 0.3,
        }));
      },
      /** End time of the VO (last word t1). */
      voEnd: () => (this.words?.length ? this.words[this.words.length - 1].t1 : null),
      set: (name, o) => (this.sets[name] = new Set(name, o)),
      shot: (s) => this.director.add(s),
      renderer: this.renderer,
    };
    return E;
  }

  /** Render frame index (or time) into the canvas. */
  renderAt(t, frameIdx = Math.round(t * this.fps)) {
    const d = this.director; const shot = d.shotAt(t); const set = this.sets[shot.set];
    if (!set) throw new Error(`shot "${shot.name}" references unknown set "${shot.set}"`);
    G.uTime.value = t;
    // ---- dissolve: render the OUTGOING shot first (its own state + lights), keep it in post.prevRT
    let mix = 0; const xf = shot.xf ?? 0.35;
    if (shot.cut === 'dissolve' && t - shot.t0 < xf) {
      const ps = d.shots[d.shots.indexOf(shot) - 1];
      if (ps) {
        const pset = this.sets[ps.set]; const pc = (this.prevCam ||= new THREE.PerspectiveCamera(50, this.W / this.H, 0.05, 120));
        pc.near = ps.near ?? pset.near; pc.far = pset.far; pc.aspect = this.W / this.H; pc.updateProjectionMatrix();
        const pst = d.apply(ps, t, pc); const pinfo = { t, shot: ps, set: pset, u: pst.u, lt: pst.lt, cam: pc, look: pst.look, frame: frameIdx };
        this.hooks.update?.(t, pinfo); ps.beat?.do?.(pst.lt, pst.u, t, pinfo); pset.update(t, pinfo); d.apply(ps, t, pc);
        pset.apply(pc, t); this.post.renderRaw(pset.scene, pc);
        mix = 1 - (t - shot.t0) / xf;
      }
    }
    this.cam.near = shot.near ?? set.near; this.cam.far = set.far; this.cam.aspect = this.W / this.H; this.cam.updateProjectionMatrix();
    const st = d.apply(shot, t, this.cam);
    const info = { t, shot, set, u: st.u, lt: st.lt, cam: this.cam, look: st.look, frame: frameIdx };
    // video hooks first: they set state that set updaters (live screens etc.) read (F-008); then the beat's own action
    this.hooks.update?.(t, info);
    shot.beat?.do?.(st.lt, st.u, t, info);
    set.update(t, info);
    // updaters may move the camera target: re-apply so camera matches this frame's state
    d.apply(shot, t, this.cam);
    if (this.camOverride) { const o = this.camOverride; this.cam.position.set(...o.pos); this.cam.lookAt(...o.look); if (o.fov) { this.cam.fov = o.fov; this.cam.updateProjectionMatrix(); } this.cam.updateMatrixWorld(true); }
    for (const j of this.rtts || []) {
      if (j.active && !j.active(t, shot)) continue;
      const src = typeof j.set === 'string' ? this.sets[j.set] : j.set; const c = j.cam(t);
      j.camera.position.set(...c.pos); j.camera.lookAt(...c.look); if (c.fov) j.camera.fov = c.fov; j.camera.far = src.far; j.camera.updateProjectionMatrix(); j.camera.updateMatrixWorld(true);
      src.update(t, info); src.apply(j.camera, t);
      this.renderer.setRenderTarget(j.rt); this.renderer.clear(); this.renderer.render(src.scene, j.camera); this.renderer.setRenderTarget(null);
    }
    set.apply(this.cam, t);
    let P = { ...DEFAULT_POST, ...set.post };
    if (shot.post) Object.assign(P, typeof shot.post === 'function' ? shot.post(st.u, st.lt) : shot.post);
    if (this.hooks.post) Object.assign(P, this.hooks.post(t, info) || {});
    if (shot.flash && st.lt < 0.12) P.flash = Math.max(P.flash || 0, (1 - st.lt / 0.12) * (shot.flash === true ? 0.9 : shot.flash));
    P.mix = mix;
    const ctx = this.post.octx; ctx.clearRect(0, 0, this.W, this.H);
    const used = this.hooks.overlay ? this.hooks.overlay(ctx, t, info) !== false : false;
    this.post.render(set.scene, this.cam, P, frameIdx, used);
    return info;
  }

  renderFrame(i) { return this.renderAt(i / this.fps, i); }

  readPixelsB64() {
    const gl = this.renderer.getContext(); const W = this.W, H = this.H;
    if (!this._buf) this._buf = new Uint8Array(W * H * 4);
    gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, this._buf);
    let s = ''; const CH = 0x8000; for (let i = 0; i < this._buf.length; i += CH) s += String.fromCharCode.apply(null, this._buf.subarray(i, i + CH));
    return btoa(s);
  }

  lumaStats() {
    const gl = this.renderer.getContext(); const W = this.W, H = this.H; const b = new Uint8Array(W * H * 4);
    gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, b); let sum = 0, hot = 0, n = W * H;
    for (let i = 0; i < b.length; i += 4) { const l = (b[i] * 0.299 + b[i + 1] * 0.587 + b[i + 2] * 0.114) / 255; sum += l; if (l > 0.97) hot++; }
    return { mean: sum / n, hot: hot / n };
  }

  /** Full QA pass. step = seconds between samples. */
  validate(step = 0.2) {
    const out = [];
    for (const s of Object.values(this.sets)) for (const i of validateSet(s)) out.push({ ...i, set: s.name, t: null, shot: null });
    const d = this.director; const tmp = new THREE.PerspectiveCamera(50, this.W / this.H, 0.05, 100);
    out.push(...validateCuts(d, (shot, t) => { d.apply(shot, t, tmp); const f = new THREE.Vector3(); tmp.getWorldDirection(f); return { fwd: f, pos: tmp.position.clone() }; }));
    const dt = 1 / this.fps; const seen = new Map();
    for (const shot of d.shots) {
      const times = []; for (let t = shot.t0; t < shot.t1 - 1e-6; t += step) times.push(t); times.push(shot.t1 - dt);
      for (const t of times) {
        const info = this.renderAt(t - dt); const f0 = new THREE.Vector3(); this.cam.getWorldDirection(f0);
        const info2 = this.renderAt(t); const set = info2.set;
        const prevShot = d.shotAt(t - dt) === shot ? f0 : null;
        const { issues } = validateSample({ set, cam: this.cam, shot, t, prevFwd: prevShot, dt });
        const L = this.lumaStats(); const nearCut = t - shot.t0 < 0.2 || shot.t1 - t < 0.2; // intentional dips at cuts
        if (!nearCut && L.mean < (shot.minLuma ?? set.minLuma ?? 0.035)) issues.push({ level: 'warn', code: 'V-DARK', msg: `mean luma ${L.mean.toFixed(3)}` });
        if (L.hot > 0.25) issues.push({ level: 'warn', code: 'V-HOT', msg: `${(L.hot * 100) | 0}% clipped` });
        for (const i of issues) {
          const key = shot.name + i.code + i.msg.replace(/[\d.]+/g, '#');
          if (seen.has(key)) { seen.get(key).t1 = +t.toFixed(2); seen.get(key).count++; continue; }
          const rec = { ...i, shot: shot.name, t: +t.toFixed(2), t1: +t.toFixed(2), count: 1 }; seen.set(key, rec); out.push(rec);
        }
      }
    }
    return out;
  }
}

window.Engine = Engine;
