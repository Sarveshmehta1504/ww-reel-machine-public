import bpy,math,numpy as np,json
from pathlib import Path
s=bpy.context.scene
assert s.frame_end==1152 and s.frame_start==1 and s.render.fps==24
assert s.render.resolution_x==1080 and s.render.resolution_y==1920
assert len(s.timeline_markers)==29 and s.camera and s.camera.animation_data
assert any(x.packed_file for x in bpy.data.images) and all(x.packed_file for x in bpy.data.sounds) and len(bpy.data.sounds)==1
assert len(s.sequence_editor.strips)==1 and s.sequence_editor.strips[0].frame_final_duration==1152
objects=[o for o in s.objects if o.name.startswith('GT ')]
assert len(objects)==15 and all(o.animation_data for o in objects)
jsondata={'Blender':bpy.app.version_string,'frames':s.frame_end,'cuts':len(s.timeline_markers),'animated_car_parts':len(objects),'mesh_vertices':sum(len(m.vertices) for m in bpy.data.meshes),'audio_and_atlas_packed':True}
if Path('cache/poses.bin').is_file():
 poses=np.fromfile('cache/poses.bin','f').reshape(1152,276)
 ident={group:s.objects[name] for name,group,*_ in json.load(open('cache/meshes.json')) if group}
 check=sorted(set([1,1152,1056]+[a.frame for a in s.timeline_markers]+[i for i in range(1,1152,24)]))
 for frame in check:
  s.frame_set(frame);expected=poses[frame-1,4:].reshape(17,4,4).transpose(0,2,1)
  assert np.allclose(np.asarray(s.camera.matrix_world),expected[0],atol=.0002)
  for idx,ob in ident.items():assert np.allclose(np.asarray(ob.matrix_world),expected[idx+1],atol=.0002),(frame,ob.name)
 jsondata['poses_sampled']=len(check)
print(jsondata,flush=True);Path('scene.json').write_text(json.dumps(jsondata,indent=2))
