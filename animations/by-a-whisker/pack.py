"""Add the final audio mix to the Blender timeline and set up the editing workspace."""
import bpy,os
s=bpy.context.scene
seq=s.sequence_editor_create()
strip=seq.strips.new_sound(name='Original score and foley',filepath=os.path.abspath('mix.wav'),channel=1,frame_start=1)
print('audio length',strip.frame_final_duration,flush=True)
s.render.resolution_x=1080;s.render.resolution_y=1920
s.render.use_sequencer=False
s.render.fps=24
s.frame_set(1)
s.name='By a Whisker'
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active
   v.region_3d.view_perspective='CAMERA'
   v.region_3d.view_camera_zoom=9
   v.shading.color_type='MATERIAL'
   v.shading.light='STUDIO'
   v.shading.show_cavity=True
   v.overlay.show_overlays=False
   v.clip_end=250
   v.clip_start=.04
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
print('mix packed',bool(strip.sound.packed_file))
assert strip.sound.packed_file
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('By a Whisker.blend'),compress=True)
