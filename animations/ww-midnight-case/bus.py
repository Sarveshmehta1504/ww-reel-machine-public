import bpy,os,math
s=bpy.context.scene
B=bpy.data
k=B.objects['Passenger_skin'].data.shape_keys.key_blocks
for key in list(k)[1:]:key.value=0
for key,pts in {
 'Blink':[(1526,0),(1550,0),(1552,1),(1555,0),(1668,0),(1670,1),(1674,0),(1713,0),(1715,1),(1718,0)],
 'Look':[(1526,.1),(1539,.47),(1617,.42),(1668,.41),(1673,.98),(1714,.78)],
 'Down':[(1526,.22),(1540,.75),(1654,.9),(1670,.24),(1676,0)],
 'Smile':[(1526,.04),(1542,.49),(1567,.33),(1619,.09),(1670,0)],
 'Frown':[(1617,0),(1635,.64),(1668,.85),(1675,.12)],
 'Arch':[(1527,0),(1545,.7),(1564,0),(1667,0),(1676,.99),(1710,.18)],
 'Brow':[(1527,.04),(1648,.12),(1676,.87),(1705,.23)]
}.items():
 for f,val in pts:k[key].value=val;k[key].keyframe_insert(data_path='value',frame=f)
for o in B.objects['Passenger_teeth'].children:o.hide_render=True;o.hide_viewport=True
s.frame_set(1)
s.render.filepath='//frames/'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('The-Missing-4000-Final.blend'),compress=True)
