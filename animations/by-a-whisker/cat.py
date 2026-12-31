layer('Third entrant • Kaju')
ginger=mat('Marmalade','ff902a',0,.56,grain=82);stripe=mat('Ginger stripes','b24113',0,.58)
muzzle=mat('Vanilla','fff0cd',0,.68,grain=93);iris=mat('Jade','53bb92',.18,.22)
pink=mat('Rose','ff827b');nose=mat('Terracotta','81383a')
cat=rig('Kaju');belly=rig('Prance',(0,0,.274),cat)
ball((0,.007,0),(.166,.247,.148),ginger,belly)
ball((0,-.084,-.021),(.13,.186,.141),muzzle,belly)
legs=[]
for a in [-1,1]:
 for j in [-1,1]:
  leg=rig('Sock',(a*.087,j*.144,.26),cat);legs.append((leg,a,j))
  ball((0,0,-.086),(.061,.068,.119),ginger,leg)
  ball((0,-.016,-.205),(.059,.085,.054),muzzle,leg)
  for k in [-1,0,1]:ball((k*.029,-.076,-.214),(.024,.03,.031),muzzle,leg)
 for j in range(3):
  ball((a*(.156-j*.009),-.052+.074*j,.035),(.012,.022,.067),stripe,belly,(0,a*-.26,0))
tail=rig('Flag',(0,.195,.015),belly)
tube([(0,0,0),(.05,.152,.117),(.1,.196,.371),(.16,.194,.503),(.25,.166,.546)],.044,ginger,tail)
for j in range(3):cyl((.071+.015*j,.179+.007*j,.214+.076*j),.046,.032,stripe,tail,(-.16,.18,0))
tube([(.178,.188,.521),(.257,.158,.549),(.298,.13,.521)],.045,muzzle,tail);ball((.298,.13,.521),.045,muzzle,tail)
ring((0,-.151,.102),.132,.031,red,belly)
ball((0,-.317,.065),.052,gold,belly);ring((0,-.317,.064),.05,.005,black,belly)
ball((0,-.366,.047),.009,black,belly)
face=rig('Curiosity',(0,-.184,.274),belly)
ball((0,0,.005),(.245,.2,.21),ginger,face,n=48)
for a in [-1,1]:
 ear=rig('Ear',(a*.152,-.014,.102),face);ear.rotation_euler.y=a*.36
 d=lathe(((.106,0),(.093,.071),(.034,.197),(.012,.219),(.001,.222)),ginger,24)
 o=obj('Ear',d,(0,0,0),ear);o.scale.y=.64
 obj('Velvet',mesh('Ear',[(0,-.026,.188),(-.064,-.048,.042),(0,-.065,.05),(.064,-.048,.042)],[(0,1,2),(0,2,3)],pink), (0,-.006,0),ear)
 for j in range(2):
  ball((a*.207,-.068,.01-j*.058),(.038,.057,.016),stripe,face,(-.26,0,a*.25))
 ball((a*.05,-.162,-.068),(.098,.056,.077),muzzle,face)
 for j in range(3):
  ball((a*(.089+.014*(j%2)),-.218,-.049-.017*j),.0045,nose,face)
  tube([(a*.105,-.203,-.067-.01*j),(a*.19,-.211,-.062-.023*j),(a*(.326-.024*j),-.187,-.037-.047*j)],.0023,cream,face)
 eye=rig('Emerald',(a*.092,-.171,.027),face)
 ball((0,0,0),(.067,.034,.077),black,eye,n=36)
 ball((0,-.012,-.002),(.061,.032,.069),iris,eye,n=32)
 ball((-a*.005,-.03,.006),(.046,.028,.062),black,eye,n=32)
 ball((.012,-.057,.028),.012,beam,eye);ball((-.016,-.056,-.019),.006,white,eye)
 for f,sz in [(1,1),(272,1),(275,.08),(278,1),(343,1),(346,.055 if a==1 else 1),(354,.055 if a==1 else 1),(358,1)]:
  key(eye,f,scale=(1,1,sz))
 tube([(0,-.222,-.069),(a*.027,-.22,-.084),(a*.051,-.218,-.066)],.0043,hair,face)
for j in [-1,0,1]:
 ball((j*.052,-.117,.159),(.019,.029,.057),stripe,face,(-.66,j*.19,0))
ball((0,-.217,-.041),(.031,.021,.021),nose,face)
ball((0,-.234,-.036),(.018,.006,.007),pink,face)
lips=ball((0,-.212,-.092),(.032,.009,.021),hair,face)
for f,k in [(1,.002),(274,.002),(279,.028),(288,.012),(292,.002),(340,.002),(345,.026),(356,.002)]:key(lips,f,scale=(.023,.009,k))
def ease(t):t=min(1,max(0,t));return t*t*(3-2*t)
def kitty(t):
 return V((-2.6*(1-ease((t-8.07)/3.17)),.59-1.61*ease((t-11.83)/2.24),0))
for f in range(189,386):
 t=(f-1)/24;ang=(1-ease((t-10.69)/.85))*1.57
 walk=(1-ease((t-10.96)/.31)+ease((t-11.8)/.33))*(1-ease((t-13.72)/.39))
 dist=2.6+kitty(t).x+.59-kitty(t).y
 ph=2*pi*dist/.45
 key(cat,f,location=kitty(t),rotation_euler=(0,0,ang))
 key(belly,f,location=(0,0,.274+.012*cos(ph*2)*walk+.004*sin(5*t)))
 key(tail,f,rotation_euler=(.14*sin(5*t),.39+.22*cos(t*4),.21*cos(5*t)))
 key(face,f,rotation_euler=(.048*sin(ph)*walk+.084,.091*sin(t*5)+.24*ease((t-14)/.6),-.72*ease((t-9.05)/.4)*(1-ease((t-10.77)/.72))+.1*sin(t*4)))
 for leg,a,j in legs:
  # Distance-driven diagonal gait. During stance the paw moves back
  # relative to the body at exactly the velocity of the street.
  phase=(ph/(2*pi)+(.5 if a*j<0 else 0))%1
  lift=0.
  if phase<.5:offset=.45*(phase-.25)
  else:
   swing=(phase-.5)*2
   offset=.1125*cos(pi*swing)
   lift=.061*sin(pi*swing)**2
  angle=math.asin(offset*walk/.212)
  key(leg,f,location=(a*.087,j*.144,.26-.207*(1-cos(angle))+walk*lift-.011*sin(angle)),rotation_euler=(angle,0,0))
lamp((-1.5,-1.86,2.36),(0,0,.34),122,'ffe5bf',1.74)
lamp((1.89,.62,1.46),(0,0,.46),106,'ffb645',1.21)
layer('Paper shower')
for i in range(182):
 x=ran(-2.4,2.4);y=ran(-1.23,.83);f=R.randint(307,364)
 c=box((0,0,0),(.052,.012,.108),pick([teal,red,yellow,peach,cream,gold]),.002)
 for dt,z in [(-1,18),(0,3.6),(20,1.64),(48,.037),(65,.036)]:
  key(c,f+dt,location=(x+.24*sin(dt*.092+i),y,z),rotation_euler=(dt*.161+i,dt*.116+i,dt*.044))
