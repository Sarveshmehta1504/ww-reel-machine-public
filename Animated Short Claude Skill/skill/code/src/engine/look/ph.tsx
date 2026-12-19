// CC0 Poly Haven textures + 3D props (assets/polyhaven, served via a public/polyhaven symlink). Fetch with tools/polyhaven.py.
// Edit TEX / MOD to the assets the story downloaded. See references/12_POLYHAVEN.md.
// Loaded once; the render waits on delayRender. Model materials are swapped to the toon look (keeps the photo colour + normal maps).
import React, {useEffect, useMemo, useState} from 'react';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {delayRender, continueRender, cancelRender, staticFile} from 'remotion';
import {lookToon, lookColor} from './look';
import type {V3} from '../core/clock';

const TEX = ['aerial_sand', 'dry_ground_01', 'clay_plaster', 'patterned_clay_plaster', 'rough_plaster_brick', 'clay_block_wall', 'wood_planks'] as const;
const MOD = ['ceramic_pot', 'planter_pot_clay', 'antique_ceramic_vase_01', 'wicker_basket_01', 'wooden_bucket_01', 'wooden_crate_01', 'rock_09', 'vintage_oil_lamp', 'wooden_stool_01', 'potted_plant_02'] as const;
export type TexN = typeof TEX[number]; export type ModN = typeof MOD[number];
export type PH = {tex: Record<TexN, {map: THREE.Texture; nor: THREE.Texture; avg: THREE.Color}>; mod: Record<ModN, THREE.Object3D>};

const avgOf = (img: CanvasImageSource) => { const c = document.createElement('canvas'); c.width = c.height = 16; const g = c.getContext('2d')!; g.drawImage(img, 0, 0, 16, 16);
  const d = g.getImageData(0, 0, 16, 16).data; let r = 0, gg = 0, b = 0; for (let i = 0; i < d.length; i += 4) { r += d[i]; gg += d[i + 1]; b += d[i + 2]; }
  return new THREE.Color().setRGB(r / 256 / 255, gg / 256 / 255, b / 256 / 255, THREE.SRGBColorSpace); };   // linear mean
const PROP_L = 0.32;   // linear luminance a prop's albedo is lifted to (photo albedo is real-world dark; the toon set is painted bright)
const load = async (): Promise<PH> => {
  const tl = new THREE.TextureLoader(), gl = new GLTFLoader();
  const tex = Object.fromEntries(await Promise.all(TEX.map(async (n) => {
    const [map, nor] = await Promise.all(['diff', 'nor'].map((k) => tl.loadAsync(staticFile(`polyhaven/tex/${n}_${k}.jpg`))));
    map.colorSpace = THREE.SRGBColorSpace; for (const t of [map, nor]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; }
    const avg = avgOf(map.image as CanvasImageSource);
    return [n, {map, nor, avg}];
  }))) as PH['tex'];
  const mod = Object.fromEntries(await Promise.all(MOD.map(async (n) => {
    const g = await gl.loadAsync(staticFile(`polyhaven/models/${n}/${n}.gltf`));
    g.scene.traverse((o) => { const me = o as THREE.Mesh; if (!me.isMesh) return; const s = me.material as THREE.MeshStandardMaterial;
      const t = lookToon({map: s.map, normalMap: s.normalMap, transparent: s.transparent, alphaTest: s.alphaTest, side: s.side});
      if (s.map?.image) { const a = avgOf(s.map.image as CanvasImageSource), l = 0.2126 * a.r + 0.7152 * a.g + 0.0722 * a.b; t.color.setScalar(Math.min(3, Math.max(1, PROP_L / l))); }
      me.material = t;
      me.castShadow = me.receiveShadow = true; });
    return [n, g.scene];
  }))) as PH['mod'];
  return {tex, mod};
};
let P: Promise<PH> | null = null, READY: PH | null = null;
export const usePH = () => {
  const [a, setA] = useState<PH | null>(READY), [h] = useState(() => (READY ? null : delayRender('polyhaven assets')));
  useEffect(() => { if (h === null) return; (P ??= load()).then(setA, (e) => cancelRender(e)); }, [h]);
  // release only after the swapped materials have committed and painted, or the still is captured with the fallback look
  useEffect(() => { if (a && h !== null) requestAnimationFrame(() => requestAnimationFrame(() => continueRender(h))); }, [a, h]);
  if (a) READY = a;
  return a;
};
/** toon material from a photo texture pair, tiled (rx, ry). `to` = the authored colour the surface should average to:
 *  the photo keeps its grain, a per-channel gain (may exceed 1, set after lookToon so it isn't clamped) lands its mean on `to` */
export const phMat = (ph: PH, n: TexN, rx: number, ry: number, to?: string, o: THREE.MeshToonMaterialParameters = {}, ns = 1) => {
  const t = ph.tex[n], map = t.map.clone(), nor = t.nor.clone(); map.repeat.set(rx, ry); nor.repeat.set(rx, ry);
  const m = lookToon({map, normalMap: nor, normalScale: new THREE.Vector2(ns, ns), ...o});
  if (to) { const c = lookColor(to); m.color.setRGB(c.r / t.avg.r, c.g / t.avg.g, c.b / t.avg.b); }
  return m;
};
/** one placed prop (s = uniform scale) */
export const Prop: React.FC<{ph: PH | null; n: ModN; p: V3; s?: number; ry?: number; r?: V3}> = ({ph, n, p, s = 1, ry = 0, r}) => {
  const o = useMemo(() => ph?.mod[n].clone(), [ph, n]);
  return o ? <primitive object={o} position={p} scale={s} rotation={r ?? [0, ry, 0]} /> : null;
};
