// World units are metres. Characters face +Z. Rebuild each frame from time for seekable renders.
import * as T from 'three';
import { RoundedBoxGeometry } from '../node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js';
const { sin, cos, PI, abs, sqrt, max, min, floor } = Math,
  tau = PI * 2,
  clamp = (x) => max(0, min(x, 1)),
  ease = (x) => clamp(x) ** 2 * (3 - 2 * clamp(x)),
  mix = (a, b, f) => a + (b - a) * f;
const V = (...a) => new T.Vector3(...a),
  scene = new T.Scene(),
  cam = new T.PerspectiveCamera(48, 9 / 16, 0.08, 170);
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFShadowMap;
const key = new T.DirectionalLight(0xfff3da, 2.12),
  sky = new T.HemisphereLight(0xfffaff, 0xd4dcff, 1.95);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
Object.assign(key.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 1, far: 72 });
key.shadow.bias = -0.0003;
key.shadow.normalBias = 0.017;
scene.add(key, sky, key.target);
scene.fog = new T.FogExp2(0xd2ebff, 0.018);
let W,
  H,
  plan,
  t,
  p,
  s,
  q,
  shot,
  night = 0,
  seed,
  labels = [],
  matrix = new T.Matrix4();
const out = document.createElement('canvas'),
  ctx = out.getContext('2d');
window.setup = (width, story) => {
  W = out.width = width;
  H = out.height = (W * 16) / 9;
  renderer.setSize(W, H);
  plan = story;
  document.body.append(out);
};
const rnd = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296;
const shapes = {
  box: new T.BoxGeometry(),
  round: new RoundedBoxGeometry(1, 1, 1, 1, 0.12),
  ball: new T.SphereGeometry(0.5, 16, 10),
  gem: new T.IcosahedronGeometry(0.55, 0),
  bush: new T.DodecahedronGeometry(0.55),
  drum: new T.CylinderGeometry(0.5, 0.5, 1, 16),
  cone: new T.ConeGeometry(0.5, 1, 8),
  ring: new T.TorusGeometry(0.44, 0.06, 6, 24),
  star: star(),
  puff: new T.SphereGeometry(0.5, 12, 8),
};
function star() {
  const shape = new T.Shape();
  for (let i = 0; i < 10; i++) {
    let r = i % 2 ? 0.235 : 0.5,
      a = (i * PI) / 5;
    shape[i ? 'lineTo' : 'moveTo'](r * sin(a), r * cos(a));
  }
  return new T.ExtrudeGeometry(shape, { depth: 0.08, bevelEnabled: false });
}
// Draw repeated shapes in one GPU call per geometry, including the crowd and town blocks.
const batches = {},
  colors = new Map(),
  temp = new T.Matrix4(),
  obj = new T.Object3D();
for (let [k, geo] of Object.entries(shapes)) {
  const mat =
    k === 'puff'
      ? new T.MeshBasicMaterial()
      : new T.MeshLambertMaterial({ flatShading: ['bush', 'gem', 'cone'].includes(k) });
  const mesh = (batches[k] = new T.InstancedMesh(geo, mat, k === 'box' ? 10000 : 2400));
  mesh.frustumCulled = false;
  mesh.castShadow = mesh.receiveShadow = k !== 'puff';
  scene.add(mesh);
}
function transform(x, y, z, w, h, d, rx = 0, ry = 0, rz = 0) {
  obj.position.set(x, y, z);
  obj.scale.set(w, h, d);
  obj.rotation.set(rx, ry, rz, 'YXZ');
  obj.updateMatrix();
  return temp.multiplyMatrices(matrix, obj.matrix);
}
function group(x, y, z, yaw, size, build, rx = 0, rz = 0) {
  const prev = matrix;
  matrix = transform(x, y, z, size, size, size, rx, yaw, rz).clone();
  build();
  matrix = prev;
}
function draw(k, c, ...args) {
  const b = batches[k];
  if (b.count >= b.instanceMatrix.count) throw Error('Instance limit ' + k);
  b.setMatrixAt(b.count, transform(...args));
  if (!colors.has(c)) colors.set(c, new T.Color(c));
  b.setColorAt(b.count++, colors.get(c));
}
const B = (...a) => draw('box', ...a),
  R = (...a) => draw('round', ...a),
  O = (...a) => draw('ball', ...a),
  D = (...a) => draw('drum', ...a),
  C = (...a) => draw('cone', ...a),
  G = (...a) => draw('bush', ...a),
  F = (...a) => draw('puff', ...a);
const white = 0xffffff,
  ink = 0x211c2b,
  lemon = 0xffe01d,
  red = 0xff323d,
  blue = 0x0085ff,
  pink = 0xff4485,
  green = 0x65de44,
  wood = 0x935133,
  orange = 0xff740a,
  milk = 0xfff4cf;
const shirts = [blue, red, lemon, 0x9f50ee, 0x00bf97, pink],
  skin = [0xffcc98, 0xffd7a2, 0x99512b, 0xd58347, 0xf2ac64, 0xffddb6];
