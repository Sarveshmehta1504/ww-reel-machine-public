#!/usr/bin/env python3
"""Build the complete 2.5D Hybrid Blender 5.3.1 EEVEE world for Electronics ₹600 Velvet Tray reel.

Reads timeline.json & mouth.json so every shot cut, prop pop, and 2D sticker-character
expression is frame-locked to ElevenLabs Hindi dialogue.
"""
import json
import math
import pathlib
import random
import sys

import bpy
import bmesh
from mathutils import Vector, Euler

HERE = pathlib.Path(__file__).resolve().parent
CHARS = HERE / "assets" / "chars"
TEX = HERE / "assets" / "tex"
FRAMES = HERE / "frames"
FRAMES.mkdir(parents=True, exist_ok=True)

META = json.loads((HERE / "timeline.json").read_text())
MOUTH = json.loads((HERE / "mouth.json").read_text())
FPS = int(META["fps"])
TOTAL_F = int(META["total_frames"])
TL = {int(e["id"]): e for e in META["timeline"]}

# Stage X offsets for instant stage culling during EEVEE render
OX_STREET = 0.0
OX_SURESH = 35.0
OX_KARAN = 70.0
OX_SHOP = 105.0
OX_MATH = 140.0

B = bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "BLENDER_EEVEE"
S.eevee.taa_render_samples = 8
if hasattr(S.eevee, "use_raytracing"):
    S.eevee.use_raytracing = False
S.render.use_persistent_data = True
S.render.fps = FPS
S.frame_start = 1
S.frame_end = TOTAL_F
S.render.resolution_x = 720
S.render.resolution_y = 1280
S.render.resolution_percentage = 100
S.render.image_settings.file_format = "JPEG"
S.render.image_settings.quality = 95
S.render.filepath = str(FRAMES) + "/"
S.render.use_file_extension = True
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"

# Deep twilight indigo sky background
S.world = B.worlds.new("NightMarket")
S.world.use_nodes = True
bg = S.world.node_tree.nodes["Background"].inputs
bg[0].default_value = (0.04, 0.055, 0.11, 1.0)
bg[1].default_value = 0.85

STAGES = {}
CUR_COL = None
IMG_CACHE = {}
MAT_CACHE = {}


def make_stage(name: str):
    global CUR_COL
    col = B.collections.new(name)
    S.collection.children.link(col)
    STAGES[name] = col
    CUR_COL = col
    return col


def load_img(path: pathlib.Path):
    key = str(path.resolve())
    if key not in IMG_CACHE:
        im = B.images.load(key)
        im.pack()
        IMG_CACHE[key] = im
    return IMG_CACHE[key]


def srgb(hexc: str):
    return tuple(((int(hexc[i : i + 2], 16) / 255.0 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)) + (1.0,)


def mat_pbr(name, hexc, rough=0.5, metal=0.0, emit=0.0, noise_scale=0.0):
    if name in MAT_CACHE:
        return MAT_CACHE[name]
    m = B.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    ln = m.node_tree.links.new
    bs = n["Principled BSDF"].inputs
    col = srgb(hexc)
    bs["Base Color"].default_value = col
    bs["Roughness"].default_value = rough
    bs["Metallic"].default_value = metal
    if emit > 0:
        bs["Emission Color"].default_value = col
        bs["Emission Strength"].default_value = emit
    if noise_scale > 0:
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = noise_scale
        t.inputs["Detail"].default_value = 5
        ln(n.new("ShaderNodeTexCoord").outputs["Object"], t.inputs["Vector"])
        r = n.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position = 0.25
        r.color_ramp.elements[1].position = 0.72
        r.color_ramp.elements[0].color = tuple(z * 0.72 for z in col[:3]) + (1.0,)
        r.color_ramp.elements[1].color = col
        ln(t.outputs["Fac"], r.inputs["Fac"])
        ln(r.outputs["Color"], bs["Base Color"])
        bump = n.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.22
        bump.inputs["Distance"].default_value = 0.02
        ln(t.outputs["Fac"], bump.inputs["Height"])
        ln(bump.outputs["Normal"], bs["Normal"])
    MAT_CACHE[name] = m
    return m


def mat_image(name: str, img_path: pathlib.Path, emit: float = 0.65, rough: float = 0.45, repeat=(1, 1)):
    if name in MAT_CACHE:
        return MAT_CACHE[name]
    m = B.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    ln = m.node_tree.links.new
    bs = n["Principled BSDF"].inputs
    tx = n.new("ShaderNodeTexImage")
    tx.image = load_img(img_path)
    if repeat != (1, 1):
        tc = n.new("ShaderNodeTexCoord")
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (repeat[0], repeat[1], 1.0)
        ln(tc.outputs["UV"], mp.inputs["Vector"])
        ln(mp.outputs["Vector"], tx.inputs["Vector"])
    ln(tx.outputs["Color"], bs["Base Color"])
    bs["Roughness"].default_value = rough
    if emit > 0:
        ln(tx.outputs["Color"], bs["Emission Color"])
        bs["Emission Strength"].default_value = emit
    MAT_CACHE[name] = m
    return m


def mat_cutout(name: str, img_path: pathlib.Path, emit_strength: float = 1.08):
    """Crisp unshaded sticker-cutout billboard material with alpha transparency."""
    if name in MAT_CACHE:
        return MAT_CACHE[name]
    m = B.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    ln = m.node_tree.links.new
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    mix = n.new("ShaderNodeMixShader")
    tr = n.new("ShaderNodeBsdfTransparent")
    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = emit_strength
    tx = n.new("ShaderNodeTexImage")
    tx.image = load_img(img_path)
    tx.extension = "CLIP"
    ln(tx.outputs["Color"], em.inputs["Color"])
    ln(tx.outputs["Alpha"], mix.inputs["Fac"])
    ln(tr.outputs["BSDF"], mix.inputs[1])
    ln(em.outputs["Emission"], mix.inputs[2])
    ln(mix.outputs["Shader"], out.inputs["Surface"])
    MAT_CACHE[name] = m
    return m


def mat_glass(name="LockedGlass"):
    if name in MAT_CACHE:
        return MAT_CACHE[name]
    m = B.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    ln = m.node_tree.links.new
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    mix = n.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.24
    tr = n.new("ShaderNodeBsdfTransparent")
    gl = n.new("ShaderNodeEmission")
    gl.inputs["Color"].default_value = srgb("7cd8ff")
    gl.inputs["Strength"].default_value = 0.85
    ln(tr.outputs["BSDF"], mix.inputs[1])
    ln(gl.outputs["Emission"], mix.inputs[2])
    ln(mix.outputs["Shader"], out.inputs["Surface"])
    MAT_CACHE[name] = m
    return m


def mat_wet_asphalt():
    m = B.materials.new("WetAsphalt")
    m.use_nodes = True
    n = m.node_tree.nodes
    ln = m.node_tree.links.new
    bs = n["Principled BSDF"].inputs
    bs["Base Color"].default_value = srgb("171a24")
    bs["Specular IOR Level"].default_value = 0.8
    t = n.new("ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = 1.6
    t.inputs["Detail"].default_value = 6
    t.inputs["Roughness"].default_value = 0.65
    ln(n.new("ShaderNodeTexCoord").outputs["Object"], t.inputs["Vector"])
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = 0.36
    r.color_ramp.elements[0].color = (0.04, 0.04, 0.04, 1.0)
    r.color_ramp.elements[1].position = 0.68
    r.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)
    ln(t.outputs["Fac"], r.inputs["Fac"])
    ln(r.outputs["Color"], bs["Roughness"])
    MAT_CACHE["WetAsphalt"] = m
    return m


def link_obj(o):
    CUR_COL.objects.link(o)
    return o


def box_obj(name, size, loc, mat, rot=(0, 0, 0)):
    me = B.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    bm.to_mesh(me)
    bm.free()
    o = B.objects.new(name, me)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat)
    return link_obj(o)


