"""Blender 5.3.1 EEVEE stage, PBR material, mesh, and camera helper library."""
import bpy
import bmesh
import math
import random
from mathutils import Vector as V, Euler
from math import sin, cos, pi
from functools import lru_cache
from pathlib import Path

R = random.Random(2027)
pick = R.choice
ran = R.uniform
B = bpy.data

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'BLENDER_EEVEE'
s.eevee.taa_render_samples = 12
s.render.fps = 24
s.frame_start = 1
s.frame_end = 1056
s.render.resolution_x = 1080
s.render.resolution_y = 1920
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'JPEG'
s.render.image_settings.quality = 98
s.render.use_motion_blur = False
s.render.motion_blur_shutter = 0.35
s.render.filepath = '//frames/'
s.render.use_file_extension = True
s.view_settings.view_transform = 'AgX'
s.view_settings.look = 'AgX - Medium High Contrast'

s.world = B.worlds.new('Midnight')
bg = s.world.node_tree.nodes['Background'].inputs
bg[0].default_value = (0.04, 0.05, 0.08, 1.0)
bg[1].default_value = 0.65

G = None


def stage(name):
    global G
    G = B.collections.new(name)
    s.collection.children.link(G)
    return G


def obj(data, loc=(0, 0, 0), par=None, rot=None, name=None):
    o = B.objects.new(name or (data.name if data else 'Empty'), data)
    G.objects.link(o)
    o.location = loc
    o.parent = par
    if rot is not None:
        o.rotation_euler = rot
    return o


def pivot(name, loc=(0, 0, 0), par=None, rot=None):
    o = obj(None, loc, par, rot, name)
    o.empty_display_size = 0.04
    return o


def color(h):
    return tuple(((int(h[i:i + 2], 16) / 255.0 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)) + (1.0,)


def paint(name, h, r=0.49, m=0.0, emit=0.0, tex=0, contrast=0.4):
    a = B.materials.new(name)
    a.diffuse_color = color(h)
    n = a.node_tree.nodes
    ln = a.node_tree.links.new
    bs = n.get('Principled BSDF').inputs
    bs['Base Color'].default_value = color(h)
    bs['Roughness'].default_value = r
    bs['Metallic'].default_value = m
    if emit:
        bs['Emission Color'].default_value = color(h)
        bs['Emission Strength'].default_value = emit
    if tex:
        t = n.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = tex
        t.inputs['Detail'].default_value = 5
        t.inputs['Roughness'].default_value = 0.72
        ln(n.new('ShaderNodeTexCoord').outputs['Object'], t.inputs[0])
        c = n.new('ShaderNodeValToRGB')
        e = c.color_ramp.elements
        e[0].position = 0.27
        e[1].position = 0.68
        e[0].color = tuple(z * (1.0 - contrast) for z in color(h))
        e[1].color = color(h)
        ln(t.outputs[0], c.inputs[0])
        ln(c.outputs[0], bs['Base Color'])
        bump = n.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = 0.30
        bump.inputs['Distance'].default_value = 0.11 / tex
        ln(t.outputs[0], bump.inputs['Height'])
        ln(bump.outputs[0], bs['Normal'])
    return a


def weather(m, scale, fine, amplitude, tones, dist=0.0004, axis=(1, 1, 1)):
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = n['Principled BSDF'].inputs
    xyz = n.new('ShaderNodeTexCoord').outputs['Object']
    v = n.new('ShaderNodeVectorMath')
    v.operation = 'MULTIPLY'
    v.inputs[1].default_value = axis
    link(xyz, v.inputs[0])

    def noise(sc):
        t = n.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = sc
        t.inputs['Detail'].default_value = 6
        t.inputs['Roughness'].default_value = 0.71
        link(v.outputs[0], t.inputs[0])
        return t.outputs[0]

    t = noise(scale)
    g = noise(fine)
    c = n.new('ShaderNodeValToRGB')
    e = c.color_ramp.elements
    for i, (u, h) in enumerate(tones):
        p = e[i] if i < 2 else e.new(u)
        p.position = u
        p.color = color(h)
    link(t, c.inputs[0])
    link(c.outputs[0], bs['Base Color'])
    b = n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = amplitude
    b.inputs['Distance'].default_value = dist
    link(g, b.inputs['Height'])
    link(b.outputs[0], bs['Normal'])
    return m


def image_mat(name, path, emit=0.25, rough=0.38):
    a = B.materials.new(name)
    n = a.node_tree.nodes
    ln = a.node_tree.links.new
    bs = n['Principled BSDF'].inputs
    bs['Roughness'].default_value = rough
    tx = n.new('ShaderNodeTexImage')
    tx.image = B.images.load(str(Path(path).resolve()))
    xyz = n.new('ShaderNodeTexCoord')
    ln(xyz.outputs['UV'], tx.inputs['Vector'])
    ln(tx.outputs[0], bs['Base Color'])
    if emit > 0:
        ln(tx.outputs[0], bs['Emission Color'])
        bs['Emission Strength'].default_value = emit
    return a


def mesh(name, verts, faces, mat, smooth=True):
    d = B.meshes.new(name)
    d.from_pydata(verts, [], faces)
    d.materials.append(mat)
    if smooth:
        d.polygons.foreach_set('use_smooth', [True] * len(faces))
    return d


def textured_quad(name, w, h, mat, loc=(0, 0, 0), par=None, rot=None):
    hw, hh = w * 0.5, h * 0.5
    d = B.meshes.new(name)
    d.from_pydata([(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)], [], [(0, 1, 2, 3)])
    d.materials.append(mat)
    uv = d.uv_layers.new(name='UVMap')
    for li, uvc in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = uvc
    return obj(d, loc, par, rot, name)


@lru_cache(None)
def cube(size, mat, b):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = V([u * e for u, e in zip(v.co, size)])
    if b:
        bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=min(b, min(size) * 0.48), segments=4, affect='EDGES')
        for f in bm.faces:
            f.smooth = max(map(abs, f.normal)) < 0.9999
    d = B.meshes.new(mat.name)
    bm.to_mesh(d)
    bm.free()
    d.materials.append(mat)
    return d


