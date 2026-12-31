from pathlib import Path
import os
def load(name):
 exec(compile(Path(name+'.py').read_text(),name,'exec'),globals())
for k in ['studio','optics','childhood','portraits','shop','play']:load(k)
s.name='2007   Next time'
s.render.resolution_percentage=92;s.eevee.taa_render_samples=6
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Memory.blend'),compress=True)
if os.getenv('PROOFS'):load('lens')
