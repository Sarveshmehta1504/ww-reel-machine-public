#!/usr/bin/env python3
"""Render a frame range using native Blender EEVEE animation=True and shot collection culling."""
import sys
from pathlib import Path
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
start_f, end_f = int(args[0]), int(args[1])
samples = int(args[2]) if len(args) > 2 else 4
scale = int(args[3]) if len(args) > 3 else 67
step = int(args[4]) if len(args) > 4 else 1

HERE = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(HERE / "Web-Wizard-2027.blend"))
s = bpy.context.scene
s.eevee.taa_render_samples = samples
if hasattr(s.eevee, "use_raytracing"):
    s.eevee.use_raytracing = False
s.render.use_persistent_data = True
s.render.resolution_percentage = scale
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 95

# Keep Subsurf at level 1 for fast Metal EEVEE evaluation while staying smooth
for ob in bpy.data.objects:
    for m in getattr(ob, "modifiers", []):
        if m.type == "SUBSURF":
            m.render_levels = 1

# Hide off-camera stages per frame to maximize EEVEE speed
cols = {c.name: c for c in bpy.data.collections}


def cull_stages(scene):
    f = scene.frame_current
    is_hook = (f <= 86)
    is_finale = (f >= 1205)
    is_station = (87 <= f <= 1204)
    if "01_HookStage" in cols:
        cols["01_HookStage"].hide_render = not is_hook
    if "02_PoliceStation" in cols:
        cols["02_PoliceStation"].hide_render = not is_station
    if "02_Cast" in cols:
        cols["02_Cast"].hide_render = not is_station
    if "03_FinaleStage" in cols:
        cols["03_FinaleStage"].hide_render = not is_finale


bpy.app.handlers.frame_change_pre.clear()
bpy.app.handlers.frame_change_pre.append(cull_stages)

frames_dir = HERE / "frames"
frames_dir.mkdir(exist_ok=True)
s.frame_start = start_f
s.frame_end = end_f
s.frame_step = step
s.render.filepath = str(frames_dir) + "/"
bpy.ops.render.render(animation=True)
print(f"[render_range] Done {start_f}..{end_f} (step={step})", flush=True)
