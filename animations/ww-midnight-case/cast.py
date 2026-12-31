"""Build 4 photorealistic MediaPipe-fitted 3D Blender characters with lip-sync, blinks, hair, and articulated arms."""
import json
import math
import random
from math import cos, pi, sin
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Vector as V

import studio as S

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
TEX = ASSETS / "tex"

verts = np.array([[float(x) for x in l.split()[1:]] for l in open(ASSETS / "canonical.obj") if l.startswith("v ")])
faces = [[int(x.split("/")[0]) - 1 for x in l.split()[1:]] for l in open(ASSETS / "canonical.obj") if l.startswith("f ")]
samples = np.array(json.load(open(ASSETS / "points.json")))

outline = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377,
           152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
Ltop = [33, 246, 161, 160, 159, 158, 157, 173, 133]
Lbottom = [33, 7, 163, 144, 145, 153, 154, 155, 133]
Rtop = [362, 398, 384, 385, 386, 387, 388, 466, 263]
Rbottom = [362, 382, 381, 380, 374, 373, 390, 249, 263]
mt = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]
mb = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]

samples[3]=np.array(json.load(open("points.json")))[0]
woman=S.B.images.load(str(ROOT/"Family.png"))
sheet_img = S.B.images.load(str((ASSETS / "cast_sheet.png").resolve()))


def skin_mat(idx: int, skin_tone=(0.78, 0.72, 0.69)):
    m = S.B.materials.new(f"Dermis_{idx}")
    m.use_nodes = True
    n = m.node_tree.nodes
    ln = m.node_tree.links.new
    bs = n["Principled BSDF"].inputs
    tx = n.new("ShaderNodeTexImage")
    tx.image = woman if idx==3 else sheet_img
    tx.interpolation = "Cubic"
    c = n.new("ShaderNodeMixRGB")
    c.blend_type = "MULTIPLY"
    c.inputs[0].default_value = 0.85
    c.inputs[2].default_value = (*skin_tone, 1.0)
    ln(tx.outputs[0], c.inputs[1])
    ln(c.outputs[0], bs["Base Color"])
    ln(c.outputs[0], bs["Emission Color"])
    bs["Emission Strength"].default_value = 0.14
    bs["Subsurface Weight"].default_value = 0.09
    bs["Subsurface Scale"].default_value = 0.0025
    bs["Specular IOR Level"].default_value = 0.28
    bs["Roughness"].default_value = 0.50

    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 760
    noise.inputs["Detail"].default_value = 4
    ln(n.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs[0])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.00014
    ln(noise.outputs[0], bump.inputs["Height"])
    ln(bump.outputs[0], bs["Normal"])
    return m


def simple_mat(name, col, rough=0.5, emit=0.0):
    m = S.B.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"].inputs
    bs["Base Color"].default_value = (*col, 1.0)
    bs["Roughness"].default_value = rough
    if emit:
        bs["Emission Color"].default_value = (*col, 1.0)
        bs["Emission Strength"].default_value = emit
    return m


def key_sk(k, f, val):
    k.value = float(val)
    k.keyframe_insert(data_path="value", frame=f)


