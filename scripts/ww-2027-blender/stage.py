"""Build the 3 Blender 5.3.1 EEVEE stages: Melting Money Hook, Police Station, and 2027 Fireworks Finale."""
import math
import random
from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Vector as V

import studio as S

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
TEX = ASSETS / "tex"


def build_hook_stage():
    """Stage A (y = -25): Dramatic spotlight on red Sculta stopwatch + melting ₹500 cash stack."""
    S.stage("01_HookStage")
    base = S.pivot("HookRoot", (0, -25.0, 0))
    F_END = S.s.frame_end

    slate = S.paint("HookSlate", "161c26", 0.32, 0.15, tex=12, contrast=0.3)
    S.box((0, 0, -0.05), (4.0, 4.0, 0.10), slate, 0.02, base)

    # Sculta red stopwatch (upright facing -Y camera!)
    bpy.ops.wm.obj_import(filepath=str((ASSETS / "stopwatch.obj").resolve()), forward_axis='Y', up_axis='Z')
    watch = bpy.context.selected_objects[0]
    watch.parent = base
    watch.location = (0, 0.08, 0.27)
    watch.scale = (1.35, 1.35, 1.35)
    red_enamel = S.paint("WatchRed", "c4181e", 0.20, 0.45)
    watch.data.materials.clear()
    watch.data.materials.append(red_enamel)

    # Circular clock dial disk cleanly inside bezel + ticking red second hand
    dial_mat = S.image_mat("ClockDial", TEX / "clock_dial.png", emit=0.28, rough=0.45)
    S.cyl((0, 0.046, 0.27), 0.168, 0.008, S.paint("DialBack", "f4f2ec", 0.3), base, S.X, n=48)
    # Circular UV-mapped disk for dial face
    bm_d = bpy.data.meshes.new("DialDisk")
    n_seg = 48
    dv = [(0.0, 0.0, 0.0)] + [(0.164 * cos(2 * pi * i / n_seg), 0.0, 0.164 * sin(2 * pi * i / n_seg)) for i in range(n_seg)]
    df = [(0, 1 + i, 1 + (i + 1) % n_seg) for i in range(n_seg)]
    bm_d.from_pydata(dv, [], df)
    bm_d.materials.append(dial_mat)
    uv_d = bm_d.uv_layers.new(name="UVMap")
    for poly in bm_d.polygons:
        for li in poly.loop_indices:
            vx, _, vz = dv[bm_d.loops[li].vertex_index]
            uv_d.data[li].uv = (0.5 + vx / 0.328, 0.5 + vz / 0.328)
    S.obj(bm_d, (0, 0.040, 0.27), base, name="DialFace")

    # Ticking red second hand aiming up to 12:00 over frames 1..155
    hand_piv = S.pivot("SecondHandPivot", (0, 0.033, 0.27), base)
    S.box((0, 0, 0.055), (0.010, 0.005, 0.125), S.paint("HandRed", "d41418", 0.25, emit=0.35), 0.002, hand_piv)
    S.cyl((0, 0, 0), 0.014, 0.012, S.paint("PinBrass", "e8b848", 0.2, 0.85), hand_piv, S.X)
    S.pin(hand_piv, [(1, (0, 0, 1.15)), (40, (0, 0, 0.65)), (85, (0, 0, 0.12)), (140, (0, 0, 0.0))], prop="rotation_euler")

    # Horizontal stack of Rs.500 notes melting into glowing green puddle
    note_mat = S.image_mat("Note500", TEX / "note500.png", emit=0.06, rough=0.65)
    paper_edge = S.paint("NoteEdge", "b8c4a6", 0.72, tex=40)
    stack = S.pivot("CashStack", (0.02, -0.14, 0.0), base)
    for k in range(14):
        z = 0.006 + k * 0.0075
        S.box((0, 0, z), (0.20, 0.10, 0.0065), paper_edge, 0.001, stack, (0, 0, (k % 3 - 1) * 0.018))
    S.textured_quad("TopNote", 0.195, 0.095, note_mat, (0, 0, 0.110), stack, (-pi / 2, 0, 0))
    S.pin(stack, [(1, (1, 1, 1.05)), (86, (1, 1, 0.65)), (150, (1, 1, 0.45))])

    # Glowing emerald melting puddle
    puddle_mat = S.paint("MeltPuddle", "1eb85c", 0.12, 0.05, emit=0.45)
    puddle = S.cyl((0.0, -0.14, 0.003), 0.18, 0.006, puddle_mat, base, n=36)
    S.pin(puddle, [(1, (0.14, 0.12, 0.006)), (45, (0.24, 0.18, 0.006)), (86, (0.32, 0.24, 0.006))])

    # Hook lighting
    S.lamp((0.0, -26.4, 1.6), (0, -25.0, 0.25), 95, "ffeedd", 0.65, shadow=True)
    S.lamp((-1.2, -24.2, 1.2), (0, -25.0, 0.25), 45, "68b8ff", 0.55)
    S.lamp((1.2, -24.4, 1.1), (0, -25.0, 0.20), 40, "ff9e58", 0.50)


