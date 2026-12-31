"""By a Whisker — procedurally built native Blender short. Coordinates in metres, race along -Y."""
import bpy,os,sys,math,random,bmesh,time
from math import sin,cos,pi,radians as rad
from mathutils import Vector as V, Euler
from functools import lru_cache
os.chdir(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open('setup_scene.py').read())
R=random.Random(1948); pick=R.choice; ran=R.uniform
D=bpy.data
group=s.collection
def layer(name):
 global group
 group=D.collections.new(name);s.collection.children.link(group)
def rgb(h):
 return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def mat(name,color,metal=0,rough=.45,glow=0,grain=0):
 m=D.materials.new(name);m.use_nodes=True;m.diffuse_color=rgb(color)
 n=m.node_tree.nodes;l=m.node_tree.links.new;b=n.get('Principled BSDF');a=b.inputs
 a['Base Color'].default_value=rgb(color);a['Roughness'].default_value=rough;a['Metallic'].default_value=metal
 if glow:
  a['Emission Color'].default_value=rgb(color);a['Emission Strength'].default_value=glow
  m.cycles.emission_sampling='NONE'
 if grain:
  q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=grain;q.inputs['Detail'].default_value=5
  l(n.new('ShaderNodeTexCoord').outputs['Object'],q.inputs['Vector'])
  k=n.new('ShaderNodeValToRGB');e=k.color_ramp.elements
  e[0].position=.27;e[0].color=tuple(c*.26 for c in rgb(color));e[1].position=.69;e[1].color=rgb(color)
  l(q.outputs['Fac'],k.inputs[0]);l(k.outputs[0],a['Base Color'])
  h=n.new('ShaderNodeBump');h.inputs['Strength'].default_value=.38;h.inputs['Distance'].default_value=.09/grain
  l(q.outputs['Fac'],h.inputs['Height']);l(h.outputs[0],a['Normal'])
 return m
def obj(name,data,pos,parent=None,rot=None):
 o=D.objects.new(name,data);group.objects.link(o);o.parent=parent;o.location=pos
 if rot is not None:o.rotation_euler=rot
 if data is None:o.empty_display_size=.1
 return o
def rig(name,pos=(0,0,0),p=None):return obj(name,None,pos,p)
def mesh(name,verts,faces,m,smooth=True):
 d=D.meshes.new(name);d.from_pydata(verts,[],faces);d.materials.append(m)
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(faces))
 return d
@lru_cache(None)
def block(size,m,b):
 bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 for v in bm.verts:v.co=V([a*z for a,z in zip(v.co,size)])
 if b:
  bmesh.ops.bevel(bm,geom=list(bm.verts)+list(bm.edges),offset=min(b,min(size)*.495),segments=5,affect='EDGES',profile=.5)
  for f in bm.faces:f.smooth=max(map(abs,f.normal))<.99999
 d=D.meshes.new('Pressing');bm.to_mesh(d);bm.free();d.materials.append(m);return d
def box(pos,size,m,b=0,p=None,r=None):
 return obj(m.name,block(tuple(size),m,b),pos,p,r)
@lru_cache(None)
def roundmesh(m,n):
 bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=n//2,radius=1)
 for f in bm.faces:f.smooth=True
 d=D.meshes.new('Sculpt');bm.to_mesh(d);bm.free();d.materials.append(m);return d
def ball(pos,size,m,p=None,r=None,n=24):
 o=obj(m.name,roundmesh(m,n),pos,p,r);o.scale=(size,)*3 if type(size) in (int,float) else size;return o
@lru_cache(None)
def lathe(prof,m,n=40,closed=False):
 a=[(r*cos(j*2*pi/n),r*sin(j*2*pi/n),z) for r,z in prof for j in range(n)]
 f=[(i*n+j,i*n+(j+1)%n,((i+1)%len(prof))*n+(j+1)%n,((i+1)%len(prof))*n+j) for i in range(len(prof)-int(not closed)) for j in range(n)]
 return mesh('Turned',a,f,m)
