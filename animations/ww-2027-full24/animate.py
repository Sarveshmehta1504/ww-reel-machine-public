motion=json.load(open('motion.json'));s.frame_end=N=motion['frames'];times=motion['times']
def pulse(t,c,w):return math.exp(-((t-c)/w)**2)
def gesture(t,beats):return sum(v*pulse(t,c,w) for c,w,v in beats)
for j,a in enumerate(men):
 obs=list(a.children_recursive)
 head=next(o for o in obs if o.name.startswith('Portrait') and o.type=='EMPTY')
 face=next(o for o in obs if o.name.startswith('Prakash • skin'))
 keys=face.data.shape_keys.key_blocks
 keys[2].slider_max=1.65
 arms=[(o,next(q for q in o.children if q.name.startswith('Forearm'))) for o in obs if o.name.startswith('Sleeve')]
 for o in obs:
  if o.type=='MESH' and o.parent==head and o.active_material and o.active_material.name.startswith(('Antique gold','Hammered brass')) and not j:o.hide_render=True
 for name in ['O and U','E and I','M B P','Inner brow','One eyebrow']:
  morph=face.shape_key_add(name=name,from_mix=False)
  for i,pt in enumerate(morph.data):
   x,y,z=keys[0].data[i].co
   if y>-.074:continue
   w=pulse(x,0,.052)*pulse(z,-.084,.026)
   if name=='O and U':pt.co.x-=x*.38*w;pt.co.y-=.009*w
   elif name=='E and I':pt.co.x+=x*.21*w;pt.co.z+=w*.004*min(1,abs(x)*27)
   elif name=='M B P':
    pt.co.z+=.003*w*(1 if z<-.084 else -1);pt.co.y-=.002*w
   elif name=='Inner brow':pt.co.z-=.01*pulse(z,.045,.022)*pulse(x,0,.053)
   elif name=='One eyebrow':pt.co.z+=.012*pulse(z,.05,.019)*pulse(x,.052,.028)
 # Teardrop-shaped upper teeth reveal, matched to the lip mesh
 teeth=paint('Ivory enamel','d6b89e',.54)
 row=pivot('Upper incisors',(keys[0].data[13].co.x,keys[0].data[13].co.y-.001,keys[0].data[13].co.z),head)
 for q in [-2.5,-1.5,-.5,.5,1.5,2.5]:
  box((q*.0075,.00052*q*q,-.001),(.00745,.0027,.0055-.00034*abs(q)),teeth,.001,row,(0,0,.12*q))
 track=motion['tracks'][j];e=1-2*j
 beats=[[(3.22,.31,.84),(4.78,.5,.98),(7.78,.37,.94),(9.9,.37,1.21),(13.3,.35,.7),(17.71,.4,.9),(22.91,.34,1.06),(24.5,.37,.63),(31.61,.43,.77),(33.24,.49,1.12),(39.46,.41,1.02),(41.44,.48,1.14)],[(6.12,.37,.85),(6.84,.26,.67),(11.56,.54,.76),(14.99,.33,1.07),(16.34,.52,.75),(19.74,.48,.78),(21.7,.47,.8),(25.98,.42,1.02),(27.72,.41,.91),(29.71,.55,.66),(34.44,.39,.79),(36.15,.46,.73),(37.83,.47,1.02),(42.97,.42,1.16)]][j]
 for f in range(1,1061):
  t=(f-1)/24;v,ou,ee,mb,active=track[f-1]
  jaw=min(1.48,v*1.36);act=gesture(t,beats)
  glance=gesture(t,[(17.95,.98,1),(20.82,.53,.82),(28.98,.86,.87),(38.94,.68,1)])
  smile=.06+.83*ease(t,38.8,40)+(.55*pulse(t,20,.92)+.35*pulse(t,14.9,.53) if j else .43*pulse(t,24.2,.7))
  blink=max(pulse(t,c+.21*j,.069) for c in [3.92,7.12,10.39,13.72,16.01,19.74,22.21,24.97,27.44,31.38,34.29,37.77,40.21,43.47])
  doubt=gesture(t,[(6.1,.5,.95),(13.82,.65,.92),(25.91,.58,.78),(32.76,.76,.85)])
  vals=[smile*(1-.65*mb),jaw,blink,min(1,.11+.63*act+.39*pulse(t,6.95,.31)),e*(.71-.76*glance+.09*sin(2*t)),ou,ee,mb,doubt*.8,min(1,doubt+.34*act)]
  for k,val in enumerate(vals):key(keys[k+1],f,value=val)
  key(row,f,scale=(.86+.14*ee-.3*ou,1,ease(jaw,.24,1.07)*(.72+.2*ee)),location=(row.location.x,keys[0].data[13].co.y-.001-.007*ou,row.location.z))
  nod=gesture(t,[(x+.135,w*.56,y) for x,w,y in beats])-act*.59
  key(a,f,rotation_euler=(.018*act+.012*sin(t*1.55),e*.027*act,e*(.77+.044*sin(1.7*t))),location=(e*(-.46+.019*sin(t*1.66)+.018*act),-.024*act,.004*sin(t*3)))
  key(head,f,rotation_euler=(.026+.014*sin(3*t)+.16*nod+.31*glance,e*(.051*sin(2*t)+.102*doubt),e*(.244+.074*sin(t*1.9)+.093*act-.64*glance)))
  for arm,fore in arms:
   side=1 if arm.location.x>0 else -1
   lift=act*(.93 if side==e else .47)+(.18 if side==-e else 0)*doubt
   key(arm,f,rotation_euler=(-.19-.35*lift,-side*(.14+.17*lift),.01))
   key(fore,f,rotation_euler=(-1.08-.91*lift+.06*sin(t*2),.2*side,-side*(.28+.32*lift)))