def cyl_obj(name, radius, depth, loc, mat, rot=(0, 0, 0), segs=24):
    me = B.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=depth)
    bm.to_mesh(me)
    bm.free()
    o = B.objects.new(name, me)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat)
    return link_obj(o)


def card_plane(name, w, h, loc, mat, rot=(math.radians(90), 0, 0), origin_bottom=False):
    """UV-mapped vertical quad (faces -Y camera by default)."""
    me = B.meshes.new(name)
    y0 = 0.0 if origin_bottom else -h / 2
    y1 = h if origin_bottom else h / 2
    verts = [(-w / 2, y0, 0), (w / 2, y0, 0), (w / 2, y1, 0), (-w / 2, y1, 0)]
    me.from_pydata(verts, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for i, loop in enumerate(me.loops):
        uv.data[i].uv = uvs[i]
    o = B.objects.new(name, me)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat)
    return link_obj(o)


def add_light(name, ltype, loc, color_hex, energy, size=1.0, rot=(0, 0, 0)):
    ld = B.lights.new(name, ltype)
    ld.color = srgb(color_hex)[:3]
    ld.energy = energy
    if ltype == "AREA":
        ld.size = size
    elif ltype == "POINT":
        ld.shadow_soft_size = size
    o = B.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = rot
    return link_obj(o)


def add_shadow_disc(name, loc, r=0.45):
    m = mat_pbr("ShadowDisc", "08080c", rough=1.0)
    m.use_nodes = True
    n = m.node_tree.nodes
    ln = m.node_tree.links.new
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    mix = n.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.42
    ln(n.new("ShaderNodeBsdfTransparent").outputs["BSDF"], mix.inputs[1])
    df = n.new("ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (0, 0, 0, 1)
    ln(df.outputs["BSDF"], mix.inputs[2])
    ln(mix.outputs["Shader"], out.inputs["Surface"])
    return cyl_obj(name, r, 0.01, (loc[0], loc[1], loc[2] + 0.015), m, segs=20)


def make_char(name: str, sprite_file: str, loc, height=1.78, yaw=0.0):
    """Place a 2D cartoon cutout sprite grounded at loc.z."""
    w = height * (768.0 / 1152.0)
    m = mat_cutout(f"mat_{sprite_file}", CHARS / f"{sprite_file}.png")
    o = card_plane(name, w, height, loc, m, rot=(math.radians(90), 0, yaw), origin_bottom=True)
    o.hide_render = False
    return o


def set_vis(o, f_start, f_end, show=True):
    """Show object + all children strictly within [f_start, f_end] (safe in Blender 5.x!)."""
    targets = [o] + list(getattr(o, "children_recursive", []))
    f0 = max(1, int(f_start))
    f1 = min(TOTAL_F, int(f_end))
    for tgt in targets:
        if f0 > 1:
            tgt.hide_render = show
            tgt.keyframe_insert("hide_render", frame=1)
            if f0 - 1 > 1:
                tgt.hide_render = show
                tgt.keyframe_insert("hide_render", frame=f0 - 1)
        tgt.hide_render = not show
        tgt.keyframe_insert("hide_render", frame=f0)
        if f1 < TOTAL_F:
            tgt.hide_render = not show
            tgt.keyframe_insert("hide_render", frame=f1)
            tgt.hide_render = show
            tgt.keyframe_insert("hide_render", frame=f1 + 1)
        if tgt.animation_data and tgt.animation_data.action:
            act = tgt.animation_data.action
            fcs = list(getattr(act, "fcurves", []))
            for layer in getattr(act, "layers", []):
                for strip in getattr(layer, "strips", []):
                    for cb in getattr(strip, "channelbags", []):
                        fcs.extend(getattr(cb, "fcurves", []))
            for fc in fcs:
                if fc.data_path == "hide_render":
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"


def key_loc(o, f, loc):
    o.location = loc
    o.keyframe_insert("location", frame=f)


def key_scale(o, f, sc):
    o.scale = (sc, sc, sc) if isinstance(sc, (int, float)) else sc
    o.keyframe_insert("scale", frame=f)


def key_rot(o, f, rot):
    o.rotation_euler = rot
    o.keyframe_insert("rotation_euler", frame=f)


def build_phone_3d(name, loc, scale=1.0, rot=(0, 0, 0)):
    """Sleek chunky 3D smartphone with glowing display."""
    p = B.objects.new(name, None)
    p.location = loc
    p.rotation_euler = rot
    p.scale = (scale, scale, scale)
    link_obj(p)
    body = box_obj(f"{name}_body", (0.28, 0.036, 0.54), (0, 0, 0), mat_pbr("PhoneMetal", "262d3c", 0.25, 0.85))
    body.parent = p
    scr = card_plane(f"{name}_scr", 0.245, 0.495, (0, -0.020, 0), mat_image("PhoneScr", TEX / "phone_screen.png", emit=1.15))
    scr.parent = p
    return p


def build_velvet_tray(name, loc, scale=1.0, with_phone=True, with_card=True):
    """Hero wooden + crimson velvet display tray with glowing smartphone & brass stand."""
    p = B.objects.new(name, None)
    p.location = loc
    p.scale = (scale, scale, scale)
    link_obj(p)
    wood = mat_pbr("TrayWood", "7c4922", 0.42, 0.0, 0.0, 8.0)
    velvet = mat_pbr("CrimsonVelvet", "8f1529", 0.92, 0.0, 0.0, 28.0)
    brass = mat_pbr("Brass", "d9a940", 0.28, 0.85)
    base = box_obj(f"{name}_base", (1.05, 0.66, 0.09), (0, 0, 0.045), wood)
    base.parent = p
    pad = box_obj(f"{name}_pad", (0.91, 0.52, 0.05), (0, 0, 0.105), velvet)
    pad.parent = p
    # Gold rim trim
    rim = box_obj(f"{name}_rim", (0.96, 0.57, 0.015), (0, 0, 0.092), brass)
    rim.parent = p
    if with_phone:
        # Angled acrylic stand + glowing smartphone
        stand = box_obj(f"{name}_stand", (0.18, 0.18, 0.04), (0, 0.02, 0.14), brass)
        stand.parent = p
        ph = build_phone_3d(f"{name}_phone", (0, 0.02, 0.42), scale=1.05, rot=(math.radians(-14), 0, 0))
        ph.parent = p
    if with_card:
        cs = card_plane(f"{name}_card", 0.66, 0.38, (0, -0.34, 0.22), mat_image("CardTry60", TEX / "card_try60.png", emit=0.95),
                        rot=(math.radians(78), 0, 0))
        cs.parent = p
    return p


def make_floor_plane(name, w, d, loc, img_path, repeat=(6, 6), emit=0.22):
    """UV-mapped horizontal floor plane so checkered/diamond tiles render crisply."""
    me = B.meshes.new(name)
    verts = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0)]
    me.from_pydata(verts, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, loop in enumerate(me.loops):
        uv.data[i].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][i]
    o = B.objects.new(name, me)
    o.location = loc
    o.data.materials.append(mat_image(f"fl_{name}", img_path, emit=emit, rough=0.35, repeat=repeat))
    return link_obj(o)