X=(pi/2,0,0);Y=(0,pi/2,0)
def cyl(pos,r,h,m,p=None,rot=None,n=24):
 d=lathe(((0,-.5),(.97,-.5),(1,-.485),(1,.485),(.97,.5),(0,.5)),m,n)
 o=obj(m.name,d,pos,p,rot);o.scale=(r,r,h);return o
def ring(pos,r,w,m,p=None,rot=None):
 d=lathe(tuple((r+w*cos(i*pi/6),w*sin(i*pi/6)) for i in range(12)),m,48,True)
 return obj(m.name,d,pos,p,rot)
def bar(a,b,w,m,p=None,n=12):
 a,b=V(a),V(b);return cyl((a+b)/2,w,(a-b).length,m,p,(b-a).to_track_quat('Z','Y').to_euler(),n)
def tube(pts,w,m,p=None,soft=True):
 d=D.curves.new('Fillet','CURVE');d.dimensions='3D';d.resolution_u=5;d.bevel_depth=w;d.bevel_resolution=2;d.use_fill_caps=True;d.materials.append(m)
 q=d.splines.new('BEZIER' if soft else 'POLY');u=q.bezier_points if soft else q.points;u.add(len(pts)-1)
 for pt,co in zip(u,pts):
  if soft:pt.co=co;pt.handle_left_type=pt.handle_right_type='AUTO'
  else:pt.co=(*co,1)
 return obj(m.name,d,(0,0,0),p)
font=D.fonts.load('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf')
def label(txt,pos,h,m,p=None,rot=X):
 d=D.curves.new(txt,'FONT');d.body=txt;d.font=font;d.size=h;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.002;d.bevel_depth=0;d.materials.append(m)
 return obj(txt,d,pos,p,rot)
def lamp(pos,tgt,power,color,sz,p=None,typ='AREA'):
 d=D.lights.new('Luminaire',typ);d.energy=power;d.color=rgb(color)[:3]
 if typ=='AREA':d.shape='DISK';d.size=sz
 else:d.shadow_soft_size=sz
 return obj('Practical',d,pos,p,(V(tgt)-V(pos)).to_track_quat('-Z','Y').to_euler())
def key(o,f,**kwargs):
 for k,v in kwargs.items():setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
black=mat('Ink','101320',.12,.34); rubber=mat('Rubber','1c1a26',0,.64,grain=55)
cream=mat('Ivory','fff1cf',.12,.32);white=mat('Porcelain','fff8e2',0,.24)
gold=mat('Brass','ffae38',.64,.25);silver=mat('Nickel','daeaf6',.84,.22);steel=mat('Gunmetal','354254',.75,.26)
red=mat('Vermilion','e42316',.3,.26);teal=mat('Lagoon','00898b',.38,.22);yellow=mat('Mango','ffb10e',.3,.26)
navy=mat('Canvas','14203b',0,.73,grain=36);purple=mat('Plum','552140',.12,.6,grain=36)
hair=mat('Coffee','24121c',0,.45);skin=mat('Sienna','ad5936',0,.52);tan=mat('Caramel','ca7244',0,.49)
amber=mat('Filament','ffad41',0,.25,6);beam=mat('Xenon','ffefb4',.1,.22,12)
aqua=mat('Neon','55eeff',0,.2,5);rose=mat('Ruby','ff3545',0,.2,4);peach=mat('Marigold','ff6705')
sky=mat('Dusk','599ddd',0,.7,.65)
def eyes(head,m,skin,old):
 for a in (-1,1):
  pivot=rig('Blink',(.073*a,-.162,.012),head)
  ball((0,0,0),(.059,.035,.062),white,pivot)
  gaze=rig('Sight',(0,-.03,0),pivot)
  ball((0,0,0),(.034,.012,.04),hair,gaze);ball((0,-.008,0),(.021,.008,.029),black,gaze)
  ball((.008,-.015,.015),.007,beam,gaze)
  brow=rig('Brow',(.07*a,-.177,.083),head)
  tube([(-a*.056,0,-.014),(0,-.008,.006),(.048*a,.005,.01)],.016,hair,brow)
  if old:
   ring((.073*a,-.209,.012),.07,.007,gold,head,X)
   bar((.143*a,-.209,.012),(.187*a,.01,.015),.006,gold,head)
  for f,z in [(1,.9),(38,.9),(40,.1),(42,1),(94,1),(96,.1),(98,.86),(202,.86),(211,1.22),(264,1.22),(269,.08),(273,1)]:
   key(pivot,f,scale=(1,1,z))
   key(brow,f,location=(.07*a,-.177,.085+max(0,z-1)*.19))
  for f,x in [(1,0),(23,0),(26,m*.016),(78,m*.016),(83,0),(200,0),(207,m*.012),(236,m*.012)]:
   key(gaze,f,location=(x,-.03,-.013 if f>200 else 0))
