import sys,os;sys.path.insert(0,os.getcwd())
from anatomy import *
import bpy,math,os,random,sys
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
s=bpy.context.scene
B=bpy.data
past=s.name.startswith('2007')
extra=s.name.startswith('2026')
sheet=B.images.load(os.path.abspath('Family.png'))
def mat(name,c,r=.54,emit=0):
 m=B.materials.new(name);m.use_nodes=True;v=m.node_tree.nodes['Principled BSDF'].inputs
 v['Base Color'].default_value=(*c,1);v['Roughness'].default_value=r
 v['Emission Color'].default_value=(*c,1);v['Emission Strength'].default_value=emit
 return m
def castmat(i):
 m=mat('Dermis • '+str(i),(.34,.15,.088))
 n=m.node_tree.nodes;ln=m.node_tree.links.new;bs=n['Principled BSDF'].inputs
 tx=n.new('ShaderNodeTexImage');tx.image=sheet;tx.interpolation='Cubic'
 c=n.new('ShaderNodeMixRGB');c.blend_type='MULTIPLY';c.inputs[0].default_value=1;c.inputs[2].default_value=(.761,.688,.67,1)
 ln(tx.outputs[0],c.inputs[1]);ln(c.outputs[0],bs['Base Color']);ln(c.outputs[0],bs['Emission Color'])
 bs['Emission Strength'].default_value=.176;bs['Subsurface Weight'].default_value=.086;bs['Subsurface Scale'].default_value=.0025
 bs['Specular IOR Level'].default_value=.25
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=764;noise.inputs['Detail'].default_value=4
 ln(n.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs[0])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.19;bump.inputs['Distance'].default_value=.00013
 ln(noise.outputs[0],bump.inputs['Height']);ln(bump.outputs[0],bs['Normal'])
 return m
def key(k,f,val):
 k.value=float(val);k.keyframe_insert(data_path='value',frame=f)
