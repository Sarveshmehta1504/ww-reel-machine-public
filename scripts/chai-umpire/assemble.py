from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
def load(part):
 print('Building',part,flush=True)
 exec(compile(Path(part+'.py').read_text(),part+'.py','exec'),globals())
for part in ['studio','bazaar','enrich','lens','cinematography','crowd']+([] if os.getenv('EARLY') else ['shop','umpire','finish','portrait','service']):load(part)
for a in B.actions:
 for l in a.layers:
  for strip in l.strips:
   for bag in strip.channelbags:
    for curve in bag.fcurves:
     for pt in curve.keyframe_points:pt.interpolation='LINEAR'
for f in range(1,301):
 key(s.render,f,motion_blur_shutter=.003 if f in cuts or f+1 in cuts or 30<=f<=59 else .23)
print('Objects',len(B.objects),flush=True)
if os.getenv('SAVE'):
 s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Third-Umpire.blend'),compress=True)
if os.getenv('PATCH') or os.getenv('PROOF') or os.getenv('TAKE'):load('shoot')
