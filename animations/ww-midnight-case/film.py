import os,sys,json,math,random
sys.path.insert(0,os.getcwd())
import studio as S,stage as setpiece,cast,bpy,numpy as np
from studio import *
from mathutils import Vector as V
D=json.load(open('motion.json'));N=s.frame_end=D['frames'];T=D['times'];F=lambda t:round(24*t)+1
S.ENTER=F(T[14]);S.CLOSE=F(T[29]+.15)
s.render.resolution_percentage=67;s.render.image_settings.quality=96;s.eevee.taa_render_samples=3;s.render.use_persistent_data=True
s.frame_step=1;s.render.use_sequencer=False
s.render.filepath='//frames/'
setpiece.build_hook_stage();setpiece.build_police_station()
def tag(n):S.stage(n)
tag('Performers')
cream=paint('Cotton','fff6d9',.71,tex=75)
ink=paint('Night','101626',.32)
gold=paint('Brass','dfac52',.25,.75)
red=paint('Crimson','ad2820',.56)
aqua=paint('Teal','175c62',.68)
white=paint('Light','ffeedd',emit=.6)
glow=paint('Screen light','9effc1',emit=1.6)
def curves(o,path,values,offset=1):
 values=np.asarray(values,dtype=np.float32)
 if values.ndim==1:values=values[:,None]
 owner=o.id_data
 if owner.animation_data is None or not owner.animation_data.action:
  o.keyframe_insert(data_path=path,frame=offset)
 ad=owner.animation_data
 strip=ad.action.layers[0].strips[0]
 bag=strip.channelbag(ad.action_slot)
 p=o.path_from_id(path) if owner!=o else path
 for j,v in enumerate(values.T):
  channel=bag.fcurves.find(p,index=j)
  if channel is None:channel=bag.fcurves.new(p,index=j)
  pts=channel.keyframe_points;pts.clear()
  ids=np.arange(len(v))
  if len(v)>3:ids=ids[np.r_[True,(np.diff(v)[:-1]!=0)|(np.diff(v)[1:]!=0),True]]
  pts.add(len(ids));pts.foreach_set('co',np.column_stack([ids+offset,v[ids]]).astype('f').ravel())
  for pt in pts:pt.interpolation='LINEAR'
  channel.update()
def gauss(t,c,w):return np.exp(-((t-c)/w)**2)
def soft(t,a,b):
 v=np.clip((t-a)/(b-a),0,1);return v*v*(3-2*v)
