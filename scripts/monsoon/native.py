"""Build the editable Blender timeline using the shared production geometry and camera samples."""
import bpy,numpy as np,os,json,math,sys
from mathutils import Matrix
from pathlib import Path
B=bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='LAST TURN    •    Monsoon GP'
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100
s.render.fps=24;s.frame_start=1;s.frame_end=1152;s.render.engine='BLENDER_EEVEE'
s.render.image_settings.file_format='PNG';s.render.filepath='//native/'
s.eevee.taa_render_samples=8
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.world=B.worlds.new('Blue hour');s.world.color=(.073,.125,.238)
def coll(name):
 c=B.collections.new(name);s.collection.children.link(c);return c
stage=coll('00   Circuit and grandstands')
autos=[coll(x) for x in ['07   Kestrel','39   Nami','11   Argent']]
rig=coll('01   Race cameras and lighting')
atlas=B.images.load(str(Path('Atlas.png').resolve()));atlas.pack()
labels=['Matte','Clearcoat','Canopy','Alloy','Rubber','Light strip','Wet asphalt','Decal','Skyline','Grid','Five lights','Carbon','Banners','Brake lights','Spectators']
mats=[]
for j,label in enumerate(labels):
 m=B.materials.new(label);m.use_nodes=True
 T=m.node_tree;wire=T.links.new
 p=T.nodes.get('Principled BSDF').inputs
 p['Roughness'].default_value=[.66,.211,.102,.27,.59,.41,.241,.34,.47,.29,.42,.35,.42,.22,.6][j]
 p['Metallic'].default_value={1:.27,2:.62,3:.795,11:.38,6:.18}.get(j,0)
 p['Coat Weight'].default_value=.8 if j in (1,2,6) else .025
 tex=T.nodes.new('ShaderNodeVertexColor');tex.layer_name='Finish';tex.location=(-480,170)
 col=tex.outputs['Color']
 if j in [7,12]:
  q=T.nodes.new('ShaderNodeTexImage');q.image=atlas;q.location=(-450,0);col=q.outputs[0]
 if j==6:
  tc=T.nodes.new('ShaderNodeTexCoord');tc.location=(-860,-385);n=T.nodes.new('ShaderNodeTexNoise');n.location=(-638,-386);n.inputs['Scale'].default_value=21
  bump=T.nodes.new('ShaderNodeBump');bump.location=(-371,-355);bump.inputs['Distance'].default_value=.006;bump.inputs['Strength'].default_value=.39
  wire(tc.outputs['Object'],n.inputs[0]);wire(n.outputs[0],bump.inputs['Height']);wire(bump.outputs[0],p['Normal'])
 if j==10:
  q=T.nodes.new('ShaderNodeRGB');col=q.outputs[0]
  for f,c in [(1,(.2,.003,.001,1)),(68,(.2,.003,.001,1)),(70,(1,.003,.001,1)),(115,(1,.003,.001,1)),(116,(.003,1,.14,1))]:
   col.default_value=c;col.keyframe_insert(data_path='default_value',frame=f)
 wire(col,p['Base Color']);wire(col,p['Emission Color']);p['Emission Strength'].default_value={5:5.,7:.33,12:1.07,10:4.2,13:5.2,8:.22}.get(j,.13)
 mats.append(m)
mov={}
for idx,(name,g,at,n,nt) in enumerate(json.load(open('cache/meshes.json'))):
 with open('cache/%03d.bin'%idx,'rb') as fp:
  v=np.fromfile(fp,'f',n*12).reshape(n,12)
  tri=np.fromfile(fp,'i',nt*3).reshape(-1,3)
 assert np.isfinite(v).all()
 data=B.meshes.new(name)
 data.vertices.add(n);data.vertices.foreach_set('co',v[:,:3].flatten())
 data.loops.add(nt*3);data.loops.foreach_set('vertex_index',tri.flatten())
 data.polygons.add(nt);data.polygons.foreach_set('loop_start',np.arange(0,nt*3,3,dtype='i'))
 for m in mats:data.materials.append(m)
 data.polygons.foreach_set('material_index',v[tri[:,0],9].astype('i'))
 data.update(calc_edges=True)
 ca=data.color_attributes.new(name='Finish',type='FLOAT_COLOR',domain='POINT')
 ca.data.foreach_set('color',np.column_stack([v[:,6:9]**2,np.ones(n,'f')]).flatten())
 uv=data.uv_layers.new(name='Livery')
 coords=v[tri.flatten(),10:12].copy();coords[:,1]=1-coords[:,1]
 uv.data.foreach_set('uv',coords.flatten())
 if g:
  data.polygons.foreach_set('use_smooth',np.ones(nt,bool))
  data.normals_split_custom_set_from_vertices(v[:,3:6].copy().tolist())
 ob=B.objects.new(name,data)
 if g:mov[g]=ob;autos[(g-1)//5].objects.link(ob)
 else:stage.objects.link(ob)
 if idx%20==0:print(name,flush=True)
cam=B.objects.new('Director • 29 shots',B.cameras.new('Vertical 9 × 16'));rig.objects.link(cam);s.camera=cam;cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36;cam.data.clip_start=.075;cam.data.clip_end=310
cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=6
mov[0]=cam
poses=np.fromfile('cache/poses.bin','f').reshape(-1,276)
def light(name,kind,p,c,energy,ang):
 l=B.lights.new(name,kind);l.energy=energy;l.color=c;l.use_shadow=kind=='SUN'
 if kind=='AREA':l.shape='DISK';l.size=6.39
 o=B.objects.new(name,l);rig.objects.link(o);o.location=p;o.rotation_euler=ang;return o
light('Dusk','SUN',(0,0,40),(.62,.78,1),2.3,(.48,-.531,.612))
light('Warm edge','SUN',(0,0,35),(1,.57,.28),2.04,(-.9,.9,-.32))
for d in np.arange(0,1810,22):
 x=poses[np.argmin(abs(poses[:,2]-d)),4:].reshape(17,4,4)[2,3,:3]
 light('Course lamps','AREA',(x[0],x[1],7.49),(1,.76,.52) if d%44 else (.53,.773,1),683,(0,0,0))
last={}
for j,vals in enumerate(poses):
 f=j+1
 for k,ob in mov.items():
  m=Matrix(vals[4:].reshape(17,4,4)[0 if k==0 else k+1].T.tolist())
  q=m.to_quaternion()
  if k in last and last[k].dot(q)<0:q.negate()
  last[k]=q;ob.rotation_mode='QUATERNION';ob.location=m.translation;ob.rotation_quaternion=q
  ob.keyframe_insert(data_path='location',frame=f);ob.keyframe_insert(data_path='rotation_quaternion',frame=f)
 cam.data.lens=float(vals[0]*18);cam.data.keyframe_insert(data_path='lens',frame=f)
 cam.data.dof.focus_distance=float(vals[1]);cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
for i,(f,title) in enumerate(json.load(open('cache/markers.json'))):s.timeline_markers.new('%02d    %s'%(i+1,title),frame=f+1)
s.sequence_editor_create().strips.new_sound(name='Hindi  /  Race mix',filepath=str(Path('Mix.wav').resolve()),channel=1,frame_start=1)
s.render.use_sequencer=True
s.frame_set(1)
for scr in B.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.color_type='VERTEX'
s['Finish']='The Metal renderer uses the same geometry and animation with two-pass road reflections and a custom film finish. See README.md.'
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Last-Turn.blend'),compress=True)
