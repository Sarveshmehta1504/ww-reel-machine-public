import bpy
s=bpy.context.scene
print('Native scene',s.render.engine,len(s.objects),len(s.timeline_markers),s.frame_end)
print('External',bpy.utils.blend_paths(absolute=True,packed=False))
print('Sound packed',[(v.name,bool(v.packed_file)) for v in bpy.data.sounds])
for o in s.objects:
 if 'skin' in o.name and o.type=='MESH' and o.data.shape_keys:
  m=o.data.shape_keys.key_blocks['Jaw and lower lip']
  vals=[]
  for f in range(1,690,11):s.frame_set(f);vals.append(m.value)
  print(o.name,min(vals),max(vals))
