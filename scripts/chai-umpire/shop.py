stage('05   •   Night Owl tea depot')
jade=paint('Old green','095759',.37,.23,tex=9,contrast=.73)
ochre=paint('Terracotta','a34627',.78,tex=62)
tea=paint('Masala','bc652b',.19,tex=67)
blacktea=paint('CTC','472114',.74,tex=87)
mint=paint('Mint','459248',.51,tex=18)
box((0,.9,1.34),(3.31,.13,2.68),wood,.015)
for a in [-1,1]:
 box((1.65*a,.12,1.23),(.108,1.68,2.41),jade,.012)
 box((1.562*a,-.676,1.31),(.124,.126,2.59),jade,.01)
 for z in [.27,1.12,2.12,2.28]:box((a*1.565,-.682,z),(.152,.15,.079),brass,.009)
# A dark recess behind the counter with handmade spice drawers and tins.
pr=R.getstate()
weather(jade,3,93,.41,[(.17,'152321'),(.41,'284032'),(.433,'905c2f'),(.455,'144440'),(.713,'316365')],.00071)
for x in [-1.331,-.72,-.18,.46,1.26]:
 box((x,.751,1.639),(.049,.18,1.524),wood,.008)
for j,z in enumerate([1.116,1.462,1.841,2.22]):
 box((0,.686,z),(3.2,.327,.044),wood,.007)
 box((0,.518,z),(3.23,.024,.014),brass)
 for i in range(16):
  x=-1.421+.19*i
  if j==3 or ran(0,1)<.29:continue
  if i in [5,6,7,8,9] and j==1:continue
  if j==0 and i in [4,5,9,10,11]:
   for l in range(3):
    box((x,.638,z+.076+l*.101),(.187,.202,.099),jade,.007)
    box((x,.531,z+.076+l*.101),(.088,.011,.042),brass,.003)
    oval((x,.51,z+.068+l*.101),.016,coal,n=12)
   continue
  hh=ran(.158,.295);t=pick([jade,wood,brass,pewter,coal])
  tin=pivot('Tea caddy',(x,ran(.618,.717),z+.024));tin.rotation_euler.z=ran(-.57,.57)
  cyl((0,0,hh*.5),.078,hh,t,tin,n=36)
  cyl((0,0,hh),.083,.028,pick([brass,pewter,coal]),tin)
  oval((0,0,hh+.014),(.023,.023,.019),brass,tin,n=14)
  for h in [.011,hh-.023]:ring((0,0,h),.078,.0025,brass,tin)
  if i%2:
   box((0,-.078,hh*.53),(.088,.011,.07),bone,.006,tin)
   text(pick(['CTC','CHAI','GOLD','LEAF','O.P.']),(0,-.086,hh*.53),.033,ink,tin)
R.setstate(pr)
box((0,-.46,.513),(3.26,.514,1.01),jade,.033)
for k in range(24):box(((k-11.5)*.131,-.726,.533),(.021,.019,.84),brass,.004)
box((0,-.449,.972),(3.42,.627,.089),wood,.018)
box((0,-.449,1.023),(3.42,.635,.034),pewter,.007)
box((0,-.782,.993),(3.43,.03,.07),brass,.007)
box((0,.03,2.542),(3.67,2.16,.138),jade,.036)
for j in range(29):
 m=red if j%2 else bone
 box(((j-14)*.126,-.987,2.497),(.126,.396,.046),m,.009,r=(.294,0,0))
 box(((j-14)*.126,-1.165,2.396),(.126,.03,.121),m,.011)
box((0,-.89,2.901),(3.56,.21,.785),brass,.05)
box((0,-1.003,2.901),(3.469,.057,.715),jade,.018)
text('NIGHT  OWL    CHAI',(0,-1.047,2.95),.482,lampY)
text('F R E S H    B R E W     /     E S T .    1 9 8 3',(0,-1.047,2.705),.099,bone)
for a in [-1,1]:
 for j in range(17):oval((a*(1.55+.05*sin(j*.28)),-.762,2.353-j*.064),.059,pick([saffron,red,ochre]),n=12)
 for k in range(5):oval((a*1.705,-1.04,2.649+k*.123),.026,lampW,n=12)
 for j in range(14):oval((a*(j+.5)*.124,-1.038,3.235),.02,lampW,n=10)
for i in range(19):
 x=(i-9)*.17
 z=2.354-.153*cos(x*3.14)**2
 if i<8 or i>10:
  rod((x,-.094,2.49),(x,-.094,z),.008,ink)
  cyl((x,-.094,z),.031,.056,brass)
  oval((x,-.094,z-.056),(.034,.034,.046),pick([lampY,lampW,lampB]),n=14)
line([(-1.59,.369,2.41),(-.64,.389,1.989),(.211,.389,1.922),(1.61,.389,2.35)],.008,coal)
for i in range(-11,12):
 x=i*.128;z=1.919+.172*x*x
 if i in [0,1,2,3,-1]:continue
 cyl((x,.387,z),.012,.042,ink,n=8);oval((x,.387,z-.029),.021,pick([lampY,lampY,lampW,lampB]),n=12)
