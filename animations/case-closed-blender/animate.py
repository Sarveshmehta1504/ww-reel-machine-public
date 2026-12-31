s.frame_end=828
amp=json.load(open('dialogue/envelope.json'))
for j,a in enumerate(men):
 obs=[o for o in s.objects if o in a.children_recursive]
 head=next(o for o in obs if o.name.startswith('Portrait') and o.type=='EMPTY')
 keys=next(o for o in obs if o.name.startswith('Prakash • skin')).data.shape_keys.key_blocks
 keys[2].slider_max=1.4
 arms=[o for o in obs if o.name.startswith('Sleeve')]
 for o in obs:
  if o.type=='MESH' and o.parent==head and o.active_material and o.active_material.name.startswith(('Antique gold','Hammered brass')) and not j:o.hide_render=True
 for f in range(1,698):
  t=(f-1)/24;v=amp[['vikram','meera'][j]][f-1];e=1-2*j
  v=min(1,v*1.32)
  key(keys[2],f,value=v*1.28)
  if f%2==0:continue
  act=sum(amp[['vikram','meera'][j]][max(0,f-6):f+6])/6
  beat=sin(6*t+2*j);glance=ease(t,18.7,19.7)*(1-ease(t,24.3,25.1))
  key(keys[1],f,value=.09+.8*ease(t,24.2,25.2)+(.36 if j else 0)*ease(t,15.4,15.8)*(1-ease(t,18,19)))
  key(keys[3],f,value=max(0,1-abs((t+.42*j)%2.73-1.2)*7.7))
  key(keys[4],f,value=min(1,.2+act*(.46+.36*beat)+.35*max(0,1-abs(t-15.85)*3)))
  key(keys[5],f,value=e*(.5+.32*sin(t*2.3)))
  key(a,f,rotation_euler=(.026*act+.007*beat,0,e*(.72+.06*sin(2*t))),location=(e*(-.46+.022*sin(2*t)),0,.004*sin(t*4)))
  key(head,f,rotation_euler=(-.11+.05*sin(t*4)+.085*act*beat-.34*glance,.06*sin(t*3.2)+.065*act*beat,e*(.18+.18*sin(t*2.1)-.15*glance)))
  for arm in arms:
   side=1 if arm.location.x>0 else -1
   fore=next(o for o in arm.children if o.name.startswith('Forearm'))
   lift=act*(.51+.35*sin(4.8*t+side))*(1 if side==e else .57)
   key(arm,f,rotation_euler=(-.24-.32*lift,-side*.125,.01))
   key(fore,f,rotation_euler=(-1.16-.92*lift,.18*side,-side*(.32+.33*lift)))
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
 u=20+6*(9-i)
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
text('WHATSAPP',(0,-.021,.109),.022,bright,p)
box((0,-.021,.064),(.127,.003,.045),green,.001,p)
text('Order le sakte ho?',(0,-.024,.064),.017,pearl,p)
text('Rs. 50,000',(0,-.022,.013),.035,lampW,p)
for u,v,label,mat in [(1,19.2,'NO REPLY',lampR),(19.2,22.75,'WEB WIZARD AI',bright),(22.75,23.92,'Ji, bilkul!',bright),(23.92,35,'CONFIRMED',bright)]:
 o=text(label,(0,-.022,-.056),.024,mat,p)
 for t,val in [(u-.045,0),(u,1),(v-.045,1),(v,0)]:key(o,round(24*t)+1,scale=(val,)*3)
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
 for k,u in [(0,-1.5),(10,.11),(15,0)]:key(o,692+i*3+k,rotation_euler=(pi/2+u,0,0))
text('HAPPY NEW YEAR',(5,0,1.935),.126,lampW)
lamp((4,-1.3,2.55),(5,0,1.6),117,'ffcd81',1.35)
lamp((5.7,-1,1.18),(5,0,1.6),65,'fff3de',.95)
def shot(t,name,eye,tgt,mm,zoom=1.09,ap=6):
 shots.append((round(t*12)*2+1,name,eye,tgt,mm,zoom,ap))
shots=[]
shot(0,'Missing',(-5.075,-1.32,1.735),(-5,0,1.557),54,1.075,12)
def close(t,j,mm):
 e=1-2*j
 shot(t,['Complaint','Question'][j],(.2*e,-1.25,1.67),(-.42*e,-.048,1.565),mm,1.085,7)
def wide(t):shot(t,'At the station',(0,-2.76,1.81),(0,0,1.49),53,1.05,11)
def phone(t):shot(t,'Evidence',(-.042,-1.48,1.235),(0,-1,1.144),62,1.09,11)
wide(3.0);close(4,0,60);close(6.08,1,62);phone(8.5);close(9.72,0,55);close(11.2,1,76);close(13.17,0,74);close(15.5,1,71);wide(16.65);close(18.92,1,57);phone(20.25);close(24.83,0,61);close(27,1,70);shot(28.83,'2027',(5.14,-2.28,1.52),(5,0,1.54),57,1.1,5)
for idx,(f,n,eye,tgt,mm,z,ap) in enumerate(shots):
 s.timeline_markers.new(n,frame=f)
 for fr,k in [(f,0),(shots[idx+1][0]-1 if idx<len(shots)-1 else 828,1)]:
  aim(fr,V(eye)+V((.065*k if n!='Evidence' else .034*k,0,-.025*k)),tgt,mm*(z if k else 1),ap)
s.frame_set(1)
s.render.filepath=os.path.abspath('frames')+'/'
s.render.frame_map_old=100;s.render.frame_map_new=100
s.frame_step=2
s.render.resolution_percentage=65
s.eevee.taa_render_samples=3
bpy.context.preferences.filepaths.save_version=0
s.sequence_editor_create().strips.new_sound('Hindi mix',os.path.abspath('mix.wav'),1,1)
s.render.use_sequencer=False
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Case-Closed.blend'),compress=True)
for f in [35,85,121,173,225,391,563,603,665,755]:
 s.frame_set(f);s.render.filepath=os.path.abspath('test%d.jpg'%f);bpy.ops.render.render(write_still=True)
