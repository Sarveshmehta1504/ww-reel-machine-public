// Voxel kit: procedural block atlas + chunked voxel world with hidden-face culling.
// Original block art (NOT Mojang textures). 1 block = 1 world unit.
import * as THREE from 'three';
import { ps1 } from '../core/material.js';
import { paint, toTex } from '../core/tex.js';
import { fbm2, noise2, hash2, RNG } from '../core/prng.js';

export const B = { AIR: 0, GRASS: 1, DIRT: 2, STONE: 3, SAND: 4, WOOD: 5, LEAVES: 6, WATER: 7, PLANK: 8, GLITCH: 9 };
// atlas tile index per block: [top, side, bottom]
const FACES = { 1: [0, 1, 2], 2: [2, 2, 2], 3: [3, 3, 3], 4: [4, 4, 4], 5: [6, 5, 6], 6: [7, 7, 7], 7: [8, 8, 8], 8: [9, 9, 9], 9: [10, 10, 10] };
const TILES = 11, TS = 16;

let ATLAS = null;
export function atlas() {
  if (ATLAS) return ATLAS;
  const c = paint(TILES * TS, TS, (x, y) => {
    const t = Math.floor(x / TS), lx = x % TS, ly = y, n = hash2(x * 1.7, y * 3.1), f = fbm2(x * 0.4, y * 0.4, 2);
    const k = 0.85 + n * 0.3;
    switch (t) {
      case 0: return [84 * k, 122 * k, 56 * k];                                  // grass top (desaturated: neon green read as toy-like)
      case 1: return ly < 3 + (hash2(lx, 7) > 0.5 ? 1 : 0) ? [84 * k, 122 * k, 56 * k] : [124 * k, 88 * k, 58 * k]; // grass side
      case 2: return [130 * k, 90 * k, 55 * k];                                   // dirt
      case 3: return [120 * k * (0.9 + f * 0.2), 120 * k * (0.9 + f * 0.2), 124 * k]; // stone
      case 4: return [220 * k, 200 * k, 140 * k];                                  // sand
      case 5: return (lx % 5 === 0) ? [70, 50, 30] : [110 * k, 80 * k, 48 * k];   // log side
      case 6: { const r = Math.hypot(lx - 7.5, ly - 7.5); return [(150 - r * 6) * k, (110 - r * 5) * k, (60 - r * 2) * k]; } // log top rings
      case 7: return n > 0.28 ? [40 * k, 110 * k, 35 * k, 255] : [0, 0, 0, 0];     // leaves (cut-out)
      case 8: return [40 * k, 90 * k, 200 * k];                                    // water
      case 9: return (ly % 4 === 0) ? [100, 70, 40] : [170 * k, 125 * k, 75 * k];  // planks
      default: return [(lx + ly) % 4 < 2 ? 200 : 40, 30 * k, (lx * ly) % 5 < 2 ? 220 : 60]; // glitch
    }
  });
  ATLAS = toTex(c, { repeat: false });
  return ATLAS;
}

/** Voxel world X×H×Z stored as Uint8Array. */
export class VoxelWorld {
  constructor(X, H, Z) { this.X = X; this.H = H; this.Z = Z; this.d = new Uint8Array(X * H * Z); }
  idx(x, y, z) { return (y * this.Z + z) * this.X + x; }
  get(x, y, z) { if (x < 0 || y < 0 || z < 0 || x >= this.X || y >= this.H || z >= this.Z) return B.AIR; return this.d[this.idx(x, y, z)]; }
  set(x, y, z, v) { if (x < 0 || y < 0 || z < 0 || x >= this.X || y >= this.H || z >= this.Z) return; this.d[this.idx(x, y, z)] = v; }
  height(x, z) { for (let y = this.H - 1; y >= 0; y--) { const b = this.get(x, y, z); if (b !== B.AIR && b !== B.LEAVES) return y; } return -1; }