def rider(p,i):
 k=1 if not i else -1; sk=skin if i else tan;shirt=yellow if not i else teal
 body=rig('Pilot',(0,.03,1.16),p)
 ball((0,.04,-.04),(.292,.198,.334),shirt,body)
 for a in (-1,1):
  tube([(a*.09,-.122,.155),(a*.128,-.163,.015),(a*.14,-.14,-.165)],.026,cream,body)
  ball((a*.248,0,.075),(.121,.135,.129),shirt,body)
  bar((a*.27,0,.067),(a*.32,-.16,-.075),.072,shirt,body)
  bar((a*.32,-.16,-.075),(a*.278,-.418,-.019),.059,sk,body)
  ball((a*.32,-.16,-.075),.065,sk,body)
  ball((a*.278,-.418,-.02),(.074,.067,.073),sk,body)
  for j in range(4):ball((a*(.227+.033*j),-.467,-.018),(.018,.028,.043),sk,body)
  ball((a*.221,-.423,.014),(.023,.051,.031),sk,body)
  bar((a*.298,-.31,-.05),(a*.291,-.34,-.04),.064,gold,body)
 bar((-.402,-.42,-.042),(.402,-.42,-.042),.024,black,body)
 bar((0,-.42,-.042),(0,-.55,-.38),.04,steel,body)
 cyl((0,0,.223),.091,.19,sk,body)
 ring((0,0,.197),.121,.045,red,body)
 h=rig('Expression',(0,-.045,.436),body)
 ball((0,0,0),(.202,.193,.235),sk,h,n=40)
 ball((0,-.058,-.091),(.163,.137,.149),sk,h,n=36)
 for a in [-1,1]:
  ball((a*.198,.005,-.018),(.045,.035,.065),sk,h)
  ball((a*.2,-.024,-.018),(.021,.01,.032),skin,h)
  ball((a*.204,-.012,-.076),.014,gold,h)
  ball((a*.173,-.056,.036),(.029,.063,.09),hair,h)
 eyes(h,k,sk,i)
 ball((0,-.196,-.038),(.042,.047,.053),sk,h)
 mouth=ball((0,-.193,-.132),(.048,.011,.012),hair,h)
 for f,z in [(1,.008),(204,.009),(211,.044),(247,.044),(256,.013)]:key(mouth,f,scale=(.042,.009,z))
 if i:
  for a in [-1,1]:
   ball((a*.057,-.2,-.087),(.072,.032,.029),hair,h,(0,a*.23,0))
   tube([(a*.056,-.204,-.085),(a*.126,-.188,-.09),(a*.155,-.17,-.062)],.013,hair,h)
  ball((0,.007,.145),(.232,.217,.16),red,h)
  for j in range(5):
   ring((0,0,.13+j*.026),.197-j*.009,.036,red if j!=1 else yellow,h,(.05,(-1)**j*.22,0))
  ball((0,-.219,.149),(.029,.017,.042),gold,h)
  ball((0,-.238,.149),.014,teal,h)
 else:
  ball((0,.02,.124),(.224,.211,.167),navy,h)
  for a in [-1,1]:
   ball((a*.19,.022,.014),(.045,.107,.138),navy,h)
   cyl((a*.224,.022,.014),.072,.025,gold,h,Y)
   ball((a*.085,-.174,.169),(.09,.043,.074),steel,h)
   ring((a*.085,-.208,.17),.067,.012,gold,h,X)
   tube([(a*.078,-.217,.211),(a*.111,-.215,.191)],.005,cream,h)
  for j in range(5):ball((.096-j*.043,-.139,.111),(.051,.053,.04),hair,h)
  ball((0,0,.288),.028,red,h)
 for f,turn,tilt in [(1,0,0),(22,0,.04),(34,.47,-.1),(67,.47,.06),(80,0,.02),(106,0,.14),(147,.08,-.07),(188,0,0),(204,0,0),(212,.21,-.22),(233,.23,.15),(249,.2,-.1),(335,.22,-.15)]:
  key(h,f,rotation_euler=(tilt,-turn*k*.17,turn*k))
  key(body,f,rotation_euler=(.05+.18*(f==233),k*tilt*.42,0))
 lamp((-.31,-.52,1.64),(0,0,1.54),10,'ffc281',.52,p)
 lamp((.31,.42,1.76),(0,0,1.52),19,'6de5ff',.38,p)
