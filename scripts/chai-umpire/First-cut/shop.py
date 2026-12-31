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
for x in [-1.331,-.72,-.18,.46,1.26]:
 box((x,.701,1.639),(.067,.267,1.524),jade,.008)
for z in [1.14,1.457,1.792,2.091]:
 box((0,.666,z),(3.2,.389,.05),jade,.009)
 box((0,.455,z),(3.23,.041,.021),brass)
 for i in range(20):
  x=-1.44+.151*i;hh=ran(.128,.248)
  cyl((x,.606,z+hh/2+.026),.064,hh,pick([ink,ochre,brass,pewter,red]),n=20)
  cyl((x,.606,z+hh+.026),.07,.028,pick([brass,nickel,coal]))
  cyl((x,.606,z+hh*.51+.024),.065,.062,pick([bone,teal,saffron]))
  for k in [-1,1]:cyl((x,.606,z+hh*.51+.024+k*.027),.066,.007,red)
  if i%2:text('TEA',(x,.539,z+hh*.51+.024),.043,ink)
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
line([(-1.59,.369,2.41),(-.64,.389,2.054),(.211,.389,1.997),(1.61,.389,2.35)],.008,coal)
for i in range(-11,12):
 x=i*.128;z=2.009+.144*x*x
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
