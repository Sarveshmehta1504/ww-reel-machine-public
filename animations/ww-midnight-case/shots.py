# Shared insert sets, spatially separated from the interview.
tag('Evidence')
def anchor(name,pos):return pivot(name,pos)
def show(o,start,end):
 pin(o,[(F(start)-1,(0,)*3),(F(start),(1,)*3),(F(end)-1,(1,)*3),(F(end),(0,)*3)],prop='scale')
def display(n,w,h,pos,p):
 m=image_mat(n,Path('assets/tex')/(n+'.png'),emit=.86,rough=.98)
 m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=.02
 return textured_quad(n,w,h,m,pos,p)
def handset(pos,label):
 p=anchor(label,pos)
 box((0,0,0),(.098,.012,.194),ink,.005,p)
 box((.048,0,.034),(.004,.006,.025),gold,.002,p)
 for n,u,v in [('sale',0,24.5),('wait',24.5,97.32),('book',97.32,101.68),('done',101.68,116)]:
  show(display(n,.088,.18,(0,-.0064,0),p),u,v)
 a=pivot('Progress wheel',(0,-.007,0),p)
 for i in range(12):
  u=i*pi/6
  box((.013*sin(u),0,.013*cos(u)),(.002,.0008,.006),[ink,ink,aqua,cream][i//3],.0003,a,(0,u,0))
 pin(a,[(1,(0,0,0)),(N,(0,N*.203,0))]);show(a,24.5,97.32)
 return p
phone=handset((0,-.25,.887),'Test device')
pin(phone,[(1,(0,0,0)),(F(23.48),(0,0,0)),(F(23.52),(1,1,1))],prop='scale')
pin(phone,[(1,(-.17,0,0)),(F(26.55),(-.17,0,0)),(F(27.6),(-.24,.05,.1)),(F(29.33),(-.17,0,0))])
pin(phone,[(1,(0,-.25,.887)),(F(26.55),(0,-.25,.887)),(F(27.6),(0,-.25,1.24)),(F(29.33),(0,-.25,.887))],prop='location')
box((0,-.246,.788),(.125,.072,.019),ink,.006)
# arm and fingertips contacting the device in macro views
finger=paint('Warm skin','a56949',.52)
thumb=anchor('Touch',(.05,-.29,.83))
oval((.016,-.02,-.021),(.014,.016,.051),finger,thumb,(0,-.66,.1))
oval((-.012,-.009,.013),(.012,.011,.02),finger,thumb,(0,-.58,0))
oval((-.011,-.019,.018),(.008,.002,.011),paint('Nail','ce9774'),thumb,(0,-.58,0))
pts=[]
for t in [24.48,33.74,97.31,101.66]:
 pts.extend([(F(t-.34),(.15,-.37,.79)),(F(t-.075),(.029,-.299,.829)),(F(t),(.025,-.282,.829)),(F(t+.28),(.159,-.37,.79))])
pin(thumb,pts,prop='location')
lap=anchor('Report',(.192,.136,.788))
box((0,0,0),(.41,.28,.012),ink,.005,lap)
for i in range(11):
 for j in range(5):box(((i-5)*.032,j*.028-.038,.009),(.028,.024,.005),aqua,.001,lap)
lid=pivot('Lid',(0,.135,.13),lap,(-.14,0,0))
box((0,0,0),(.41,.015,.254),ink,.006,lid)
for n,u,v in [('track',0,51.8),('audit',51.8,91.44),('repair',91.44,116)]:show(display(n,.387,.237,(0,-.008,0),lid),u,v)
show(lap,34.46,96.03)
# Route 27 bus with passing streets
tag('Last stop')
metal=paint('Chrome','abb6b4',.25,.74);navy=paint('Vinyl','104957',.47)
def bus(x,y,z):return x,y-12,z
box(bus(0,.92,1.5),(8,.1,3.4),aqua)
box(bus(0,.84,1.66),(4,.04,1.13),ink,.018)
box(bus(0,.8,1.65),(3.92,.02,1.035),paint('Dusk','47728c',emit=.3))
city=anchor('Outside',bus(0,.74,0))
for i in range(23):
 x=i*.53-5.8;h=ran(1.27,2.15)
 box((x,0,h/2),(.5,.025,h),navy,p=city)
 for k in range(2):
  for z in range(4):box((x-.13+.24*k,-.03,h-.11-z*.17),(.115,.015,.08),pick([white,ink,gold]),p=city)
pin(city,[(F(62),bus(3,.74,0)),(F(71),bus(-3,.74,0))],prop='location')
for x in [-.77,.68]:
 cyl(bus(x,.46,1.42),.023,2.84,metal)
for z in [1.29,1.48]:cyl(bus(0,.66,z),.011,4,metal,r=Y)
for x in [-.75,0,.75]:
 box(bus(x,.33,.99),(.67,.195,.92),navy,.075)
 box(bus(x,-.029,.56),(.68,.61,.16),navy,.065)
blue=paint('Denim','1855a1',tex=55)
r,ar=cast.build_body('Commuter',blue,blue,ink,finger,bus(0,0,-.22),-.21)
# Fourth portrait on the local cast sheet
cast.samples[3]=np.array(json.load(open('assets/points.json')))[3]
h,_=cast.build_head(3,'Passenger',r,[],[],[])
for child in h.children:
 if child.type=='MESH' and child.active_material and child.active_material.name.startswith(('Black silk','Gold')):child.hide_render=True
m=B.objects['Passenger_skin'].active_material
for node in m.node_tree.nodes:
 if node.type=='TEX_IMAGE':node.image=cast.sheet_img
uv=B.objects['Passenger_skin'].data.uv_layers.active
for pt in uv.data:pt.uv=(pt.uv.x+.5,pt.uv.y-.5)
for a,(arm,fore,hand) in ar.items():
 arm.rotation_euler.x=-.48 if a=='R' else -.31
 fore.rotation_euler.x=-1.94 if a=='R' else -.78
 fore.rotation_euler.z=-.42 if a=='R' else .26
 if a=='R':
  for t,v in [(62,-1.94),(65,-2.08),(68.75,-2.02),(69.95,-1.94),(71.35,-.63)]:key(fore,F(t),rotation_euler=(v,0,-.42))
  hand.rotation_euler.x=-.27
for sg in [-1,1]:
 thigh=oval((sg*.114,-.23,.73),(.101,.31,.109),ink,r)
 for t,u in [(62,1),(70.21,1),(70.89,.01)]:key(thigh,F(t),scale=(.101,.31*u,.109))

device=box((0,.024,-.102),(.096,.018,.194),ink,.006,ar['R'][2],(-.49,0,0))
for t,az,ax in [(62,.12,.15),(64,.18,.31),(67,.22,.36),(69,.2,.29),(69.8,.62,-.12),(70.44,.75,-.14),(72,.12,.19)]:
 key(h,F(t),rotation_euler=(ax,.08,az))
for t,z,x in [(62,-.22,0),(69.7,-.22,0),(70.3,-.15,.01),(70.97,.04,.09),(71.8,.04,.79),(72.6,.037,1.54)]:
 key(r,F(t),location=bus(x,0,z))
lamp(bus(-.72,-1.1,2.11),bus(0,0,1.4),55,'ffedcf',1)
lamp(bus(.82,.48,2.1),bus(0,0,1.44),43,'70ceff',.8)
# Closing sign
tag('January')
base=anchor('Sign',(0,16,1.8))
box((0,.86,0),(10,.02,8),ink,p=base)
for i in range(180):
 x=ran(-1.6,1.6);z=ran(-1.9,1.9)
 if abs(z)<.71 and abs(x)<.9:continue
 oval((x,ran(.26,.84),z),ran(.002,.009),pick([white,glow,gold]),base,n=8)
enamel=paint('Celebration gold','ffb746',.25,.68,.39)
for i,n in enumerate('2027'):
 o=text(n,((i-1.5)*.23,0,.047),.52,enamel,base,font='Arial Bold')
 o.data.extrude=.034;o.data.bevel_depth=.005
 for u,v in [(0,-1.3),(10,.04),(15,0)]:key(o,F(110.21)+i*2+u,rotation_euler=(pi/2+v,0,0))
text('HAPPY NEW YEAR',(0,0,.369),.117,white,base)
lamp((1.2,14.75,2.4),(0,16,1.8),91,'ffce7e',1.25)
lamp((-.7,14.9,2.75),(0,16,1.8),62,'fff6e9',.83)
tag('Camera')
lens=B.cameras.new('Primes');lens.sensor_fit='HORIZONTAL';lens.clip_start=.007;lens.dof.use_dof=True;lens.dof.aperture_blades=7
cam=s.camera=obj(lens,name='Case camera')
shots=[]
def cut(t,n,eye,target,mm,zoom=1.072,ap=7):shots.append((F(t),n,V(eye),V(target),mm,zoom,ap))
def close(t,j,mm=68,dx=0):
 eye=[(.07+dx,.61,1.465),(.12+dx,-.52,1.47),(-.09+dx,.61,1.465),(-.19,.26+dx,1.55)][j]
 target=[(.435,-.609,1.334),(0,.706,1.345),(-.435,-.6,1.334),(1.11,.06,1.43)][j]
 cut(t,['Owner','Inspector','Agent','Developer'][j],eye,target,mm)
def wide(t):cut(t,'Desk',(.69,1.42,1.59),(-.04,-.58,1.26),43,1.05,10)
def mobile(t):cut(t,'Mobile',(.027,-.614,.949),(0,-.252,.886),83,1.06,11)
def laptop(t):cut(t,'Report',(.18,-.35,1.06),(.192,.27,.918),51,1.083,10)
cut(0,'Money',(-.073,-26.01,.38),(0,-25,.212),59,1.105,13)
wide(3.43);close(4.67,0);close(6.5,1,73);close(9.17,0,60);wide(11.53);close(13.53,2);close(16.78,1);close(19.61,0,73);close(20.56,2,65,.08)
close(23.55,1,65);mobile(24.11)
cut(25.45,'Spinning',(.23,-.54,1.13),(0,-.05,2.73),40)
close(26.64,0);close(29.49,1,72,-.24);close(31.89,0,60,.08);mobile(33.21);close(34.46,2);laptop(36.26);close(39.96,1,71);close(41.66,0,65)
cut(44.64,'Entry',(.35,1.11,1.64),(1.49,-.75,1.45),53)
close(47.02,3,60);close(50.04,0,68);close(53.42,3);laptop(54.62);close(57.31,0);close(58.07,1,63);wide(60.8);close(62.27,2,71)
cut(63.57,'Bus',bus(.32,-1.57,1.52),bus(0,0,1.29),71)
mobile(65.46)
cut(67.39,'Waiting',bus(.31,-1.28,1.485),bus(0,0,1.309),64)
cut(69.65,'Exit',bus(.45,-1.75,1.55),bus(.12,0,1.46),67)
close(72.37,2,61);close(73.78,0);close(75.79,2,65);laptop(78.12);close(80.04,2,75);close(82.35,3,66);close(85.73,0,71);close(88.06,1,64);close(91.43,3,65);laptop(92.92);close(95.68,1,62);mobile(96.79);close(98.82,0,67);mobile(101.18);close(102.1,1,71);wide(104.33);close(105.68,0,62);close(108.51,1,65);cut(110.21,'New Year',(.13,13.88,1.77),(0,16,1.8),55,1.085)
for idx,(a,n,eye,tar,mm,z,ap) in enumerate(shots):
 b=shots[idx+1][0]-1 if idx+1<len(shots) else N
 s.timeline_markers.new(n,frame=a)
 for f,u in [(a,0),(b,1)]:
  delta=V((.055 if n not in ['Mobile','Report'] else .017,0,-.013))*u
  e=eye+delta
  key(cam,f,location=e,rotation_euler=(tar-e).to_track_quat('-Z','Y').to_euler());key(lens,f,lens=mm*(1+u*(z-1)))
  key(lens.dof,f,focus_distance=(tar-e).length-(.105 if n in ['Owner','Inspector','Agent','Developer','Waiting','Bus'] else .0),aperture_fstop=ap)
s.frame_set(1);s.sequence_editor_create().strips.new_sound('Performances',os.path.abspath('mix.wav'),1,1);s.render.use_sequencer=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('The-Missing-4000.blend'),compress=True)
Path('cuts.json').write_text(json.dumps([[f,n] for f,n,*_ in shots]))
s.render.resolution_percentage=36;s.eevee.taa_render_samples=2
for t in []:
 s.frame_set(F(t));s.render.filepath=os.path.abspath(f'shot{t}.jpg');bpy.ops.render.render(write_still=True)
