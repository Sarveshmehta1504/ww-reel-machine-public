import bpy as b,os
s=b.context.scene;s.render.resolution_percentage=39;s.eevee.taa_render_samples=5
for t in os.environ.get('AT','5.3 8.17 10.58 14 16.86 25.7 28.68 41.32 54.2 56.4').split():
 s.frame_set(round(float(t)*24)+1);s.render.filepath=os.path.abspath('p'+t+'.jpg');b.ops.render.render(write_still=True)
