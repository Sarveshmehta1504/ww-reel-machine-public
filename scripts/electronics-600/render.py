#!/usr/bin/env python3
"""Fast Blender 5.3.1 EEVEE stage-culled renderer on twos (12 unique poses/sec -> 24fps master)."""
import json
import pathlib
import sys
import time
import bpy

HERE = pathlib.Path(__file__).resolve().parent
FRAMES = HERE / "frames"
FRAMES.mkdir(parents=True, exist_ok=True)
SHOTS = json.loads((HERE / "shots.json").read_text())

ALL_STAGES = ("Stage_Street", "Stage_Suresh", "Stage_Karan", "Stage_Shop", "Stage_Math")


def apply_cull(scene, depsgraph=None):
    f = scene.frame_current
    active = "Stage_Suresh"
    for f0, f1, st_name in SHOTS:
        if f0 <= f <= f1:
            active = st_name
            break
    for st in ALL_STAGES:
        col = bpy.data.collections.get(st)
        if col:
            col.hide_render = (st != active)


def main():
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    # Fast crisp settings tailored for stylized 2.5D sticker animation on twos
    s.eevee.taa_render_samples = 2
    if hasattr(s.eevee, "use_raytracing"):
        s.eevee.use_raytracing = False
    if hasattr(s.eevee, "shadow_ray_count"):
        s.eevee.shadow_ray_count = 1
    if hasattr(s.eevee, "shadow_step_count"):
        s.eevee.shadow_step_count = 2
    s.render.resolution_x = 540
    s.render.resolution_y = 960
    s.render.resolution_percentage = 100
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 94
    s.render.filepath = str(FRAMES) + "/"
    # Disable expensive shadow-map rebuilds on secondary lamps (huge EEVEE 5.3 speedup on M4!)
    for ld in bpy.data.lights:
        ld.use_shadow = False

    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if argv and argv[0] == "proof":
        proof_dir = HERE / "proof"
        proof_dir.mkdir(parents=True, exist_ok=True)
        for tok in argv[1:]:
            f = int(tok)
            s.frame_set(f)
            apply_cull(s)
            s.render.filepath = str(proof_dir / f"f{f:04d}.jpg")
            bpy.ops.render.render(write_still=True)
            print(f"Proof frame {f} -> proof/f{f:04d}.jpg", flush=True)
        return

    if argv and argv[0] == "bench":
        s.frame_start = 1
        s.frame_end = 20
        s.frame_step = 2
        bpy.app.handlers.frame_change_pre.clear()
        bpy.app.handlers.frame_change_pre.append(apply_cull)
        apply_cull(s)
        t0 = time.time()
        bpy.ops.render.render(animation=True)
        dt = time.time() - t0
        print(f"BENCH 10 frames: {dt:.2f}s ({dt/10:.3f}s/rendered-frame)", flush=True)
        return

    # Full animation on twos (1,326 unique EEVEE frames -> 2,652 frames @ 24fps in finish.py!)
    s.frame_step = 2
    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(apply_cull)
    apply_cull(s)
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    print(f"Full Blender EEVEE render finished in {time.time() - t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
