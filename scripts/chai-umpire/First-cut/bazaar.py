stage('01   •   Vora lane / blue hour')
road=paint('Rain on asphalt','344154',.27,.32,tex=8,contrast=.91)
plaster=[paint('Patina '+str(k),h,.72,tex=1.3,contrast=.94) for k,h in enumerate(['536778','237c82','c3a678','7c8589','697fa9'])]
box((0,-10,-.081),(10,53,.16),road)
for sign in (-1,1):
 box((sign*3.073,-10,.096),(1.09,43,.194),plaster[2])
 for j in range(46):box((2.51*sign,j*.81-28,.093),(.14,.794,.196),saffron if j%2 else ink,.012)
 for j in range(13):
  home=pivot('Block 0'+str(j),(sign*ran(3.18,3.52),3.77*j-31.8,0));home.rotation_euler.z=-sign*pi/2
  def b(x,sz,m):return box(x,sz,m,p=home)
  ht=pick([8,10.8,13.6]);wall=pick(plaster);acc=pick([red,teal,wood,ink]);light=pick([lampB,lampY,lampW])
  b((0,2,ht/2),(3.77,4,ht),wall)
  b((0,0,1.36),(3.28,.23,2.54),pick([teal,coal,ink,wood]))
  for l in range(15):b((0,-.126,.31+l*.143),(3.29,.045,.026),pewter)
  b((0,-.18,2.71),(3.37,.26,.64),acc)
  text(pick(['M O T I   S I L K','RADIO PALACE','GOOD LUCK','MAHAL  BAKERY','N I G H T   B U S','SITARA  CLUB','BANDRA  SPORTS','STAR  TAILORS']),(0,-.319,2.74),.394,light,home)
  for a in [-1,1]:
   b((0,-.32,2.71+a*.26),(3.36,.035,.017),brass)
   b((a*1.715,-.125,1.32),(.253,.36,2.632),wall)
   b((a*1.715,-.182,.41),(.34,.411,.825),plaster[1])
  for k in range(12):box(((k-5.5)*.278,-.346,2.252),(.278,.762,.029),bone if k%2 else acc,p=home,r=(.29,0,0))
  for f in range(int((ht-2)/2.8)):
   z=3.17+f*2.8
   for a in [-1,1]:
    b((a*.838,-.11,z+1.03),(1.245,.218,1.956),acc)
    b((a*.838,-.221,z+1.03),(1.097,.03,1.838),pick([lampY,ink,coal,ink]))
    for o in [-1,0,1]:b((a*.838+o*.29,-.249,z+1.03),(.034,.036,1.906),wood)
    b((a*.838,-.252,z+1.444),(1.202,.04,.061),acc)
    b((a*.838,-.173,z+2.081),(1.479,.607,.116),wall)
   b((0,-.235,z),(3.63,1.16,.14),wall)
   for o in [.18,.76]:b((0,-.804,z+o),(3.537,.041,.041),pewter)
   for k in range(16):b(((k-7.5)*.228,-.802,z+.44),(.027,.028,.87),pewter)
   if f==0:
    for k in range(3):
     x=ran(-1.44,1.44);cyl((x,-.55,z+.239),.149,.316,wood,home,n=10)
     for _ in range(5):oval((x+ran(-.145,.142),-.553,z+ran(.39,.67)),(.066,.084,.265),teal,home,(0,ran(-.9,.9),0),10)
  if j%2:
   b((1.73,-.629,4.44),(.197,1.223,1.78),acc)
   for a in [-1,1]:
    for k,c in enumerate('TAXI'):text(c,(1.73+a*.111,-.666,5.092-k*.441),.481,light,home,(pi/2,0,a*pi/2))
  b((0,-.153,ht),(3.77,.404,.162),wall)
  cyl((0,1.3,ht+.642),.738,1.283,ink,home)
  for k in range(4):ring((0,1.3,ht+.12+k*.325),.739,.037,coal,home)
 for l in range(5):line([(sign*(2.22+l*.1),j*4.1-31,6.6+.12*l-ran(.51,1.26)*(j%2)) for j in range(11)],.017,ink)
for j in range(14):
 y=-29+j*2.42;sl=ran(-.38,.38);z=ran(5.43,6.27)
 def wire(x):return (x,y+x*sl,z-1.12*(1-(x/3.4)**2))
 line([wire(k*.4) for k in range(-8,9)],.012,ink)
 for k in range(-9,10):
  x=k*.322;u,v,w=wire(x)
  if j%3==1:
   obj(mesh('Bunting',[wire(x-.154),wire(x+.154),(x+.09,v-.04,w-.439)],[(0,1,2)],pick([red,saffron,bone,teal])),(0,0,0))
  else:
   cyl((x,v,w-.062),.035,.116,ink,n=8)
   oval((x,v,w-.144),(.056,.056,.077),pick([lampY,lampY,lampW,lampB]),n=12)
 if j%2==0:
  lamp((-.7,y,4.11),(0,y,0),298,'ffbb6b',2)
  lamp((2.2,y,2.09),(-1,y+.74,.56),127,'65bcff',1.67)
for x in [-2.35,2.35]:
 for y in [-23,-14,-5]:
  cyl((x,y,2.615),.062,5.23,coal)
  line([(x,y,4.36),(x,y,5.22),(x*.774,y,5.33),(x*.774,y,5.14)],.03,coal)
  cyl((x*.774,y,5.14),.24,.087,coal);oval((x*.774,y,5.057),(.138,.138,.106),lampW)
sun=lamp((1,4,12),(0,-1,0),2.13,'80b8ff',1,typ='SUN',shadow=True);sun.data.angle=.17
for y in [-27,7]:
 for j in range(-3,4):
  box((j*2.53,y,5.31),(2.519,2,10.62),pick(plaster))
  for k in range(6):box((j*2.53,y+(1 if y<0 else -1)*1.012,.78+k*1.663),(1.38,.14,1.086),pick([ink,coal,lampY]))
