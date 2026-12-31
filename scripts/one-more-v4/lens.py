import bpy,os
s=bpy.context.scene
if os.getenv('PROOFS'):
 s.render.resolution_percentage=35;s.eevee.taa_render_samples=3
 for f in os.environ['PROOFS'].split():
  s.frame_set(int(f));s.render.filepath=os.path.abspath('proof/'+s.name.split()[0]+f+'.jpg');bpy.ops.render.render(write_still=True)
else:
 s.frame_start,s.frame_end,s.frame_step=map(int,os.environ['RANGE'].split())
 s.render.filepath=os.path.abspath('frames')+'/'+os.environ['CLIP']
 bpy.ops.render.render(animation=True)