def box(x, sz, mat, b=0, p=None, r=None, name=None):
    return obj(cube(tuple(sz), mat, b), x, p, r, name)


@lru_cache(None)
def uv(mat, n):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(6, n // 2), radius=1)
    for f in bm.faces:
        f.smooth = True
    d = B.meshes.new(mat.name)
    bm.to_mesh(d)
    bm.free()
    d.materials.append(mat)
    return d


def oval(x, sz, mat, p=None, r=None, n=26, name=None):
    o = obj(uv(mat, n), x, p, r, name)
    o.scale = (sz,) * 3 if isinstance(sz, (float, int)) else sz
    return o


def lathe(prof, mat, pos=(0, 0, 0), p=None, r=None, n=40, closed=False, name=None):
    verts = []
    for row in prof:
        rx, zz = row[:2]
        ry = row[2] if len(row) > 2 else rx
        dy = row[3] if len(row) > 3 else 0
        for j in range(n):
            a = 2 * pi * j / n
            verts.append((rx * cos(a), dy + ry * sin(a), zz))
    faces = [(a * n + j, a * n + (j + 1) % n, b * n + (j + 1) % n, b * n + j)
             for a in range(len(prof) - int(not closed)) for b in [(a + 1) % len(prof)] for j in range(n)]
    return obj(mesh(name or mat.name, verts, faces, mat), pos, p, r, name)


X = (pi / 2, 0, 0)
Y = (0, pi / 2, 0)


@lru_cache(None)
def cylinder(mat, n):
    o = lathe([(0, -0.5), (0.995, -0.5), (1, -0.49), (1, 0.49), (0.995, 0.5), (0, 0.5)], mat, n=n)
    d = o.data
    B.objects.remove(o, do_unlink=True)
    return d


def cyl(x, w, h, mat, p=None, r=None, n=24, name=None):
    o = obj(cylinder(mat, n), x, p, r, name)
    o.scale = (w, w, h)
    return o


def rod(a, b, w, m, p=None, n=12, name=None):
    a, b = V(a), V(b)
    return cyl((a + b) / 2, w, (a - b).length, m, p, (b - a).to_track_quat('Z', 'Y').to_euler(), n, name)


def ring(x, ra, w, m, p=None, r=None, n=48, name=None):
    return lathe([(ra + w * cos(t * pi / 5), w * sin(t * pi / 5)) for t in range(10)], m, x, p, r, n, True, name)


def line(pts, w, mat, p=None, taper=None, res=4, name=None):
    d = B.curves.new(name or mat.name, 'CURVE')
    d.dimensions = '3D'
    d.resolution_u = res
    d.bevel_depth = w
    d.bevel_resolution = 1
    d.use_fill_caps = True
    d.materials.append(mat)
    q = d.splines.new('BEZIER')
    q.bezier_points.add(len(pts) - 1)
    for j, (u, x) in enumerate(zip(q.bezier_points, pts)):
        u.co = x
        u.handle_left_type = u.handle_right_type = 'AUTO'
        if taper:
            u.radius = taper[j]
    return obj(d, (0, 0, 0), p, name=name)


def paths(name, lst, mat, w=0.001, p=None, res=3):
    d = B.curves.new(name, 'CURVE')
    d.dimensions = '3D'
    d.resolution_u = res
    d.bevel_depth = w
    d.bevel_resolution = 0
    d.materials.append(mat)
    for pts in lst:
        sp = d.splines.new('NURBS')
        sp.points.add(len(pts) - 1)
        for bp, v in zip(sp.points, pts):
            bp.co = (*v[:3], 1.0)
            if len(v) > 3:
                bp.radius = v[3]
        sp.order_u = min(4, len(pts))
        sp.use_endpoint_u = True
    return obj(d, (0, 0, 0), p, name=name)


def lamp(x, tgt, power, h, sz, p=None, typ='AREA', shadow=False):
    d = B.lights.new('Practical', typ)
    d.energy = power
    d.color = color(h)[:3]
    d.use_shadow = shadow
    if typ == 'AREA':
        d.shape = 'DISK'
        d.size = sz
    else:
        d.shadow_soft_size = sz
    return obj(d, x, p, (V(tgt) - V(x)).to_track_quat('-Z', 'Y').to_euler())


def key(o, f, **props):
    for k, v in props.items():
        setattr(o, k, v)
        o.keyframe_insert(data_path=k, frame=f)


def pin(o, pts, prop='rotation_euler'):
    for f, v in pts:
        setattr(o, prop, v)
        o.keyframe_insert(data_path=prop, frame=f)


def ease(f, a, b):
    u = min(1.0, max(0.0, (f - a) / max(1e-6, b - a)))
    return u * u * (3.0 - 2.0 * u)


fonts = {}


def text(txt, x, ht, mat, p=None, r=X, font='Arial Bold'):
    path = f'/System/Library/Fonts/Supplemental/{font}.ttf'
    if not Path(path).exists():
        path = '/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'
    if path not in fonts:
        fonts[path] = B.fonts.load(path)
    d = B.curves.new(txt, 'FONT')
    d.body = txt
    d.font = fonts[path]
    d.size = ht
    d.align_x = 'CENTER'
    d.align_y = 'CENTER'
    d.extrude = 0.0025
    d.materials.append(mat)
    return obj(d, x, p, r)
