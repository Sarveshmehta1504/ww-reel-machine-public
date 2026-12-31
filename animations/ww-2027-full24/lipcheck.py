import bpy
for o in bpy.context.scene.objects:
 if o.name.startswith('Prakash • skin'):
  print([(i,[round(c,4) for c in o.data.vertices[i].co]) for i in [78,13,14,308,87,317,17,0,37,267,81,312,311]],sum(v.material_index==1 for v in o.data.polygons))
