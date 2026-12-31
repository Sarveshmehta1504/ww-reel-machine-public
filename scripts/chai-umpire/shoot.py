import os,bpy,time
s=bpy.context.scene
if os.getenv('CLOSE') or (os.getenv('TAKE') and int(os.environ['TAKE'].split('-')[0])>=97):
 ground=next(o for o in s.objects if o.name=='Rain on asphalt')
 if ground.name not in s.collection.objects:s.collection.objects.link(ground)
 for g in s.collection.children:
  if g.name.startswith(('01','02','04')):g.hide_render=True
s.render.resolution_percentage=int(os.getenv('PCT',40 if os.getenv('PROOF') else 100))
s.eevee.taa_render_samples=int(os.getenv('SAMPLES',4 if os.getenv('PROOF') else 8))
if os.getenv('PATCH'):
 s.render.use_motion_blur=False
 for x in os.environ['PATCH'].split():
  s.frame_set(int(x));s.render.filepath=os.path.abspath('frames/%04d.jpg'%int(x))
  bpy.ops.render.render(write_still=True)
elif os.getenv('PROOF'):
 for x in os.environ['PROOF'].split():
  s.frame_set(int(x));s.render.filepath=os.path.abspath('proof/%03d.jpg'%int(x))
  t=time.time();bpy.ops.render.render(write_still=True);print(x,round(time.time()-t,2),flush=True)
else:
 s.frame_start,s.frame_end=map(int,os.environ['TAKE'].split('-'));s.render.filepath=os.path.abspath(os.getenv('DEST','frames'))+'/'
 bpy.ops.render.render(animation=True)
