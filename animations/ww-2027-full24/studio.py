"""R13 | Blender EEVEE stage and cinematography library."""
import bpy,bmesh,math,os,random,sys,time
from mathutils import Vector as V, Euler,Quaternion
from math import sin,cos,pi,sqrt,radians as deg
from functools import lru_cache
from pathlib import Path
R=random.Random(612);pick=R.choice;ran=R.uniform
B=bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE'
s.eevee.taa_render_samples=8;s.render.fps=24;s.frame_start=1;s.frame_end=384
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=100
s.render.use_motion_blur=False;s.render.motion_blur_shutter=.31
s.render.filepath='//frames/';s.render.use_file_extension=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.world=B.worlds.new('Before sunrise')
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.024,.056,.126,1)
def stage(name):
 global G
 G=B.collections.new(name);s.collection.children.link(G)
def obj(data,loc,par=None,rot=None,name=None):
 o=B.objects.new(name or data.name,data);G.objects.link(o);o.location=loc;o.parent=par
 if rot is not None:o.rotation_euler=rot
 return o
def pivot(name,loc=(0,0,0),par=None):
 o=obj(None,loc,par,None,name);o.empty_display_size=.04;return o
def color(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1.,)
def paint(name,h,r=.49,m=0,emit=0,tex=0,contrast=.4):
 a=B.materials.new(name);a.diffuse_color=color(h)
 n=a.node_tree.nodes;ln=a.node_tree.links.new;bs=n.get('Principled BSDF').inputs
 bs['Base Color'].default_value=color(h);bs['Roughness'].default_value=r;bs['Metallic'].default_value=m
 if emit:bs['Emission Color'].default_value=color(h);bs['Emission Strength'].default_value=emit
 if tex:
  t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=tex;t.inputs['Detail'].default_value=5;t.inputs['Roughness'].default_value=.72
  ln(n.new('ShaderNodeTexCoord').outputs['Object'],t.inputs[0])
  c=n.new('ShaderNodeValToRGB');e=c.color_ramp.elements;e[0].position=.27;e[1].position=.68
  e[0].color=tuple(z*(1-contrast) for z in color(h));e[1].color=color(h)
  ln(t.outputs[0],c.inputs[0]);ln(c.outputs[0],bs['Base Color'])
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.115/tex
  ln(t.outputs[0],bump.inputs['Height']);ln(bump.outputs[0],bs['Normal'])
 return a
def mesh(name,verts,faces,mat,smooth=True):
 d=B.meshes.new(name);d.from_pydata(verts,[],faces);d.materials.append(mat)
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(faces))
 return d
@lru_cache(None)
def cube(size,mat,b):
 bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 for v in bm.verts:v.co=V([u*e for u,e in zip(v.co,size)])
 if b:
  bmesh.ops.bevel(bm,geom=list(bm.verts)+list(bm.edges),offset=min(b,min(size)*.48),segments=4,affect='EDGES')
  for f in bm.faces:f.smooth=max(map(abs,f.normal))<.9999
 d=B.meshes.new(mat.name);bm.to_mesh(d);bm.free();d.materials.append(mat);return d
def box(x,sz,mat,b=0,p=None,r=None):return obj(cube(tuple(sz),mat,b),x,p,r)
@lru_cache(None)
def uv(mat,n):
 bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=n//2,radius=1)
 for f in bm.faces:f.smooth=True
 d=B.meshes.new(mat.name);bm.to_mesh(d);bm.free();d.materials.append(mat);return d
def oval(x,sz,mat,p=None,r=None,n=26):
 o=obj(uv(mat,n),x,p,r);o.scale=(sz,)*3 if isinstance(sz,(float,int)) else sz;return o
def lathe(prof,mat,pos=(0,0,0),p=None,r=None,n=40,closed=False):
 verts=[]
 for row in prof:
  rx,zz=row[:2];ry=row[2] if len(row)>2 else rx;dy=row[3] if len(row)>3 else 0
  for j in range(n):
   a=2*pi*j/n;verts.append((rx*cos(a),dy+ry*sin(a),zz))
 faces=[(a*n+j,a*n+(j+1)%n,b*n+(j+1)%n,b*n+j) for a in range(len(prof)-int(not closed)) for b in [(a+1)%len(prof)] for j in range(n)]
 return obj(mesh(mat.name,verts,faces,mat),pos,p,r)
