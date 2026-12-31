import bpy,os,math,json
from mathutils import Vector
s=bpy.context.scene
for name in ['Agent','Owner','Rao','Nisha']:
 d=bpy.data.objects[name+'_skin'].data
 b=d.shape_keys.key_blocks
 for i,(p,q) in enumerate(zip(b[0].data,b['Speak'].data)):
  v=q.co-p.co
  q.co=p.co+Vector((v.x,v.y*.9,v.z*(1.79 if name in ['Owner','Rao'] else 1.53)))
 m=d.materials[1]
 bs=m.node_tree.nodes.get('Principled BSDF').inputs
 bs['Base Color'].default_value=(.016,.001,.001,1)
 bs['Specular IOR Level'].default_value=.015
 for o in bpy.data.objects[name+'_teeth'].children:
  o.scale.z=1.47
  o.location.z-=.0015
  o.location.y-=.0018
# Improve silhouette of cuffs and neckline
for m in bpy.data.materials:
 if 'hair_' in m.name:
  bs=m.node_tree.nodes.get('Principled BSDF').inputs
  bs['Specular IOR Level'].default_value=.125
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Performance.blend'),compress=True)
for f in [125,188,370,1170,1537,1697]:
 s.frame_set(f);s.render.filepath=os.path.abspath(f'check{f}.jpg');bpy.ops.render.render(write_still=True)
