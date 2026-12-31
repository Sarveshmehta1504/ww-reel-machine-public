import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'

export { T }
export const { sin, cos, abs, max, min, PI } = Math
export const tau = 2 * PI
export const mint = '#73ffdb', hot = '#ff6145', gold = '#ffac4c', snow = '#f6f3e7', coal = '#121927', iron = '#263346', steel = '#8192ab', blue = '#48bcff'

export const rand = (i) => ((Math.sin(i * 88.725 + 17) * 9897) % 1 + 1) % 1
export const cl = (x) => Math.min(1, Math.max(0, x))
export const ease = (x) => 0.5 - 0.5 * Math.cos(PI * cl(x))
export const pt = (...p) => new T.Vector3(...p)

export function put(p, o, x = 0, y = 0, z = 0) {
  p.add(o)
  o.position.set(x, y, z)
  return o
}
export const group = (p, ...a) => put(p, new T.Group(), ...a)

const cache = new Map()
const memo = (key, fn) => {
  if (!cache.has(key)) cache.set(key, fn())
  return cache.get(key)
}

export const lit = (col) => memo('l' + col, () => new T.MeshBasicMaterial({ color: col }))
export const mat = (col) =>
  typeof col !== 'string'
    ? col
    : memo('m' + col, () =>
        new T.MeshPhongMaterial({
          color: col,
          specular: col === steel ? 0xadbcd4 : 0x384255,
          shininess: col === steel ? 42 : 24,
        })
      )

export const mesh = (p, g, m, ...a) => put(p, new T.Mesh(g, mat(m)), ...a)

export function box(p, x, y, z, w, h, d, m, r = 0) {
  const g = memo([w, h, d, r].join(':'), () =>
    r ? new RoundedBoxGeometry(w, h, d, 2, r) : new T.BoxGeometry(w, h, d)
  )
  return mesh(p, g, m, x, y, z)
}

export function cyl(p, x, y, z, r, h, m, axis = 'y', n = 24, r2 = r) {
  const g = memo('c' + [r, h, n, r2].join(':'), () => new T.CylinderGeometry(r, r2, h, n))
  const o = mesh(p, g, m, x, y, z)
  if (axis === 'x') o.rotation.z = -PI / 2
  if (axis === 'z') o.rotation.x = PI / 2
  return o
}

export function ball(p, x, y, z, w, h, d, m, n = 20) {
  const o = mesh(p, memo('s' + n, () => new T.SphereGeometry(1, n, Math.ceil(n * 0.66))), m, x, y, z)
  o.scale.set(w, h, d)
  return o
}

export function rod(p, a, b, r, m, n = 12) {
  const v = pt(...b).sub(pt(...a))
  const c = pt(...a).addScaledVector(v, 0.5)
  const o = cyl(p, c.x, c.y, c.z, r, v.length(), m, 'y', n)
  o.quaternion.setFromUnitVectors(pt(0, 1, 0), v.normalize())
  return o
}

export function tube(p, points, r, m) {
  return mesh(
    p,
    new T.TubeGeometry(new T.CatmullRomCurve3(points.map((a) => pt(...a))), 18, r, 8, false),
    m
  )
}

export function texture(w, h, paint) {
  const a = document.createElement('canvas')
  a.width = w
  a.height = h
  paint(a.getContext('2d'), w, h)
  const tex = new T.CanvasTexture(a)
  tex.colorSpace = T.SRGBColorSpace
  tex.anisotropy = 4
  return tex
}

export function panel(p, x, y, z, w, h, tex) {
  return mesh(
    p,
    new T.PlaneGeometry(w, h),
    new T.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false }),
    x, y, z
  )
}

export function batch(p) {
  p.updateWorldMatrix(true, true)
  const inv = p.matrixWorld.clone().invert()
  const b = new Map()
  p.traverse((o) => {
    if (o.isMesh && !o.material.transparent && !o.userData.moving) {
      const l = b.get(o.material) || []
      l.push(o)
      b.set(o.material, l)
    }
  })
  for (const [m, objects] of b) {
    if (objects.length < 2) continue
    const geos = objects.map((o) => {
      const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone()
      g.applyMatrix4(inv.clone().multiply(o.matrixWorld))
      o.removeFromParent()
      return g
    })
    mesh(p, mergeGeometries(geos), m)
    geos.forEach((g) => g.dispose())
  }
}

function radial() {
  return memo('rad', () =>
    texture(192, 192, (c) => {
      const g = c.createRadialGradient(96, 96, 0, 96, 96, 96)
      for (const [n, a] of [[0, 1], [0.13, 0.8], [0.35, 0.39], [0.65, 0.12], [1, 0]]) {
        g.addColorStop(n, 'rgba(255,255,255,' + a + ')')
      }
      c.fillStyle = g
      c.fillRect(0, 0, 192, 192)
    })
  )
}

export function glow(p, x, y, z, w, h, col, alpha = 0.66) {
  const o = put(
    p,
    new T.Sprite(
      new T.SpriteMaterial({
        map: radial(),
        color: col,
        opacity: alpha,
        transparent: true,
        blending: T.AdditiveBlending,
        depthWrite: false,
      })
    ),
    x, y, z
  )
  o.scale.set(w, h, 1)
  o.renderOrder = 4
  return o
}

export function shadow(p, x, z, w, d, y = 0.006, alpha = 0.95) {
  const m = mesh(
    p,
    new T.PlaneGeometry(w, d),
    new T.MeshBasicMaterial({
      map: radial(),
      transparent: true,
      depthWrite: false,
      opacity: alpha,
      color: '#000009',
    }),
    x, y, z
  )
  m.rotation.x = -PI / 2
  return m
}
