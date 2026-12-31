import os,time,bpy
s=bpy.context.scene
if os.getenv('CPU'):s.cycles.device='CPU'
if os.getenv('W'):
 s.render.resolution_x=int(os.environ['W']);s.render.resolution_y=round(s.render.resolution_x*16/9)
if os.getenv('SPP'):s.cycles.samples=int(os.environ['SPP'])
cutset={m.frame for m in s.timeline_markers}
proof=os.getenv('PROOF')
seq=map(int,proof.split()) if proof else range(int(os.getenv('START',1)),int(os.getenv('STOP',384))+1,int(os.getenv('STEP',1)))
for f in seq:
 fn=os.path.abspath(('proof' if proof else 'frames')+'/%03d.png'%f)
 if not proof and os.path.isfile(fn):continue
 t=time.monotonic();s.frame_set(f)
 s.render.motion_blur_shutter=.003 if f in cutset or f+1 in cutset else .37
 s.render.filepath=fn;bpy.ops.render.render(write_still=True)
 print('Frame',f,'seconds',round(time.monotonic()-t,2),flush=True)