const sides = [-1, 1];
function view(x, y, z, a = 0, b = 1.5, c = 0, fov = 48, roll = 0) {
  cam.position.set(x, y, z);
  cam.fov = fov;
  cam.updateProjectionMatrix();
  cam.lookAt(a, b, c);
  cam.rotateZ(roll);
  cam.updateMatrixWorld();
  key.target.position.set(a, 0, c);
  key.position.set(a + 13, 23, c + 11);
}
function label(str, x, y, z, sz = 0.1, color = '#ffea28', bg = false) {
  labels.push([str, V(x, y, z).applyMatrix4(matrix), sz, color, bg]);
}
function rod(c, a, b, w) {
  const [x, y, z] = a,
    [X, Y, Z] = b,
    dx = X - x,
    dy = Y - y,
    dz = Z - z,
    l = Math.hypot(dx, dy, dz);
  B(c, x + dx / 2, y + dy / 2, z + dz / 2, w, l + 0.025, w, Math.acos(dy / l), Math.atan2(dx, dz));
}
function eyes(x, y, z, r, animal = false, closed = false) {
  for (let i of sides) {
    if (animal) {
      O(ink, x * i, y, z, r * 2.27, r * 2.47, r);
      O(white, x * i, y, z + 0.09 * r, r * 2.02, r * 2.2, r);
    }
    let u = z + (animal ? 0.49 : 0) * r;
    O(ink, x * i, y, u, 1.15 * r, (closed ? 0.22 : 1.55) * r, 0.51 * r);
    if (!closed) {
      O(white, x * i - r * 0.17, y + r * 0.32, u + 0.247 * r, r * 0.37, r * 0.41, r * 0.13);
      O(white, x * i + r * 0.26, y - r * 0.22, u + 0.24 * r, r * 0.17, r * 0.17, r * 0.08);
    }
  }
}
function person(id, opt = {}) {
  const { walk = 0, wave = false, pull = -1, toss = -1, sleep = false, amazed = false } = opt;
  const c = id === 0 ? plan.shirt : shirts[id % 6],
    f = skin[id % 6],
    granny = id === 5 && !sleep,
    hair = granny ? 0xf1edf2 : id === 1 ? 0xffc344 : id === 0 ? 0x65351e : 0x30212a;
  const pants = granny ? 0x7735be : sleep ? 0x43a3ff : 0x223b70;
  const up = pull < 0 ? 0 : pull * 0.69;
  group(
    0,
    up,
    0,
    0,
    1,
    () => {
      for (let i of sides) {
        group(
          i * 0.266,
          1.15,
          0,
          0,
          1,
          () => {
            B(pants, 0, -0.5, 0, 0.52, 1.02, 0.58);
            B(white, 0, -1.01, 0.026, 0.52, 0.23, 0.66);
            B(c, 0, -1.098, 0.026, 0.526, 0.048, 0.67);
            for (let j = 0; j < 2; j++) B(0xabb5cc, 0, -0.94 - j * 0.05, 0.361, 0.24, 0.021, 0.012);
          },
          sleep ? -0.97 : i * walk * 0.52,
        );
      }
      B(c, 0, 1.71, 0, 1.07, 1.16, 0.64);
      B(ink, 0, 1.16, 0, 1.06, 0.063, 0.645);
      B(lemon, 0, 1.16, 0.33, 0.14, 0.07, 0.02);
      if (granny || id === 1 || id === 3) {
        B(white, 0, 1.73, 0.325, 0.35, 1.04, 0.015);
        for (let i of sides) B(milk, i * 0.22, 2.12, 0.34, 0.1, 0.32, 0.03, 0, 0, i * -0.5);
        for (let j = 0; j < 3; j++) O(lemon, 0.245, 1.44 + 0.22 * j, 0.34, 0.045, 0.045, 0.022);
      } else {
        D(id === 0 ? 0x004bdd : pink, 0, 1.78, 0.325, 0.69, 0.026, 0.69, PI / 2);
        draw('star', lemon, 0, 1.78, 0.345, 0.58, 0.58, 0.15);
      }
      for (let i of sides) {
        const x = 0.746 * i,
          y = 2.075;
        if (pull >= 0) {
          const elbow = [x + i * 0.12 * pull, y + 0.49 - 0.38 * pull, 0.08 - 0.53 * pull],
            hand = [x, 3.18 - up, 0.045];
          rod(c, [x, y, 0], elbow, 0.416);
          rod(f, elbow, hand, 0.396);
          R(f, ...hand, 0.41, 0.3, 0.39);
        } else {
          const waving = wave && i === 1,
            throwing = toss >= 0 && i === -1;
          group(
            x,
            y,
            0,
            0,
            1,
            () => {
              B(c, 0, -0.055, 0, 0.43, 0.53, 0.626);
              B(f, 0, -0.712, 0, 0.417, 0.81, 0.59);
            },
            throwing ? mix(-2.29, -3.55, ease(toss)) : sleep ? -0.66 : -walk * i * 0.5,
            waving ? 2.86 + 0.26 * sin(t * 14) : amazed ? i * 1.15 : i * 0.076,
          );
        }
      }
      group(
        0,
        2.71,
        0,
        0,
        1,
        () => {
          R(f, 0, 0, 0, 0.916, 0.923, 0.88);
          if (granny) {
            O(hair, 0, 0.31, -0.05, 1.05, 0.58, 1.01);
            O(hair, 0, 0.61, -0.18, 0.42, 0.4, 0.42);
            B(0x06baae, 0, 0.326, 0.36, 0.97, 0.088, 0.21);
          } else if (sleep) {
            D(0xffce62, 0, 0.465, 0, 1.67, 0.093, 1.67);
            D(0xf4b94e, 0, 0.59, 0, 1.01, 0.24, 1.01);
            D(wood, 0, 0.505, 0, 1.02, 0.09, 1.02);
          } else {
            R(hair, 0, 0.4, -0.05, 1.04, 0.35, 1.01);
            for (let j = -2; j <= 2; j++)
              R(hair, j * 0.179, 0.39 + 0.04 * cos(j * 2), 0.383, 0.31, 0.31, 0.28, 0, -0.06, -0.55 + j * 0.06);
            for (let i of sides) B(hair, 0.444 * i, 0.19, -0.08, 0.108, 0.35, 0.72);
          }
          if (sleep) {
            B(ink, 0, 0.076, 0.46, 0.88, 0.2, 0.08);
            for (let i of sides) R(ink, 0.223 * i, 0.03, 0.48, 0.37, 0.25, 0.065);
          } else {
            eyes(0.177, 0.049, 0.442, amazed ? 0.116 : 0.087, false, sin(t * 4.93 + id) > 0.997);
            if (granny || id === 3) {
              for (let i of sides) draw('ring', ink, i * 0.19, 0.055, 0.48, 0.356, 0.355, 0.4);
              B(ink, 0, 0.09, 0.48, 0.071, 0.035, 0.03);
            }
          }
          if (amazed) O(ink, 0, -0.17, 0.443, 0.102, 0.133, 0.03);
          else
            for (let j = -4; j <= 4; j++)
              O(ink, j * 0.035, -0.155 + 0.003 * j * j + 0.005 * j, 0.444, 0.056, 0.039, 0.024);
        },
        0.055 * sin(t * 5),
        wave ? -0.13 + 0.05 * sin(t * 7) : 0.034 * sin(t * 4),
      );
    },
    sleep ? -0.46 : 0,
  );
}
function pet(type, speed = 0, phase = 0) {
  const stride = sin(t * 15 + phase) * speed,
    tilt = 0.075 * sin(t * 5 + phase);
  group(
    0,
    0.13 * abs(stride),
    0,
    0,
    1,
    () => {
      if (type === 'penguin') {
        O(0x202238, 0, 0.72, 0, 1, 1.41, 0.91);
        O(white, 0, 0.64, 0.23, 0.84, 1.05, 0.59);
        O(0x202238, 0, 1.27, 0, 0.87, 0.84, 0.81);
        for (let i of sides) {
          O(white, 0.131 * i, 1.268, 0.303, 0.406, 0.417, 0.28);
          O(pink, i * 0.29, 1.19, 0.42, 0.099, 0.056, 0.04);
          O(orange, 0.208 * i, 0.09 + max(0, i * stride * 0.15), 0.1, 0.32, 0.156, 0.442);
          O(ink, 0.482 * i, 0.8, 0, 0.193, 0.76, 0.33, 0, 0, i * (0.23 + 0.24 * sin(t * 8 + phase)));
        }
        for (let i = -1; i <= 1; i++) C(ink, 0.063 * i, 1.705, 0, 0.152, 0.262, 0.145, 0, 0, i * -0.42);
        eyes(0.141, 1.311, 0.443, 0.074);
        C(orange, 0, 1.19, 0.519, 0.218, 0.247, 0.18, PI / 2);
      } else if (type === 'frog') {
        O(0x58cd45, 0, 0.39, 0, 1.08, 0.733, 0.8);
        O(0xebffaf, 0, 0.36, 0.236, 0.81, 0.57, 0.486);
        O(0x60eb51, 0, 0.834, 0, 1.323, 0.66, 0.85);
        for (let i of sides) {
          O(0x54d13f, i * 0.344, 1.12, 0, 0.61, 0.621, 0.66);
          O(0x54c937, i * 0.472, 0.174, 0.2, 0.491, 0.23, 0.6);
          O(pink, i * 0.455, 0.83, 0.32, 0.147, 0.082, 0.093);
        }
        eyes(0.34, 1.131, 0.282, 0.203, true);
        for (let j = -6; j <= 6; j++)
          O(ink, j * 0.05, 0.739 + 0.0021 * j * j, 0.419 - 0.0013 * j * j, 0.062, 0.032, 0.044);
      } else if (type === 'gorilla') {
        R(0x242036, 0, 1.52, 0, 1.68, 1.57, 1.04);
        R(0x605461, 0, 1.55, 0.49, 1.19, 1.12, 0.22);
        for (let i of sides) {
          R(ink, 0.45 * i, 0.45, 0, 0.57, 0.92, 0.74);
          R(0x474151, 0.45 * i, 0.132, 0.12, 0.66, 0.276, 0.81);
          group(
            1.05 * i,
            2.02,
            0,
            0,
            1,
            () => {
              R(ink, 0, -0.512, 0, 0.68, 1.56, 0.86);
              R(0x49404b, 0, -1.31, 0, 0.719, 0.58, 0.81);
            },
            0,
            i * (1.26 + 0.63 * sin(t * 13 + i)),
          );
        }
        R(ink, 0, 2.687, 0, 1.36, 1.42, 1.22);
        R(0x675865, 0, 2.71, 0.555, 1.15, 1.01, 0.38);
        eyes(0.296, 2.881, 0.72, 0.182, true);
        R(0x948590, 0, 2.506, 0.79, 0.827, 0.438, 0.26);
        for (let i of sides) {
          O(ink, i * 0.096, 2.62, 0.922, 0.065, 0.088, 0.03);
          C(milk, i * 0.27, 2.39, 0.937, 0.116, 0.21, 0.115, PI);
        }
        for (let i = -1; i <= 1; i++) C(ink, i * 0.25, 3.44, 0, 0.27, 0.341, 0.32);
      } else {
        const lion = type === 'lion',
          fur = lion ? 0xf4a428 : 0xff6308;
        R(fur, 0, 0.924, -0.22, 0.86, 0.817, 1.511);
        for (let i of sides)
          for (let j of sides)
            group(
              0.298 * i,
              0.79,
              0.515 * j - 0.176,
              0,
              1,
              () => {
                R(fur, 0, -0.32, 0, 0.253, 0.714, 0.266);
                R(lion ? milk : ink, 0, -0.67, 0.055, 0.281, 0.206, 0.342);
              },
              i * j * stride * 0.59,
            );
        group(
          0,
          0.91,
          -0.87,
          0,
          1,
          () => {
            R(fur, 0, 0.25, -0.304, 0.34, 0.38, 0.97);
            R(lion ? wood : milk, 0, 0.25, -0.81, 0.355, 0.383, 0.364);
          },
          0.5,
          0.48 * sin(t * 6),
        );
        R(milk, 0, 1.044, 0.5, 0.53, 0.608, 0.248);
        group(
          0,
          1.703,
          0.484,
          0,
          1,
          () => {
            if (lion) {
              G(0x91401c, 0, 0, -0.146, 2, 1.979, 1.398);
              for (let j = 0; j < 14; j++)
                group(
                  0,
                  0,
                  -0.14,
                  0,
                  1,
                  () => C(j % 2 ? 0x8f411f : 0xb55120, 0, 0.972, 0, 0.472, 0.684, 0.495),
                  0,
                  (j * tau) / 14,
                );
            }
            R(fur, 0, 0, 0, 1.238, 1.093, 0.963);
            for (let i of sides) {
              if (lion) O(fur, i * 0.522, 0.449, 0, 0.43, 0.428, 0.338);
              else {
                C(fur, i * 0.432, 0.615, 0, 0.491, 0.802, 0.45, 0, 0, -0.24 * i);
                C(ink, i * 0.45, 0.641, 0.104, 0.311, 0.514, 0.27, 0, 0, -0.24 * i);
                C(fur, i * 0.621, -0.196, 0, 0.43, 0.54, 0.46, 0, 0, -i * 1.981);
              }
              O(pink, i * 0.481, -0.144, 0.491, 0.176, 0.11, 0.054);
              B(0x5b2d19, i * 0.302, 0.408, 0.477, 0.358, 0.081, 0.091, 0, 0, i * 0.265);
            }
            eyes(0.292, 0.096, 0.471, 0.22, true);
            R(milk, 0, -0.271, 0.527, 0.562, 0.396, 0.35);
            R(ink, 0, -0.168, 0.706, 0.246, 0.148, 0.099);
            B(wood, 0, -0.356, 0.706, 0.225, 0.032, 0.02);
            if (lion) for (let i of sides) C(white, 0.188 * i, -0.439, 0.71, 0.102, 0.23, 0.101, PI);
          },
          0,
          tilt * 1.94,
        );
      }
    },
    0,
    stride * 0.077,
  );
}
function snack(type) {
  if (type === 'burger') {
    O(0xffaa25, 0, 0.197, 0, 1, 0.546, 1);
    D(0x7a2a18, 0, -0.058, 0, 1, 0.173, 1);
    B(lemon, 0, 0.059, 0, 0.818, 0.05, 0.818, 0, 0.5);
    D(red, 0, 0.115, 0, 0.979, 0.063, 0.979);
    D(0x59bf27, 0, -0.17, 0, 1.047, 0.067, 1.047);
    D(0xffa833, 0, -0.274, 0, 0.976, 0.16, 0.976);
    for (let j = 0; j < 12; j++) O(milk, 0.33 * sin(j * 2.4), 0.412, 0.3 * cos(j * 2.4), 0.071, 0.028, 0.045);
  } else if (type === 'banana') {
    for (let j = -5; j <= 5; j++) O(abs(j) === 5 ? wood : lemon, j * 0.127, 0.022 * j * j, 0, 0.258, 0.245, 0.242);
  } else if (type === 'carrot') {
    C(orange, 0, 0, 0, 0.538, 1.303, 0.538, PI);
    for (let i = -1; i <= 1; i++) G(0x2fdd24, i * 0.114, 0.764, 0, 0.155, 0.512, 0.221, 0, 0, -i * 0.5);
  } else if (type === 'steak') {
    O(0xffa98c, 0, 0, 0, 1.38, 0.414, 0.986);
    O(0xb52321, 0, 0.068, 0, 1.299, 0.371, 0.9);
    O(milk, 0.296, 0.25, 0, 0.235, 0.049, 0.276);
  } else {
    O(0xf21024, 0, 0, 0, 0.923, 0.89, 0.899);
    D(wood, 0, 0.478, 0, 0.076, 0.284, 0.078, 0, 0, -0.25);
    G(0x39c524, 0.161, 0.527, 0, 0.331, 0.146, 0.15, 0, 0, 0.383);
    F(white, -0.205, 0.216, 0.336, 0.123, 0.171, 0.056);
  }
}
function coin(x, y, z, size, rot) {
  group(
    x,
    y,
    z,
    rot,
    size,
    () => {
      D(0xffa912, 0, 0, 0, 1, 0.159, 1, PI / 2);
      D(lemon, 0, 0, 0, 0.84, 0.185, 0.84, PI / 2);
      for (let i of sides) draw('star', 0xffaf0a, 0, 0, i * 0.1, 0.581, 0.581, 0.151, 0, i < 0 ? PI : 0);
    },
    0.25,
  );
}
function burst(x, y, z, u) {
  if (u < 0 || u > 1.18) return;
  for (let i = 0; i < 8; i++) {
    const f = clamp(u * 2.65),
      a = i * 2.4,
      size = (1 - f) * 0.99;
    if (f < 1) F(white, x + sin(a) * 1.37 * f, y + cos(a) * f, z + 0.86 * f, size, size, size);
    const k = (u - i * 0.054) * 1.39;
    if (k > 0 && k < 1)
      coin(
        x + 1.45 * k * sin(a * 2),
        y + 3.27 * k * (2 - k) + 0.273 * cos(a),
        z + k,
        0.47 * min(1, 5 * (1 - k)),
        k * 9 + a,
      );
  }
}
function tree(x, z, h) {
  D(wood, x, h * 0.291, z, 0.124 * h, 0.606 * h, 0.127 * h);
  if (rnd() > 0.56)
    for (let i = 0; i < 3; i++)
      C(
        [0x16884a, 0x14a753, 0x3ace57][i],
        x,
        (0.502 + i * 0.178) * h,
        z,
        h * (0.532 - i * 0.089),
        0.493 * h,
        h * (0.532 - i * 0.089),
      );
  else {
    G(0x28bc41, x, h * 0.738, z, h * 0.704, h * 0.69, h * 0.638);
    G(0x6fd928, x + h * 0.184, h * 0.776, z + h * 0.116, h * 0.417, h * 0.463, h * 0.387);
  }
}
function world() {
  B(green, 0, -0.155, 0, 155, 0.3, 155);
  for (let j = 0; j < 28; j++) {
    let a = j * 2.4,
      h = 12 + rnd() * 20,
      x = sin(a) * 73,
      z = cos(a) * 73;
    C(0x798cbb, x, 0, z, h * 1.34, h * 2, h * 1.34);
    C(white, x, h * 0.812, z, h * 0.514, h * 0.389, h * 0.514);
    const y = 11 + rnd() * 21;
    x = sin(a) * 49;
    z = cos(a) * 49;
    if (j % 3 === 0) {
      B(0x7cb4f5, x, y * 0.32, z, 5, y * 0.65, 5);
      for (let k = 1; k < y * 0.65; k += 1.34) B(white, x, k, z, 5.05, 0.124, 5.05);
      for (let k = -2; k <= 2; k++) B(white, x + k, y * 0.32, z, 0.104, y * 0.651, 5.066);
    }
    for (let k = -1; k <= 1; k++)
      G(white, x + k * 1.674 + t * 0.14, y + 0.7 * (k === 0), z, 3.66, 2.488 + 1 * (k === 0), 3.11);
  }
  for (let i = 0; i < 38; i++) tree((i % 2 ? 1 : -1) * (9 + rnd() * 17), -28 + rnd() * 53, 3 + rnd() * 5);
}
function fence(x, z, n) {
  for (let j = 0; j < n; j++) B(white, x + j * 0.487, 0.455, z, 0.127, 0.916, 0.139);
  for (let i of [0.28, 0.682]) B(white, x + (n - 1) * 0.2435, i, z, 0.487 * n, 0.108, 0.112);
}
function home(index = 0) {
  let color = [0xffe652, 0x76e6ff, 0xffb568, 0xcf99fb, 0xfff6d7][index % 5],
    roof = [red, 0x186ee0, 0x9a4f26, 0x253951][index % 4];
  B(color, 0, 3.364, -6, 10.88, 6.734, 5.39);
  B(white, 0, 0.149, -3.28, 10.86, 0.249, 0.221);
  for (let i of sides) {
    B(roof, 0, 7.288, -6 + 1.49 * i, 11.43, 0.264, 3.486, 0.396 * i);
    B(white, 0, 6.59, -6 + 3.126 * i, 11.42, 0.168, 0.193);
    for (let y of [1.85, 4.966])
      for (let j of [1.978, 4.268]) {
        let x = i * j;
        B(white, x, y, -3.25, 1.664, 1.969, 0.115);
        B(0x9bf4ff, x, y, -3.182, 1.506, 1.776, 0.046);
        B(white, x, y, -3.145, 0.065, 1.841, 0.065);
        B(white, x, y + 0.134, -3.144, 1.554, 0.07, 0.065);
        B(white, x, y - 0.947, -3.092, 1.786, 0.142, 0.35);
      }
    for (let j = 0; j < 6; j++) {
      G(j % 2 ? 0x31c331 : 0x74d82f, i * (1.66 + j * 0.57), 0.339, -2.819, 0.96, 0.89, 0.929);
      G(j % 2 ? pink : milk, i * (1.81 + j * 0.54), 0.765, -2.57, 0.199, 0.217, 0.194);
    }
    fence(i > 0 ? 1.37 : -5.266, 0.611, 9);
  }
  B(white, 0, 1.51, -3.24, 2.128, 3.02, 0.27);
  B(index ? 0xad5c1d : red, 0, 1.48, -3.08, 1.955, 2.966, 0.16);
  B(roof, 0, 3.147, -2.861, 2.514, 0.165, 1.017, 0.18);
  O(lemon, 0.677, 1.361, -2.934, 0.168, 0.169, 0.186);
  B(0xf7ecdc, 0, 0.003, -0.984, 2.317, 0.025, 4.55);
  B(0xe2eaf6, 0, 0.009, 2.6, 11.9, 0.045, 3.27);
}
function suburb(id = 0) {
  world();
  for (let i = -1; i <= 1; i++) group(i * 12, 0, 0, 0, 1, () => home(i ? id + i + 2 : id));
  tree(5.88, -2, 5);
  tree(-5.77, -2, 4);
}
function gym(id, offset = 0) {
  const c = [orange, red, blue, 0x9e4afa, 0x1fc88a, lemon][id % 6];
  for (let i of sides) {
    D(c, i * 1.24, 1.842, 0, 0.108, 3.686, 0.108);
    O(c, i * 1.24, 3.718, 0, 0.196, 0.196, 0.196);
    D(0x6c7887, i * 1.24, 0.036, 0, 0.295, 0.085, 0.295);
  }
  D(0x8b98b0, 0, 3.455, 0, 0.104, 2.472, 0.104, 0, 0, PI / 2);
  group(0, 0.276, -0.045, 0, 1, () => person(id, { pull: (1 + sin((id === 5 ? 13 : 6) * t + offset)) * 0.5 }));
}
function street() {
  world();
  B(0x414c61, 0, 0.018, 0, 9, 0.04, 112);
  for (let j = -15; j <= 15; j++) B(lemon, 0, 0.042, j * 3, 0.116, 0.014, 1.42);
  for (let side of sides) {
    for (let j = -5; j <= 2; j++) {
      const z = 12 * j,
        idx = j + 6 + (side === 1 ? 1 : 0);
      group(side * 8, 0.04, z, (-side * PI) / 2, 1, () => {
        home(idx);
        group(0, 0.034, 2.47, 0, 1, () => gym(idx % 6, idx * 2));
        tree(4.992, 1.21, 4.69);
        if (side > 0 || j !== 0) {
          B(ink, 3.943, 2.61, 3.24, 0.119, 5.26, 0.141);
          B(ink, 3.94, 5.23, 3.97, 0.154, 0.141, 1.56);
          B(white, 3.94, 5.133, 4.681, 0.55, 0.124, 0.763);
        }
      });
    }
  }
  for (let j = 0; j < 2; j++)
    group(j ? 2.1 : -2.1, 0.041, (j ? -49 : -28) + ((t * 4) % 24), 0, 1, () => {
      R(j ? lemon : red, 0, 0.669, 0, 1.99, 0.929, 3.574);
      R(0x5f85a3, 0, 1.297, -0.077, 1.713, 0.724, 2.122);
      B(0xefffff, 0, 1.684, -0.09, 1.682, 0.077, 1.898);
      for (let i of sides) {
        B(milk, i * 0.683, 0.737, 1.803, 0.425, 0.272, 0.045);
        for (let a of sides) D(ink, i * 0.928, 0.455, a * 1.159, 0.833, 0.198, 0.833, 0, 0, PI / 2);
      }
    });
}
function field(river = false) {
  world();
  for (let i = -4; i <= 4; i++) {
    B(white, 0, 0.015, i * 6, 18, 0.024, 0.082);
    if (i % 2 === 0)
      for (let j of sides) {
        D(white, j * 6.42, 1.811, i * 5, 0.067, 3.63, 0.065);
        B(shirts[(i + 4) % 6], j * 6.42 + 0.587, 3.307, i * 5, 1.19, 0.51, 0.061);
        B(white, j * 6.42 + 0.587, 3.314, i * 5 + 0.034, 1.179, 0.095, 0.018);
      }
  }
  for (let i of sides) {
    B(white, i * 3.713, 0.025, 0, 0.086, 0.021, 51);
    G(0x4bc932, i * 11, 0, -30, 34, 11, 26);
    for (let j = 0; j < 7; j++) tree(i * (8 + rnd() * 2), -20 + j * 4, 3 + rnd() * 3);
    for (let j = 0; j < 4; j++) {
      let z = -2 - j * 5;
      D(wood, i * 4.716, 0.673, z, 0.089, 1.36, 0.089);
      B(0x486796, i * 4.716, 1.3, z, 2.217, 1.024, 0.106);
      B(white, i * 4.716, 1.3, z + 0.051, 2.131, 0.93, 0.07);
      if (j === 0 || q === 'flight')
        label([10, 25, 100, 1000][j] + ' FT', i * 4.716, 1.286, z + 0.11, 0.032, '#263452', true);
    }
  }
  D(orange, 0, 0.031, 0, 3, 0.026, 3);
  D(0xffec83, 0, 0.047, 0, 2.75, 0.019, 2.75);
  for (let j = 0; j < 12; j++) B(j % 2 ? orange : lemon, 0, 0.023, -j * 1.202, 0.66, 0.019, 1.198);
  if (river) {
    B(0x149fe8, 0, 0.076, -4, 23, 0.094, 4);
    for (let i = 0; i < 65; i++)
      B(0x78eaff, rnd() * 20 - 10 + 0.406 * sin(i + t * 5), 0.13, -6 + rnd() * 4, rnd() + 0.27, 0.015, 0.069);
  }
}
function garage() {
  world();
  B(0xc4d0e5, 0, 0.006, 0, 32, 0.029, 16);
  B(0x92add0, 0, 2.704, -3, 10, 5.409, 0.22);
  B(0xd7e3fd, 0, 5.3, 0, 10, 0.193, 6.4);
  B(white, 0, 5.142, 0, 3.7, 0.064, 0.53);
  for (let i of sides) {
    B(0xffe183, i * 5, 2.65, 0, 1, 5.315, 6.42);
    B(white, i * 4.48, 2.581, 3.262, 0.166, 5.165, 0.147);
  }
  B(red, 0, 5.648, 0.24, 11.53, 0.76, 7.081);
  B(white, 0, 5.214, 3.72, 11.6, 0.16, 0.223);
  B(0x2261b4, 0, 3.17, -2.84, 2, 2, 0.074);
  draw('star', lemon, 0, 3.17, -2.781, 1.5, 1.5, 0.19);
  for (let i of sides) draw('ring', ink, -2.625 + i * 0.677, 2.91, -2.811, 1.14, 1.14, 0.91);
  rod(red, [-3.3, 2.91, -2.65], [-2.35, 3.353, -2.65], 0.091);
  rod(red, [-2.386, 3.53, -2.66], [-1.952, 2.91, -2.66], 0.094);
  for (let j = 0; j < 3; j++) {
    B(wood, 3.148, 0.6 + j * 1.275, -2, 2.34, 0.15, 1.12);
    for (let i = 0; i < 3; i++) B(shirts[i + j], 2.489 + 0.68 * i, 1 + j * 1.275, -2, 0.557, 0.658, 0.642);
  }
  B(red, -3, 0.6, -1, 2.54, 1.24, 1.441);
  for (let j = 0; j < 3; j++) B(white, -3, 0.317 + j * 0.348, -0.249, 1.53, 0.075, 0.086);
  group(0, 0.026, 0.35, 0, 1, () => pet('gorilla'));
  group(-4, 0.034, 4, 0.61, 1, () => person(2, { amazed: true }));
  view(0.435, 1.104 + ease(p) * 2, 4.84 + ease(p) * 12, 0, 1.991, 0);
}
function flight(food, kind) {
  field(kind === 'river');
  const high = kind !== 'river',
    height = high ? 10 : 2.8,
    dist = high ? 28 : 10;
  function point(r) {
    return [-2 + r * 4, 1.84 + 4 * height * r * (1 - r), -r * dist];
  }
  if (high) {
    for (let i = 0; i < 11; i++) {
      group(2.7 - i * 0.39 + 1.65 * s, 8.97 + sin(i * 13) * 0.48, -19 - abs(5 - i) * 0.48, 0, 1, () => {
        for (let j of sides) rod(0x2f3852, [0, 0, 0], [j * 0.151, 0.123 * sin(t * 11 + i), 0], 0.031);
      });
    }
  }
  const u = 0.075 + 0.843 * p;
  const [x, y, z] = point(u);
  view(x + 4.5, y * (high ? 0.81 : 1.07) + 1.6, z + 6.14, x, y - (high ? 0.49 : 0.7), z, 51, -0.073 * cos(PI * p));
  for (let j = 1; j < 24; j++) {
    let r = u - j * 0.012;
    if (r < 0) break;
    let size = 0.233 * (1 - j / 25);
    F(j % 3 ? white : lemon, ...point(r), size, size, size);
  }
  group(x, y, z, t * 6, high ? 0.682 : 0.79, () => snack(food), s * 7, s * 4);
}
function pitch(id, food) {
  field();
  const u = ease((p - 0.52) * 2.3);
  group(0, 0.065 + 0.178 * sin(u * PI), 0, -0.16 + 0.24 * u, 1, () => person(id, { toss: u }));
  group(
    -1.017 + 0.44 * u,
    2.941 + u * 1.97,
    0.958 - 0.68 * u,
    0,
    food === 'burger' ? 1.21 : 0.691,
    () => snack(food),
    -0.3 + u * 6,
    -0.26,
  );
  for (let i = -3; i <= 3; i++) group(2 * i, 0.036, -6, 0, 0.78, () => person(i + 3, { wave: true }));
  view(-1.54 + u * 2, 2.067 + u * 1.32, 8.75 - p * 0.51, 0, 1.74 + u * 1.25, 0, 51, -u * 0.1);
}
function reveal(type) {
  field();
  const f = ease((p - 0.12) * 1.43),
    fox = type === 'fox',
    frog = type === 'frog';
  const z = fox ? -5 + 5 * f : 0;
  group(0, 0.049 + (frog ? 0.922 * sin(PI * p) : 0), z, fox ? -0.629 * (1 - f) : 0.15, 1, () => pet(type, 1 - f));
  if (fox) group(0.93, 0.413, 0.2, 0, 0.788, () => snack('apple'));
  if (frog || shot.coins) burst(0, 1, z, s - 0.024);
  view(0.742 - f * 0.74, 1.331, 7.121 - 1.85 * f, 0, frog ? 1.08 : 1.409, z * 0.216, 49);
}
function yard() {
  world();
  group(0, 0, -7, 0, 1.76, () => home(1));
  for (let j = 0; j < 23; j++) B(wood, j - 11, 1, -9, 0.964, 2, 0.19);
  for (let i = 0; i < 25; i++)
    C(shirts[i % 6], (i - 12) * 0.79, 4.22 + (i % 12) * 0.103, -8, 0.52, 0.546, 0.091, PI);
}
function lounger() {
  yard();
  D(white, -1.832, 2.151, -0.72, 0.068, 4.362, 0.068);
  C(red, -1.832, 4.242, -0.72, 5.29, 1, 5.29);
  B(white, 0, 0.6, 1.061, 1.901, 0.211, 3);
  R(lemon, 0, 0.807, 1.061, 1.924, 0.257, 3);
  R(lemon, 0, 1.432, -0.527, 1.92, 2.244, 0.273, -0.483);
  for (let i of sides) for (let j of [-0.15, 2.24]) B(white, i * 0.799, 0.3, j, 0.13, 0.6, 0.134);
  group(0, 0.13, 0.771, 0, 1, () => person(5, { sleep: true }));
  for (let i = 0; i < 86; i++) coin(2.11 * rnd() - 1, 0.073 + rnd() * 0.353, 3.173 + rnd(), 0.568, rnd() * tau);
  view(4.268 - p, 2.407, 7.944 - p, 0, 1.726, 0.362, 52);
  label('Z', 0.62 + 0.25 * sin(t * 4), 3.336 + (s % 1), 0.298, 0.076, 'white');
  if (q === 'rest' && s > 0.87) label(plan.years + ' YEARS', 0, 3.779, 0, 0.125);
}
function clouds() {
  night = 0.92 * Math.pow(cos(p * PI * 2), 2);
  for (let j = 0; j < 180; j++) {
    let x = rnd() * 34 - 17,
      y = rnd() * 4 - 7,
      z = rnd() * 38 - 25 + ((j * 0.42 + s * 7) % 5);
    G(white, x, y, z, 5, 4, 5);
  }
  for (let j = 0; j < 6; j++)
    group((j % 2 ? 1 : -1) * (3 + j * 0.54), 2 + sin(j * 4 + t) * 2, -j * 4 - 0.51, 0, 1, () => {
      O(shirts[j], 0, 1, 0, 3, 3.6, 3);
      R(wood, 0, -1.516, 0, 0.796, 0.608, 0.798);
      for (let i of sides) rod(wood, [0.33 * i, -1.407, 0], [0.67 * i, -0.43, 0], 0.049);
    });
  const x = -1 + 2 * p,
    y = 0.439 * sin(t * 6);
  for (let j = 0; j < 17; j++) F(j % 3 ? white : lemon, x - j * 0.265, y + 0.023 * j, 0, 0.151, 0.151, 0.151);
  group(x, y, 0, t * 7, 1.073, () => snack('burger'), s * 5);
  view(0, 0.5, 8, 0, 0, 0);
  label('DAY ' + (1 + floor(p * 3)), 0, 2.077, 0, 0.139);
}
function choreograph() {
  let a, b;
  switch (q) {
    case 'street':
    case 'training':
    case 'aerial':
      street();
      if (q === 'aerial') view(0.06, 15.7 - 5 * p, 15 - 15 * p, 0, 1, -18 - 15 * p, 56);
      else
        view(
          q === 'training' ? -2.21 : -1.11,
          1.49 + 0.308 * p,
          10.37 - p * 5.36,
          -5.16,
          1.68,
          -0.39 - p * 0.19,
          52,
        );
      break;
    case 'pitch':
      pitch(shot.id, shot.food);
      break;
    case 'flight':
      flight(shot.food, shot.kind);
      break;
    case 'pet':
      reveal(shot.pet);
      break;
    case 'garage':
      garage();
      break;
    case 'hero':
    case 'best':
    case 'shrug':
      suburb();
      group(0, 0.031, 0, 0, 1, () =>
        person(0, { wave: q !== 'shrug' && p > 0.133, amazed: q === 'shrug' && p > 0.421 }),
      );
      if (q === 'hero') {
        view(0.229, 1.668, 6.91 - p * 0.782, 0, 1.836, 0);
        if (p > 0.288) label(plan.name.toUpperCase(), 0, 3.968, 0, 0.115);
      } else view(1 - p, 1.93, 4.835 - 0.938 * p, 0, 2.121, 0, 50, 0.06 * sin(s * 6));
      if (q === 'shrug') coin(0.771, 3.581 - 0.42 * s, 0.833, 0.537, t * 10);
      break;
    case 'lineup':
      field();
      a = 3.46 - 6.92 * ease(p);
      for (let [i, type] of ['frog', 'fox', 'lion'].entries()) {
        const x = (1 - i) * 3.46;
        group(x, 0.045, 0, 0.114, 1, () => pet(type));
        label(['10 FT', '100 FT', '1000 FT'][i], x, [2, 3.119, 3.57][i], 0, 0.076);
      }
      view(a, 1.679, 8.33, a, 1.646, 0, 54);
      break;
    case 'walk':
      suburb(2);
      group(0, 0.069, 2.76 * p, 0, 1, () => pet('lion', 1));
      view(1.341 - 0.961 * p, 0.618, 7.771 + p, 0, 1.386, 2 * p);
      break;
    case 'door':
      suburb();
      group(0, 0.03, -2.37, 0, 1, () => person(2, { amazed: p > 0.492 }));
      group(0, 0.048, 2.304 - p * 3.144, PI, 1, () => pet('lion', 1));
      view(3.795, 1.658, 4.025 - p, 0, 1.529, -1.198, 57);
      break;
    case 'reward':
      suburb(4);
      group(1.308, 0.033, 0, 0, 1, () => person(3, { wave: p > 0.28 }));
      group(-0.822, 0.051, 0.2, 0.16, 1, () => pet('lion'));
      burst(-0.822, 2.023, 0.53, s - 0.337);
      view(0.082, 1.616, 9.584 - 1.638 * p, 0, 1.667, 0, 56);
      if (p > 0.47) label('+1', -0.858, 3.666 + p * 0.341, 0, 0.097);
      break;
    case 'timer':
      suburb(4);
      group(0, 0.04, 0, 0.22, 1, () => pet('penguin', 0.491));
      view(0.778, 1.161, 3.989 - p * 0.627, 0, 1.194, 0);
      label(p < 0.5 ? '2' : '1', 0, 2.187, 0, 0.157);
      break;
    case 'coins':
      suburb(2);
      for (let [i, type] of ['frog', 'penguin', 'fox', 'lion'].entries()) {
        a = (i - 1.5) * 1.371;
        b = i % 2 ? -1.189 : 0.692;
        group(a, 0.053, b, 0.162, 1, () => pet(type, 0.167, i));
        burst(a, 1.187, b, s - i * 0.154);
        if (p > i * 0.096) label('+1', a, 2.317 + ((s + i * 0.317) % 1), b, 0.065);
      }
      view(-1.548 + 3 * p, 2.157, 10.86 - 1.947 * p, 0, 1.569, 0, 55);
      break;
    case 'pool':
    case 'rest':
      lounger();
      break;
    case 'flock':
      yard();
      for (let j = 0; j < plan.count; j++) {
        const cols = Math.ceil(sqrt(plan.count)),
          x = ((j % cols) - (cols - 1) / 2) * 1.78,
          z = 2 - floor(j / cols) * 1.711;
        group(x + 0.259 * sin(j), 0.031, z + 0.336 * cos(t * 3 + j), 0.316 * sin(t * 2 + j), 0.847, () =>
          pet('penguin', 0.833, j),
        );
      }
      view(1, 3.12 + 5 * p, 7.968 + p * 7.65, 0, 1.507, -2, 62);
      label(String(Math.ceil(plan.count * min(1, p * 1.5625))), 0, 4.699, -3, 0.116);
      break;
    case 'gym':
      suburb(shot.id % 5);
      group(0, 0.046, 1, 0, 1, () => gym(shot.id));
      view(
        shot.id === 5 ? 1.54 - p : 3.234 - 1.238 * p,
        shot.id === 4 ? 0.39 : 1.67,
        shot.id === 4 ? 5.68 : 8.664 - 0.651 * p,
        0,
        1.92,
        1,
        53,
        0.042 * sin(t * 7),
      );
      if (shot.id === 5 && s > 1.06)
        label(String(Math.floor(plan.reps * ease((s - 1.06) / 0.825))), 0, 4.207, 1, 0.112);
      if (shot.sunset) night = 0.683 * ease(p);
      break;
    case 'clouds':
      clouds();
      break;
    default:
      throw Error('Unknown scene ' + q);
  }
}
function text(str, x, y, w, color = '#ffff36', board = false) {
  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round';
  ctx.font = '1000 ' + w + 'px "Arial Black", Arial, sans-serif';
  let width = ctx.measureText(str).width;
  if (width > 0.88 * W) {
    w *= (0.88 * W) / width;
    ctx.font = '1000 ' + w + 'px "Arial Black", Arial, sans-serif';
    width = ctx.measureText(str).width;
  }
  if (!board) {
    x = max(width / 2 + 12, min(W - width / 2 - 12, x));
    ctx.shadowColor = '#130f2e99';
    ctx.shadowBlur = w * 0.065;
    ctx.shadowOffsetY = w * 0.082;
    ctx.strokeStyle = '#19151e';
    ctx.lineWidth = 0.183 * w;
    ctx.strokeText(str, x, y);
    ctx.shadowColor = 'transparent';
  }
  ctx.fillStyle = ctx.strokeStyle = color;
  ctx.lineWidth = w * 0.022;
  ctx.fillText(str, x, y);
  ctx.strokeText(str, x, y);
  ctx.restore();
}
function composite() {
  let gradient = ctx.createLinearGradient(0, 0, 0, H * 0.62);
  gradient.addColorStop(0, '#64b6fc');
  gradient.addColorStop(1, '#dbf3ff');
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, W, H);
  ctx.drawImage(renderer.domElement, 0, 0);
  if (night) {
    ctx.fillStyle = q === 'clouds' ? '#031541' : '#aa4116';
    ctx.globalAlpha = night * (q === 'clouds' ? 0.65 : 0.813);
    ctx.fillRect(0, 0, W, H);
    ctx.globalAlpha = 1;
  }
  if (q === 'clouds') {
    ctx.save();
    ctx.shadowBlur = W * 0.045;
    ctx.shadowColor = '#fff6a0';
    ctx.fillStyle = '#fff8c2';
    ctx.beginPath();
    ctx.arc(W * (0.79 - 0.6 * p), H * (0.16 - 0.059 * sin(p * PI)), W * 0.081, 0, tau);
    ctx.fill();
    ctx.restore();
  }
  for (let [str, v, sz, c, board] of labels) {
    let d = v.distanceTo(cam.position);
    v.project(cam);
    if (v.z >= 1 || v.z < 0 || abs(v.x) > (board ? 1.3 : 0.919) || abs(v.y) > 0.966) continue;
    text(str, ((1 + v.x) * W) / 2, ((1 - v.y) * H) / 2, W * sz * (board ? 13 / d : 1), c, board);
  }
  for (let i = 0; i < 47; i++) {
    const x = W * ((i * 0.381966 + t * 0.019) % 1),
      y = H * ((i * 0.71651 + 3 - t * 0.036) % 1),
      r = W * (0.00125 + 0.00129 * sin(i * 7 + t * 6));
    if (r <= 0) continue;
    ctx.fillStyle = '#fffef9ab';
    ctx.beginPath();
    ctx.arc(x, y, r, 0, tau);
    ctx.fill();
  }
  if (plan.captions !== false) {
    const word = plan.words?.findLast((w) => w[0] <= t + 0.033);
    if (word && t < word[1] + 0.17) {
      const str = word[2],
        f = min(0.085, 0.81 / (str.length * 0.631)),
        pop = 1 + 0.171 * sin(PI * clamp((t + 0.033 - word[0]) / 0.129));
      text(str, W * 0.5, H * 0.734, W * f * pop, plan.captionColor);
    }
  }
}
window.frame = (time, quality = 0.96) => {
  t = time;
  shot = plan.shots.findLast((v) => v.at <= time);
  s = t - shot.at;
  q = shot.scene;
  p = clamp(s / ((plan.shots[plan.shots.indexOf(shot) + 1]?.at ?? plan.duration) - shot.at));
  labels = [];
  seed = 71;
  night = 0;
  for (let b of Object.values(batches)) b.count = 0;
  choreograph();
  for (let b of Object.values(batches)) {
    b.instanceMatrix.needsUpdate = true;
    if (b.instanceColor) b.instanceColor.needsUpdate = true;
    b.visible = b.count > 0;
  }
  renderer.render(scene, cam);
  composite();
  return out.toDataURL('image/jpeg', quality).split(',')[1];
};
