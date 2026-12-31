"""Run against the packed master with Blender in background mode."""
import bpy, json, math
from pathlib import Path
from mathutils import Vector
result={'faces':{}}
for sc in bpy.data.scenes:
 for ob in sc.objects:
  if not ob.name.startswith(('Mira • skin','Prakash • skin')):continue
  keys=ob.data.shape_keys
  moves={}
  for layer in keys.animation_data.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for curve in bag.fcurves:
      name=curve.data_path.split('"')[1]
      vals=[curve.evaluate(i) for i in range(1,sc.frame_end+1)]
      assert all(math.isfinite(v) for v in vals)
      moves[name]=round(max(vals)-min(vals),3)
  result['faces'][sc.name+' / '+ob.name]=moves
  assert len(moves)==5
assert len(result['faces'])==6
assert all(min(moves.values())>0 for moves in result['faces'].values())
# Evaluate world transforms in the active stage with its own dependency graph.
bpy.ops.wm.open_mainfile(filepath=str(Path('Wedding.blend').resolve()))
s=bpy.context.scene
assert s.name=='One More'
result['guests']=len([o for o in s.objects if o.name.startswith('Sway')])
pairs={}
for o in s.objects:
 if o.name.startswith('Palm') and o.parent.name.startswith('Applause'):
  root=o.parent.parent.parent.parent
  pairs.setdefault(root.name,[]).append(o)
assert len(pairs)==result['guests']==14 and all(len(pair)==2 for pair in pairs.values())
contacts={name:[] for name in pairs if int(name.split()[-1])%2==0}
for frame in range(278,303):
 s.frame_set(frame)
 for name,frames in contacts.items():
  a,b=[o.matrix_world @ Vector((0,0,-.031)) for o in pairs[name]]
  if (b-a).length<.052*s.objects[name].scale[0]:frames.append(frame)
result['applause_contact_frames']=contacts
print(result,flush=True)
assert len(contacts)==7 and min(map(len,contacts.values()))>=2 and max(map(len,contacts.values()))<15
Path('motion-check.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