stage('02   •   Match point')
for x in [-.11,0,.11]:
 cyl((x,-19.866,.46),.023,.92,bone)
 for z in [.13,.38,.72,.75,.78]:cyl((x,-19.866,z),.024,.019,red)
for x in [-.056,.056]:cyl((x,-19.866,.939),.017,.118,bone,r=Y)
for yy in [-20,-19.35]:box((0,yy,.002),(3.75,.035,.004),bone)
for xx in [-1.02,1.02]:box((xx,-19.68,.003),(.037,.712,.004),bone)
denim=paint('Indigo','20314f',.77,tex=35,contrast=.73)
for a in [-1,1]:
 foot=pivot('Leather high top',(.384+a*.248,-19.365+a*.16,0));foot.rotation_euler.z=pi+a*.46
 oval((0,.03,.088),(.094,.184,.077),denim,foot)
 box((0,.01,.048),(.18,.372,.067),white,.032,foot)
 oval((0,-.108,.093),(.092,.089,.055),white,foot)
 for j in range(5):rod((-.052,-.074+j*.021,.152),(.052,-.064+j*.021,.152),.006,bone,foot)
 lathe([(.058,.091),(.071,.178),(.097,.234),(.089,.257),(.113,.288),(.108,.388),(.125,.512),(.114,.638),(.132,.806),(.153,.94)],denim,p=foot)
 for j in range(7):
  box(((.043*(j-3)),-.092,.399),(.041,.059,.397),bone,.018,foot,(0,.04*(j-3),0))
 for j in range(2):box((0,-.097,.27+j*.236),(.303,.071,.035),teal,.015,foot)
willow=paint('Kashmir willow','e5ad61',.48,tex=19)
bat=pivot('Cover drive')
box((0,0,-.415),(.179,.073,.743),willow,.028,bat)
box((0,-.03,-.392),(.087,.051,.656),willow,.024,bat)
cyl((0,0,.094),.035,.37,ink,bat)
for j in range(21):ring((0,0,-.041+j*.015),.034,.003,teal,bat)
for a in [-1,1]:
 box((0,a*.055,-.205),(.166,.009,.244),teal,.003,bat)
 for j in range(3):box((0,a*.041,-.412-j*.033),(.165,.011,.018),red,.004,bat,(0,-.196,0))
 text('XI',(0,a*.065,-.21),.197,bone,bat,(pi/2,0,pi if a>0 else 0))
box((0,0,-.758),(.178,.072,.035),red,.011,bat)
for f in range(1,49):
 ang=-.82*(1-ease(f,-4,14))+1.09*ease(f,14,28)
 # -Z swings towards +Y.
 key(bat,f,location=(0,-19+.066*sin(ang),.862+.04*cos(ang)),rotation_euler=(ang,.06,.039))
lamp((-.32,-18.21,1.77),(0,-19,.281),87,'ffc179',1.38,shadow=True)
lamp((.11,-20.18,1.3),(0,-19,.4),177,'74caff',1)
stage('03   •   The last delivery')
leather=paint('Oxblood leather','ae1214',.31,.08,tex=5.5,contrast=.46)
seam=paint('Waxed cotton','ffe6ae',.66,tex=76)
ball=pivot('Six?')
oval((0,0,0),.0485,leather,ball,n=72)
for j in [-1,1]:
 ring((0,0,j*.0016),.0481,.00115,red,ball,n=100)
 for k in range(3):
  z=j*(.0029+.00213*k);rr=sqrt(.0486**2-z*z)
  for m in range(46):
   a=m*pi/23+.022*k
   rod((rr*cos(a),rr*sin(a),z-.00041),(rr*cos(a+.089),rr*sin(a+.089),z+.00042),.00062,seam,ball,8)
for t in range(118):
 y=ran(-21,-2)
 if abs(y+19)<.55:continue
 x=ran(-2.26,2.26)
 box((x,y,.008),(ran(.008,.052),.024,.01),pick([saffron,red,bone]),.003,r=(0,.3,ran(0,6)))
for j in range(61):
 drop=oval((0,0,0),ran(.001,.006),pick([bone,saffron,lampY]),n=8)
 v=V((ran(-.61,.61),ran(.06,.813),ran(-.4,.59)))
 for f in [13,14,20,31,37]:
  sz=drop.scale[0] if f==13 else ran(.001,.005)
  key(drop,f,scale=(sz,)*3 if 14<=f<37 else (0,0,0),location=V((-.028,-18.926,.324))+v*((f-14)*.065))
stage('04   •   Striker')
player=pivot('Captain',(.39,-19.39,.86))
oval((0,0,.04),(.368,.209,.201),denim,player)
oval((0,.054,.34),(.321,.216,.414),teal,player,(-.177,-.24,.13))
oval((-.11,.13,.852),(.142,.142,.194),wood,player)
oval((-.122,.13,.945),(.176,.177,.151),denim,player)
for j in range(4):
 line([(-.253,.211,.937-.042*j),(-.122,.321,.913-.042*j),(.026,.224,.937-.042*j)],.007,nickel,player)
for a in [-1,1]:
 oval((a*.244-.07,.061,.538),(.127,.136,.14),teal,player)
 rod((a*.244-.07,.061,.538),(a*.249-.162,.239,.244),.093,teal,player)
 rod((a*.249-.162,.239,.244),(-.37,.354,.17+a*.065),.07,wood,player)
 oval((0,0,.129+a*.064),(.078,.061,.073),bone,bat)
 for j in range(3):oval((.018,.049,.129+a*.064+(j-1)*.03),(.058,.035,.016),white,bat)
