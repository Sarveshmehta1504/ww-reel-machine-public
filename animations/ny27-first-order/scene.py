import bpy as b,json,os,random,math
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector as V
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='BLENDER_EEVEE';s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=67;s.render.fps=24;s.frame_end=1608
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.eevee.taa_render_samples=6
s.world=b.data.worlds.new('Dusk');s.world.color=(.24,.22,.27)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.film_transparent=False
random.seed(42)
mats={}
def mat(c):
 if c in mats:return mats[c]
 m=b.data.materials.new(c);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');col=tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 p.inputs['Base Color'].default_value=col;p.inputs['Roughness'].default_value=.47;p.inputs['Specular IOR Level'].default_value=.23
 if c.endswith('+'):p.inputs['Emission Color'].default_value=col;p.inputs['Emission Strength'].default_value=2.4
 if c.endswith('*'):p.inputs['Metallic'].default_value=.67;p.inputs['Roughness'].default_value=.24
 mats[c]=m;return m
def obj(n,data=None,parent=None,q=(0,0,0),c=None):
 o=b.data.objects.new(n,data);s.collection.objects.link(o);o.parent=parent;o.location=q
 if c:data.materials.append(mat(c))
 return o
def mesh(p,n,q,vs,fs,c,sub=0):
 d=b.data.meshes.new(n);d.from_pydata(vs,[],fs);d.update()
 for poly in d.polygons:poly.use_smooth=True
 o=obj(n,d,p,q,c)
 if sub:o.modifiers.new('Silk','SUBSURF').render_levels=sub
 return o
cache={}
def ball(p,q,r,c,n='Sculpt',rot=0):
 if c not in cache:
  b.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=18)
  tmp=b.context.object;d=tmp.data;d.materials.append(mat(c));cache[c]=d
  for f in d.polygons:f.use_smooth=True
  b.data.objects.remove(tmp,do_unlink=True)
 o=obj(n,cache[c],p,q);o.scale=r if isinstance(r,tuple) else (r,)*3;o.rotation_euler.y=rot;return o
def box(p,q,r,c,w=.024,n='Block'):
 x,y,z=[a*.5 for a in r];vs=[(i*x,j*y,k*z)for k in (-1,1)for j in (-1,1)for i in (-1,1)]
 o=mesh(p,n,q,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],c)
 for f in o.data.polygons:f.use_smooth=False
 if w:
  a=o.modifiers.new('Round','BEVEL');a.width=w;a.segments=5;a.harden_normals=True
 return o
def lathe(p,q,rows,c,n='Form'):
 vs=[];fs=[];N=36
 for i,(z,x,y,d) in enumerate(rows):
  for j in range(N):
   u=j*2*pi/N;vs.append((x*sin(u),d-y*cos(u),z))
   h=i*N+j;l=i*N+(j+1)%N
   if i:fs.append((h-N,l-N,l,h))
 fs.extend([tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))])
 return mesh(p,n,q,vs,fs,c,2)
def line(p,pts,r,c,n='Stroke',weights=None):
 d=b.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=3;d.resolution_u=6;d.use_fill_caps=True
 a=d.splines.new('BEZIER');a.bezier_points.add(len(pts)-1)
 for i,(z,pt) in enumerate(zip(a.bezier_points,pts)):
  z.co=pt;z.handle_left_type=z.handle_right_type='AUTO'
  if weights:z.radius=weights[i]
 return obj(n,d,p,c=c)
def ring(p,q,w,h,r,c):
 return line(p,[(q[0]+w*cos(i*pi/8),q[1],q[2]+h*sin(i*pi/8))for i in range(17)],r,c)
font=b.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Black.ttf')
def txt(p,q,t,w,c,ext=.003):
 d=b.data.curves.new(t,'FONT');d.body=t;d.align_x='CENTER';d.align_y='CENTER';d.font=font;d.extrude=ext;d.bevel_depth=.002
 o=obj(t,d,p,q,c);o.rotation_euler.x=pi/2;b.context.view_layer.update();o.scale=(w/max(.001,o.dimensions.x),)*3;return o
def key(o,*names):
 for name in names:o.keyframe_insert(data_path=name,frame=f)
