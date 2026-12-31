import bpy,json,os
import numpy as np
s=bpy.context.scene
assert s.camera and len(s.timeline_markers)==14
assert s.render.fps==24 and (s.frame_start,s.frame_end)==(1,384)
assert all(x.packed_file for x in bpy.data.sounds) and len(bpy.data.sounds)>0
layout=json.load(open('realtime/layout.json'))
anim=np.fromfile('realtime/animation.bin',dtype='<f4').reshape((384,layout['n'],4,4)).transpose(0,1,3,2)
err=[]
for f in [1,36,78,98,180,217,267,305,351,384]:
 s.frame_set(f)
 for i,name in enumerate(layout['names']):
  err.append(np.max(abs(np.array(bpy.data.objects[name].matrix_world)-anim[f-1,i])))
print('Rig comparison',max(err),len(err),'samples',flush=True)
assert max(err)<.001
print('Cameras, timeline and packed sound verified',flush=True)
