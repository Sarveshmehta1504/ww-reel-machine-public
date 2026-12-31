import bpy,sys,os,json,math
sys.path.insert(0,os.getcwd())
from story import beats
s=bpy.context.scene
assert s.render.engine=='BLENDER_EEVEE' and s.frame_end==384 and s.frame_start==1 and s.render.resolution_percentage==100
assert s.render.fps==24 and s.camera
assert sorted(t.frame for t in s.timeline_markers)==[v[0] for v in beats]
assert all(x.packed_file for x in bpy.data.sounds) and len(bpy.data.sounds)>0
assert len([o for o in s.objects if o.name.startswith('Sway')])==14
assert len([o for o in s.objects if o.name.startswith('Applause')])==28
m={}
for f in [70,155,187,225,251,292,328,344,360,377]:
 s.frame_set(f)
 m[f]=[v.matrix_world.translation.copy() for v in s.objects if v.name.startswith('Palm')]
 assert all(math.isfinite(t) for t in s.camera.location)
assert sum((b-a).length>.15 for a,b in zip(m[155],m[292]))>=24
out={'version':bpy.app.version_string,'objects':len(s.objects),'frames':384,'shots':len(beats),'guests':14,'gesturing_hands':sum((b-a).length>.15 for a,b in zip(m[155],m[292])),'packed_audio':True}
# Palm contacts in the reaction shot, measured at each pair of palm centers.
from mathutils import Vector
pairs={}
for o in s.objects:
 if o.name.startswith('Palm') and o.parent.name.startswith('Applause'):
  root=o.parent.parent.parent.parent
  pairs.setdefault(root.name,[]).append(o)
contacts={}
for name,group in pairs.items():
 if int(name.split()[-1])%2:continue
 assert len(group)==2
 contacts[name]=[]
for f in range(278,303):
 s.frame_set(f)
 for name,points in contacts.items():
  a,b=[o.matrix_world @ Vector((0,0,-.031)) for o in pairs[name]]
  if (b-a).length < .052*s.objects.get(name).scale[0]:points.append(f)
print(contacts,flush=True)
assert len(contacts)==7 and min(map(len,contacts.values()))>=2
out['applause_contact_frames']=contacts
open('scene-check.json','w').write(json.dumps(out,indent=2));print(out)
