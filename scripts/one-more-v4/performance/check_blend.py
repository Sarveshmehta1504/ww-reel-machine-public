import bpy,os,sys,json
sys.path.insert(0,os.getcwd())
from edit import cuts
s=bpy.context.scene
assert len(bpy.data.libraries)==4 and all(l.packed_file for l in bpy.data.libraries)
assert s.frame_start==1 and s.frame_end==1200 and s.render.fps==24
assert s.render.resolution_x==1080 and s.render.resolution_y==1920 and s.render.use_sequencer
assert len(s.timeline_markers)==29
tracks=s.sequence_editor.strips
takes=sorted((v for v in tracks if v.type=='SCENE'),key=lambda v:v.frame_final_start)
assert len(takes)==29
for tr,(f,n,k,start,label) in zip(takes,cuts()):
 assert tr.scene.camera and tr.scene.render.engine=='BLENDER_EEVEE'
 assert tr.frame_offset_start==start-1 and tr.frame_final_start==f and tr.frame_final_end==f+n
 assert start+n-1<=tr.scene.frame_end and tr.scene.name.startswith({'M':'2007','W':'2026','V':'One More','D':'Paper'}[k])
assert len([v for v in tracks if v.type=='SOUND' and v.sound.packed_file])==1
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.filepath and im.name!='Render Result')
d=dict(version=bpy.app.version_string,timeline=1200,shots=len(takes),stages={v.name:len(v.objects) for v in bpy.data.scenes if v!=s},audio='Packed',materials=len(bpy.data.materials))
d['lead_meshes']=sum(1 for o in bpy.data.objects if o.name.startswith(('Mira • skin','Prakash • skin')) and o.data.shape_keys and len(o.data.shape_keys.key_blocks)>=6)
assert d['lead_meshes']==6
print(d,flush=True);open('blender-check.json','w').write(json.dumps(d,indent=2))
