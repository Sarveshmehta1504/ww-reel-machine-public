import bpy as b,os
s=b.context.scene
p=b.data.objects['Commuter']
d=next(o.data for o in s.objects if o.name.startswith('Sculpt') and o.active_material and o.active_material.name=='20192a')
for i in [-1,1]:
 for loc,r in [((.263*i,-.32,.807),(.286,.775,.253)),((.263*i,-.856,.284),(.236,.225,.597))]:
  o=b.data.objects.new('Denim',d);s.collection.objects.link(o);o.parent=p;o.location=loc;o.scale=r
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('First-Order.blend'),compress=True)
