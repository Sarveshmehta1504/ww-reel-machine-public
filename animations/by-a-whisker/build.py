import os,sys,time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def load(part):
 print('Building',part,flush=True)
 exec(compile(open(part).read(),part,'exec'),globals())
for part in ('film.py','street.py','cat.py','shots.py'):load(part)
s.render.filepath='//frames/'
s.frame_set(1)
if os.getenv('SAVE'):
 bpy.ops.file.pack_all()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('By a Whisker.blend'),compress=True)
print('Ready:',len(D.objects),'objects',flush=True)
if os.getenv('PROOF') or os.getenv('FINAL'):load('render.py')