def build_cash_bundle(name, loc, scale=1.0):
    p = B.objects.new(name, None)
    p.location = loc
    p.scale = (scale, scale, scale)
    link_obj(p)
    top = box_obj(f"{name}_stack", (0.58, 0.28, 0.19), (0, 0, 0.095), mat_pbr("NoteGreen", "76b384", 0.55))
    top.parent = p
    face = card_plane(f"{name}_face", 0.56, 0.18, (0, -0.142, 0.095), mat_image("Note500", TEX / "note_500.png", emit=0.55))
    face.parent = p
    strap = box_obj(f"{name}_strap", (0.065, 0.295, 0.198), (0, 0, 0.095), mat_pbr("RedStrap", "c9342d", 0.5))
    strap.parent = p
    return p


# -----------------------------------------------------------------------------
# STAGE 1: WET NIGHT INDIAN MARKET STREET
# -----------------------------------------------------------------------------
def build_street():
    make_stage("Stage_Street")
    ox = OX_STREET
    # Wet reflective street road
    box_obj("Street_Road", (26, 36, 0.1), (ox, 8, -0.05), mat_wet_asphalt())
    # Sidewalks left & right
    side_m = mat_pbr("Sidewalk", "3a3634", 0.72, 0.0, 0.0, 4.0)
    box_obj("Sidewalk_L", (7.0, 26, 0.18), (ox - 5.2, 6, 0.09), side_m)
    box_obj("Sidewalk_R", (7.0, 26, 0.18), (ox + 5.2, 6, 0.09), side_m)

    # LEFT SHOP: SURESH ELECTRONICS (warm cozy green/cream/wood!)
    s_wall = mat_pbr("SureshWall", "c99c58", 0.7, 0.0, 0.0, 4.0)
    s_trim = mat_pbr("SureshGreen", "174c3c", 0.52)
    box_obj("Suresh_Back", (5.8, 0.4, 5.8), (ox - 4.7, 8.2, 2.9), s_wall)
    box_obj("Suresh_SideL", (0.4, 6.2, 5.8), (ox - 7.5, 5.2, 2.9), s_wall)
    box_obj("Suresh_SideR", (0.4, 6.2, 5.8), (ox - 1.9, 5.2, 2.9), s_trim)
    box_obj("Suresh_Roof", (6.2, 6.8, 0.5), (ox - 4.7, 5.0, 5.6), s_trim)
    # Sidewalks & UV tiled floors
    make_floor_plane("Suresh_Floor", 5.4, 5.8, (ox - 4.7, 5.2, 0.21), TEX / "floor_warm.png", repeat=(4, 4), emit=0.28)
    # Signboard!
    card_plane("Suresh_Sign", 5.2, 1.62, (ox - 4.7, 2.08, 4.35), mat_image("SignSuresh", TEX / "sign_suresh.png", emit=0.95))
    # Warm glow doorway interior light
    add_light("Suresh_WarmGlow", "AREA", (ox - 4.7, 5.2, 3.6), "ffb85c", 650, size=3.2, rot=(0, 0, 0))
    # Warm awning bulbs
    for i in range(6):
        cyl_obj(f"Suresh_Bulb_{i}", 0.09, 0.14, (ox - 6.8 + i * 0.85, 2.0, 3.4), mat_pbr("WarmBulb", "ffd278", 0.2, 0.0, 8.0))
    # Counter inside Suresh doorway
    box_obj("Suresh_DoorCounter", (3.2, 0.8, 1.05), (ox - 4.7, 5.6, 0.72), mat_pbr("DarkWood", "5c351c", 0.5))

    # RIGHT SHOP: KARAN DIGITAL (dark neon cyan/magenta!)
    k_wall = mat_pbr("KaranWall", "121428", 0.25, 0.3)
    box_obj("Karan_Back", (5.8, 0.4, 6.8), (ox + 4.7, 8.2, 3.4), k_wall)
    box_obj("Karan_SideL", (0.4, 6.2, 6.8), (ox + 1.9, 5.2, 3.4), k_wall)
    box_obj("Karan_SideR", (0.4, 6.2, 6.8), (ox + 7.5, 5.2, 3.4), k_wall)
    box_obj("Karan_Roof", (6.2, 6.8, 0.5), (ox + 4.7, 5.0, 6.4), k_wall)
    make_floor_plane("Karan_FloorTile", 5.4, 5.8, (ox + 4.7, 5.2, 0.215), TEX / "floor_rival.png", repeat=(4, 4), emit=0.28)
    card_plane("Karan_Sign", 5.2, 1.62, (ox + 4.7, 1.52, 4.35), mat_image("SignKaran", TEX / "sign_karan.png", emit=1.25))
    card_plane("Karan_Discount", 5.0, 2.05, (ox + 4.7, 1.50, 6.25), mat_image("SignDisc", TEX / "sign_discount.png", emit=1.15))
    # Neon vertical tubes!
    cyan_m = mat_pbr("NeonCyan", "00ecff", 0.1, 0.0, 14.0)
    pink_m = mat_pbr("NeonPink", "ff38b8", 0.1, 0.0, 14.0)
    for i in range(5):
        mx = ox + 2.35 + i * 1.18
        box_obj(f"Karan_Tube_{i}", (0.09, 0.09, 4.2), (mx, 2.08, 2.35), cyan_m if i % 2 == 0 else pink_m)
    add_light("Karan_CoolGlow", "AREA", (ox + 4.7, 4.6, 3.6), "5588ff", 850, size=3.4)
    add_light("Karan_PinkRim", "POINT", (ox + 2.4, 1.4, 2.8), "ff48c4", 350, size=0.6)

    # Overhead warm fairy string lights across street
    bulb_m = mat_pbr("Fairy", "ffd884", 0.2, 0.0, 12.0)
    for row_y in (1.5, 4.5, 7.5):
        for i in range(9):
            fx = ox - 3.6 + i * 0.9
            fz = 5.4 - 0.55 * math.sin(math.pi * i / 8.0)
            cyl_obj(f"Fairy_{row_y}_{i}", 0.055, 0.09, (fx, row_y, fz), bulb_m, segs=10)

    # Cute 3D Indian auto-rickshaw in alley background
    ay = 11.2
    auto_g = mat_pbr("AutoGreen", "197c46", 0.38)
    auto_y = mat_pbr("AutoYellow", "f0be28", 0.38)
    box_obj("Auto_Base", (1.35, 2.35, 0.65), (ox, ay, 0.55), auto_g)
    box_obj("Auto_Top", (1.28, 1.85, 0.85), (ox, ay + 0.12, 1.28), auto_y)
    box_obj("Auto_Roof", (1.36, 1.98, 0.16), (ox, ay + 0.12, 1.75), mat_pbr("AutoRoof", "222226", 0.8))
    cyl_obj("Auto_HL", 0.14, 0.1, (ox, ay - 1.18, 0.68), mat_pbr("Headlamp", "fff0b8", 0.1, 0.0, 12.0), rot=(math.radians(90), 0, 0))

    # Distant background building silhouettes
    for bx, bw, bh in [(-9, 6, 11), (0, 8, 9), (9, 6, 12)]:
        box_obj(f"SkyBld_{bx}", (bw, 2.5, bh), (ox + bx, 18.0, bh / 2), mat_pbr(f"Bld_{bx}", "121728", 0.9))

    add_light("Street_Key", "AREA", (ox, -4.5, 6.5), "c8dcff", 480, size=6.0, rot=(math.radians(52), 0, 0))