def wheel(x,y,p,paint):
 w=rig('Axle',(x,y,.297),p)
 ring((0,0,0),.217,.08,rubber,w,Y)
 cyl((0,0,0),.16,.158,steel,w,Y)
 for a in [-1,1]:
  ring((a*.069,0,0),.202,.009,cream,w,Y)
  ring((a*.084,0,0),.154,.012,silver,w,Y)
  cyl((a*.09,0,0),.133,.02,paint,w,Y)
  cyl((a*.103,0,0),.065,.038,silver,w,Y)
  for j in range(8):
   t=pi*j/4;cyl((a*.106,.094*cos(t),.094*sin(t)),.017,.014,black,w,Y,12)
 for j in range(36):
  t=j*pi/18
  for a in [-1,1]:box((a*.03,-.29*sin(t),.29*cos(t)),(.072,.018,.011),rubber,.004,w,(t,0,a*.38))
 return w
cars=[];wheels=[]
for i in range(2):
 layer(['01 • Monsoon','02 • Mirchi'][i])
 paint=[teal,red][i];trim=[yellow,cream][i];roof=[navy,purple][i]
 root=rig('Race '+str(i+1));cars.append(root)
 wheels.append([wheel(x,y,root,paint) for x,y in [(0,-.885),(-.68,.81),(.68,.81)]])
 p=rig('Suspension',(0,0,0),root)
 box((0,.3,.36),(1.38,1.86,.157),steel,.056,p)
 box((0,.34,.49),(1.46,1.85,.2),paint,.063,p)
 box((0,1,.706),(1.48,.62,.59),paint,.12,p)
 box((0,.89,1.314),(1.435,.69,1.3),roof,.146,p)
 box((0,-.673,.786),(1.413,.718,.589),paint,.21,p)
 box((0,-.614,1.046),(1.443,.75,.143),trim,.068,p)
 box((0,-.51,1.108),(1.3,.54,.06),steel,.024,p)
 # chromed bumper, fork, fender, lamp
 for a in (-1,1):
  bar((a*.123,-.886,.291),(a*.123,-.712,.729),.032,silver,p)
  bar((a*.124,-.886,.291),(a*.124,-.822,.477),.041,black,p)
  cyl((a*.153,-.886,.291),.045,.024,gold,p,Y)
  tube([(a*.236,-1.039,.58),(a*.58,-1,.58),(a*.702,-.862,.58),(a*.714,-.578,.58)],.031,silver,p)
  tube([(a*.31,-1.037,.637),(a*.572,-.992,.637),(a*.678,-.866,.637)],.009,trim,p)
  for j in range(4):box((a*(.37+.054*j),-1.035+.005*j,.768),(.023,.03,.119),black,.01,p,(0,.35*a,0))
  box((a*.575,-.988,.912),(.133,.061,.084),silver,.02,p)
  box((a*.575,-1.02,.912),(.113,.021,.067),amber,.01,p)
  tube([(a*.676,-.758,1.072),(a*.625,-.607,1.886),(a*.546,-.54,1.971),(a*.45,-.54,1.982)],.046,trim,p)
  bar((a*.67,.37,.51),(a*.67,.37,2.03),.034,silver,p)
  bar((a*.676,-.71,1.242),(a*.87,-.707,1.354),.014,silver,p)
  ball((a*.862,-.71,1.393),(.087,.041,.112),paint,p)
  ring((a*.862,-.739,1.393),.058,.007,gold,p,X)
  bar((a*.72,-.345,.545),(a*.72,-.345,1.057),.026,silver,p)
  box((a*.717,.594,.763),(.059,.888,.45),paint,.026,p)
  box((a*.75,.595,.888),(.021,.87,.05),trim,.01,p)
  box((a*.761,1.144,.745),(.041,.088,.237),rose,.018,p)
  label(['07','21'][i],(.754*a,.57,1.38),.396,cream,p,(pi/2,0,a*pi/2))
  tube([(a*.352,-1.038,.765),(a*.574,-1.004,.77),(a*.699,-.83,.77)],.009,gold,p)
 ball((0,-.903,.563),(.188,.397,.13),trim,p)
 tube([(0,-1.29,.561),(0,-1.25,.607),(0,-1.033,.68)],.012,gold,p)
 cyl((0,-1.034,.876),.204,.137,black,p,X)
 cyl((0,-1.105,.876),.182,.06,silver,p,X)
 ring((0,-1.149,.876),.155,.016,gold,p,X)
 ball((0,-1.145,.876),(.146,.046,.146),beam,p)
 for j in range(-4,5):bar((j*.026,-1.185,.814),(j*.026,-1.185,.938),.0027,cream,p)
 lamp((0,-1.232,.85),(0,-3,.06),46,'ffcc71',.32,p)
 box((0,-1.011,1.059),(.481,.039,.136),black,.012,p)
 label(['MH  07  •  007','MH  21  •  021'][i],(0,-1.033,1.06),.107,yellow,p)
 box((0,.312,2.025),(1.55,2.037,.256),roof,.127,p)
 box((0,.308,1.953),(1.566,2.032,.064),trim,.032,p)
 box((0,-.632,1.923),(1.455,.148,.128),paint,.055,p)
 box((0,-.237,2.177),(.536,.247,.179),gold,.058,p)
 box((0,-.36,2.179),(.481,.026,.127),amber,.013,p)
 label(['MONSOON','MIRCHI'][i],(0,-.382,2.181),.136,black,p)
 for j in range(-10,11):
  ball((j*.065,-.709,1.934),.021,[amber,beam,aqua][j%3],p,n=12)
  z=1.885-.032*cos(j*pi/5)
  ball((j*.065,-.699,z),(.039,.035,.044),peach if j%3 else yellow,p,n=12)
 for a in [-1,1]:
  for j in range(7):
   ball((a*.648,-.68-j*.006,1.851-.051*j),.032,[yellow,peach,red][j%3],p,n=12)
  bar((a*.754,-.42,2.107),(a*.754,1.04,2.107),.016,gold,p)
  bar((a*.74,1.04,1.953),(a*.754,1.04,2.108),.015,gold,p)
 rider(p,i)
 for f in range(1,386,3):
  drift=sin(f*.094+i*2)
  stop=math.exp(-((f-234)/7)**2)
  key(p,f,location=(0,0,.011*sin(f*.48+i)-.029*stop),rotation_euler=(.064*stop+.009*sin(f*.26),.036*drift+.015*sin(f*.56),0))
def path(t,i):
 q=1-i*2;v=8.35
 y=2.12+.26*i+v*(max(0,8.5-t)+.75*min(1,max(0,(10-t)/1.5))**2)
 move=min(1,max(0,(9.9-t)*1.2))
 return V((-q*(.972+.138*sin(t*2.3+i)*move),y+q*.55*sin(t*2.71)*move,0))
for i,car in enumerate(cars):
 for f in range(0,387,2):
  t=(f-1)/24;loc=path(t,i)
  key(car,f,location=loc,rotation_euler=(0,0,.039*cos(t*2.3+i)*(1-2*i)*min(1,max(0,10-t))))
  for w in wheels[i]:key(w,f,rotation_euler=((79-loc.y)/.297,0,0))