stage('Time and money')
cx=-5
box((cx,.35,1.55),(3,.06,3),night)
enamel=paint('Lacquer','cb0c17',.2,.21)
cyl((cx,0,1.73),.343,.102,enamel,r=X,n=96)
cyl((cx,-.055,1.73),.311,.011,pearl,r=X,n=96)
ring((cx,-.057,1.73),.318,.027,enamel,r=X,n=96)
for i in range(60):
 u=i*pi/30;box((cx+.282*sin(u),-.067,1.73+.282*cos(u)),(.003,.004,.022 if i%5==0 else .008),ink,r=(0,u,0))
 if i%5==0:text(str(i//5 or 12),(cx+.225*sin(u),-.068,1.73+.225*cos(u)),.092,ink if i else enamel)
text('31 DEC',(cx,-.069,1.625),.045,ink)
def needle(name,w,l,m,y):
 a=pivot(name,(cx,y,1.73));box((0,0,l*.39),(w,.01,l),m,.003,a);return a
needle('Hour',.022,.188,ink,-.08)
minute=needle('Final minutes',.009,.267,enamel,-.096)
for i in range(7):key(minute,1+12*i,rotation_euler=(0,-pi*(6-i)/12,0))
cyl((cx,-.108,1.73),.025,.024,brass,r=X)
cyl((cx,-.14,1.168),.35,.08,coal,n=72);cyl((cx,-.14,1.21),.347,.013,brass,n=72)
mint=paint('Mint','88ab78',tex=81)
for i in range(10):
 a=pivot('Bundle')
 for n in range(5):box((0,0,.005*n),(.364,.171,.0049),mint if n%2==0 else bone,.001,a)
 box((0,0,.01),(.065,.175,.027),saffron,.002,a)
 u=10+5*(9-i)
 for k in [0,1,2]:
  key(a,u+5*k,location=(cx+(-1)**i*.315*k,-.18-.038*k,1.222+.028*i+.115*k-.024*k*k),rotation_euler=(.32*k,.44*k*(-1)**i,.13*sin(i*3.7)))
lamp((-5.6,-1.1,2.7),(-5,0,1.55),54,'ffe4cd',1,shadow=True)
lamp((-4.35,-.63,1.9),(-5,0,1.45),24,'b2eaff',.8)
stage('Order desk')
p=pivot('Phone',(0,-.98,1.143));p.rotation_euler=(-.16,0,0)
box((0,0,0),(.154,.022,.308),nickel,.01,p);box((0,-.012,0),(.149,.009,.303),coal,.004,p)
screen=paint('Screen','0c2729',emit=.58)
box((0,-.017,0),(.14,.003,.283),screen,.001,p)
cyl((0,-.021,.132),.004,.002,ink,p,X)
bright=paint('Chat','71ffbf',emit=1.45)
text('THE CHAI SHOP',(0,-.021,.104),.021,bright,p)
text('Chai gift box',(0,-.021,.068),.022,pearl,p)
spinner=pivot('Loading indicator',(0,-.024,.008),p)
for i in range(12):
 u=i*pi/6;box((.022*sin(u),0,.022*cos(u)),(.004,.003,.011),[bright,pearl,green,green][i//3],.001,spinner,(0,u,0))
for f in range(1,1177,10):key(spinner,f,rotation_euler=(0,f*.234,0))
for t,val in [(0,0),(17.58,0),(17.63,1),(38.6,1),(38.66,0)]:key(spinner,round(t*24)+1,scale=(val,)*3)
for u,v,label,mat,z in [(0,17.6,'SHOP NOW',lampW,-.04),(17.6,38.62,'Loading...',pearl,-.047),(38.62,49,'ORDER RECEIVED',bright,-.048),(38.62,49,'THANK YOU!',lampW,.015)]:
 o=text(label,(0,-.022,z),.019,mat,p)
 for t,val in [(u-.045,0),(u,1),(v-.045,1),(v,0)]:key(o,round(24*t)+1,scale=(val,)*3)
cup=pivot('Cutting chai',(.28,-.895,.991))
cyl((0,0,.011),.119,.02,pearl,cup,n=64)
lathe([(.057,.02),(.066,.028),(.079,.145),(.077,.15),(.071,.15),(.067,.14),(.056,.039)],teal,p=cup,n=60)
ring((.078,0,.084),.042,.012,teal,cup,X)
cyl((0,0,.137),.069,.004,wood,cup,n=64)
ring((0,0,.15),.075,.003,brass,cup)
for t,x in [(0,2),(18.41,2),(18.92,.327),(19.09,.28)]:key(cup,round(t*24)+1,location=(x,-.895,.991))
box((0,1.34,2.48),(1.26,.06,.246),night,.012)
text('POLICE STATION',(0,1.30,2.48),.164,pearl)
box((0,-.021,-.13),(.05,.003,.002),pearl,p=p)
box((0,-.961,.995),(.19,.127,.019),ink,.008)
box((0,-.84,.48),(2.86,.73,.92),wood,.012)
stage('Midnight')
gold=paint('Firelight','ffbd45',.23,.68,.23)
box((5,.6,1.5),(4,.07,5),ink)
for i in range(140):
 x=ran(-1.12,1.12);z=ran(-.1,3.12)
 if abs(x)<.65 and abs(z-1.52)<.57:continue
 oval((5+x,ran(.18,.49),z),ran(.002,.012),pick([lampB,lampW,lampY]),n=8)
for i,n in enumerate('2027'):
 o=text(n,(5+(i-1.5)*.245,0,1.58),.65,gold)
 o.data.extrude=.042;o.data.bevel_depth=.007
 for k,u in [(0,-1.5),(10,.11),(15,0)]:key(o,1057+i*3+k,rotation_euler=(pi/2+u,0,0))
text('HAPPY NEW YEAR',(5,0,1.935),.126,lampW)
lamp((4,-1.3,2.55),(5,0,1.6),117,'ffcd81',1.35)
lamp((5.7,-1,1.18),(5,0,1.6),65,'fff3de',.95)
def shot(t,name,eye,tgt,mm,zoom=1.09,ap=6):
 shots.append((round(t*24)+1,name,eye,tgt,mm,zoom,ap))
shots=[]
shot(0,'Missing',(-5.075,-1.32,1.735),(-5,0,1.557),54,1.075,12)
def close(t,j,mm):
 e=1-2*j
 shot(t,['Complaint','Question'][j],(.31*e,-1.25,1.67),(-.392*e,-.048,1.565),mm,1.085,7)
def wide(t):shot(t,'At the station',(0,-2.76,1.81),(0,0,1.49),53,1.05,11)
def phone(t):shot(t,'Evidence',(-.042,-1.48,1.235),(0,-1,1.144),62,1.09,11)
wide(2.72);close(3.81,0,65);close(5.8,1,72);close(7.24,0,56);wide(8.97);close(10.62,1,65);close(12.46,0,69);close(14.65,1,69);wide(16.51);phone(17.46)
shot(18.48,'Tea arrives',(.12,-1.67,1.38),(.215,-.88,1.116),56,1.08,11)
close(19.96,1,60);close(22.48,0,67);close(25.23,1,68);phone(27.98);wide(29.95);close(31.07,0,66);close(33.89,1,62);wide(36.78);phone(38.37);close(39.88,0,62);close(42.1,1,64);shot(44,'2027',(5.14,-2.28,1.52),(5,0,1.54),57,1.1,5)
for idx,(f,n,eye,tgt,mm,z,ap) in enumerate(shots):
 s.timeline_markers.new(n,frame=f)
 for fr,k in [(f,0),(shots[idx+1][0]-1 if idx<len(shots)-1 else N,1)]:
  aim(fr,V(eye)+V((.065*k if n!='Evidence' else .034*k,0,-.025*k)),tgt,mm*(z if k else 1),ap)
s.frame_set(1)
s.render.filepath=os.path.abspath('frames')+'/'
s.render.frame_map_old=100;s.render.frame_map_new=100
s.frame_step=1
s.render.resolution_percentage=67
s.eevee.taa_render_samples=3
s.render.image_settings.quality=96
bpy.context.preferences.filepaths.save_version=0
s.sequence_editor_create().strips.new_sound('Hindi mix',os.path.abspath('mix.wav'),1,1)
s.render.use_sequencer=False
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Web-Wizard-24.blend'),compress=True)
for f in [104,153,458,536,955]:
 s.frame_set(f);s.render.filepath=os.path.abspath('test%d.jpg'%f);bpy.ops.render.render(write_still=True)