X=(pi/2,0,0);Y=(0,pi/2,0)
@lru_cache(None)
def cylinder(mat,n):
 o=lathe([(0,-.5),(.995,-.5),(1,-.49),(1,.49),(.995,.5),(0,.5)],mat,n=n)
 d=o.data;B.objects.remove(o,do_unlink=True);return d
def cyl(x,w,h,mat,p=None,r=None,n=24):
 o=obj(cylinder(mat,n),x,p,r);o.scale=(w,w,h);return o
def rod(a,b,w,m,p=None,n=12):
 a,b=V(a),V(b);return cyl((a+b)/2,w,(a-b).length,m,p,(b-a).to_track_quat('Z','Y').to_euler(),n)
def ring(x,ra,w,m,p=None,r=None,n=48):
 return lathe([(ra+w*cos(t*pi/5),w*sin(t*pi/5)) for t in range(10)],m,x,p,r,n,True)
def line(pts,w,mat,p=None,taper=None,res=4):
 d=B.curves.new(mat.name,'CURVE');d.dimensions='3D';d.resolution_u=res;d.bevel_depth=w;d.bevel_resolution=1;d.use_fill_caps=True;d.materials.append(mat)
 q=d.splines.new('BEZIER');q.bezier_points.add(len(pts)-1)
 for j,(u,x) in enumerate(zip(q.bezier_points,pts)):
  u.co=x;u.handle_left_type=u.handle_right_type='AUTO'
  if taper:u.radius=taper[j]
 return obj(d,(0,0,0),p)
def lamp(x,tgt,power,h,sz,p=None,typ='AREA',shadow=False):
 d=B.lights.new('Practical',typ);d.energy=power;d.color=color(h)[:3];d.use_shadow=shadow
 if typ=='AREA':d.shape='DISK';d.size=sz
 else:d.shadow_soft_size=sz
 return obj(d,x,p,(V(tgt)-V(x)).to_track_quat('-Z','Y').to_euler())
def key(o,f,**props):
 for k,v in props.items():setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def ease(f,a,b):
 u=min(1,max(0,(f-a)/(b-a)));return u*u*(3-2*u)
def lerp(a,b,t):return V(a).lerp(V(b),t)
fonts={}
def text(txt,x,ht,mat,p=None,r=X,font='DIN Condensed Bold'):
 path='/System/Library/Fonts/Supplemental/'+font+'.ttf'
 if path not in fonts:fonts[path]=B.fonts.load(path)
 d=B.curves.new(txt,'FONT');d.body=txt;d.font=fonts[path];d.size=ht;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.0012;d.materials.append(mat)
 return obj(d,x,p,r)
ink=paint('Ink','091625');coal=paint('Enamel','101a27',.25,.42)
brass=paint('Hammered brass','dd973c',.27,.76,tex=34);nickel=paint('Steel','c6d3db',.24,.82)
pewter=paint('Stained tin','697982',.39,.66,tex=26)
red=paint('Chilli','b42c19',.51,tex=18);saffron=paint('Saffron','ffae1e',.58,tex=22)
bone=paint('Unbleached','ffe1ab',.58,tex=54);teal=paint('Dented teal','157076',.34,.14,tex=12)
wood=paint('Teak','70412b',.61,tex=11,contrast=.85)
lampY=paint('Edison','ffac40',.36,0,7);lampW=paint('Tungsten','ffdda3',.22,0,11)
lampB=paint('Tube','6cdef9',.44,0,5);lampR=paint('Stop','ff391c',.22,0,5)
white=paint('China','f6ecd9',.27)
def weather(m,scale,fine,amplitude,tones,dist=.0004,axis=(1,1,1)):
 n=m.node_tree.nodes;link=m.node_tree.links.new;bs=n['Principled BSDF'].inputs
 xyz=n.new('ShaderNodeTexCoord').outputs['Object']
 v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=axis;link(xyz,v.inputs[0])
 def noise(sc):
  t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=6;t.inputs['Roughness'].default_value=.71
  link(v.outputs[0],t.inputs[0]);return t.outputs[0]
 t=noise(scale);g=noise(fine);c=n.new('ShaderNodeValToRGB');e=c.color_ramp.elements
 for i,(u,h) in enumerate(tones):
  p=e[i] if i<2 else e.new(u);p.position=u;p.color=color(h)
 link(t,c.inputs[0]);link(c.outputs[0],bs['Base Color'])
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=amplitude;b.inputs['Distance'].default_value=dist
 link(g,b.inputs['Height']);link(b.outputs[0],bs['Normal'])
 return m
