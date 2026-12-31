stage('01b   •   Neighbours on the boundary')
local=R.getstate()
trousers=paint('Cotton twill','252432',.72)
crowdskin=[paint('Neighbour',h,.61) for h in ['975338','6e3a26','be815a','794630']]
shirts=[paint('Match jerseys',h,.76,tex=26) for h in ['7e3934','cf9c50','295f62','395b74','bea789','8b7045','433d53']]
black=paint('Bakelite','151316',.42)
for i in range(40):
 a=[-1,1][i%2];u=i//2
 if u in [3,4]:continue
 y=-22.54+1.118*u+ran(-.28,.28);x=a*ran(1.85,2.45)
 if abs(y+5)<.41 or abs(y+14)<.41 or abs(y+23)<.47:x=a*1.72
 spectator=pivot('Onlooker',(x,y,0))
 spectator.rotation_euler.z=-a*(pi*.5+ran(-.55,.24))
 h=ran(.809,1.099);spectator.scale=(h,h,h)
 cotton=pick(shirts);flesh=pick(crowdskin)
 for k in [-1,1]:
  oval((k*.146,-.041,.063),(.082,.155,.062),black,spectator,n=12)
  rod((k*.146,0,.074),(k*.103,0,.924),.092,trousers,spectator)
 lathe([(.182,.805,.141),(.206,.921,.16),(.177,1.112,.132),(.242,1.353,.132),(.186,1.414,.117),(.071,1.458,.075)],cotton,p=spectator,n=16)
 cyl((0,0,1.447),.068,.156,flesh,spectator)
 face0=pivot('Watch',(0,0,1.59),spectator)
 for f,r in [(1,-.5),(39,-.15),(75,.16),(96,.49)]:key(face0,f,rotation_euler=(-.24,.04,a*r))
 oval((0,-.015,.027),(.11,.124,.151),flesh,face0,n=16)
 oval((0,.017,.094),(.121,.138,.109),black,face0,n=12)
 oval((0,-.139,.013),(.021,.029,.03),flesh,face0,n=12)
 if i%3==0:
  oval((0,0,.142),(.132,.148,.085),pick(shirts),face0,n=12)
  oval((0,-.112,.111),(.107,.113,.013),cotton,face0,n=12)
 for k in [-1,1]:
  oval((k*.114,-.008,.017),(.021,.024,.04),flesh,face0,n=10)
  oval((k*.042,-.131,.041),(.024,.009,.009),black,face0,n=10)
  up=i%4==1 or (i%3==0 and k<0)
  elbow=(k*.347,-.159,1.497 if up else 1.062);wrist=(k*.27,-.24,1.81 if up else ran(.841,1.416))
  rod((k*.19,0,1.338),elbow,.081,cotton,spectator)
  rod(elbow,wrist,.054,flesh,spectator)
  oval(wrist,(.057,.051,.084),flesh,spectator,n=12)
  if up and k<0:box((wrist[0],-.254,wrist[2]+.065),(.085,.02,.146),black,.01,spectator)
 if i%2==1:ring((0,0,1.412),.105,.023,pick(shirts),spectator)
R.setstate(local)
local=R.getstate()
for home0 in [j for j in s.objects if j.name.startswith('Block 0')]:
 wallpaint=pick(plaster)
 for side in [-1,1]:
  x=side*1.52
  cyl((x,-.253,2.34),.027,4.68,pewter,home0)
  for j in range(5):cyl((x,-.253,.45+j*.82),.044,.049,ink,home0)
  for j in range(2):
   box((x,-.282,1.43+.336*j),(.232,.092,.25),wallpaint,.013,home0)
   box((x,-.35,1.47+.33*j),(.15,.04,.081),coal,.012,home0)
  line([(x,-.378,1.24),(x-.19,-.34,2.38),(x-.29,-.88,3.62),(x-.66,-.872,4.05)],.016,ink,home0)
 for j in range(2):
  x=ran(-1.,.94)
  poster=pivot('Handbill',(x,-.168-j*.008,ran(.86,1.66)),home0);poster.rotation_euler.y=ran(-.17,.17)
  box((0,0,0),(.48,.009,.656),bone,p=poster)
  box((0,-.01,.13),(.425,.013,.321),pick([red,teal,wood]),p=poster)
  text(pick(['FINAL','CUP','XI']),(0,-.024,.129),.191,bone,poster)
  for k in range(6):box((0,-.014,-.075-k*.041),(.34 if k%2 else .276,.009,.012),ink,p=poster)
for j in range(66):
 xx=pick([-1,1])*ran(1.76,2.46)
 yy=ran(-23,-1)
 box((xx,yy,.011),(ran(.041,.161),ran(.052,.211),.006),pick([bone,teal,red,ink]),r=(0,.033,ran(0,6)))
for yy in [-20.7,-17,-11,-6,-1.48]:
 for side in [-1,1]:
  lamp((side*2.54,yy,2.81),(side*1.8,yy,1.78),62,'8cc8f3' if side>0 else 'ffb057',.58,typ='POINT')
  cyl((side*2.57,yy,2.79),.026,.776,lampB if side>0 else lampW,r=X)
R.setstate(local)
for boot in [o for o in s.objects if o.name.startswith('Leather high top')]:
 oval((0,-.043,.102),(.091,.118,.079),denim,boot,n=32)
 for i in range(5):
  line([(-.061,-.087+i*.026,.149),(0,-.077+i*.026,.184),(.061,-.087+i*.026,.148)],.0057,bone,boot)
 for k in [-1,1]:line([(k*.089,.13,.104),(k*.095,-.063,.072),(k*.057,-.162,.097)],.005,saffron,boot)
for k in [-1,1]:
 text('PACE',(0,k*.066,-.298),.034,white,bat,(pi/2,0,pi if k>0 else 0))
 for j in range(2):
  box((k*.068,.037,-.596),(.004,.005,.193),teal,.001,bat)
  box((k*.058,.037,-.605),(.002,.005,.165),red,.001,bat)
text('BOMBAY',(0,.039,-.62),.038,ink,bat,(pi/2,0,pi))