# Hand-thrown kulhads, froth and a vintage copper kettle.
def kulhad(x,y,z,filled=True):
 lathe([(.001,0),(.034,0),(.041,.009),(.05,.067),(.056,.087),(.058,.09),(.058,.1),(.051,.1),(.051,.087),(.039,.022),(.001,.022)],ochre,(x,y,z))
 for zz in [.028,.039,.056,.075]:ring((x,y,z+zz),.04+zz*.139,.0018,bone if zz==.056 else ochre)
 if filled:
  cyl((x,y,z+.088),.05,.006,tea)
  for i in range(39):
   a=ran(0,6.28);r=ran(.036,.047);oval((x+r*sin(a),y+r*cos(a),z+.091),ran(.0007,.0029),bone,n=8)
for x in [.061,.211,-.186]:kulhad(x,-.618,1.041)
for x in [-.873,-1.047,1.27]:
 for j in range(4):kulhad(x,-.531,1.04+.048*j,False)
for x in [-1.27,.97]:
 cyl((x,-.446,1.283),.182,.477,pewter)
 for j in range(4):ring((x,-.446,1.13+j*.107),.183,.009,nickel)
 cyl((x,-.446,1.55),.192,.059,brass)
 oval((x,-.446,1.608),.043,ink)
kettle=pivot('Kettle',(.547,-.516,1.041))
lathe([(.001,.001),(.114,.001),(.141,.024),(.157,.131),(.155,.2),(.132,.265),(.103,.292),(.081,.301),(.08,.319),(.001,.323)],brass,p=kettle,n=64)
for z,r in [(.028,.142),(.076,.15),(.194,.156),(.302,.098),(.32,.089)]:ring((0,0,z),r,.006,nickel,kettle)
oval((0,0,.339),(.037,.037,.026),coal,kettle)
line([(-.113,0,.094),(-.186,0,.131),(-.233,0,.213),(-.295,0,.229)],.051,brass,kettle,[1,.83,.45,.49])
line([(-.114,0,.277),(-.157,0,.441),(0,0,.51),(.157,0,.441),(.114,0,.277)],.017,ink,kettle)
for j in range(6):cyl((-.619,-.45,1.071+j*.041),.094,.042,nickel)
for x in [-1.16,1.18]:
 box((x,.282,1.694),(.502,.059,.734),brass,.012)
 box((x,.239,1.694),(.46,.034,.692),ink,.012)
 text('MENU',(x,.213,1.916),.132,saffron)
 for j,t in enumerate(['CHAI     12','BUN      20','TOAST   18','COFFEE  25']):text(t,(x,.215,1.78-.1*j),.071,bone)
for j in range(2):
 for k in range(13):
  x=ran(-.418,-.326);y=ran(-.647,-.451)
  oval((x,y,1.054+j*.017),(.057,.018,.008),mint,r=(.01,ran(-.41,.41),ran(-.71,.64)),n=12)
# A warm key cut with blue dawn, a thin back rim and counter bounce.
lamp((-.767,-.492,2.081),(.06,0,1.511),12,'ffb366',.51,shadow=True)
lamp((.87,-.193,1.861),(0,0,1.617),6,'77c8ff',.611,shadow=True)
lamp((.311,.256,1.993),(0,0,1.567),15,'ffab63',.391,shadow=True)
lamp((-.276,-.682,1.158),(0,0,1.51),.65,'f8b88a',.34)
lamp((0,-1.28,3.226),(0,-.6,.62),18,'ffb35c',1.36,shadow=True)
lamp((0,-2.13,2.313),(0,-1,2.839),41,'ffb667',1.91,shadow=True)
# Copper measuring ladles and old brass storage rail
for a in (-1,1):
 rod((a*.344,.224,2.187),(a*.971,.224,2.187),.013,brass)
 for j in range(4):
  x=a*(.402+.134*j)
  h=ran(1.735,1.924)
  ring((x,.224,2.185),.022,.0049,brass,r=Y)
  rod((x,.216,2.178),(x,.216,h),.011,brass)
  ring((x,.216,h+.088),.013,.0029,nickel)
  oval((x,.211,h),(.052,.023,.067),pewter,r=(.1,.14,.36*j),n=20)
  ring((x,.193,h),.039,.0032,brass,r=X)
  # Festival flowers
  for l in range(6):oval((x+ran(-.02,.02),.125,2.101+l*.029),(.033,.027,.032),pick([red,ochre,saffron]),n=10)
for i in range(35):
 x=ran(-.502,-.232);y=ran(-.722,-.499)
 if abs(x+.19)>.093:
  oval((x,y,1.041+ran(.002,.006)),(ran(.004,.009),.004,.0036),pick([blacktea,ochre,wood]),r=(0,0,ran(-2,2)),n=10)
for i in range(3):
 rod((-.482,-.63+i*.022,1.053),(-.341,-.71+i*.029,1.053),.0096,wood)
ring((-.294,0,.229),.023,.0039,nickel,kettle,Y)
cyl((-.297,0,.229),.021,.004,ink,kettle,Y)
for j in range(25):
 ring((-.085+j*.007,0,.509-.47*(-.085+j*.007)**2),.0176,.0027,wood,kettle,Y,n=20)
