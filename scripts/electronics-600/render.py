#!/usr/bin/env python3
"""Fast Blender 5.3.1 EEVEE stage-culled renderer (run via `blender -b Electronics-600.blend -P render.py`)."""
import json
import pathlib
import sys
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
    s.eevee.taa_render_samples = 8
    if hasattr(s.eevee, "use_raytracing"):
        s.eevee.use_raytracing = False
    s.render.use_persistent_data = True
    s.render.filepath = str(FRAMES) + "/"

    # Parse optional `-- proof` args: frame numbers to render as quick stills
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

    # Full animation render via native Blender animation loop (super fast!)
    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(apply_cull)
    apply_cull(s)
    bpy.ops.render.render(animation=True)
    print("Full Blender EEVEE render finished!", flush=True)


if __name__ == "__main__":
    main()