def person(i):
 woman=i<2
 actor=s.objects['Mira' if woman else 'Prakash']
 h=next(o for o in actor.children if o.name.startswith('Portrait'))
 old=next(o for o in h.children if o.type=='MESH' and o.data.name.startswith('Portrait sculpt'))
 lips=next(o for o in h.children if o.type=='MESH' and o.data.name.startswith('Smile'))
 eyes=[v for v in h.children if v.name.startswith('Blink')]
 iris=next(c for c in eyes[0].children if c.name.startswith('Iris focus'))
 def hide(o):
  o.hide_render=True;o.hide_set(True)
  for c in o.children:hide(c)
 for o in list(h.children):
  d=o.data;name=o.name
  if name.startswith(('Blink','Eyebrow','Smile','Portrait sculpt','Moustache','Shadow •','Stubble','Fold','Swept strands','Comb lines','Wave','Temples','Hair at nape')):hide(o);continue
  if name.startswith('Spectacles'):
   o.location.z=.004;o.location.y=-.157;o.location.x*=1.09
   continue
  if d is None or name.startswith(('Jhumka','Braid')):continue
  if not d.materials:continue
  m=d.materials[0].name
  if not woman and m.startswith('Hammered brass') and o.type=='CURVE':
   if min(u.co.y for u in o.data.splines[0].bezier_points)<-.12:
    o.location.y-=.014
    if min(u.co.y for u in o.data.splines[0].bezier_points)<-.151:o.scale.x=1.46
    else:o.scale.x=1.045
  if not woman and m.startswith('Antique gold') and o.type=='MESH' and o.location.y<-.12:
   o.location.y-=.014;o.location.x*=1.045
  if m.startswith(('Mouth','Creases','Fold','Hazel','Pupil','Sclera','Lac','Lower lip','Dark brown')):hide(o)
  if m.startswith(('Pepper','Salt','Smoke','Satin hair')) and o.type=='CURVE':hide(o)
  if m.startswith(('Mira','Prakash')) and o.type=='CURVE' and abs(o.location.x)<.001:
   pass
  if m.startswith(('Smoke','Pepper')) and o.type=='MESH' and o.location.z>.04 and not woman and abs(o.location.x)>.062:
   o.scale.x*=.847;o.scale.y*=.905
  if m.startswith(('Smoke','Pepper','Satin hair')) and o.type=='MESH' and o.location.z>.086:
   o.location.y+=.059
  if m.startswith('Lustre') and woman and o.location.z<0 and o.location.y<-.12:o.location.y-=.009
  if m.startswith('Antique gold') and woman and o.location.z<-.04 and o.location.y<-.12:o.location.y-=.009
 # Geometric fit in portrait space. Positive depth points back.
 sample=samples[i];p=sample[:468].copy()
 cx=sample[[468,473],0].mean();cy=sample[[468,473],1].mean()
 width=sample[454,0]-sample[234,0]
 x=(p[:,0]-cx)*(.231 if woman else .239)/width
 z=.009+(cy-p[:,1])*.157/(p[152,1]-cy)
 depth=(p[:,2]-np.mean(p[[468-2,33,263],2]))*.334-.108
 y=.77*depth+.23*(-.049-verts[:,2]*.017)
 y+=.008*np.exp(-((z+.037)/.033)**2-(x/.021)**2)
 y-=.005*np.exp(-((z+.075)/.075)**2)
 P=np.c_[x,y,z]
 P[:,1]+=np.maximum(0,(np.abs(x)-.081)/.039)**2*.016
 # Extend the cranial vault and close the underside of the mandible
 base=list(P);uv=list(p[:,:2]);F=list(faces)
 for u in [.25,.5,.75,1.]:
  for k in outline:
   X,Y,Z=P[k]
   if Z>.019:
    base.append((X*(1+.079*u),Y+.049*u,Z+.056*u*(max(0,1-(X/.126)**2)**.54)))
    uv.append((p[k,0]+(p[k,0]-cx)*.046*u,max(.049,p[k,1]-.118*u*(max(0,1-(X/.126)**2)**.54))))
   else:
    base.append((X*(1-.06*u),Y+.06*u,Z+.009*u*u))
    uv.append((p[k,0]+.006*u*np.sign(X),p[k,1]-.005*u))
 for k in outline:
  X,Y,Z=P[k]
  base.append((X*.89,.079,Z*.896+.036))
  uv.append((p[k,0],p[k,1]))
 for k in outline:
  X,Y,Z=P[k]
  base.append((X*.59,.12,Z*.628+.037));uv.append((p[k,0],p[k,1]))
 for j in range(6):
  for k in range(36):
   a,b=(outline[k],outline[(k+1)%36]) if j==0 else (468+36*(j-1)+k,468+36*(j-1)+(k+1)%36)
   c=468+36*j+k;d=468+36*j+(k+1)%36
   F.append([a,b,d,c])
 base.append((0,.133,.047));uv.append((cx,cy))
 for k in range(36):F.append([648+k,648+(k+1)%36,684])
 P=np.array(base);U=np.array(uv)
 mesh=B.meshes.new('Facial anatomy • '+str(i));mesh.from_pydata(P.tolist(),[],F);mesh.update()
 obj=B.objects.new('Mira • skin' if woman else 'Prakash • skin',mesh);h.users_collection[0].objects.link(obj);obj.parent=h
 mesh.materials.append(castmat(i));mesh.materials.append(mat('Mouth cavity',(.048,.006,.006)));mesh.materials.append(mat('Incisors',(.6,.491,.374),.39,.1))
 uvlay=mesh.uv_layers.new(name='Portrait coordinates')
 for poly in mesh.polygons:
  poly.use_smooth=True
  if set(poly.vertices).issubset(set(mt+mb)):poly.material_index=1
  for li in poly.loop_indices:
   a,b=U[mesh.loops[li].vertex_index];uvlay.data[li].uv=((a+i%2)/2,1-(b+i//2)/2)
 mod=obj.modifiers.new('Facial subdivision','SUBSURF');mod.levels=1;mod.render_levels=2
 obj.shape_key_add(name='Neutral')
 def morph(name,V):
  k=obj.shape_key_add(name=name);k.data.foreach_set('co',V.astype('f').ravel());return k
 x,y,z=P.T
 def g(x0,z0,dx,dz):return np.exp(-((abs(x)-x0)/dx)**2-((z-z0)/dz)**2)*np.clip((.03-y)*12,0,1)
 q=P.copy()
 q[:,2]+=.011*g(.046,-.086,.031,.038)+.004*g(.072,-.029,.037,.04)-.003*g(0,-.113,.021,.025)
 q[:,0]+=.007*np.sign(x)*g(.046,-.086,.031,.042)
 q[:,1]-=.004*g(.06,-.032,.027,.045)
 q[mb[1:-1],2]-=.0035
 smile=morph('Smile and cheek lift',q)
 q=P.copy();w=g(0,-.117,.067,.045)
 q[:,2]-=.013*w;q[:,1]+=.004*w
 for idx in mb[1:-1]:q[idx,2]=P[idx,2]-.012*max(0,1-(x[idx]/.047)**2)
 for idx in mt[1:-1]:q[idx,2]=P[idx,2]+.002*max(0,1-(x[idx]/.047)**2)
 speak=morph('Jaw and lower lip',q)
 q=P.copy()
 for top,bottom in [(Ltop,Lbottom),(Rtop,Rbottom)]:
  for t,b in zip(top[1:-1],bottom[1:-1]):
   q[t,2]=q[b,2]=.72*P[b,2]+.28*P[t,2]
   q[t,1]=q[b,1]=min(P[t,1],P[b,1])-.0005
 blink=morph('Lid closure',q)
 q=P.copy();q[:,2]+=.0085*g(.055,.042,.041,.017);brow=morph('Brow raise',q)
 q=P.copy()
 for a in [33,133,362,263]:
  pass
 for top,bottom in [(Ltop,Lbottom),(Rtop,Rbottom)]:
  for j in range(1,8):
   for e in [top[j],bottom[j]]:q[e,0]+=.0047*sin(pi*j/8)
 gaze=morph('Eye shift',q);gaze.slider_min=-1
 def curve(o,prop,axis=0):
  return next(c for layer in o.animation_data.action.layers for st in layer.strips for bag in st.channelbags for c in bag.fcurves if c.data_path==prop and c.array_index==axis)
 smile0=curve(lips.data.shape_keys,'key_blocks["Smile"].value')
 speech0=curve(lips.data.shape_keys,'key_blocks["Speak"].value')
 eyelids=curve(eyes[0],'scale',2);look=curve(iris,'location')
 for f in range(1,s.frame_end+1):
  key(smile,f,min(1,smile0.evaluate(f)*1.04))
  key(speak,f,speech0.evaluate(f)*.89)
  op=eyelids.evaluate(f)/(1.36 if i==1 else 1.)
  key(blink,f,np.clip((.48-op)*2.3,0,1) if op<.48 else max(0,1-op)*.23)
  key(brow,f,np.clip((op-.67)*2.11,0,1))
  key(gaze,f,np.clip(look.evaluate(f)/.005,-1,1))
 if not woman and not past and not extra:
  for f in [56,68,73,86,99]:key(blink,f,.083)
 # Short layered hair fibres with tapered tips
 rng=random.Random(402+i)
 for j in range(3):
  curves=B.curves.new('Groom','CURVE');curves.dimensions='3D';curves.resolution_u=3;curves.bevel_depth=.00086;curves.bevel_resolution=0
  haircol=[(.025,.014,.011),(.054,.028,.018),(.012,.009,.009)] if i!=2 else [(.19,.174,.15),(.33,.31,.278),(.087,.068,.055)]
  curves.materials.append(mat('Hair fibres',haircol[j],.59))
  groom=B.objects.new('Parted hair',curves);h.users_collection[0].objects.link(groom);groom.parent=h
  for strand in range(1040 if not woman else 485):
   side=rng.choice([-1,1]);u=rng.uniform(.003,.118)
   v=1-(u/.12)**2;v=max(0,v)
   z0=(.068 if woman else .063)+.041*v-.027*(1-v)**3+rng.uniform(-.012,.009)+(.006*cos(66*u)+.004*sin(129*u+side) if not woman else .0)
   y0=-.13+.084*(u/.117)**2
   if woman:pts=[(side*u,y0,z0,.086),(side*(u*.771+.042),y0-.008,z0+.053,1.07),(side*(u*.449+.08),-.037,.174-u*.31,1.22),(side*.125,.049,.108,.98),(side*.111,.093,.056,.014)]
   else:pts=[(side*u,y0+.019,z0-.012,.07),(side*u-.019,y0+.003,z0+.054,1),(side*u-.023,-.048,.191-u*u*2.16+rng.uniform(-.012,.016),1.28),(side*u*.87-.029,.055,.179-u*u*1.656,1.08),(side*u,.116,.081,.035)]
   if strand%2==1:
    za=rng.uniform(.024,.124)
    pts=[(side*.103,-.057,za,.03),(side*.133,-.044,za+.022,.94),(side*.145,.016,za+.005,1.05),(side*.132,.069,za-.011,.95),(side*.083,.107,za-.036,.02)]
   spl=curves.splines.new('NURBS');spl.points.add(4);spl.order_u=4;spl.use_endpoint_u=True
   for point,(xx,yy,zz,rr) in zip(spl.points,pts):
    point.co=(xx+rng.uniform(-.003,.003),yy+rng.uniform(-.003,.003),zz,1);point.radius=rr
 if i==0:
  import bmesh
  bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=1)
  gem=B.meshes.new('Kumkum');bm.to_mesh(gem);bm.free()
  bind=B.objects.new('Kumkum',gem);h.users_collection[0].objects.link(bind);bind.parent=h
  bind.location=(.002,-.143,.046);bind.scale=(.0046,.002,.0046)
  gem.materials.append(mat('Sindoor',(.37,.012,.007)))
 print(i,'nose',P[4],'eye',P[159],'lip',P[13],flush=True)
person(1 if past else 0)
person(3 if past else 2)
s.frame_set(1)
sheet.pack()
s.render.resolution_percentage=90;s.eevee.taa_render_samples=6
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['LABEL']+'.blend'),compress=True)
if os.getenv('PROOFS'):
 s.render.resolution_percentage=42;s.eevee.taa_render_samples=4
 for f in os.getenv('PROOFS').split():
  s.frame_set(int(f));s.render.filepath=os.path.abspath('test/'+os.environ['LABEL']+f+'.jpg');bpy.ops.render.render(write_still=True)