# -----------------------------------------------------------------------------
# STAGE 2: SURESH ELECTRONICS INTERIOR
# -----------------------------------------------------------------------------
def build_suresh_interior():
    make_stage("Stage_Suresh")
    ox = OX_SURESH
    box_obj("S_Floor", (12, 12, 0.06), (ox, 2, -0.04), mat_pbr("SFloorBase", "6e482c", 0.7))
    make_floor_plane("S_FloorTile", 12, 12, (ox, 2, 0.005), TEX / "floor_warm.png", repeat=(8, 8), emit=0.22)
    wall_m = mat_pbr("WarmCreamWall", "c99450", 0.82, 0.0, 0.0, 6.0)
    wood_m = mat_pbr("TeakWood", "5c351c", 0.48, 0.0, 0.0, 9.0)
    # Walls + wainscoting
    box_obj("S_WallB", (12, 0.3, 6.2), (ox, 7.6, 3.1), wall_m)
    box_obj("S_WainB", (12, 0.34, 1.3), (ox, 7.55, 0.65), wood_m)
    box_obj("S_WallL", (0.3, 12, 6.2), (ox - 5.8, 2, 3.1), wall_m)
    box_obj("S_WallR", (0.3, 12, 6.2), (ox + 5.8, 2, 3.1), wall_m)
    box_obj("S_Ceil", (12, 12, 0.25), (ox, 2, 6.0), mat_pbr("SCeil", "3c2c20", 0.9))

    # Back shelf full of colorful phone boxes!
    box_obj("S_Shelf", (7.4, 0.7, 3.1), (ox, 7.0, 2.3), wood_m)
    box_colors = ["d64045", "3880c8", "f2b838", "3ba67c", "8a4ec4", "e8eef4"]
    rng = random.Random(42)
    for row in range(3):
        for col in range(9):
            bx = ox - 3.1 + col * 0.78
            bz = 1.45 + row * 0.92
            box_obj(f"PBox_{row}_{col}", (0.56, 0.38, 0.72), (bx, 6.75, bz), mat_pbr(f"PBM_{row}_{col}", rng.choice(box_colors), 0.45))

    # Brass wall clock (high center!)
    card_plane("S_Clock", 1.35, 1.35, (ox, 7.38, 4.75), mat_image("ClockTex", TEX / "clock.png", emit=0.9))

    # Warm Edison pendant lamps
    for lx in (-2.6, 0.0, 2.6):
        cyl_obj(f"S_Cord_{lx}", 0.02, 1.7, (ox + lx, 2.4, 5.15), mat_pbr("Cord", "141418", 0.9))
        cyl_obj(f"S_Shade_{lx}", 0.42, 0.28, (ox + lx, 2.4, 4.25), mat_pbr("BrassShade", "d8a846", 0.32, 0.8))
        add_light(f"S_Lamp_{lx}", "POINT", (ox + lx, 2.4, 3.85), "ffc878", 320, size=0.45)

    # Wide hero billing counter in foreground
    box_obj("S_Counter", (5.8, 1.15, 1.05), (ox, 1.85, 0.525), wood_m)
    box_obj("S_CounterTop", (6.1, 1.35, 0.08), (ox, 1.85, 1.07), mat_pbr("CounterTop", "88542a", 0.38, 0.0, 0.0, 10.0))

    # Hero velvet tray on counter + open bill book + Safe-Kit boxes
    build_velvet_tray("S_HeroTray", (ox, 1.75, 1.11), scale=1.05, with_phone=True, with_card=True)
    # Bill book slightly left, angled toward camera so "Discount: ₹0" reads crisply
    card_plane("S_BillBook", 1.15, 0.80, (ox - 1.55, 1.72, 1.32), mat_image("BillBook", TEX / "bill_book.png", emit=0.68),
               rot=(math.radians(52), 0, 0))
    # Brass service bell
    cyl_obj("S_Bell", 0.14, 0.10, (ox + 1.45, 1.68, 1.16), mat_pbr("Brass", "d9a940", 0.28, 0.85))
    # Safe-Kit accessory boxes on right
    for i, c in enumerate(["26a67c", "2e7ad6", "f2b838"]):
        box_obj(f"SafeKit_{i}", (0.34, 0.22, 0.44), (ox + 1.85 + i * 0.38, 1.95, 1.33), mat_pbr(f"SKM_{i}", c, 0.4))

    add_light("S_Fill", "AREA", (ox, -2.8, 3.6), "ffe4c0", 420, size=4.5, rot=(math.radians(60), 0, 0))


