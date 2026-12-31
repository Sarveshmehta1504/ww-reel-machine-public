import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def load(q):
 print(q,flush=True)
 exec(compile(Path(q+'.py').read_text(),q+'.py','exec'),globals())
for part in ['studio','optics','haveli','cast']+([] if os.getenv('FATHER') else ['party'])+['shots']:load(part)
for a in B.actions:
 for l in a.layers:
  for strip in l.strips:
   for bag in strip.channelbags:
    for curve in bag.fcurves:
     for pt in curve.keyframe_points:pt.interpolation='LINEAR'
print('Ready',len(B.objects),flush=True)
if os.getenv('SAVE'):
 s.frame_set(1);s.name='One More'
 if Path('mix.wav').is_file():
  s.sequence_editor_create().strips.new_sound(name='Daughter • Hindi',filepath=os.path.abspath('mix.wav'),channel=1,frame_start=1)
  s.render.use_sequencer=False
 for screen in B.screens:
  for ar in screen.areas:
   if ar.type=='VIEW_3D':
    ar.spaces.active.region_3d.view_perspective='CAMERA';ar.spaces.active.overlay.show_overlays=False;ar.spaces.active.shading.color_type='MATERIAL'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('One-More.blend'),compress=True)
if os.getenv('PROOF') or os.getenv('TAKE'):load('shoot')
