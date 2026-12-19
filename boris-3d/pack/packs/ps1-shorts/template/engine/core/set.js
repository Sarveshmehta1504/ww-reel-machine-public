// A Set is one physical location (diner, bar, forest, cpu die...). It owns its THREE.Scene,
// its light rig (driving the global PS1 uniforms), fog, per-frame updaters, and a PROP REGISTRY
// used by the validator to reject floating / intersecting / clipping props.
import * as THREE from 'three';
import { G, MAX_PT, MAX_DIR } from './material.js';

const _v = new THREE.Vector3();

export class Set {
  constructor(name, o = {}) {
    this.name = name; this.scene = new THREE.Scene(); this.scene.name = name;
    this.bg = new THREE.Color(o.background ?? o.fog?.color ?? 0x000000);
    this.fog = { color: new THREE.Color(o.fog?.color ?? 0x000000), near: o.fog?.near ?? 8, far: o.fog?.far ?? 40 };
    this.ambient = new THREE.Color(o.ambient ?? 0x141418);
    this.hemi = { sky: new THREE.Color(o.hemi?.sky ?? 0x202028), ground: new THREE.Color(o.hemi?.ground ?? 0x0a0a0a) };
    this.dirs = []; this.points = []; this.updaters = [];
    this.props = []; // {obj, ground, solid, support, name}
    this.near = o.near ?? 0.05; this.far = o.far ?? 120;
    this.post = o.post || {};
    this.wrap = o.wrap ?? 0.35;
    this.raycaster = new THREE.Raycaster();
  }

  add(...objs) { for (const o of objs) this.scene.add(o); return objs[0]; }

  /** Directional light: dir = direction light TRAVELS (e.g. [0,-1,0] = straight down). */
  dir(dir, color = 0xffffff, intensity = 1) { const d = { dir: new THREE.Vector3(...dir).normalize(), color: new THREE.Color(color), intensity }; this.dirs.push(d); return d; }

  /** Point light. Returns Object3D (parentable/animatable). userData: color, intensity, range, flicker */
  point(pos, color = 0xffffff, intensity = 1, range = 6, parent = null) {
    const o = new THREE.Object3D(); o.position.set(...pos);
    o.userData = { color: new THREE.Color(color), intensity, range, isPS1Light: true };
    (parent || this.scene).add(o); this.points.push(o); return o;
  }

  onUpdate(fn) { this.updaters.push(fn); }

  /** Attach obj to the camera (POV hands, held props). offset: local position in camera space. */
  attach(obj, offset = [0, 0, 0]) { obj.userData.camOffset = new THREE.Vector3(...offset); (this.camAttached ||= []).push(obj); this.scene.add(obj); return obj; }

  /** Make obj face the camera every frame (screen-aligned billboard). */
  billboard(obj) { (this.billboards ||= []).push(obj); return obj; }

  /** Register a prop for validation. ground: must rest on something; solid: must not intersect other solids. */
  prop(obj, o = {}) {
    obj.userData.prop = { ground: o.ground ?? true, solid: o.solid ?? true, name: o.name || obj.name || 'prop', hangs: o.hangs ?? false, allowOverlap: o.allowOverlap || [] };
    if (!obj.name) obj.name = obj.userData.prop.name;
    if (!obj.parent) this.scene.add(obj);
    this.props.push(obj); return obj;
  }

  /** Raycast down at (x,z) against `surfaces` (default: all meshes except obj) and rest obj's bbox bottom on the hit. */
  placeOn(obj, x, z, { surfaces = null, yFrom = 50, rotY = null } = {}) {
    if (rotY != null) obj.rotation.y = rotY;
    obj.position.x = x; obj.position.z = z; obj.updateWorldMatrix(true, true);
    const targets = surfaces || this.scene.children.filter((c) => c !== obj);
    this.raycaster.set(new THREE.Vector3(x, yFrom, z), new THREE.Vector3(0, -1, 0)); this.raycaster.far = yFrom + 50;
    const hits = this.raycaster.intersectObjects(targets, true).filter((h) => !isChildOf(h.object, obj) && !h.object.userData.noCollide);
    const y = hits.length ? hits[0].point.y : 0;
    const b = new THREE.Box3().setFromObject(obj); obj.position.y += y - b.min.y; obj.updateWorldMatrix(true, true);
    return obj;
  }

  /** Write this set's lighting into the global uniforms. Picks the MAX_PT most relevant point lights for the camera. */
  apply(cam, t) {
    G.uAmbient.value.copy(this.ambient); G.uHemiSky.value.copy(this.hemi.sky); G.uHemiGround.value.copy(this.hemi.ground);
    G.uFogColor.value.copy(this.fog.color); G.uFogNear.value = this.fog.near; G.uFogFar.value = this.fog.far; G.uWrap.value = this.wrap;
    for (let i = 0; i < MAX_DIR; i++) {
      const d = this.dirs[i];
      if (d) { G.uDirDir.value[i].copy(d.dir); G.uDirCol.value[i].copy(d.color).multiplyScalar(d.intensity); } else G.uDirCol.value[i].setRGB(0, 0, 0);
    }
    const ranked = this.points.filter((p) => p.userData.intensity > 0 && p.visible !== false).map((p) => {
      p.getWorldPosition(_v); return { p, pos: _v.clone(), score: Math.max(0, _v.distanceTo(cam.position) - p.userData.range) };
    }).sort((a, b) => a.score - b.score);
    for (let i = 0; i < MAX_PT; i++) {
      const r = ranked[i];
      if (r) { G.uPtPos.value[i].copy(r.pos); G.uPtCol.value[i].copy(r.p.userData.color).multiplyScalar(r.p.userData.intensity); G.uPtRange.value[i] = r.p.userData.range; }
      else { G.uPtCol.value[i].setRGB(0, 0, 0); G.uPtRange.value[i] = 1; }
    }
    this.scene.background = this.bg;
    if (this.camAttached) for (const o of this.camAttached) { o.position.copy(o.userData.camOffset).applyQuaternion(cam.quaternion).add(cam.position); o.quaternion.copy(cam.quaternion); o.updateMatrixWorld(true); }
    if (this.billboards) for (const b of this.billboards) { const pq = new THREE.Quaternion(); b.parent?.getWorldQuaternion(pq); b.quaternion.copy(pq.invert().multiply(cam.quaternion)); b.updateMatrixWorld(true); }
  }

  update(t, ctx) { for (const f of this.updaters) f(t, ctx); }
}

export function isChildOf(o, parent) { while (o) { if (o === parent) return true; o = o.parent; } return false; }
