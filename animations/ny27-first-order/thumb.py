import bpy as b,os
s=b.context.scene
tips=[o for o in s.objects if o.parent and o.parent.name.startswith('Phone in hand') and o.type=='MESH' and o.active_material.name=='bc6946']
assert len(tips)==2
for tip in tips:
 for name,loc,r in [('Thumb base',(0,.16,-.91),(.94,1.03,.76)),('Palm',(.62,.47,-1.74),(2.09,1.35,1.16))]:
  o=b.data.objects.new(name,tip.data);s.collection.objects.link(o);o.parent=tip;o.location=loc;o.scale=r
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('First-Order.blend'),compress=True)
