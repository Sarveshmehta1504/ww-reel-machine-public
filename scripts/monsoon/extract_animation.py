"""Transfer edited rigid transforms, lens and focus settings to the racing renderer."""
import json,bpy,numpy as np
from pathlib import Path
s=bpy.context.scene
assert s.frame_start==1 and s.frame_end==1152 and s.render.fps==24
file=Path('cache/poses.bin')
p=np.fromfile(file,'f').reshape(1152,276)
objs={g:s.objects[n] for n,g,*rest in json.load(open('cache/meshes.json')) if g}
assert len(objs)==15
for f,row in enumerate(p):
 s.frame_set(f+1);d=row[4:].reshape(17,4,4)
 row[0]=s.camera.data.lens/18;row[1]=s.camera.data.dof.focus_distance
 d[0]=np.array(s.camera.matrix_world).T
 for k,o in objs.items():d[k+1]=np.array(o.matrix_world).T
assert np.isfinite(p).all()
p.tofile(file)
print('Read camera and 15 rigid transforms on all',len(p),'frames')