def build_police_station():
    """Stage B (y = 0): Authentic Indian Thana interior + desk + chalkboard + corkboard + fire buckets + fan + laptop."""
    S.stage("02_PoliceStation")
    F_END = S.s.frame_end

    # Materials
    floor_m = S.weather(S.paint("ThanaFloor", "b8a890", 0.55), 8, 60, 0.22, [(0.2, "7c6e58"), (0.55, "b8a890"), (0.85, "cfc2aa")])
    wall_cream = S.weather(S.paint("WallCream", "dfd6be", 0.72), 6, 90, 0.18, [(0.2, "c2b89e"), (0.6, "dfd6be"), (0.9, "ebe4d0")])
    wall_green = S.weather(S.paint("WallMint", "5c8c72", 0.66), 7, 85, 0.20, [(0.2, "3e6852"), (0.6, "5c8c72"), (0.85, "75a488")])
    wood_dark = S.weather(S.paint("TeakDesk", "5c301c", 0.44), 4, 80, 0.20, [(0.2, "381a0e"), (0.6, "5c301c"), (0.85, "7c482c")], axis=(1, 8, 2))
    baize = S.paint("DeskBaize", "1d5c42", 0.78, tex=90, contrast=0.25)
    brass = S.paint("StationBrass", "d9a13b", 0.26, 0.85)
    steel = S.paint("CupboardSteel", "66757d", 0.42, 0.65)
    red_bucket = S.paint("FireBucketRed", "bd1e24", 0.35, 0.25)
    door_green = S.paint("DoorGreen", "4a7860", 0.52, tex=35)

    # Room shell (6.2m x 6.0m x 3.2m)
    S.box((0, 0, -0.05), (6.4, 6.2, 0.10), floor_m)
    S.box((0, 0, 3.15), (6.4, 6.2, 0.10), wall_cream)
    # Back wall (+Y = 2.45) with window cutout
    S.box((-1.35, 2.45, 1.6), (3.7, 0.16, 3.2), wall_cream)
    S.box((2.45, 2.45, 1.6), (1.5, 0.16, 3.2), wall_cream)
    S.box((1.10, 2.45, 0.55), (1.2, 0.16, 1.1), wall_cream)
    S.box((1.10, 2.45, 2.85), (1.2, 0.16, 0.7), wall_cream)
    # Lower green dado on back wall
    S.box((-1.35, 2.36, 0.60), (3.7, 0.03, 1.2), wall_green)
    S.box((2.45, 2.36, 0.60), (1.5, 0.03, 1.2), wall_green)
    # Window grille bars + night skyline outside
    for gx in range(-2, 3):
        S.cyl((1.10 + gx * 0.24, 2.45, 1.80), 0.012, 1.45, S.paint("GrilleIron", "1e2228", 0.4, 0.8))
    S.box((1.10, 2.45, 1.80), (1.20, 0.024, 0.024), S.paint("GrilleBar", "1e2228", 0.4, 0.8))
    # Night buildings visible through back window
    win_lit = S.paint("WinLit", "ffd98e", 0.3, emit=2.5)
    win_bldg = S.paint("BldgNight", "12182c", 0.6)
    for bi in range(-4, 5):
        bx = 1.1 + bi * 0.85
        bh = 2.8 + (abs(bi * 7) % 3) * 0.9
        S.box((bx, 5.2 + (bi % 2) * 1.4, bh * 0.5 - 0.3), (0.72, 0.72, bh), win_bldg)
        for wy in range(4):
            if (bi + wy) % 2 == 0:
                S.box((bx - 0.15, 4.82 + (bi % 2) * 1.4, 0.8 + wy * 0.45), (0.14, 0.03, 0.20), win_lit)

    # Front wall (-Y = -2.65) behind Sharma & Vendor (visible in Inspector-POV shots!)
    S.box((-0.6, -2.65, 1.6), (4.8, 0.16, 3.2), wall_cream)
    S.box((-0.6, -2.56, 0.60), (4.8, 0.03, 1.2), wall_green)
    # Left & Right walls
    S.box((-2.85, 0, 1.6), (0.16, 5.6, 3.2), wall_cream)
    S.box((-2.76, 0, 0.60), (0.03, 5.6, 1.2), wall_green)
    S.box((2.85, 0.6, 1.6), (0.16, 4.2, 3.2), wall_cream)

    # Double green police station doorway at x = +2.15, y = -2.45 (where Rohan enters!)
    S.box((2.15, -2.60, 2.75), (1.35, 0.18, 0.90), wall_cream)
    door_L = S.pivot("DoorL", (1.52, -2.52, 0.0))
    S.box((0.30, 0.0, 1.15), (0.58, 0.05, 2.30), door_green, 0.01, door_L)
    door_R = S.pivot("DoorR", (2.78, -2.52, 0.0))
    S.box((-0.30, 0.0, 1.15), (0.58, 0.05, 2.30), door_green, 0.01, door_R)
    S.pin(door_L, [(1, (0, 0, 0)), (655, (0, 0, 0)), (685, (0, 0, 1.35)), (745, (0, 0, 0.35)), (F_END, (0, 0, 0.35))])
    S.pin(door_R, [(1, (0, 0, 0)), (655, (0, 0, 0)), (685, (0, 0, -1.35)), (745, (0, 0, -0.35)), (F_END, (0, 0, -0.35))])

    # Chalkboard on back wall behind Inspector (x = -0.75, y = 2.34, z = 1.72)
    chalk_m = S.image_mat("ChalkboardMat", TEX / "chalkboard.png", emit=0.14, rough=0.72)
    S.box((-0.75, 2.36, 1.72), (1.52, 0.03, 1.02), wood_dark, 0.008)
    S.textured_quad("ChalkboardFace", 1.44, 0.95, chalk_m, (-0.75, 2.338, 1.72))

    # File shelves on back-left (x = -2.1, y = 2.05) packed with red-tied file stacks
    S.box((-2.10, 2.05, 1.15), (0.95, 0.42, 2.30), steel, 0.01)
    file_tan = S.paint("FilePaper", "d8c296", 0.78, tex=40)
    ribbon_red = S.paint("FileRibbon", "b41c24", 0.55)
    for row_z in (0.55, 1.05, 1.55, 2.05):
        for col in range(3):
            fx = -2.40 + col * 0.28
            S.box((fx, 2.02, row_z), (0.22, 0.32, 0.28), file_tan, 0.005)
            S.box((fx, 2.02, row_z), (0.226, 0.326, 0.025), ribbon_red)

    # Corkboard on front wall behind Sharma & Vendor (visible when camera shoots from Inspector's side!)
    cork_m = S.image_mat("CorkboardMat", TEX / "corkboard.png", emit=0.12, rough=0.75)
    S.box((-0.15, -2.54, 1.72), (1.52, 0.03, 1.02), wood_dark, 0.008)
    S.textured_quad("CorkboardFace", 1.44, 0.95, cork_m, (-0.15, -2.518, 1.72), rot=(0, 0, pi))

    # 3 Red Fire Buckets (AAG) hanging on front wall!
    for bi in range(3):
        bx = -1.65 + bi * 0.32
        S.lathe([(0.075, -0.11), (0.105, 0.11), (0.100, 0.11), (0.072, -0.10)], red_bucket, (bx, -2.40, 1.92), n=20)
        S.cyl((bx, -2.40, 2.02), 0.015, 0.14, S.paint("HookIron", "24262c", 0.4, 0.8), r=(0.4, 0, 0))

    # Center Green-Topped Police Desk (y = 0.08, z = 0..0.76)
    S.box((0.0, 0.08, 0.74), (1.92, 0.92, 0.06), wood_dark, 0.01)
    S.box((0.0, 0.08, 0.772), (1.82, 0.82, 0.010), baize, 0.004)
    S.box((0.0, 0.08, 0.37), (1.76, 0.78, 0.72), wood_dark, 0.01)

    # Chairs
    chair_m = S.paint("ChairBrown", "4a2818", 0.5)
    for cx, cy, rz in ((0.0, 0.72, 0), (0.48, -0.66, 0.32), (-0.52, -0.66, -0.38)):
        S.box((cx, cy, 0.44), (0.44, 0.44, 0.06), chair_m, 0.01, r=(0, 0, rz))
        S.box((cx + 0.19 * sin(rz), cy + 0.19 * cos(rz) * (1 if cy > 0 else -1), 0.76), (0.42, 0.06, 0.58), chair_m, 0.01, r=(0, 0, rz))

    # Red SHIKAYAT REGISTER book on desk (flips to CASE CLOSED at f1175!)
    reg_cov = S.image_mat("RegCover", TEX / "register_cover.png", emit=0.08, rough=0.45)
    reg_closed = S.image_mat("RegClosed", TEX / "register_closed.png", emit=0.22, rough=0.40)
    S.box((-0.34, -0.02, 0.795), (0.28, 0.34, 0.036), S.paint("RegRed", "9a1820", 0.45), 0.004)
    reg_q1 = S.textured_quad("RegTop1", 0.27, 0.33, reg_cov, (-0.34, -0.02, 0.815), rot=(-pi / 2, 0, 0.1))
    reg_q2 = S.textured_quad("RegTop2", 0.27, 0.33, reg_closed, (-0.34, -0.02, 0.816), rot=(-pi / 2, 0, 0.1))
    S.pin(reg_q1, [(1, (1, 1, 1)), (1173, (1, 1, 1)), (1174, (0, 0, 0))], prop="scale")
    S.pin(reg_q2, [(1, (0, 0, 0)), (1173, (0, 0, 0)), (1174, (1, 1, 1)), (F_END, (1, 1, 1))], prop="scale")

    # Inspector wooden desk nameplate
    S.box((0.28, -0.18, 0.81), (0.28, 0.07, 0.065), wood_dark, 0.005)
    S.textured_quad("DeskPlate", 0.25, 0.055, S.image_mat("DeskPlateMat", TEX / "tag_inspector.png", emit=0.1, rough=0.35), (0.28, -0.217, 0.81))

    # Silver Laptop on Desk (center-desk, unobstructed for close-ups)
    lap_piv = S.pivot("RohanLaptop", (0.16, 0.02, 0.78))
    lap_piv.rotation_euler.z = -0.10
    alu = S.paint("SilverAlu", "c4ccd4", 0.25, 0.85)
    S.box((0, 0, 0.008), (0.36, 0.24, 0.014), alu, 0.004, lap_piv)
    S.box((0, 0.02, 0.016), (0.31, 0.14, 0.004), S.paint("KeysBlack", "1a1c22", 0.5), 0.001, lap_piv)
    lid = S.pivot("LaptopLid", (0, 0.12, 0.015), lap_piv)
    S.box((0, 0.0, 0.12), (0.36, 0.009, 0.235), alu, 0.003, lid)
    scr_slow = S.image_mat("LapSlowMat", TEX / "laptop_slow.png", emit=0.85, rough=0.92)
    scr_ww = S.image_mat("LapWWMat", TEX / "laptop_ww.png", emit=0.95, rough=0.92)
    q_slow = S.textured_quad("LapSlow", 0.335, 0.210, scr_slow, (0, -0.006, 0.12), lid)
    q_ww = S.textured_quad("LapWW", 0.335, 0.210, scr_ww, (0, -0.0065, 0.12), lid)
    S.pin(lap_piv, [(1, (0, 0, 0)), (709, (0, 0, 0)), (710, (1, 1, 1)), (F_END, (1, 1, 1))], prop="scale")
    S.pin(lid, [(710, (1.4, 0, 0)), (722, (-0.18, 0, 0)), (F_END, (-0.18, 0, 0))])
    S.pin(q_slow, [(1, (1, 1, 1)), (940, (1, 1, 1)), (941, (0, 0, 0))], prop="scale")
    S.pin(q_ww, [(1, (0, 0, 0)), (940, (0, 0, 0)), (941, (1, 1, 1)), (F_END, (1, 1, 1))], prop="scale")

    # Spinning 3D Ceiling Fan (for classic overhead slow-loading gag!)
    fan_piv = S.pivot("CeilingFan", (0.0, -0.05, 2.72))
    fan_dark = S.paint("FanBrown", "382820", 0.35, 0.5)
    S.cyl((0, 0, 0.24), 0.016, 0.44, fan_dark, fan_piv)
    S.cyl((0, 0, 0.0), 0.11, 0.065, fan_dark, fan_piv)
    S.ring((0, 0, -0.02), 0.095, 0.008, brass, fan_piv)
    for b_idx in range(3):
        ang = b_idx * 2 * pi / 3
        arm_b = S.pivot(f"Blade_{b_idx}", (0, 0, 0), fan_piv, (0, 0, ang))
        S.box((0.36, 0, 0), (0.58, 0.13, 0.012), fan_dark, 0.004, arm_b, (0.14, 0, 0))
    S.pin(fan_piv, [(1, (0, 0, 0)), (F_END, (0, 0, F_END * 0.28))])

    # Police Station Cinema Lighting (Warm desk practicals + soft overhead fill + cool window moonlight)
    S.lamp((0.0, -0.35, 2.55), (0.0, 0.15, 1.35), 185, "fff1dc", 1.25, shadow=True)
    S.lamp((-1.2, 1.25, 2.25), (0.0, -0.5, 1.45), 115, "ffdca8", 0.95, shadow=True)
    S.lamp((1.3, 1.45, 2.15), (0.0, 0.55, 1.45), 95, "9ed0ff", 0.85)
    S.lamp((0.0, -1.65, 2.15), (0.0, 0.65, 1.45), 120, "ffe8c8", 1.15)


