import bpy,os
s=bpy.context.scene
s.name='Third Umpire'
seq=s.sequence_editor_create()
if not len(seq.strips):
 seq.strips.new_sound(name='Match call / Hindi',filepath=os.path.abspath('mix.wav'),channel=1,frame_start=1)
s.render.use_sequencer=False
s.frame_set(1)
for scr in bpy.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active
   v.region_3d.view_perspective='CAMERA'
   v.region_3d.view_camera_zoom=6
   v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
   v.shading.show_cavity=True;v.overlay.show_overlays=False
   v.clip_end=235;v.clip_start=.01
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
assert all(sound.packed_file for sound in bpy.data.sounds)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Third-Umpire.blend'),compress=True)