def build_head(idx: int, name: str, parent_empty, env_vals, smile_tracks, brow_tracks, blink_offset=0, skin_col=(0.45, 0.28, 0.20)):
    head = S.pivot(f"{name}_head", (0, -0.02, 1.56), parent_empty)
    sample = samples[idx]
    p = sample[:468].copy()
    cx = sample[[468, 473], 0].mean()
    cy = sample[[468, 473], 1].mean()
    width = max(0.01, sample[454, 0] - sample[234, 0])
    jaw_h = max(0.01, p[152, 1] - cy)

    x = (p[:, 0] - cx) * 0.236 / width
    z = 0.009 + (cy - p[:, 1]) * 0.157 / jaw_h
    depth = (p[:, 2] - np.mean(p[[466, 33, 263], 2])) * 0.334 - 0.108
    y = 0.77 * depth + 0.23 * (-0.049 - verts[:, 2] * 0.017)
    y += 0.008 * np.exp(-((z + 0.037) / 0.033) ** 2 - (x / 0.021) ** 2)
    y -= 0.005 * np.exp(-((z + 0.075) / 0.075) ** 2)
    P = np.c_[x, y, z]
    P[:, 1] += np.maximum(0, (np.abs(x) - 0.081) / 0.039) ** 2 * 0.016

    base = list(P)
    uv = list(p[:, :2])
    F = list(faces)
    for u in [0.25, 0.5, 0.75, 1.0]:
        for k in outline:
            X, Y, Z = P[k]
            if Z > 0.019:
                base.append((X * (1 + 0.079 * u), Y + 0.049 * u, Z + 0.056 * u * (max(0, 1 - (X / 0.126) ** 2) ** 0.54)))
                uv.append((p[k, 0] + (p[k, 0] - cx) * 0.046 * u, max(0.049, p[k, 1] - 0.118 * u * (max(0, 1 - (X / 0.126) ** 2) ** 0.54))))
            else:
                base.append((X * (1 - 0.06 * u), Y + 0.06 * u, Z + 0.009 * u * u))
                uv.append((p[k, 0] + 0.006 * u * np.sign(X), p[k, 1] - 0.005 * u))
    for k in outline:
        X, Y, Z = P[k]
        base.append((X * 0.89, 0.079, Z * 0.896 + 0.036))
        uv.append((p[k, 0], p[k, 1]))
    for k in outline:
        X, Y, Z = P[k]
        base.append((X * 0.59, 0.12, Z * 0.628 + 0.037))
        uv.append((p[k, 0], p[k, 1]))
    for j in range(6):
        for k in range(36):
            a, b = (outline[k], outline[(k + 1) % 36]) if j == 0 else (468 + 36 * (j - 1) + k, 468 + 36 * (j - 1) + (k + 1) % 36)
            c = 468 + 36 * j + k
            d = 468 + 36 * j + (k + 1) % 36
            F.append([a, b, d, c])
    base.append((0, 0.133, 0.047))
    uv.append((cx, cy))
    for k in range(36):
        F.append([648 + k, 648 + (k + 1) % 36, 684])

    P = np.array(base)
    U = np.array(uv)
    msh = S.B.meshes.new(f"{name}_face_mesh")
    msh.from_pydata(P.tolist(), [], F)
    msh.update()
    obj = S.obj(msh, (0, 0, 0), head, name=f"{name}_skin")
    msh.materials.append(skin_mat(idx))
    msh.materials.append(simple_mat(f"{name}_cavity", (0.048, 0.008, 0.008)))
    msh.materials.append(simple_mat(f"{name}_teeth", (0.72, 0.65, 0.55), 0.35, 0.08))
    is_sharma = (idx == 0)
    skull_col = (0.14, 0.13, 0.12) if is_sharma else (0.022, 0.016, 0.013)
    msh.materials.append(simple_mat(f"{name}_skull_hair", skull_col, 0.85))

    uvlay = msh.uv_layers.new(name="PortraitUV")
    n_face_polys = len(faces)
    for p_idx, poly in enumerate(msh.polygons):
        poly.use_smooth = True
        if p_idx >= n_face_polys + 36:
            poly.material_index = 3
        elif set(poly.vertices).issubset(set(mt + mb)):
            poly.material_index = 1
        for li in poly.loop_indices:
            a, b = U[msh.loops[li].vertex_index]
            uvlay.data[li].uv = ((a + (idx%2 if idx!=3 else 0))/2,1-(b+(idx//2 if idx!=3 else 0))/2)

    sub = obj.modifiers.new("FacialSubsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1

    obj.shape_key_add(name="Neutral")

    def morph(sk_name, Varr):
        k = obj.shape_key_add(name=sk_name)
        k.data.foreach_set("co", Varr.astype("f").ravel())
        return k

    px, py, pz = P.T

    def g(x0, z0, dx, dz):
        return np.exp(-((np.abs(px) - x0) / dx) ** 2 - ((pz - z0) / dz) ** 2) * np.clip((0.03 - py) * 12, 0, 1)

    q = P.copy()
    q[:, 2] += 0.011 * g(0.046, -0.086, 0.031, 0.038) + 0.004 * g(0.072, -0.029, 0.037, 0.04) - 0.003 * g(0, -0.113, 0.021, 0.025)
    q[:, 0] += 0.007 * np.sign(px) * g(0.046, -0.086, 0.031, 0.042)
    q[:, 1] -= 0.004 * g(0.06, -0.032, 0.027, 0.045)
    q[mb[1:-1], 2] -= 0.0035
    smile_sk = morph("Smile", q)

    q = P.copy()
    w = g(0, -0.117, 0.067, 0.045)
    q[:, 2] -= 0.014 * w
    q[:, 1] += 0.004 * w
    for ii in mb[1:-1]:
        q[ii, 2] = P[ii, 2] - 0.013 * max(0, 1 - (px[ii] / 0.047) ** 2)
    for ii in mt[1:-1]:
        q[ii, 2] = P[ii, 2] + 0.0025 * max(0, 1 - (px[ii] / 0.047) ** 2)
    speak_sk = morph("Speak", q)

    q = P.copy()
    for top, bottom in [(Ltop, Lbottom), (Rtop, Rbottom)]:
        for t, b in zip(top[1:-1], bottom[1:-1]):
            q[t, 2] = q[b, 2] = 0.72 * P[b, 2] + 0.28 * P[t, 2]
            q[t, 1] = q[b, 1] = min(P[t, 1], P[b, 1]) - 0.0005
    blink_sk = morph("Blink", q)

    q = P.copy()
    q[:, 2] += 0.0085 * g(0.055, 0.042, 0.041, 0.017)
    brow_sk = morph("Brow", q)

    for tag in ['Round','Spread','Seal','Frown','Arch','Look','Down','Sneer','Squint']:
        q=P.copy()
        mask=g(0,-.085,.056,.026)
        if tag=='Round':q[:,0]-=.43*px*mask;q[:,1]-=.009*mask
        if tag=='Spread':q[:,0]+=.18*px*mask;q[:,2]+=.003*mask
        if tag=='Seal':
            for a,b in zip(mt[1:-1],mb[1:-1]):
                q[a,2]=q[b,2]=.5*(pz[a]+pz[b])
            q[:,1]-=.002*mask
        if tag=='Frown':q[:,2]-=.011*g(.024,.045,.029,.026);q[:,0]-=.1*px*g(.026,.045,.022,.025)
        if tag=='Arch':q[:,2]+=.013*g(.05,.044,.037,.021)*(px>0)
        if tag=='Sneer':q[:,2]+=.009*g(.04,-.081,.023,.025)*(px<0)
        if tag in ['Look','Down','Squint']:
            for upper,lower in [(Ltop,Lbottom),(Rtop,Rbottom)]:
                for k in range(1,8):
                    for v in (upper[k],lower[k]):
                        if tag=='Look':q[v,0]+=.0056*sin(pi*k/8)
                        if tag=='Down':q[v,2]-=.004*sin(pi*k/8)
                    if tag=='Squint':q[lower[k],2]+=.005*sin(pi*k/8)
        sk=morph(tag,q)
        if tag=='Look':sk.slider_min=-1
    speak_sk.slider_max=1.55
    head.location.z=1.602
    head.scale=(.82,.86,.86) if idx!=3 else (.79,.81,.82)
    tooth=S.pivot(name+'_teeth',tuple(P[13]),head)
    for t in [-2.5,-1.5,-.5,.5,1.5,2.5]:
        S.box((t*.008,.00051*t*t-.001,-.0015),(.00796,.0028,.0055-abs(t)*.0005),msh.materials[2],.0009,tooth,(0,0,.105*t))
    if idx==3:
        locks=S.paint('Black silk','140f10',.49)
        S.oval((0,.115,.015),(.132,.107,.162),locks,head)
        S.oval((0,.229,-.012),(.103,.085,.103),locks,head)
        for side in [-1,1]:
            S.ring((side*.129,-.012,-.055),.014,.0027,S.paint('Gold','dea63d',.25,.5),head,S.X)
    # Hair
    # 3D Groomed Hair Strands + Ears
    skin_neck = S.paint(f"{name}_neck_skin", "8c563a" if idx < 2 else "9e6445", 0.52)
    for side in (-1, 1):
        S.oval((side * 0.118, 0.015, -0.008), (0.020, 0.016, 0.036), skin_neck, head, (0, 0.18 * side, 0))

    # Hair strands anchored directly onto cranial surface (no protruding sphere cap!)
    rng = random.Random(402 + idx)
    hair_cols = (
        ((0.026, 0.019, 0.013), (0.09, 0.085, 0.07), (0.04, 0.04, 0.04)) if is_sharma
        else ((0.020, 0.014, 0.012), (0.042, 0.028, 0.020), (0.010, 0.008, 0.008))
    )
    n_strands = 720 if is_sharma else 1140
    for j in range(3):
        curves = S.B.curves.new(f"{name}_groom_{j}", "CURVE")
        curves.dimensions = "3D"
        curves.resolution_u = 3
        curves.bevel_depth = 0.00136
        curves.bevel_resolution = 0
        curves.materials.append(simple_mat(f"{name}_hair_{j}", hair_cols[j], 0.84))
        groom = S.obj(curves, (0, 0, 0), head, name=f"{name}_hair_obj_{j}")
        for strand in range(n_strands // 3):
            side = rng.choice([-1, 1])
            if is_sharma:
                u = rng.uniform(0.0, 0.116)
                v = max(0.0, 1.0 - (u / 0.12) ** 2)
                z_front = 0.061 + 0.040 * v + rng.uniform(-0.006, 0.006)
                y_front = -0.125 + 0.068 * (u / 0.118) ** 2
                pts = [
                    (side * u, y_front, z_front, 0.10),
                    (side * (u * 0.94) + 0.006, y_front + 0.020, z_front + 0.042 + rng.uniform(-0.006, 0.006), 0.95),
                    (side * (u * 0.90) + 0.008, 0.015, 0.168 - u * u * 2.2 + rng.uniform(-0.008, 0.008), 1.05),
                    (side * (u * 0.85), 0.092, 0.115 - u * u * 1.4, 0.85),
                    (side * (u * 0.72), 0.124, 0.016, 0.04),
                ]
            else:
                u = rng.uniform(0.001, 0.114)
                v = max(0.0, 1.0 - (u / 0.12) ** 2)
                z0 = 0.054 + 0.038 * v + 0.005 * sin(u * 38.0) + rng.uniform(-0.006, 0.006)
                y0 = -0.130 + 0.066 * (u / 0.117) ** 2
                if strand % 3 == 1:
                    za = rng.uniform(0.015, 0.105)
                    pts = [
                        (side * 0.102, -0.055, za, 0.10),
                        (side * 0.122, -0.022, za + 0.014, 0.95),
                        (side * 0.128, 0.024, za + 0.004, 1.05),
                        (side * 0.116, 0.074, za - 0.015, 0.90),
                        (side * 0.074, 0.114, za - 0.038, 0.05),
                    ]
                else:
                    pts = [
                        (side * u, y0, z0, 0.10),
                        (side * u * 0.94 + (0.039 if idx==2 else -0.016), y0 + 0.020, z0 + 0.044, 1.08),
                        (side * u * 0.90 + 0.010, 0.012, (0.186 if idx==2 else .155) - u * u * 1.9 + rng.uniform(-0.008, 0.008), 1.18),
                        (side * u * 0.86, 0.090, 0.118 - u * u * 1.4, 0.92),
                        (side * u * 0.72, 0.124, 0.018, 0.05),
                    ]
            spl = curves.splines.new("NURBS")
            spl.points.add(4)
            spl.order_u = 4
            spl.use_endpoint_u = True
            for pt, (xx, yy, zz, rr) in zip(spl.points, pts):
                pt.co = (xx + rng.uniform(-0.0025, 0.0025), yy + rng.uniform(-0.0025, 0.0025), zz, 1.0)
                pt.radius = rr

    # Sharma Ji 3D round wire-frame spectacles (clear of cheeks/nosebridge)
    if is_sharma:
        frame_mat = S.paint("SpecFrame", "24201e", 0.22, 0.88)
        for a in (-1, 1):
            sp = S.ring((a * 0.048, -0.140, 0.010), 0.031, 0.0017, frame_mat, head, S.X, n=36)
            sp.scale.y = 0.89
            S.line([(a * 0.068, -0.138, 0.012), (a * 0.104, -0.090, 0.016), (a * 0.118, 0.012, 0.024)], 0.0017, frame_mat, head)
        S.line([(-0.018, -0.141, 0.012), (0.0, -0.146, 0.016), (0.018, -0.141, 0.012)], 0.0017, frame_mat, head)

    return head, skin_neck


def build_body(name: str, torso_mat, shirt_mat, pants_mat, skin_mat_body, loc=(0, 0, 0), rot_z=0.0, tie=False, vest=False, khaki=False):
    actor = S.pivot(name, loc, rot=(0, 0, rot_z))
    # Neck
    S.lathe([(0.082, 1.33), (0.058, 1.40), (0.062, 1.48), (0.060, 1.54)], skin_mat_body, p=actor)
    # Shirt collar
    S.lathe([(0.088, 1.36), (.099,1.422),(.078,1.447),(.054,1.442),(.052,1.368)], shirt_mat, p=actor, closed=True)
    # Torso
    rows = [(0.23, 0.56, 0.16), (0.20, 0.84, 0.145), (0.195, 1.08, 0.14), (0.225, 1.22, 0.155), (0.242, 1.32, 0.14), (0.215, 1.38, 0.12), (0.088, 1.397, 0.092)]
    S.lathe(rows, torso_mat, p=actor, n=48)
    # Folded shirt collar and lapels
    def panel(pts,m):
        mesh=S.B.meshes.new('Tailoring');mesh.from_pydata(pts,[],[list(range(len(pts)))])
        mesh.materials.append(m);tail=S.obj(mesh,(0,0,0),actor)
        mod=tail.modifiers.new('Cloth thickness','SOLIDIFY');mod.thickness=.003
        mod=tail.modifiers.new('Trim','BEVEL');mod.width=.002;mod.segments=2
    if vest or tie:
        panel([(-.109,-.121,1.411),(.109,-.121,1.411),(0,-.168,1.192)],shirt_mat)
    if khaki or vest or tie:
        for side in [-1,1]:
            panel([(side*.076,-.055,1.435),(side*.127,-.115,1.392),(side*.073,-.156,1.315),(0,-.144,1.397)],shirt_mat)
            if tie:
                panel([(side*.115,-.121,1.4),(side*.178,-.13,1.324),(side*.125,-.164,1.311),(side*.151,-.165,1.28),(0,-.19,1.114)],S.paint('Lapel','383b43',.61))
    # Trousers
    S.lathe([(0.22, 0.44, 0.16), (0.20, 0.80, 0.15)], pants_mat, p=actor, n=32)
    for a in (-1, 1):
        S.cyl((a * 0.105, 0, 0.25), 0.085, 0.48, pants_mat, actor)

    if vest:
        # Clean gold vest buttons + yellow pocket pen (white shirt collar sits neatly at neck!)
        gold = S.paint("VestButton", "d8a236", 0.25, 0.85)
        for j in range(4):
            S.cyl((0, -0.148, 1.24 - j * 0.095), 0.010, 0.008, gold, actor, S.X)
        S.cyl((0.10, -0.152, 1.28), 0.006, 0.075, S.paint("YellowPen", "f2c22e", 0.25), actor)

    if tie:
        tie_mat = S.paint("NavyTie", "162238", 0.42)

        S.box((0, -0.18, 1.26), (0.039, 0.012, 0.205), tie_mat, 0.005, actor)
        S.box((0,-.164,1.362),(.044,.022,.052),tie_mat,.008,actor)
        badge_mat = S.image_mat("VendorTag", TEX / "manager.png", emit=0.15, rough=0.35)
        S.textured_quad("VendorBadge", 0.10, 0.032, badge_mat, (0.148, -0.176, 1.245), actor)

    if khaki:
        # Police uniform details: shoulder tabs, buttons, Inspector tag, Sculta shield badge
        tab_mat = S.paint("PoliceTab", "8c1d24", 0.45)
        brass = S.paint("KhakiBrass", "e2ad42", 0.24, 0.85)
        for a in (-1, 1):
            S.box((a * 0.165, 0.0, 1.40), (0.09, 0.042, 0.016), tab_mat, 0.004, actor, (0, -a * 0.18, 0))
            S.box((a * 0.105, -0.152, 1.23), (0.085, 0.016, 0.095), torso_mat, 0.005, actor)
        for j in range(4):
            S.cyl((0, -0.148, 1.31 - j * 0.095), 0.009, 0.008, brass, actor, S.X)
        tag_mat = S.image_mat("InspectorTag", TEX / "tag_inspector.png", emit=0.12, rough=0.35)
        S.textured_quad("InspectorBadgePlate", 0.11, 0.035, tag_mat, (-0.11, -0.163, 1.29), actor)
        # Import Sculta watertight shield badge onto Inspector's left pocket!
        bpy.ops.wm.obj_import(filepath=str((ASSETS / "badge.obj").resolve()), forward_axis='Y', up_axis='Z')
        badge_obj = bpy.context.selected_objects[0]
        badge_obj.parent = actor
        badge_obj.location = (0.105, -0.164, 1.29)
        badge_obj.scale = (0.95, 0.95, 0.95)
        badge_obj.data.materials.clear()
        badge_obj.data.materials.append(brass)

    # Articulated arms + 5-finger hands
    sleeve_mat = shirt_mat if vest else torso_mat
    cuff_mat = shirt_mat if vest else (torso_mat if khaki else (torso_mat if not tie else torso_mat))
    arms = {}
    for a in (-1, 1):
        side = "L" if a < 0 else "R"
        x = 0.215 * a
        z = 1.32
        S.oval((x * 0.92, 0, z), (0.086, 0.088, 0.082), sleeve_mat, actor)
        arm = S.pivot(f"{name}_arm_{side}", (x, 0, z), actor)
        S.lathe([(0.058, -0.28), (0.068, -0.24), (0.072, -0.16), (0.076, -0.06), (0.075, 0.0)], sleeve_mat, p=arm, n=24)
        fore = S.pivot(f"{name}_fore_{side}", (0, 0, -0.28), arm)
        fore_m = skin_mat_body if (not tie and not vest and not khaki) else cuff_mat
        S.lathe([(0.038, -0.27), (0.044, -0.18), (0.052, -0.07), (0.056, 0.02)], fore_m, p=fore, n=24)
        S.oval((0, 0, 0), 0.052, fore_m, fore)
        S.oval((0,0,-.259),(.034,.035,.049),skin_mat_body,fore)
        S.cyl((0,0,-.261),.038,.016,fore_m,fore)
        hand = S.pivot(f"{name}_hand_{side}", (0, 0, -0.265), fore)
        S.oval((0, 0, -0.032), (0.042, 0.025, 0.052), skin_mat_body, hand)
        for fi in range(4):
            u = (fi - 1.5) * 0.019
            ll = [0.118, 0.132, 0.126, 0.110][fi]
            S.line([(u, 0, -0.058), (u * 1.09, -0.006, -0.084), (u * 1.21, -0.030, -ll)], 0.009, skin_mat_body, hand, [1.0, 0.85, 0.55])
            S.oval((u * 1.21, -0.030, -ll), 0.0075, skin_mat_body, hand, n=12)
        S.line([(-a * 0.026, 0.004, -0.020), (-a * 0.046, -0.014, -0.046), (-a * 0.052, -0.026, -0.064)], 0.010, skin_mat_body, hand, [1.0, 0.85, 0.6])
        S.oval((-a * 0.052, -0.026, -0.064), 0.008, skin_mat_body, hand, n=12)
        arms[side] = (arm, fore, hand)

    return actor, arms


