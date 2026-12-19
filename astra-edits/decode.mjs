// Rebuild the local Three.js buffers from the two packed meshes. No network calls.
// Run "node decode.mjs" next to packed/ or pass output and input folders, in order.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import draco from 'draco3d';

function decode(d, file) {
  const bytes = fs.readFileSync(file);
  const decoder = new d.Decoder(), mesh = new d.Mesh();
  let ptr = 0;
  try {
    const src = new Int8Array(bytes.buffer, bytes.byteOffset, bytes.length);
    const status = decoder.DecodeArrayToMesh(src, src.length, mesh);
    if (!status.ok()) throw Error(status.error_msg());
    const n = mesh.num_points(), f = mesh.num_faces();
    if (!n || !f || n > 2e6 || f > 4e6) throw Error('Unexpected mesh dimensions');
    // Header, positions, normals, per-vertex occlusion, triangle indices.
    const out = Buffer.alloc(8 + 28*n + 12*f);
    out.writeUInt32LE(n, 0);
    out.writeUInt32LE(f, 4);
    ptr = d._malloc(12*Math.max(n, f));
    if (!ptr) throw Error('Draco allocation failed');
    function copy(ok, offset, size) {
      if (!ok) throw Error('Could not unpack geometry');
      out.set(d.HEAPU8.subarray(ptr, ptr + size), offset);
    }
    for (const [kind, width, offset] of [[d.POSITION, 3, 8], [d.NORMAL, 3, 8+12*n], [d.GENERIC, 1, 8+24*n]]) {
      const id = decoder.GetAttributeId(mesh, kind);
      if (id < 0) throw Error('Missing vertex attribute');
      const attr = decoder.GetAttribute(mesh, id);
      if (attr.num_components() !== width) throw Error('Bad attribute width');
      const size = n*width*4;
      copy(decoder.GetAttributeDataArrayForAllPoints(mesh, attr, d.DT_FLOAT32, size, ptr), offset, size);
    }
    // Keep the thinnest edges intact with an optional sparse sub-grid correction.
    if (mesh.num_attributes() === 4) {
      const residual = decoder.GetAttribute(mesh, 3);
      if (residual.num_components() !== 3 ||
          !decoder.GetAttributeDataArrayForAllPoints(mesh, residual, d.DT_INT16, n*6, ptr)) {
        throw Error('Invalid sub-grid data');
      }
      const xyz = new Float32Array(out.buffer, out.byteOffset + 8, n*3);
      const delta = new Int16Array(d.HEAPU8.buffer, ptr, n*3);
      for (let i = 0; i < xyz.length; i++) xyz[i] += delta[i] / 1073741824;
    }
    copy(decoder.GetTrianglesUInt32Array(mesh, 12*f, ptr), 8+28*n, 12*f);
    return out;
  } finally {
    if (ptr) d._free(ptr);
    d.destroy(mesh);
    d.destroy(decoder);
  }
}

// Draco may reorder vertices. Recompute the 1,400 Voronoi cells on the decoded head
// so each boundary vertex has its own copy for every shard that touches it.
function fracture(head) {
  const n = head.readUInt32LE(0), f = head.readUInt32LE(4);
  const v = new Float32Array(head.buffer, head.byteOffset + 8, 3*n);
  const tri = new Uint32Array(head.buffer, head.byteOffset + 8 + 28*n, 3*f);
  const seeds = new Set();
  let state = 7;
  while (seeds.size < Math.min(1400, n)) {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    seeds.add(Math.floor(state/4294967296*n));
  }
  // A small 3D k-d tree keeps nearest-center lookup fast for all triangles.
  function tree(ids, axis = 0) {
    if (!ids.length) return null;
    ids.sort((i, j) => v[3*i+axis] - v[3*j+axis]);
    const h = ids.length >>> 1, next = (axis+1)%3;
    return {id:ids[h], axis, l:tree(ids.slice(0,h), next), r:tree(ids.slice(h+1), next)};
  }
  const root = tree([...seeds]);
  let x, y, z, best, center;
  function visit(node) {
    if (!node) return;
    const p = node.id*3;
    const dx = x-v[p], dy = y-v[p+1], dz = z-v[p+2];
    const r2 = dx*dx + dy*dy + dz*dz;
    if (r2 < best) { best = r2; center = node.id; }
    const delta = node.axis === 0 ? dx : node.axis === 1 ? dy : dz;
    visit(delta < 0 ? node.l : node.r);
    if (delta*delta <= best) visit(delta < 0 ? node.r : node.l);
  }
  const slots = new Map(), indices = new Uint32Array(3*f);
  for (let i = 0; i < tri.length; i += 3) {
    const a = 3*tri[i], b = 3*tri[i+1], c = 3*tri[i+2];
    x = (v[a]   + v[b]   + v[c])/3;
    y = (v[a+1] + v[b+1] + v[c+1])/3;
    z = (v[a+2] + v[b+2] + v[c+2])/3;
    best = Infinity;
    visit(root);
    for (let j = i; j < i+3; j++) {
      const key = center*n + tri[j];
      if (!slots.has(key)) slots.set(key, slots.size);
      indices[j] = slots.get(key);
    }
  }
  const m = slots.size, result = Buffer.alloc(4 + 16*m + indices.byteLength);
  result.writeUInt32LE(m, 0);
  const map = new Uint32Array(result.buffer, result.byteOffset + 4, m);
  const origins = new Float32Array(result.buffer, result.byteOffset + 4 + 4*m, 3*m);
  for (const [key, index] of slots) {
    map[index] = key % n;
    const offset = Math.floor(key/n) * 3;
    for (let k = 0; k < 3; k++) origins[3*index+k] = v[offset+k];
  }
  result.set(new Uint8Array(indices.buffer), 4+16*m);
  return result;
}

const here = path.dirname(fileURLToPath(import.meta.url));
export async function unpack(root = here, packed = path.join(here, 'packed')) {
  if (new Uint8Array(Uint32Array.of(1).buffer)[0] !== 1) throw Error('Little-endian CPU required.');
  const d = await draco.createDecoderModule({});
  const cast = decode(d, path.join(packed, 'cast.drc'));
  const queen = decode(d, path.join(packed, 'queen.drc'));
  const shards = fracture(cast);
  for (const [name, bytes] of [['models/cast.bin', cast], ['assets/queen.bin', queen], ['assets/fragments.bin', shards]]) {
    const dest = path.join(root, name);
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.writeFileSync(dest, bytes);
    console.log('Built', name, bytes.length, 'bytes');
  }
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await unpack(process.argv[2], process.argv[3]);
}