def build_finale_stage():
    """Stage C (y = +25): Midnight skyline + Sculta 3D golden 2027 crest + animated 3D fireworks."""
    S.stage("03_FinaleStage")
    base = S.pivot("FinaleRoot", (0, 25.0, 0))
    F_END = S.s.frame_end

    # Rooftop parapet & midnight buildings
    night_b = S.paint("SkylineNight", "10162b", 0.55)
    win_g = S.paint("WinGold", "ffd166", 0.25, emit=2.8)
    win_c = S.paint("WinCyan", "76d0ff", 0.25, emit=2.2)
    rng = random.Random(2027)
    for row in range(2):
        for i in range(-6, 7):
            bx = i * 1.45 + rng.uniform(-0.15, 0.15)
            by = 4.5 + row * 2.8
            bh = 4.5 + rng.uniform(0.5, 5.2) + row * 1.2
            S.box((bx, by, bh * 0.5 - 2.0), (1.15, 1.15, bh), night_b, 0.02, base)
            for k in range(3):
                for l in range(int(bh * 1.4)):
                    if rng.random() > 0.38:
                        S.box((bx - 0.32 + k * 0.32, by - 0.59, bh - 2.35 - l * 0.45), (0.16, 0.02, 0.22), win_g if rng.random() > 0.35 else win_c, 0, base)

    # Sculpted Smooth 3D Gold "2027" + Sculta Shield Emblem underneath!
    gold_m = S.paint("Gold2027", "ffbe38", 0.18, 0.92, emit=0.35)
    crest_txt = S.text("2027", (0, 0.85, 2.65), 0.58, gold_m, base, S.X, font="DIN Condensed Bold")
    crest_txt.data.extrude = 0.06
    crest_txt.data.bevel_depth = 0.012
    crest_txt.data.bevel_resolution = 3
    S.pin(crest_txt, [(1200, (pi / 2, 0, -0.22)), (1260, (pi / 2, 0, 0.08)), (1320, (pi / 2, 0, 0.0))])
    bpy.ops.wm.obj_import(filepath=str((ASSETS / "badge.obj").resolve()), forward_axis='Y', up_axis='Z')
    crest_badge = bpy.context.selected_objects[0]
    crest_badge.parent = base
    crest_badge.location = (0, 0.85, 2.15)
    crest_badge.scale = (3.5, 3.5, 3.5)
    crest_badge.data.materials.clear()
    crest_badge.data.materials.append(gold_m)

    # 6 Animated 3D Fireworks Bursts (expanding glowing star trails!)
    burst_specs = [
        (1208, -1.1, 2.8, 3.8, "ffcf48"),
        (1228, 1.2, 3.2, 4.1, "ff6858"),
        (1250, -0.4, 3.6, 4.5, "68d8ff"),
        (1272, 1.0, 2.9, 3.5, "ffd868"),
        (1292, -1.3, 3.3, 3.9, "ff88b8"),
        (1315, 0.3, 3.5, 4.4, "ffcf48"),
    ]
    for bi, (f0, bx, by, bz, col_h) in enumerate(burst_specs):
        fw_piv = S.pivot(f"FW_{bi}", (bx, by, bz), base)
        fw_m = S.paint(f"FWMat_{bi}", col_h, 0.2, emit=4.5)
        for si in range(22):
            th = (si * 2.39996)
            ph = math.acos(1 - 2 * (si + 0.5) / 22.0)
            dx = sin(ph) * cos(th)
            dy = sin(ph) * sin(th)
            dz = cos(ph)
            S.oval((dx * 0.7, dy * 0.7, dz * 0.7), 0.042, fw_m, fw_piv, n=8)
        S.pin(fw_piv, [(1, (0, 0, 0)), (f0, (0.05, 0.05, 0.05)), (f0 + 18, (1.15, 1.15, 1.15)), (f0 + 36, (1.55, 1.55, 1.55)), (f0 + 44, (0, 0, 0))], prop="scale")

    S.lamp((0.0, 22.5, 3.4), (0.0, 25.85, 2.55), 140, "ffdf9a", 1.2)
    S.lamp((-1.8, 24.0, 4.0), (0.0, 25.85, 2.55), 75, "82ccff", 1.0)