  /** Terrain: rolling hills, water, beaches, trees. opts.farlands switches to the overflow-wall generator. */
  generate({ seed = 1, sea = 14, base = 16, amp = 10, trees = 0.012, farlands = false } = {}) {
    const r = new RNG(seed);
    for (let x = 0; x < this.X; x++) for (let z = 0; z < this.Z; z++) {
      let h;
      if (farlands) { // stretched, striped noise that saturates: tall walls with carved holes
        const s = Math.sin(x * 0.55) * 0.5 + 0.5; h = Math.floor(8 + s * (this.H - 12));
        for (let y = 0; y <= h; y++) { const hole = Math.sin(y * 0.9 + z * 0.35) > 0.72 && Math.sin(x * 1.3 + y * 0.2) > 0.2; if (!hole) this.set(x, y, z, y > h - 1 ? B.GRASS : y > h - 3 ? B.DIRT : B.STONE); }
        continue;
      }
      h = Math.floor(base + (fbm2(x * 0.045 + seed, z * 0.045, 4) - 0.5) * 2 * amp + (noise2(x * 0.15, z * 0.15) - 0.5) * 2);
      h = Math.max(2, Math.min(this.H - 8, h));
      for (let y = 0; y <= h; y++) this.set(x, y, z, y === h ? (h <= sea + 1 ? B.SAND : B.GRASS) : y > h - 3 ? (h <= sea + 1 ? B.SAND : B.DIRT) : B.STONE);
      for (let y = h + 1; y <= sea; y++) this.set(x, y, z, B.WATER);
    }
    if (!farlands) for (let x = 3; x < this.X - 3; x++) for (let z = 3; z < this.Z - 3; z++) {
      const h = this.height(x, z); if (this.get(x, h, z) !== B.GRASS || r.next() > trees) continue;
      const th = r.int(4, 6); for (let y = 1; y <= th; y++) this.set(x, h + y, z, B.WOOD);
      for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) for (let dy = th - 2; dy <= th + 1; dy++) { if (Math.abs(dx) + Math.abs(dz) + Math.max(0, dy - th) > 3) continue; if (this.get(x + dx, h + dy, z + dz) === B.AIR) this.set(x + dx, h + dy, z + dz, B.LEAVES); }
    }
    return this;
  }

  /**
   * Mesh the region [x0,x1)×[z0,z1). cull=true emits only faces touching air/transparent (the real game's trick);
   * cull=false emits all 6 faces of every solid block (for the "impossible" comparison). Returns {geometry, faces}.
   */
  mesh(x0, z0, x1, z1, { cull = true, yMax = this.H } = {}) {
    const pos = [], uv = [], col = [], idx = [], nrm = []; let faces = 0;
    const transparent = (b) => b === B.AIR || b === B.LEAVES || b === B.WATER;
    const DIR = [[1, 0, 0, 1], [-1, 0, 0, 1], [0, 1, 0, 0], [0, -1, 0, 2], [0, 0, 1, 1], [0, 0, -1, 1]]; // dx,dy,dz,faceType(0 top,1 side,2 bottom)
    const SHADE = [0.8, 0.8, 1.0, 0.5, 0.65, 0.65];
    const inset = 0.5 / (TILES * TS);
    for (let y = 0; y < Math.min(yMax, this.H); y++) for (let z = z0; z < z1; z++) for (let x = x0; x < x1; x++) {
      const b = this.get(x, y, z); if (!b) continue;
      for (let f = 0; f < 6; f++) {
        const [dx, dy, dz, ft] = DIR[f]; const nb = this.get(x + dx, y + dy, z + dz);
        if (cull && !(transparent(nb) && nb !== b)) continue;
        if (b === B.WATER && f !== 2) continue; // water: top surface only
        const tile = FACES[b][ft], u0 = tile / TILES + inset, u1 = (tile + 1) / TILES - inset;
        // quad corners
        const q = quad(x, y, z, f); const base = pos.length / 3;
        for (const p of q) pos.push(p[0], b === B.WATER ? p[1] - 0.12 : p[1], p[2]);
        uv.push(u0, 0.02, u1, 0.02, u1, 0.98, u0, 0.98);
        const s = SHADE[f] * (b === B.LEAVES ? 0.9 : 1); for (let k = 0; k < 4; k++) { col.push(s, s, s); nrm.push(dx, dy, dz); }
        idx.push(base, base + 1, base + 2, base, base + 2, base + 3); faces++;
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3)); g.setIndex(idx);
    return { geometry: g, faces };
  }
}

function quad(x, y, z, f) {
  switch (f) {
    case 0: return [[x + 1, y, z + 1], [x + 1, y, z], [x + 1, y + 1, z], [x + 1, y + 1, z + 1]];
    case 1: return [[x, y, z], [x, y, z + 1], [x, y + 1, z + 1], [x, y + 1, z]];
    case 2: return [[x, y + 1, z + 1], [x + 1, y + 1, z + 1], [x + 1, y + 1, z], [x, y + 1, z]];
    case 3: return [[x, y, z], [x + 1, y, z], [x + 1, y, z + 1], [x, y, z + 1]];
    case 4: return [[x, y, z + 1], [x + 1, y, z + 1], [x + 1, y + 1, z + 1], [x, y + 1, z + 1]];
    default: return [[x + 1, y, z], [x, y, z], [x, y + 1, z], [x + 1, y + 1, z]];
  }
}

export function voxelMaterial(o = {}) { return ps1({ map: atlas(), vcol: true, alphaTest: 0.5, affine: 0.45, side: THREE.DoubleSide, ...o }); }

/** Build a group of chunk meshes (size cs) for the whole world. userData.chunks = [{mesh, cx, cz, faces}] */
export function chunkMeshes(world, { cs = 16, mat = voxelMaterial(), cull = true } = {}) {
  const g = new THREE.Group(); g.name = 'voxel_world'; const chunks = [];
  for (let cz = 0; cz < world.Z; cz += cs) for (let cx = 0; cx < world.X; cx += cs) {
    const { geometry, faces } = world.mesh(cx, cz, Math.min(world.X, cx + cs), Math.min(world.Z, cz + cs), { cull });
    const m = new THREE.Mesh(geometry, mat); m.name = `chunk_${cx / cs}_${cz / cs}`; m.userData.shell = true; g.add(m); chunks.push({ mesh: m, cx: cx / cs, cz: cz / cs, faces });
  }
  g.userData.chunks = chunks; return g;
}