def strength(m,val):m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=val
def rough(m,val):m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=val
import numpy as np
def trail(name,mat,paths,rad=.001,p=None,res=2):
 d=B.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=res;d.bevel_depth=rad;d.bevel_resolution=1;d.materials.append(mat)
 for path in paths:
  sp=d.splines.new('NURBS');sp.points.add(len(path)-1)
  for bp,v in zip(sp.points,path):
   bp.co=(*v[:3],1)
   if len(v)>3:bp.radius=v[3]
  sp.order_u=min(3,len(path));sp.use_endpoint_u=True
 return obj(d,(0,0,0),p)
def beads(name,m,points,p=None,n=8):
 vs=[];fs=[]
 for x,y,z,r in points:
  l=len(vs)
  for i in range(5):
   u=(i-2)*pi/4
   for j in range(n):
    t=j*2*pi/n;vs.append((x+r*cos(u)*cos(t),y+r*cos(u)*sin(t),z+r*sin(u)))
  for i in range(4):
   for j in range(n):
    a=l+i*n+j;b=l+i*n+(j+1)%n;fs.append((a,b,b+n,a+n))
 if vs:return obj(mesh(name,vs,fs,m),(0,0,0),p)
def pin(o,frames):
 for f,r in frames:key(o,f,rotation_euler=r)
gold=paint('Antique gold','edb251',.24,.72,emit=.075,tex=87)
pearl=paint('Lustre','fff2d2',.2,.22,emit=.09)
jade=paint('Emerald','0d6a59',.21,.43)
wine=paint('Vermilion','970c1e',.58,tex=85)
night=paint('Midnight','0e2532',.5)
wall=paint('Courtyard','31516a',.72)
weather(wall,1.8,22,.44,[(.14,'161f2a'),(.44,'24475a'),(.665,'496777'),(.699,'a18662')],.01)
rose=paint('Petal','db2742',.57)
ochre=paint('Marigold','ef7916',.62,emit=.061)
bronze=paint('Oxidised','996330',.37,.59)
strength(lampW,8);strength(lampY,4.4);strength(lampB,4)
def paths(name,pts,mat,r,p=None):return trail(name,mat,pts,r,p)
def aim(f,eye,target,mm,ap=4.9,roll=0,dist=None):
 eye=V(eye);v=V(target)-eye;q=v.to_track_quat('-Z','Y').to_euler();q.rotate_axis('Z',deg(roll))
 key(cam,f,location=eye,rotation_euler=q);key(lens,f,lens=mm);key(lens.dof,f,aperture_fstop=ap,focus_distance=dist or v.length)
stage('01   Direction')
lens=B.cameras.new('Portrait primes');lens.sensor_fit='HORIZONTAL';lens.sensor_width=36;lens.clip_start=.008;lens.clip_end=90
lens.dof.use_dof=True;lens.dof.aperture_blades=9;lens.dof.aperture_ratio=1.16
cam=obj(lens,(0,0,0));s.camera=cam
cuts=[(1,'Three hundred',93),(27,'The missing face',25),(53,'Behind the lens',24),(89,'The courtyard',6),(126,'My wedding',43),(166,'Papa',87),(195,'This side',45),(229,'Permission',105),(262,'Self timer',29),(278,'The cheer',55),(303,'Come closer',97),(336,'One more',107),(366,'The print',1)]
for f,n,t in cuts:s.timeline_markers.new(n,frame=f)