def area(p,q,target,power,size,col):
 d=b.data.lights.new('Light','AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=col;d.use_custom_distance=True;d.cutoff_distance=7.8
 o=obj('Light',d,p,q);o.rotation_euler=(V(target)-V(q)).to_track_quat('-Z','Y').to_euler()
night='102241';gold='f3ad43*';ink='20192a';white='fff3d9';bulb='ffbe57+';black='160f1b';wine='541828'
def stage(i,n):
 p=obj(n,q=(i*11,0,0))
 area(p,(-2.6,-3,5.1),(0,0,2.42),410,3.15,(1,.78,.58));area(p,(2.5,-2.6,3.2),(0,0,2.6),184,3,(.54,.77,1));area(p,(1.4,1.3,4.4),(0,0,2.4),375,2,(1,.64,.32))
 return p
def room(p,k):
 box(p,(0,2.35,2),(9,.18,8),'184653' if k!=4 else night)
 for i in range(-10,11):box(p,(i*.36,2.18,.6),(.35,.1,2.52),'11323e')
 box(p,(0,2.09,1.88),(8,.18,.1),gold)
 for x in [-1.63,1.63]:
  box(p,(x,2.1,3.05),(1.48,.18,2.12),'703621',.05)
  box(p,(x,1.98,3.05),(1.34,.09,1.96),night)
  for j in range(17):
   ball(p,(x+random.uniform(-.59,.59),1.91,random.uniform(2.18,3.82)),random.uniform(.016,.049),random.choice([bulb,'55bfea+','ff7050+']))
  for d in [-.65,0,.65]:box(p,(x+d,1.86,3.05),(.042,.05,2.03),'0c2836')
  box(p,(x,1.86,3.25),(1.36,.05,.038),'0c2836')
 box(p,(0,2.03,3.18),(1.58,.1,1.77),'0a2836')
 if k==2:
  for h in (0,.09):line(p,[(-.47,1.94,3.73+h),(0,1.94,3.53+h),(.47,1.94,3.73+h)],.024,gold)
  txt(p,(0,1.94,3.29),'POLICE',1.12,'ffc561')
 else:txt(p,(0,1.94,3.52),'2027',1.12,'ffbf55')
 for a in range(-2,2):
  pts=[(a*1.45+j*.145,1.7,4.26-.37*sin(j*pi/10))for j in range(11)]
  line(p,pts,.009,ink)
  for j,v in enumerate(pts[:-1]):ball(p,v,.042,bulb if j%3 else 'fc6044+')
 box(p,(0,-1.01,1.27),(4,1.02,.16),'7e4228',.045)
 box(p,(0,-1,1.13),(4,.92,.14),gold)
def between(o,a,b,h):
 v=V(b)-V(a);o.location=(V(a)+V(b))/2;o.scale.z=v.length/2+h;o.rotation_mode='QUATERNION';o.rotation_quaternion=v.to_track_quat('Z','Y');key(o,'location','rotation_quaternion','scale')
motion=json.load(open('mouth.json'))
def beat(t,ls,w=.26):return sum(exp(-((t-a)/w)**2) for a in ls)
def ease(t,a,d=.46):
 z=min(1,max(0,(t-a)/d));return z*z*(3-2*z)
def span(t,a,h,d=.46):return ease(t,a,d)-ease(t,h,d)
ranges={1:[(0,10.5),(11.8,14.7),(18.9,24.55),(26,28.6),(33.7,38.55),(48,50.7),(52,55.55),(56.6,61.7)],2:[(3.5,5.5),(9,12.6),(15,17),(22.7,27.9),(35,36),(48,50),(54.4,57.3),(58.8,62)],3:[(26.9,35),(37.4,48.8),(56.8,62)],4:[(15,20.6),(47.8,52.5),(56,60)]}
def cast(k):
 global f
 root=stage(k,['','Sharma','Inspector Dev','Aryan','Commuter'][k]);room(root,k) if k!=4 else bus(root)
 skin=['','c87749','aa5d3a','d48c5b','995039'][k];ear=['','ac5034','8e4028','c56543','843a26'][k]
 coat=['','9e2532','b39764','046478','423782'][k];cloth=['','f9e5be','b99b68','0c546a','453784'][k];hair=['','332028','211a22','281823','211622'][k]
 body=obj('Spine',parent=root,q=(0,0,1.34));w=[0,.75,.68,.59,.59][k]
 lathe(body,(0,0,0),[(-.53,.54,.33,0),(-.1,w*.97,.41,-.04),(.27,w,.43,-.04),(.65,w,.34,0),(.78,w*.9,.29,0),(.85,.24,.22,0)],coat,'Tailoring')
 ball(body,(0,0,.86),(.214,.2,.34),skin)
 lathe(body,(0,0,0),[(.68,.32,.33,0),(.82,.29,.27,0),(.92,.235,.24,0)],cloth if k!=1 else wine)
 for i in [-1,1]:
  line(body,[(i*.2,-.156,.88),(i*.29,-.239,.76),(0,-.39,.51)],.036,cloth if k!=1 else gold)
  if k==2:
   box(body,(.46*i,-.06,.777),(.39,.32,.064),'665137').rotation_euler.y=i*.14
   for j in range(2):ball(body,(i*(.43+j*.108),-.231,.79-j*.018),.037,gold)
   box(body,(.338*i,-.336,.415),(.282,.04,.165),'8a7047')
   if i==1:box(body,(.337,-.366,.56),(.25,.035,.077),ink);txt(body,(.337,-.395,.56),'DEV',.16,white)
  if k==3:line(body,[(i*.24,-.14,.84),(i*.17,-.36,.48),(0,-.497,.15)],.021,'f69d32')
 for i in range(3):ball(body,(0,-.413-.024*i,.48-.157*i),.027,gold if k<3 else ink)
 if k==3:box(body,(0,-.516,.09),(.26,.035,.21),white);txt(body,(0,-.539,.1),'TECH',.19,night)
 head=obj('Neck pivot',parent=body,q=(0,-.04,1.388))
 wide=[0,1.095,.976,.947,.957][k];head.scale=(wide,1,1 if k!=2 else 1.065)
 lathe(head,(0,0,0),[(-.557,.112,.151,-.12),(-.51,.317,.301,-.084),(-.357,.491 if k<3 else .415,.402,-.046),(-.13,.54,.49,.015),(.1,.514,.48,.02),(.36,.466,.445,.04),(.55,.32,.312,.055),(.606,.123,.134,.055)],skin,'Face')
 eyes=[];brows=[];stache=[]
 for i in [-1,1]:
  ball(head,(i*.512,.004,-.08),(.107,.081,.16),skin,rot=i*.19);ball(head,(i*.549,-.07,-.08),(.05,.018,.093),ear)
  if k==1:ball(head,(i*.47,.074,.151),(.072,.25,.233),hair)
  eye=obj('Eyelids',parent=head,q=(i*.2,-.413,.015))
  eye.rotation_euler.z=i*.267
  ball(eye,(0,0,0),(.145,.081,.109),white)
  gaze=obj('Gaze',parent=eye,q=(0,-.073,.0));ball(gaze,(0,0,0),(.067,.024,.072),'593428');ball(gaze,(0,-.011,.003),(.057,.023,.064),'190f15')
  ball(gaze,(-.022,-.034,.037),.017,'fff8ed+');ball(gaze,(.024,-.034,-.014),.006,white)
  line(eye,[(-.141,-.024,.014),(0,-.053,.102),(.141,-.024,.014)],.013,hair,weights=[.25,1,.4])
  eyes.append((eye,gaze))
  brow=obj('Brow',parent=head,q=(i*.198,-.439,.19));brow.rotation_euler.z=.37*i
  line(brow,[(-i*.137,0,-.01),(i*.016,-.01,.03),(i*.155,.034,.006)],.042 if k<3 else .033,hair,weights=[.45,1,.1]);brows.append(brow)
  if k in (1,4):
   ring(head,(.201*i,-.546,.01),.18,.161,.014,gold if k==1 else black);line(head,[(.372*i,-.546,.026),(.47*i,-.325,.024),(.535*i,.03,.038)],.013,ink)
  if k in [1,2]:
   m=obj('Whisker',parent=head,q=(0,-.509,-.185))
   line(m,[(0,0,0),(.073*i,-.01,.008),(.17*i,.033,-.012),(.25*i,.079,.021 if k==2 else -.035)],.052 if k==2 else .043,hair,weights=[.7,1.1,.77,.04]);stache.append(m)
 if k in (1,4):line(head,[(-.037,-.549,.05),(0,-.56,.064),(.037,-.549,.05)],.014,ink)
 ball(head,(0,-.435,-.038),(.078,.083,.153),skin)
 ball(head,(0,-.503,-.119),(.127 if k==1 else .104,.117,.089),'d87a4a' if k in (1,3) else 'aa5735')
 for i in [-1,1]:ball(head,(.064*i,-.571,-.17),(.024,.016,.012),ear)
 ball(head,(0,.156,.212),(.51,.416,.453),hair)
 if k==2:
  ball(head,(0,.04,.461),(.602,.554,.22),'9d7645')
  ball(head,(0,-.004,.37),(.526,.51,.11),'4e3225')
  ball(head,(0,-.389,.332),(.474,.289,.045),'241c22')
  ball(head,(0,-.514,.465),(.096,.028,.11),gold);txt(head,(0,-.548,.463),'D',.106,white)
 elif k==4:
  ball(head,(0,.005,.422),(.56,.527,.303),'d95426')
  ball(head,(0,-.336,.321),(.549,.443,.047),'da6429')
  ball(head,(0,-.513,.472),(.097,.02,.084),white)
  txt(head,(0,-.54,.472),'27',.121,night)
 elif k!=1:
  for j in range(8):
   x=(j-3.5)*.115
   ball(head,(x,-.178,.462-.126*(x/.41)**2+.054*sin(j*.68)),(.163,.26,.197),hair,rot=.53)
  for i in [-1,1]:ball(head,(i*.468,.03,.182),(.073,.254,.235),hair)
 else:
  for i in [-1,1]:
   for j in range(4):ball(head,(i*(.465-j*.018),-.024,.208+.049*j),(.077,.198,.093),'483038',rot=-.27*i)
  for j in range(3):line(head,[(-.28,-.184,.43+j*.024),(-.11,-.168,.564+j*.02),(.151,-.193,.53+j*.019)],.011,hair,weights=[1,.9,.08])
 # mouth on a convex moving jaw
 jaw=obj('Jaw',parent=head,q=(0,-.431,-.284))
 ball(jaw,(0,.098,-.091),(.257,.113,.133),skin)
 lips=obj('Speech',parent=jaw)
 ball(lips,(0,0,0),(.182,.028,.093),'441523')
 ball(lips,(0,-.019,-.042),(.117,.014,.039),'d76566')
 ball(lips,(0,-.019,.049),(.149,.014,.033),'fff3e1')
 lip=line(jaw,[(-.18,0,0),(0,-.029,0),(.18,0,0)],.014,'8a3629',weights=[.4,1,.4])
 corners=[]
 for side in (-1,1):
  corners.append(line(jaw,[(0,0,0),(.042*side,.002,.008),(.077*side,.009,.036)],.014,'762e26',weights=[1,.93,.25]))
 arms=[]
 for i in [-1,1]:
  upper=ball(body,(0,0,0),(.149,.164,1),cloth);fore=ball(body,(0,0,0),(.119,.125,1),cloth);hand=obj('Wrist',parent=body)
  ball(hand,(0,0,0),(.122,.073,.142),skin)
  digits=[]
  for j in range(4):
   digit=obj('Knuckle',parent=hand,q=(i*(j-1.5)*.052,0,.077-abs(j-1)*.013));digit.rotation_euler.y=(j-1.5)*i*.127
   ball(digit,(0,0,.055),(.034,.044,.088-.006*abs(j-1)),skin)
   ball(digit,(0,-.023,.126),(.031,.037,.06-.006*abs(j-1)),skin,rot=.047*i);digits.append(digit)
  ball(hand,(-.107*i,-.037,.028),(.051,.047,.116),skin,rot=-i*.68)
  if i==1 and k in (1,4):
   box(hand,(0,.065,.113),(.277,.058,.496),'112236',.026)
   for j in range(2):ball(hand,(.076,-.001,.291-j*.058),.029,black)
  arms.append((upper,fore,hand,digits))
 events=[[],[1.2,4.96,6.03,7.76,8.6,9.5,12.4,14,20.21,21.85,23.28,34.88,35.64,36.97,49.2,52.7,53.77,54.49,58.44],[4.53,10.34,11.4,16.31,24.46,25.64,26.63,35.5,55.39,55.9,59.4],[27.78,28.64,29.85,30.85,32.4,33.52,38.34,39.6,41.16,42.87,43.92,45.7,46.7,47.38,57.68],[16.65,18.53,19.15,48.78,50.03,50.92,51.73,57.8]][k]
 looks=[[],[(0,.16,.03),(3,.31,0),(5.5,.04,.17),(6.6,.26,0),(8.89,.13,-.1),(9.33,.29,.02),(11.98,-.24,-.42),(19.46,-.17,-.31),(20.24,.24,.03),(22.2,.38,.04),(23.1,.2,0),(26.5,-.33,-.03),(34.76,-.34,.02),(36.12,-.11,-.06),(36.82,-.33,.01),(48,-.25,-.34),(52.75,-.25,-.31),(53.49,.21,.08),(56.96,.08,.31),(59.2,-.23,.08)],[(0,-.32,.045),(10.96,-.23,-.06),(11.29,-.25,.01),(15,-.05,-.22),(23.75,-.37,.04),(24.9,-.1,.13),(25.54,-.29,.03),(26.4,-.33,.03),(54.66,-.27,-.16),(55.15,-.19,0),(55.54,-.18,-.19),(56.09,-.29,.01),(59.3,.03,.29)],[(0,.27,.02),(28.15,-.24,-.32),(29.43,.24,.01),(31.46,-.19,-.22),(32.7,.2,.04),(37.65,.23,.04),(39.32,.08,0),(40.6,0,0),(42.84,-.21,-.15),(46.26,.11,0),(57,.18,.25)],[(0,.2,-.31),(17.65,-.27,.12),(18.1,.22,-.33),(18.79,-.32,.1),(48,.18,-.34),(49.76,.02,0),(56,.05,.3)]][k]
 def aim(t):
  x,y=looks[0][1:]
  for a,j,l in looks[1:]:
   q=ease(t,a,.38);x=x*(1-q)+j*q;y=y*(1-q)+l*q
  return x,y
 for f in range(1,1609):
  t=(f-1)/24
  if not any(a<=t<=z for a,z in ranges[k]):continue
  x,y=aim(t);gx,gy=aim(t+.207);bx,by=aim(t-.13)
  punch=beat(t,events,.15);prep=beat(t+.18,events,.18);drift=sin(t*2.18+k);slow=sin(t*1.09+2*k)
  happy=span(t,52.23,67,.55) if k!=3 else span(t,40.45,67,.79)
  if k==4:happy+=span(t,48.36,51.95)
  shock=beat(t,events,.34)
  row=motion.get(str(f),[0]*5);a,o,ee,pres=row[1:] if row[0]==k else (0,0,0,0)
  blink=beat(t,[2.14,4.61,6.97,9.29,11.06,12.23,14.95,17.88,19.61,22,24.05,25.31,27.28,28.07,31.54,33.8,34.91,36.51,38.94,40.62,43.31,45.86,48.19,49.73,51.47,53.35,55.64,57.59,59.39,60.31],.068)
  body.rotation_euler=(.059+.035*drift-.15*by+.071*beat(t-.08,events,.27)-.049*prep,.048*slow+.055*bx+.023*drift,bx*.52+.049*sin(t*1.67))
  body.location=(.081*slow+.052*bx,.032*drift-.066*shock,1.34+.018*drift+.013*prep-.016*punch);key(body,'rotation_euler','location')
  head.rotation_euler=(y*.78+prep*.081-.093*punch-.05+.021*sin(4*t),-.091*sin(t*1.49+k)+.031*drift+.075*shock*slow,x*.65+.031*sin(t*3.36))
  head.location.z=1.388+.012*prep-.018*punch;key(head,'rotation_euler','location')
  for j,(eye,gaze) in enumerate(eyes):
   eye.scale.y=.38+.62*(1-blink);eye.scale.z=max(.064,(1-1.18*blink)*(.88+.162*shock-.139*happy+.034*drift));key(eye,'scale')
   gaze.location.x=(gx-x)*.135+.038*x+(.008 if not j else -.008)+.002*sin(12*t);gaze.location.z=(gy-y)*.105+.055*y+.004*drift;key(gaze,'location')
   br=brows[j];i=j*2-1;br.location.z=.183+.042*shock-.026*blink+.026*i*slow+.015*happy
   br.rotation_euler.y=i*((-.058 if k==2 else .114)+.18*drift-.23*punch+.18*happy);key(br,'location','rotation_euler')
  jaw.location.z=-.276-.049*a+.01*happy;key(jaw,'location')
  lips.scale=(.79-.32*o+.22*ee+.12*a+.24*happy,1,.013+.944*a+.22*happy*(1-pres));key(lips,'scale')
  lip.scale.x=lips.scale.x;lip.location.z=-.091*lips.scale.z;key(lip,'location','scale')
  for j,cr in enumerate(corners):
   cr.location=(.147*(2*j-1)*lips.scale.x,-.013,0);cr.scale=(.004+happy,1,.004+happy);key(cr,'location','scale')
  for j,m in enumerate(stache):
   m.rotation_euler.y=(1-2*j)*(.21*happy+.044*shock+.068*a);key(m,'rotation_euler')
  for j,(up,lo,hand,fingers) in enumerate(arms):
   i=2*j-1;phone=j and k in (1,4)
   beats=events[j::2]
   gest=beat(t+.049,beats,.33);hold=beat(t-.16,beats,.54)
   if phone:
    raised=span(t,11.7,20.31)+span(t,48,53.77) if k==1 else 1-span(t,18.43,47)
    target=(.56-.265*raised+.035*drift,-.607-.214*raised,.25+.642*raised+.071*gest+.031*slow)
    hand.rotation_euler=(.06+.193*raised,-.148-.19*raised,.23)
   else:
    amt=.55*gest+.31*hold
    target=(i*(.518+.186*slow-.162*gest+.073*drift),-.68-.112*hold+.045*drift,.174+amt+.044*drift)
    hand.rotation_euler=(1.08-.82*amt+.22*slow,i*(.3*drift-.53*gest),i*(.25+.73*hold))
   shoulder=V((i*(w-.053),.002,.605+.044*gest));target=V(target)
   pole=V((i*.92,-.16,-.86));v=(target-shoulder).normalized();u=(pole-v*pole.dot(v)).normalized()
   elbow=(target+shoulder)*.5+u*sqrt(max(.016,.523**2-(target-shoulder).length**2/4))
   between(up,shoulder,elbow,.122);between(lo,elbow,target,.075)
   hand.location=target;key(hand,'location','rotation_euler')
   if f%3==1:
    for l,d in enumerate(fingers):
     d.rotation_euler.x=(-1.55 if phone else -.27-.37*hold-.11*l+.15*sin(t*3+l));key(d,'rotation_euler')
 print('actor',k,flush=True)
def bus(p):
 global f
 box(p,(0,2,2),(8,.2,6),'0c1c3a')
 for j in range(14):
  o=ball(p,(0,1.82,random.uniform(1.85,3.78)),(.11,.032,.044),random.choice([bulb,'f54431+','53c8ff+']))
  for a in [14,20,48,53]:
   f=round(a*24)+1;o.location.x=(j-7)*.82+(a-17 if a<30 else a-51);key(o,'location')
 for j in [-1,1]:
  box(p,(.91*j,1.21,2.54),(.137,.16,3.26),'307282')
  line(p,[(j*.801,.77,1),(j*.801,.77,3.87)],.035,gold)
 box(p,(0,1.3,3.92),(5,.19,.13),'1e7591')
 for x in [-1,0,1]:
  line(p,[(x,1.08,3.93),(x,1.08,3.63)],.026,ink)
  ring(p,(x,1.08,3.525),.109,.103,.028,'fc8431')
 box(p,(0,.56,1.28),(1.79,.32,1.62),'12799c',.14)
for k in range(1,5):cast(k)
cam=obj('Director',b.data.cameras.new('Portrait'));s.camera=cam;cam.data.lens=58
def shot(t,k,z=2.498,width=1.98,x=0,y=0,dx=0):
 global f
 f=round(t*24)+1
 if f>1:
  f-=1;cam.location.x+=.104;cam.location.y+=.246;cam.rotation_euler=(V(focus)-cam.location).to_track_quat('-Z','Y').to_euler();key(cam,'rotation_euler','location');f+=1
 focus[:]=[11*k+x,y,z];cam.location=(k*11+x+dx,y-width*58/20.25,z+.072);cam.rotation_euler=(V(focus)-cam.location).to_track_quat('-Z','Y').to_euler();key(cam,'rotation_euler','location')
 s.timeline_markers.new(str(k)+' | '+str(t),frame=f)
focus=[0,0,0]
if os.path.exists('sets.py'):exec(open('sets.py').read())
else:
 for v in [(0,1),(10,2),(15,4),(27,3),(34,1),(38,3),(52,1),(55,2)]:shot(*v)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('First-Order.blend'),compress=True)
