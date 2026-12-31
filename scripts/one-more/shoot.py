import bpy,os,time
s=bpy.context.scene
s.render.resolution_percentage=int(os.getenv('PCT',42 if os.getenv('PROOF') else 100))
s.eevee.taa_render_samples=int(os.getenv('SAMPLES',5 if os.getenv('PROOF') else 8))
if os.getenv('PROOF') or os.getenv('PATCH'):
 for f in (os.getenv('PROOF') or os.getenv('PATCH')).split():
  s.frame_set(int(f));s.render.filepath=os.path.abspath(('proof/' if os.getenv('PROOF') else 'frames/')+'%04d.jpg'%int(f));bpy.ops.render.render(write_still=True)
else:
 s.frame_start,s.frame_end=map(int,os.environ['TAKE'].split('-'));s.render.filepath=os.path.abspath('frames')+'/'
 bpy.ops.render.render(animation=True)
