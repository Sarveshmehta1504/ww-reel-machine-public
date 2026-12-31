import bpy,os,sys,json
sys.path.insert(0,os.getcwd())
from edit import cuts
B=bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
main=bpy.context.scene
main.name='01   One More  /  50 seconds'
main.render.resolution_x=1080;main.render.resolution_y=1920;main.render.resolution_percentage=100
main.render.fps=24;main.render.engine='BLENDER_EEVEE'
main.frame_start=1;main.frame_end=1200
main.render.use_sequencer=True
main.render.image_settings.file_format='JPEG';main.render.image_settings.quality=100;main.render.filepath='//timeline/'
main.view_settings.view_transform='AgX';main.view_settings.look='AgX - Medium High Contrast'
sources={}
for k,name in [('M','Memory'),('D','Albums'),('W','Wedding-pickups'),('V','Wedding')]:
 with B.libraries.load(os.path.abspath(name+'.blend'),link=True) as (src,dst):dst.scenes=[src.scenes[0]]
 sc=dst.scenes[0];print(name,len(sc.objects),flush=True)

 sources[k]=sc
ed=main.sequence_editor_create()
for j,(f,n,k,start,title) in enumerate(cuts()):
 label='%02d   %s'%(j+1,title)
 strip=ed.strips.new_scene(label,sources[k],2+(j%2),f-start+1)
 strip.frame_final_start=f
 strip.frame_final_end=f+n
 if hasattr(strip,'scene_input'):strip.scene_input='CAMERA'
 assert strip.frame_final_start==f and strip.frame_final_end==f+n and strip.frame_offset_start==start-1,(strip.name,strip.frame_start,strip.frame_final_start,strip.frame_offset_start)
 main.timeline_markers.new(label,frame=f)
ed.strips.new_sound(name='Hindi   /   Mix',filepath=os.path.abspath('Hindi.wav'),channel=1,frame_start=1)
main.frame_set(1)
for screen in B.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   if screen.name.startswith('Layout'):
    ar.type='SEQUENCE_EDITOR';ar.spaces.active.view_type='SEQUENCER_PREVIEW'
   else:ar.spaces.active.region_3d.view_perspective='CAMERA';ar.spaces.active.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
print('Packing four stages',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("One-More-V4.blend"),compress=True)
bpy.ops.file.make_paths_relative()
for lib in B.libraries:lib.filepath="//"+os.path.basename(lib.filepath)
bpy.ops.file.pack_libraries()
for l in B.libraries:assert l.packed_file
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('One-More-V4.blend'),compress=True)
