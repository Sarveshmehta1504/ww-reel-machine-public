#!/usr/bin/env python3
"""Master Blender 5.3.1 EEVEE scene builder, camera director, and renderer for Web Wizard 2027."""
import argparse
import json
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import studio as S  # noqa: E402
import stage  # noqa: E402
import cast  # noqa: E402


def build_scene():
    env_data = json.loads((HERE / "dialogue" / "envelope.json").read_text())
    S.s.frame_start = 1
    S.s.frame_end = int(env_data["total_frames"])  # 1416 @ 24 fps
    S.s.render.fps = int(env_data["fps"])

    stage.build_hook_stage()
    stage.build_police_station()
    stage.build_finale_stage()
    cast.build_cast(env_data)

    # Setup Cinema Camera
    S.stage("04_Camera")
    cam_data = S.B.cameras.new("CinemaCam")
    cam_data.clip_start = 0.05
    cam_data.clip_end = 100.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.0
    cam = S.obj(cam_data, (0, -26.2, 0.4), name="CinemaCam")
    S.s.camera = cam

    # Target empty for clean Track-To framing
    aim = S.pivot("CamAim", (0, -24.95, 0.20))
    con = cam.constraints.new("TRACK_TO")
    con.target = aim
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"

    # Helper to resolve exact world coordinates of held props at key frames
    def world_pos(obj_name: str, frame: int):
        S.s.frame_set(frame)
        bpy.context.view_layer.update()
        return S.B.objects[obj_name].matrix_world.translation.copy()

    sh_phone_mid = world_pos("SharmaPhone", 520)
    lap_center = V((0.16, 0.13, 0.91))

    # Cuts: (start_f, end_f, pos0, pos1, aim0, aim1, lens_mm, fstop)
    cuts = [
        # 1. Hook: Melting Rs.500 notes + Red Sculta Stopwatch (0.0s - 3.6s)
        (1, 86, (-0.12, -26.05, 0.42), (0.06, -25.88, 0.30), (0.0, -24.98, 0.18), (0.0, -24.98, 0.20), 42, 3.6),
        # 2. Police station wide establish past Inspector's left side so Sharma & Vendor are unobstructed (3.6s - 6.5s)
        (87, 156, (0.68, 1.48, 1.56), (0.48, 1.42, 1.52), (-0.08, -0.60, 1.24), (-0.08, -0.60, 1.24), 34, 5.6),
        # 3. 4,000 customers gayab - medium 2-shot Sharma + Vendor (6.5s - 10.8s)
        (157, 260, (0.48, 1.22, 1.46), (0.62, 1.15, 1.44), (-0.05, -0.60, 1.30), (0.12, -0.60, 1.32), 40, 4.5),
        # 4. Sharma close-up: "Inspector sahab, 12 bajne wale hain!" (10.8s - 15.6s)
        (261, 375, (0.08, 0.62, 1.44), (0.16, 0.48, 1.42), (0.48, -0.62, 1.38), (0.48, -0.62, 1.38), 52, 2.8),
        # 5. Inspector close-up: "Aakhri baar kahaan dekha tha?" (15.6s - 17.5s)
        (376, 422, (-0.15, -0.45, 1.44), (0.10, -0.35, 1.42), (0.0, 0.68, 1.38), (0.0, 0.68, 1.38), 52, 2.8),
        # 6. Sharma lifts phone: "Phone pe dikhata hoon..." (17.5s - 19.5s)
        (423, 468, (0.10, 0.45, 1.42), (0.18, 0.35, 1.40), (0.48, -0.62, 1.36), (0.48, -0.62, 1.36), 48, 3.2),
        # 7. Ceiling fan spinning overhead gag (19.5s - 20.9s)
        (469, 502, (0.0, -0.35, 1.15), (0.08, -0.25, 1.25), (0.0, -0.05, 2.72), (0.0, -0.05, 2.72), 32, 5.6),
        # 8. Phone macro close-up facing the screen cleanly: "Loading... 8 seconds..." (20.9s - 22.5s)
        (503, 540,
         (sh_phone_mid.x + 0.08, sh_phone_mid.y + 0.38, sh_phone_mid.z + 0.02),
         (sh_phone_mid.x + 0.05, sh_phone_mid.y + 0.32, sh_phone_mid.z + 0.02),
         tuple(sh_phone_mid), tuple(sh_phone_mid), 50, 3.2),
        # 9. Sharma turns to Inspector: "Wi-Fi weak hai kya?" (22.5s - 24.0s)
        (541, 578, (-0.12, 0.42, 1.44), (-0.02, 0.32, 1.42), (0.45, -0.58, 1.36), (0.45, -0.58, 1.36), 46, 3.2),
        # 10. Inspector holding chai: "Har customer ko Wi-Fi main doonga?" (24.0s - 27.1s)
        (579, 652, (0.18, -0.38, 1.42), (-0.06, -0.32, 1.40), (0.0, 0.68, 1.36), (0.0, 0.68, 1.36), 50, 2.8),
        # 11. Doorway: Rohan bursts in with laptop! (27.1s - 30.0s)
        (653, 720, (0.25, 0.95, 1.48), (0.05, 0.85, 1.45), (1.75, -1.65, 1.15), (0.98, -0.18, 1.25), 34, 4.5),
        # 12. Laptop screen close-up: "25 MB ki video! 12 seconds!" (30.0s - 33.8s)
        (721, 812, (0.10, -0.45, 1.05), (0.14, -0.38, 0.99), tuple(lap_center), tuple(lap_center), 35, 4.5),
        # 13. Sharma defends himself: "Maine toh ₹20,000 diye the!" (33.8s - 36.8s)
        (813, 884, (0.05, 0.48, 1.42), (0.15, 0.36, 1.40), (0.48, -0.62, 1.38), (0.48, -0.62, 1.38), 50, 2.8),
        # 14. Rohan presents Web Wizard Smart System on glowing laptop (36.8s - 41.0s)
        (885, 984, (0.15, -0.95, 1.46), (-0.15, -0.82, 1.44), (0.85, -0.12, 1.32), (0.72, -0.05, 1.18), 38, 3.6),
        # 15. Web Wizard Dashboard hero push-in (41.0s - 45.8s)
        (985, 1100, (0.10, -0.44, 1.04), (0.14, -0.36, 0.98), tuple(lap_center), tuple(lap_center), 35, 4.5),
        # 16. Sharma smiling: "Arre waah! Order confirm!" (45.8s - 48.4s)
        (1101, 1162, (0.12, 0.42, 1.40), (0.18, 0.32, 1.39), (0.48, -0.62, 1.37), (0.48, -0.62, 1.37), 54, 2.6),
        # 17. Inspector stamps register: "Case closed!" (48.4s - 50.1s)
        (1163, 1204, (-0.28, -0.58, 1.42), (-0.12, -0.46, 1.34), (-0.10, 0.35, 1.05), (-0.18, 0.25, 0.95), 42, 3.5),
        # 18. Grand New Year 2027 Finale + 3D Gold 2027 + Fireworks (50.1s - 59.0s)
        (1205, S.s.frame_end, (0.25, 20.6, 2.35), (0.0, 21.2, 2.55), (0.0, 25.85, 2.50), (0.0, 25.85, 2.65), 35, 4.5),
    ]

    for a, b, p0, p1, t0, t1, mm, fs in cuts:
        S.key(cam, a, location=p0)
        S.key(cam, b, location=p1)
        S.key(aim, a, location=t0)
        S.key(aim, b, location=t1)
        S.key(cam_data, a, lens=mm)
        S.key(cam_data, b, lens=mm)
        S.key(cam_data.dof, a, aperture_fstop=fs)
        S.key(cam_data.dof, b, aperture_fstop=fs)
        # Update DOF focus distance smoothly
        d0 = (V(t0) - V(p0)).length
        d1 = (V(t1) - V(p1)).length
        S.key(cam_data.dof, a, focus_distance=d0)
        S.key(cam_data.dof, b, focus_distance=d1)

    # Constant interpolation on cut jumps (linear inside each shot, instant jump between cuts)
    for ob in (cam, aim, cam_data):
        act = getattr(ob, "animation_data", None)
        if not act or not act.action:
            continue
        for layer in act.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = "LINEAR"

    # Pack images into .blend
    for img in S.B.images:
        if not img.packed_file and img.filepath:
            try:
                img.pack()
            except Exception:
                pass

    blend_path = HERE / "Web-Wizard-2027.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    print("Saved blend:", blend_path, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-only", action="store_true")
    ap.add_argument("--proof", nargs="+", type=int, default=[])
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--scale", type=int, default=100)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    build_scene()
    S.s.eevee.taa_render_samples = args.samples
    S.s.render.resolution_percentage = args.scale

    if args.proof:
        proof_dir = HERE / "proof"
        proof_dir.mkdir(exist_ok=True)
        for f in args.proof:
            S.s.frame_set(f)
            S.s.render.filepath = str(proof_dir / f"p{f:04d}.jpg")
            bpy.ops.render.render(write_still=True)
            print("Rendered proof frame", f, flush=True)

    if args.render:
        frames_dir = HERE / "frames"
        frames_dir.mkdir(exist_ok=True)
        S.s.render.filepath = str(frames_dir) + "/"
        for f in range(S.s.frame_start, S.s.frame_end + 1):
            out_f = frames_dir / f"{f:04d}.jpg"
            if out_f.exists() and out_f.stat().st_size > 4000:
                continue
            S.s.frame_set(f)
            S.s.render.filepath = str(out_f)
            bpy.ops.render.render(write_still=True)
            if f % 100 == 0:
                print(f"Rendered {f}/{S.s.frame_end}", flush=True)


if __name__ == "__main__":
    main()
