import bpy
s=bpy.context.scene;s.frame_set(1537)
for k in ['Passenger','Agent','Owner','Rao','Nisha']:
 o=bpy.data.objects[k+'_skin'];d=o.data
 print(k,[(q.name,round(q.value,2)) for q in d.shape_keys.key_blocks if q.value],[(i,tuple(round(v,4) for v in d.uv_layers.active.data[next(l.index for l in d.loops if l.vertex_index==i)].uv)) for i in [13,159]], [n.image.name for n in o.active_material.node_tree.nodes if n.type=='TEX_IMAGE'])
print(s.frame_step,s.render.fps,len(s.timeline_markers),s.frame_end,[(q.name,bool(q.packed_file)) for q in bpy.data.sounds])