# -----------------------------------------------------------------------------
# STAGE 3: KARAN DIGITAL HUB INTERIOR (FLASHY NEON + LOCKED GLASS)
# -----------------------------------------------------------------------------
def build_karan_interior():
    make_stage("Stage_Karan")
    ox = OX_KARAN
    box_obj("K_Floor", (12, 12, 0.06), (ox, 2, -0.04), mat_pbr("KFloorBase", "121428", 0.35))
    make_floor_plane("K_FloorTile", 12, 12, (ox, 2, 0.005), TEX / "floor_rival.png", repeat=(8, 8), emit=0.22)
    wall_m = mat_pbr("KWall", "14162c", 0.32, 0.2)
    box_obj("K_WallB", (12, 0.3, 6.2), (ox, 7.6, 3.1), wall_m)
    box_obj("K_WallL", (0.3, 12, 6.2), (ox - 5.8, 2, 3.1), wall_m)
    box_obj("K_WallR", (0.3, 12, 6.2), (ox + 5.8, 2, 3.1), wall_m)
    box_obj("K_Ceil", (12, 12, 0.25), (ox, 2, 6.0), mat_pbr("KCeil", "0d0f20", 0.6))

    # Giant discount board on back wall
    card_plane("K_BigSign", 5.8, 2.38, (ox, 7.36, 4.1), mat_image("SignDisc", TEX / "sign_discount.png", emit=1.4))

    # Vertical neon bars
    cyan_m = mat_pbr("NeonCyan", "00ecff", 0.1, 0.0, 14.0)
    pink_m = mat_pbr("NeonPink", "ff38b8", 0.1, 0.0, 14.0)
    for i, nx in enumerate([-4.6, -2.9, 2.9, 4.6]):
        box_obj(f"K_Neon_{i}", (0.12, 0.12, 5.2), (ox + nx, 7.32, 2.6), cyan_m if i % 2 == 0 else pink_m)

    # Gold ring chandeliers
    gold_m = mat_pbr("Brass", "d9a940", 0.28, 0.85)
    for cz, cr in [(4.9, 1.4), (4.5, 0.9)]:
        bpy.ops.mesh.primitive_torus_add(major_radius=cr, minor_radius=0.055, location=(ox, 2.6, cz))
        ring = bpy.context.active_object
        ring.data.materials.append(gold_m)
        # Move into Stage_Karan collection
        for c in list(ring.users_collection):
            c.objects.unlink(ring)
        STAGES["Stage_Karan"].objects.link(ring)

    # Locked glass showcase towers placed behind the front walkway so characters never clip inside
    gm = mat_glass()
    for tx in (-2.0, 0.0, 2.0):
        box_obj(f"K_Ped_{tx}", (1.15, 0.95, 1.05), (ox + tx, 2.85, 0.525), mat_pbr("KPed", "1c1f36", 0.25, 0.4))
        build_phone_3d(f"K_LockedPhone_{tx}", (ox + tx, 2.85, 1.50), scale=1.0)
        box_obj(f"K_GlassCase_{tx}", (1.12, 0.92, 1.25), (ox + tx, 2.85, 1.68), gm)
        for cx_s in (-0.56, 0.56):
            box_obj(f"K_Bar_{tx}_{cx_s}", (0.04, 0.04, 1.26), (ox + tx + cx_s, 2.39, 1.68), gold_m)

    add_light("K_Main", "AREA", (ox, -2.2, 4.2), "8ab4ff", 580, size=5.0, rot=(math.radians(55), 0, 0))
    add_light("K_Pink", "POINT", (ox + 3.2, 3.0, 2.8), "ff48c4", 360, size=0.8)


# -----------------------------------------------------------------------------
# STAGE 4: TINY VELVET & WOOD WORKSHOP
# -----------------------------------------------------------------------------
def build_workshop():
    make_stage("Stage_Shop")
    ox = OX_SHOP
    mint_m = mat_pbr("MintCounter", "5ea68e", 0.55, 0.0, 0.0, 6.0)
    wood_m = mat_pbr("TeakWood", "5c351c", 0.48)
    box_obj("W_Floor", (10, 10, 0.1), (ox, 2, -0.05), mat_pbr("WFloor", "4c4640", 0.7))
    box_obj("W_WallB", (10, 0.3, 5.8), (ox, 6.2, 2.9), mat_pbr("WWall", "e8dfc8", 0.8))
    # Colorful workshop shelves
    pal = ["d64045", "f0b838", "3a80c4", "48a878", "c85898", "e88a38"]
    rng = random.Random(7)
    for row in range(4):
        box_obj(f"W_Plank_{row}", (6.8, 0.5, 0.08), (ox, 5.85, 1.35 + row * 0.95), wood_m)
        for col in range(10):
            box_obj(f"W_Box_{row}_{col}", (0.52, 0.4, 0.72), (ox - 2.9 + col * 0.64, 5.8, 1.75 + row * 0.95),
                    mat_pbr(f"WB_{row}_{col}", rng.choice(pal), 0.5))
    # Counter
    box_obj("W_Counter", (5.8, 1.2, 1.05), (ox, 2.2, 0.525), mint_m)
    box_obj("W_Top", (6.0, 1.35, 0.08), (ox, 2.2, 1.07), wood_m)
    # Stack of 3 velvet trays + ₹600 price tag!
    for i in range(3):
        build_velvet_tray(f"W_Tray_{i}", (ox - 0.55, 2.1, 1.11 + i * 0.16), scale=0.88, with_phone=(i == 2), with_card=False)
    card_plane("W_Tag600", 0.96, 0.64, (ox + 0.08, 1.62, 1.48), mat_image("Card600", TEX / "card_600.png", emit=0.78))
    add_light("W_Warm", "AREA", (ox, -1.8, 4.2), "ffefd2", 520, size=4.5, rot=(math.radians(52), 0, 0))


