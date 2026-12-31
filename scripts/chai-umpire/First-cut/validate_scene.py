import bpy,os,math,json
s=bpy.context.scene
assert s.render.engine=='BLENDER_EEVEE' and s.camera is not None
assert s.render.fps==24 and (s.frame_start,s.frame_end)==(1,300)
assert len(s.timeline_markers)==12
assert len(bpy.data.sounds)>0 and all(a.packed_file for a in bpy.data.sounds)
assert len(bpy.data.fonts)>1
ball=bpy.data.objects['Six?'];net=bpy.data.objects['Channi']
for f in [1,14,96,149,180,201,207,242,280,300]:
 s.frame_set(f)
 assert all(math.isfinite(x) for x in s.camera.location)
 if f>=201:
  pos=net.matrix_world.inverted()@ball.matrix_world.translation
  assert abs(pos.x)<.003 and abs(pos.y)<.003 and -.036<pos.z<.024
report=dict(engine=s.render.engine,version=bpy.app.version_string,objects=len(s.objects),markers={t.name:t.frame for t in s.timeline_markers},sound_packed=True)
open('scene-check.json','w').write(json.dumps(report,indent=2))
print('R13 native Blender scene verified', report)