def zone(t,a,b,w=.26):return soft(t,a-w,a)*soft(-t,-b-w,-b)
def animate(j,name,loc,zrot):
 tag(name)
 mat=paint(name+' cloth',['76172b','b89d72','41444c','a42621'][j],.72,tex=68)
 skin=paint(name+' skin',['955c39','885339','a46644','a2694a'][j],.56)
 act,arms=cast.build_body(name,mat,mat if j==1 else cream,ink,skin,loc,zrot,j==2,j==0,j==1)
 head,_=cast.build_head(j,name,act,[],[],[])
 if j==3:
  act.scale=(.87,.91,.957)
  for n in range(4):cyl((0,-.15,1.33-n*.043),.006,.012,gold,act,X)
  for a in [-1,1]:line([(a*.07,-.06,1.415),(a*.058,-.137,1.37),(0,-.158,1.28)],.006,gold,act)
 obj=B.objects[name+'_skin'];mouth=B.objects[name+'_teeth']
 k=obj.data.shape_keys.key_blocks
 t=np.arange(N)/24
 jaw,rounding,spread,closed,voice=np.array(D['tracks'][j]).T
 if j==2:jaw[:F(T[1])]=0;jaw[F(T[30])-1:]=0
 beat=np.convolve(voice,np.hanning(19)/9,mode='same')
 peaks=np.zeros_like(t)
 for i in range(6,N-6):
  if jaw[i]>.7 and jaw[i]==max(jaw[i-6:i+7]):peaks+=gauss(t,i/24,.155)*.65
 reply=np.zeros_like(t)
 for i in [1,2,4,5,7,9,11,12,13,15,17,20,23,24,27,28,29]:
  reply+=gauss(t,T[i]+.29,.42)
 think=zone(t,24.1,29.45)+zone(t,32.7,34.44)+zone(t,53.2,57.7)+zone(t,92.32,94.1)+zone(t,96.6,99.01)
 amused=zone(t,29.8,31.8)+zone(t,59.4,62.1)+zone(t,72.4,75.72)+soft(t,98.39,99.28)
 concern=zone(t,3.5,18.5)+zone(t,25.4,38.3)+zone(t,48.2,56.6)
 blink=np.zeros(N)
 rng=random.Random(811+j)
 tm=2.25+j*.62
 while tm<T[-1]:
  blink+=np.where(t<tm,gauss(t,tm,.047),gauss(t,tm,.08))
  tm+=rng.uniform(2.14,5.52)
 gaze=[.56*zone(t,13.36,16.93)+.53*zone(t,33.8,39.7)-.75*zone(t,42.68,58.2)+.55*zone(t,62,83),.54-.99*zone(t,13.32,16.87)-1.03*zone(t,20.5,24.02)-.93*zone(t,34.49,39.88)+.31*zone(t,45.46,58.03)-1.0*zone(t,62,82),-.78*zone(t,3.51,13.68)-.69*zone(t,25.5,33.82)-.71*zone(t,42,58.1)-.75*zone(t,67.2,85.85),.48-.97*zone(t,51,57.5)-.87*zone(t,91.5,99.11)][j]
 sign=[1,-1,-1,1][j]
 surprise=np.minimum(1,reply*.62+.51*peaks)
 smile=(.035+.51*amused+.21*gauss(t,20.05,.71)+.22*gauss(t,75,.5))*(1-.63*closed)
 q=np.clip(jaw*1.19,0,1.4)
 expressions=[smile,q,blink,surprise,rounding*.86,spread*.94,closed*.87,concern*(.32+.24*beat),.83*reply,np.clip(.78*gaze+.09*np.sin(3.45*t+j),-1,1),.76*think,.35*amused,.16*beat+.42*amused]
 for a,v in enumerate(expressions):curves(k[a+1],'value',v)
 curves(mouth,'scale',np.c_[.86+.12*spread-.32*rounding,np.ones(N),soft(q,.21,1.15)*(.62+.2*spread)])
 curves(mouth,'location',np.c_[np.full(N,mouth.location.x),mouth.location.y-.006*rounding,np.full(N,mouth.location.z)])
 lean=.046*beat+.062*think+.014*np.sin(t*2.6+j)
 side=.04*np.sin(t*1.86+j)*(.5+.6*beat)
 x,y,z=loc
 walk=1-soft(t,45.05,47.04) if j==3 else np.zeros(N)
 curves(act,'location',np.c_[x+side*.41+walk*.92,y-.021*beat-1.68*walk,z+.006*np.sin(t*3+j)+.023*np.sin(14*t)*walk*(1-walk)*4])
 curves(act,'rotation_euler',np.c_[lean*.68,.25*side,zrot+.089*gaze+side-1.11*walk])
 nod=.125*(np.roll(peaks,3)-np.roll(peaks,-2))
 curves(head,'rotation_euler',np.c_[.012+.265*think+.035*np.sin(2.6*t+j)+nod-.086*reply,.085*reply*sign+.041*np.sin(2.82*t+j)+.028*beat,.39*np.roll(gaze,3)+.051*np.sin(2.31*t+j)+.042*np.sin(5*t)*beat])
 for a,(arm,fore,palm) in arms.items():
  sg=1 if a=='R' else -1
  lift=(.74*beat+.26*np.roll(peaks,2))*(.58+.34*sg*sign+.23*sg*np.sin(t*2.7+j))
  lift+=.25*reply+.17*amused
  if j==0 and sg<0:lift+=.56*zone(t,43.1,44.61)
  curves(arm,'rotation_euler',np.c_[-.38-.43*lift,-sg*(.15+.17*lift),.09*np.sin(t*2+j)])
  curves(fore,'rotation_euler',np.c_[-1.05-.84*lift+.056*np.sin(2*t+j),.11*sg+side,-sg*(.29+.29*lift)])
  curves(palm,'rotation_euler',np.c_[-.14+.33*lift,.08*sg+sg*.48*lift+sg*.28*np.sin(t*2.17),.17*np.sin(3*t+j)])
  for child in palm.children:
   if child.type=='CURVE':child.data.bevel_resolution=1
 print(name,flush=True)
 return act
for j,(name,loc,rot) in enumerate([('Owner',(.47,-.65,-.18),-2.8),('Rao',(0,.74,-.16),.01),('Agent',(-.47,-.65,-.18),2.8),('Nisha',(1.14,.06,0),-1.54)]):
 animate(j,name,loc,rot)
if not os.path.exists('shots.py'):
 tag('Proof')
 cam=obj(B.cameras.new('Proof'),(0,0,0));s.camera=cam;cam.data.sensor_fit='HORIZONTAL'
 for i,(f,x,y,tx,ty,tz) in enumerate([(114,.19,.59,.47,-.65,1.32),(180,-.06,-.46,0,.74,1.33),(350,-.23,.66,-.47,-.65,1.32),(1208,-.23,.25,1.14,.06,1.44)]):
  s.frame_set(f);cam.location=(x,y,1.44);cam.rotation_euler=(V((tx,ty,tz))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=76;s.render.filepath=os.path.abspath('cast%d.jpg'%i);bpy.ops.render.render(write_still=True)
else:exec(open('shots.py').read())