# -----------------------------------------------------------------------------
# STAGE 5: VISUAL MATHS COUNTER ARENA
# -----------------------------------------------------------------------------
def build_math_arena():
    make_stage("Stage_Math")
    ox = OX_MATH
    box_obj("M_Floor", (12, 12, 0.06), (ox, 2, -0.04), mat_pbr("MFloorBase", "6e482c", 0.7))
    make_floor_plane("M_FloorTile", 12, 12, (ox, 2, 0.005), TEX / "floor_warm.png", repeat=(8, 8), emit=0.22)
    box_obj("M_WallB", (12, 0.3, 6.2), (ox, 7.6, 3.1), mat_pbr("MWall", "c48c4c", 0.8))
    card_plane("M_Clock", 1.35, 1.35, (ox, 7.38, 4.75), mat_image("ClockTex", TEX / "clock.png", emit=0.9))
    wood_m = mat_pbr("TeakWood", "5c351c", 0.48, 0.0, 0.0, 9.0)
    box_obj("M_Counter", (6.8, 1.6, 1.12), (ox, 1.8, 0.56), wood_m)
    box_obj("M_Top", (7.1, 1.8, 0.08), (ox, 1.8, 1.14), mat_pbr("MTop", "88542a", 0.35, 0.0, 0.0, 10.0))

    # Mini crowd row popping up (3 -> 9 buyers!)
    minis = []
    sprites = ["extra_1_idle_happy", "extra_2_idle_smile", "extra_3_walk_smile", "extra_4_idle_happy", "extra_5_walk_happy",
               "rahul_hold_phone_happy", "priya_cheer_happy", "extra_1_idle_happy", "extra_2_idle_smile"]
    for i in range(9):
        mx = ox - 1.9 + i * 0.48
        my = 2.05 + (i % 2) * 0.18
        m = make_char(f"MiniBuyer_{i}", sprites[i], (mx, my, 1.18), height=0.82)
        minis.append(m)

    # Floating brass rod + ₹20,000 card (rich crisp emit for AgX)
    rod = cyl_obj("M_Rod", 0.025, 1.15, (ox, 1.55, 1.7), mat_pbr("Brass", "d9a940", 0.28, 0.85))
    c_20k = card_plane("M_Card20k", 1.48, 0.82, (ox, 1.50, 2.55), mat_image("Card20k", TEX / "card_20k.png", emit=0.72))

    # Cash register + ₹1,80,000/day sales card
    reg = box_obj("M_Reg", (1.28, 0.92, 0.82), (ox - 0.15, 1.65, 1.58), mat_pbr("Brass", "d9a940", 0.28, 0.85))
    c_180k = card_plane("M_Card180k", 1.72, 0.95, (ox, 1.25, 2.48), mat_image("Card180k", TEX / "card_180k.png", emit=0.72))

    # Big cash stack + ₹9,000/day profit card
    bundles = [build_cash_bundle(f"M_Bundle_{k}", (ox - 0.65 + (k % 2) * 0.56, 1.55, 1.18 + (k // 2) * 0.20), scale=1.08) for k in range(6)]
    c_9k = card_plane("M_Card9k", 1.62, 0.90, (ox - 0.35, 1.25, 2.38), mat_image("Card9k", TEX / "card_9k.png", emit=0.72))

    # DAY 30 calendar + ₹2,70,000/month card!
    c_cal = card_plane("M_CardCal", 1.05, 0.82, (ox - 0.92, 1.42, 1.75), mat_image("CardCal", TEX / "card_cal.png", emit=0.72))
    c_270k = card_plane("M_Card270k", 1.78, 0.98, (ox + 0.55, 1.28, 1.98), mat_image("Card270k", TEX / "card_270k.png", emit=0.72))

    # Flying ₹500 notes
    notes = []
    for k in range(6):
        nt = card_plane(f"M_Note_{k}", 0.56, 0.26, (ox - 0.6 + k * 0.26, 1.32, 1.9 + (k % 3) * 0.28),
                        mat_image("Note500", TEX / "note_500.png", emit=0.95))
        notes.append(nt)

    add_light("M_Key", "AREA", (ox, -2.5, 4.4), "ffe8c8", 620, size=5.0, rot=(math.radians(52), 0, 0))
    return minis, rod, c_20k, reg, c_180k, bundles, c_9k, c_cal, c_270k, notes


def f_of(sec: float) -> int:
    return max(1, min(TOTAL_F, int(round(sec * FPS)) + 1))


def main():
    build_street()
    build_suresh_interior()
    build_karan_interior()
    build_workshop()
    math_props = build_math_arena()
    minis, rod, c_20k, reg, c_180k, bundles, c_9k, c_cal, c_270k, notes = math_props

    # Camera setup
    cam_d = B.cameras.new("MainCam")
    cam_d.lens = 30.0
    cam = B.objects.new("MainCam", cam_d)
    S.collection.objects.link(cam)
    S.camera = cam

    def aim_cam(f, pos, target, lens=30.0, const=False):
        cam.location = pos
        direction = Vector(target) - Vector(pos)
        cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        cam_d.lens = lens
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_d.keyframe_insert("lens", frame=f)

    # Timeline beat helper
    def seg(i):
        return f_of(TL[i]["start"]), f_of(TL[i]["end"])

    # Character collection
    make_stage("Characters")

    # Helper to spawn & show a character only during specific beats with gentle bounce
    def actor(name, sprite, loc, f0, f1, height=1.82, bounce=True, talk_speaker=None, alt_sprite=None):
        o = make_char(name, sprite, loc, height=height)
        set_vis(o, f0, f1, True)
        if bounce:
            key_scale(o, f0, 0.85)
            key_scale(o, min(f1, f0 + 5), 1.04)
            key_scale(o, min(f1, f0 + 9), 1.0)
        # Gentle idle living breath + speech bounce!
        for ff in range(f0, f1 + 1, 4):
            amp = MOUTH.get(str(ff), {}).get("a", 0.0) if (talk_speaker and MOUTH.get(str(ff), {}).get("s") == talk_speaker) else 0.0
            dy = 0.015 * math.sin(ff * 0.25) + 0.045 * amp
            rz = 0.03 * math.sin(ff * 0.14)
            key_loc(o, ff, (loc[0], loc[1], loc[2] + dy))
            key_rot(o, ff, (math.radians(90), rz, 0))
        return o

    # Stage shot map (for stage-culling handler!)
    shot_stage = []

    def reg_shot(f0, f1, st_name):
        shot_stage.append((f0, f1, st_name))

    # --- ACT 0: HOOK (Suresh empty -> ₹600 Velvet Tray macro -> 3x flash!) ---
    s0, e0 = seg(0)
    m0 = (s0 + e0) // 2
    reg_shot(1, e0 + 4, "Stage_Suresh")
    aim_cam(1, (OX_SURESH - 0.5, -3.2, 2.25), (OX_SURESH, 1.85, 1.65), 26)
    aim_cam(m0 - 2, (OX_SURESH + 0.05, -1.85, 2.02), (OX_SURESH, 1.78, 1.75), 28)
    aim_cam(e0 + 4, (OX_SURESH, -2.9, 2.25), (OX_SURESH, 1.85, 1.82), 26)
    actor("Suresh_Hook", "suresh_hold_tray_smile", (OX_SURESH + 0.95, 2.65, 0.25), 1, m0 - 2, height=2.22)
    actor("Suresh_HookCash", "suresh_hold_cash_happy", (OX_SURESH + 0.95, 2.65, 0.25), m0 - 1, e0 + 4, height=2.24)
    tag600_h = card_plane("Hook_600", 0.88, 0.58, (OX_SURESH - 0.82, 1.48, 2.48), mat_image("Card600", TEX / "card_600.png", emit=0.72))
    set_vis(tag600_h, m0 - 18, m0 + 6, True)
    card3x_h = card_plane("Hook_3x", 0.96, 0.55, (OX_SURESH + 0.78, 1.52, 2.48), mat_image("Card3x", TEX / "card_3x.png", emit=0.78))
    set_vis(card3x_h, m0 + 2, e0 + 4, True)

    # --- ACT 1: TWO RIVALS WET NIGHT STREET (WIDE so BOTH full signs show!) ---
    s1, e1 = seg(1)
    reg_shot(s1, e1 + 4, "Stage_Street")
    aim_cam(s1, (OX_STREET, -14.2, 4.1), (OX_STREET, 4.2, 2.85), 19)
    aim_cam(e1 + 4, (OX_STREET, -10.8, 3.3), (OX_STREET, 4.2, 2.65), 20)
    actor("St_Suresh", "suresh_idle_smile", (OX_STREET - 3.6, 2.9, 0.2), s1, e1 + 4, height=2.15)
    actor("St_Karan", "karan_idle_smirk", (OX_STREET + 3.6, 2.9, 0.2), s1, e1 + 4, height=2.15)

    # --- ACT 2: KARAN ₹8 LAKH NEON SHOWROOM (Karan cleanly IN FRONT of locked glass!) ---
    s2, e2 = seg(2)
    reg_shot(s2, e2 + 4, "Stage_Karan")
    aim_cam(s2, (OX_KARAN - 0.6, -5.2, 2.35), (OX_KARAN, 3.0, 2.25), 24)
    aim_cam(e2 + 4, (OX_KARAN + 0.3, -4.0, 2.15), (OX_KARAN, 2.8, 2.1), 26)
    actor("K_Flex", "karan_point_mock", (OX_KARAN + 0.35, 1.45, 0.05), s2, e2 + 4, height=2.18, talk_speaker="NARRATOR")

    # --- ACT 3: ₹600 VELVET TRAY WORKSHOP (WIDE so Uncle + Suresh + ₹600 tag all fit!) ---
    s3, e3 = seg(3)
    reg_shot(s3, e3 + 4, "Stage_Shop")
    aim_cam(s3, (OX_SHOP, -4.4, 2.25), (OX_SHOP, 2.2, 1.78), 22)
    aim_cam(e3 + 4, (OX_SHOP + 0.1, -3.2, 2.05), (OX_SHOP, 2.1, 1.68), 24)
    actor("W_Uncle", "uncle_hold_tray_smile", (OX_SHOP + 1.25, 2.95, 0.42), s3, e3 + 4, height=2.25)
    actor("W_Suresh", "suresh_hold_tray_smile", (OX_SHOP - 1.25, 2.95, 0.42), s3, e3 + 4, height=2.25)

    # --- ACT 4 & 5: KARAN MOCKERY -> CALM SURESH ---
    s4, e4 = seg(4)
    s5, e5 = seg(5)
    reg_shot(s4, e5 + 4, "Stage_Suresh")
    aim_cam(s4, (OX_SURESH - 0.3, -4.2, 2.25), (OX_SURESH, 2.4, 1.85), 24)
    aim_cam(e4, (OX_SURESH + 0.4, -3.4, 2.15), (OX_SURESH + 0.3, 2.4, 1.85), 26)
    aim_cam(s5, (OX_SURESH - 0.4, -2.5, 2.05), (OX_SURESH - 0.55, 2.55, 1.88), 30)
    aim_cam(e5 + 4, (OX_SURESH - 0.4, -2.1, 2.05), (OX_SURESH - 0.55, 2.55, 1.88), 32)
    actor("Mock_Karan", "karan_point_talk_open", (OX_SURESH + 1.18, 2.65, 0.18), s4, e5 + 4, height=2.18, talk_speaker="KARAN")
    actor("Mock_Suresh", "suresh_hold_tray_smirk", (OX_SURESH - 0.65, 2.65, 0.18), s4, e5 + 4, height=2.18, talk_speaker="SURESH")
    actor("Mock_Sunita", "sunita_idle_worry", (OX_SURESH - 1.78, 2.9, 0.18), s4, e5 + 4, height=2.05)

    # --- ACT 6 & 7: COUPLE AT KARAN'S LOCKED GLASS -> "ONLINE DEKH LENGE" ---
    s6, e6 = seg(6)
    s7, e7 = seg(7)
    reg_shot(s6, e7 + 4, "Stage_Karan")
    aim_cam(s6, (OX_KARAN - 0.4, -4.6, 2.1), (OX_KARAN, 2.2, 1.8), 25)
    aim_cam(e7 + 4, (OX_KARAN + 0.3, -3.4, 1.98), (OX_KARAN, 1.6, 1.72), 28)
    actor("C_Rahul_K", "rahul_idle_worry", (OX_KARAN - 0.58, 1.35, 0.05), s6, e7 + 4, height=2.02)
    actor("C_Priya_K", "priya_idle_talk_open", (OX_KARAN + 0.58, 1.35, 0.05), s6, e7 + 4, height=1.98, talk_speaker="PRIYA")

    # --- ACT 8 & 9: COUPLE TRIES OPEN TRAY AT SURESH -> BUYS PHONE + SAFE-KIT! ---
    s8, e8 = seg(8)
    s9, e9 = seg(9)
    reg_shot(s8, e9 + 4, "Stage_Suresh")
    aim_cam(s8, (OX_SURESH + 0.1, -3.6, 2.15), (OX_SURESH, 2.1, 1.78), 25)
    aim_cam(e9 + 4, (OX_SURESH - 0.15, -2.8, 2.08), (OX_SURESH, 2.0, 1.8), 27)
    actor("C_Rahul_S", "rahul_hold_phone_happy", (OX_SURESH - 0.62, 2.65, 0.18), s8, e9 + 4, height=2.14, talk_speaker="RAHUL")
    actor("C_Priya_S", "priya_cheer_happy", (OX_SURESH + 0.72, 2.65, 0.18), s8, e9 + 4, height=2.08)
    actor("C_Suresh_S", "suresh_idle_smile", (OX_SURESH - 1.75, 2.95, 0.18), s8, e9 + 4, height=2.12)

    # --- ACT 10: LINE OUTSIDE SURESH'S SHOP! ---
    s10, e10 = seg(10)
    reg_shot(s10, e10 + 4, "Stage_Street")
    aim_cam(s10, (OX_STREET - 3.6, -7.2, 2.8), (OX_STREET - 3.6, 3.0, 1.85), 24)
    aim_cam(e10 + 4, (OX_STREET - 1.8, -6.2, 2.65), (OX_STREET - 2.6, 2.8, 1.85), 24)
    crowd_sp = ["extra_1_idle_happy", "extra_2_idle_smile", "extra_3_walk_smile", "extra_4_idle_happy", "extra_5_walk_happy"]
    for i, sp in enumerate(crowd_sp):
        actor(f"Crowd_{i}", sp, (OX_STREET - 5.4 + i * 0.85, 2.2 + (i % 2) * 0.4, 0.2), s10, e10 + 4, height=1.82)
    actor("Crowd_KaranShock", "karan_idle_shock", (OX_STREET + 2.8, 2.5, 0.2), s10, e10 + 4, height=2.08)

    # --- ACT 11 & 12: BILL BOOK REVEAL ("₹0 DISCOUNT") ---
    s11, e11 = seg(11)
    s12, e12 = seg(12)
    reg_shot(s11, e12 + 4, "Stage_Suresh")
    aim_cam(s11, (OX_SURESH - 0.1, -3.7, 2.2), (OX_SURESH - 0.05, 2.4, 1.8), 25)
    aim_cam(s12, (OX_SURESH - 0.55, -2.5, 2.02), (OX_SURESH - 0.55, 2.15, 1.72), 29)
    aim_cam(e12 + 4, (OX_SURESH + 0.45, -2.8, 2.05), (OX_SURESH + 0.5, 2.35, 1.78), 29)
    actor("Rev_Suresh", "suresh_hold_book_smile", (OX_SURESH - 0.85, 2.65, 0.18), s11, e12 + 4, height=2.18, talk_speaker="SURESH")
    actor("Rev_Karan", "karan_shrug_shock", (OX_SURESH + 0.88, 2.65, 0.18), s11, e12 + 4, height=2.18, talk_speaker="KARAN")

    # --- ACT 13: ENDOWMENT EFFECT ANALOGY (HERO CLOSE-UP) ---
    s13, e13 = seg(13)
    reg_shot(s13, e13 + 4, "Stage_Suresh")
    aim_cam(s13, (OX_SURESH, -2.6, 2.05), (OX_SURESH, 1.85, 1.75), 29)
    aim_cam(e13 + 4, (OX_SURESH + 0.2, -3.4, 2.18), (OX_SURESH, 2.05, 1.82), 26)
    actor("Eff_Rahul", "rahul_hold_phone_happy", (OX_SURESH + 0.88, 2.55, 0.18), s13, e13 + 4, height=2.15)
    actor("Eff_Suresh", "suresh_hold_tray_smile", (OX_SURESH - 0.92, 2.55, 0.18), s13, e13 + 4, height=2.15)

    # --- ACT 14: MATHS PART 1 (3 -> 9 BUYERS, ₹20,000, ₹1,80,000/day!) ---
    s14, e14 = seg(14)
    m14 = (s14 + e14) // 2
    reg_shot(s14, e14 + 2, "Stage_Math")
    aim_cam(s14, (OX_MATH, -4.4, 2.45), (OX_MATH, 1.8, 1.98), 24)
    aim_cam(m14, (OX_MATH, -3.8, 2.38), (OX_MATH, 1.7, 2.02), 26)
    aim_cam(e14 + 2, (OX_MATH + 0.15, -4.0, 2.42), (OX_MATH, 1.6, 2.04), 26)
    actor("M_Suresh1", "suresh_idle_smile", (OX_MATH + 1.55, 2.95, 0.58), s14, e14 + 2, height=2.25)
    for i, mm in enumerate(minis):
        show_f = s14 + (0 if i < 3 else 18 + (i - 3) * 5)
        set_vis(mm, show_f, m14 + 14, True)
        key_scale(mm, show_f, 0.05)
        key_scale(mm, min(m14 + 14, show_f + 6), 1.0)
    set_vis(rod, s14 + 32, m14 + 14, True)
    set_vis(c_20k, s14 + 32, m14 + 14, True)
    set_vis(reg, m14 + 6, e14 + 2, True)
    set_vis(c_180k, m14 + 12, e14 + 2, True)

    # --- ACT 15: MATHS PART 2 (₹9,000/DAY -> ₹2,70,000/MONTH!) ---
    s15, e15 = seg(15)
    m15 = (s15 + e15) // 2
    reg_shot(s15, e15 + 4, "Stage_Math")
    aim_cam(s15, (OX_MATH, -4.1, 2.38), (OX_MATH, 1.6, 2.05), 25)
    aim_cam(e15 + 4, (OX_MATH, -4.5, 2.45), (OX_MATH, 1.6, 2.1), 24)
    actor("M_Suresh2", "suresh_cheer_happy", (OX_MATH + 1.55, 2.95, 0.62), s15, e15 + 4, height=2.28)
    for k, b in enumerate(bundles):
        set_vis(b, s15 + k * 4, e15 + 4, True)
    set_vis(c_9k, s15 + 10, m15 + 12, True)
    set_vis(c_cal, m15 + 6, e15 + 4, True)
    set_vis(c_270k, m15 + 10, e15 + 4, True)
    for k, nt in enumerate(notes):
        set_vis(nt, s15 + 6 + k * 4, e15 + 4, True)
        key_loc(nt, s15 + 6 + k * 4, (OX_MATH - 0.7 + k * 0.28, 1.32, 1.45))
        key_loc(nt, e15, (OX_MATH - 0.8 + k * 0.34, 1.32, 2.85 + (k % 2) * 0.3))

    # --- ACT 16: ONE MONTH LATER CALLBACK ---
    s16, e16 = seg(16)
    m16 = (s16 + e16) // 2
    reg_shot(s16, TOTAL_F, "Stage_Street")
    aim_cam(s16, (OX_STREET, -12.8, 3.8), (OX_STREET, 3.8, 2.55), 20)
    aim_cam(m16, (OX_STREET - 0.6, -7.2, 2.55), (OX_STREET - 0.2, 2.8, 1.85), 24)
    aim_cam(TOTAL_F, (OX_STREET, -6.4, 2.45), (OX_STREET, 2.8, 1.85), 25)
    actor("End_Suresh", "suresh_hold_tray_smile", (OX_STREET - 1.1, 2.8, 0.2), s16, TOTAL_F, height=2.12)
    actor("End_Karan", "karan_hold_tray_smile", (OX_STREET + 1.1, 2.8, 0.2), s16, TOTAL_F, height=2.12)
    actor("End_Sunita", "sunita_idle_happy", (OX_STREET - 2.35, 3.0, 0.2), s16, TOTAL_F, height=2.02)
    for i, sp in enumerate(["extra_1_idle_happy", "extra_2_idle_smile", "extra_4_idle_happy"]):
        actor(f"End_C_{i}", sp, (OX_STREET - 4.4 + i * 0.85, 3.6, 0.2), s16, TOTAL_F, height=1.78)

    # Constant interpolation on camera cuts between distinct acts
    # (Leave smooth glides inside each act!)
    # Save editable .blend and configure fast stage-culling handler
    blend_path = HERE / "Electronics-600.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"Saved {blend_path} | Total frames: {TOTAL_F} ({META['duration']}s @ {FPS}fps)")

    # Write shot stage table for fast rendering script
    (HERE / "shots.json").write_text(json.dumps(shot_stage, indent=2))


if __name__ == "__main__":
    main()
