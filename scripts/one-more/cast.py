skin=paint('Prakash','a16544',.5)
weather(skin,29,470,.24,[(.14,'503023'),(.35,'845235'),(.57,'a36d50'),(.76,'bd8564')],.00025)
bs=skin.node_tree.nodes['Principled BSDF'].inputs
bs['Subsurface Weight'].default_value=.11;bs['Subsurface Scale'].default_value=.0038
lip=paint('Lower lip','905139',.49,tex=134)
crease=paint('Creases','58301f',.68)
shade=paint('Fold','754b34',.68)
deep=paint('Mouth','260f0a',.8)
hair=paint('Pepper','261d1b',.57,tex=61,contrast=.54)
salt=paint('Salt','b5aca1',.54,tex=59)
grey=paint('Smoke','645850',.61,tex=79)
brow=paint('Dark brown','3b2b23',.54,tex=84)
iris=paint('Hazel','5a3921',.21,tex=15)
pupil=paint('Pupil','100d0a',.13)
ivory=paint('Sclera','b5a48c',.26)
den=paint('Indigo cotton','244653',.78,tex=61,contrast=.53)
apron=paint('Ochre canvas','7d4c33',.65,tex=76,contrast=.66)

warm=skin
honey=paint('Mira','bb7855',.53)
weather(honey,23,355,.17,[(.12,'8c4831'),(.45,'b56c50'),(.77,'cf9069')],.00019)
lips=paint('Lac','951929',.42,tex=187)
ruby=paint('Garnet','bc0e2a',.19,.32)
coalhair=paint('Satin hair','170e12',.32,tex=111)
tan=paint('Silk ivory','ddc79f',.66,tex=105)
def person(lady):
 stage('05   Mira' if lady else '04   Prakash')
 skin=honey if lady else warm
 actor=pivot('Mira' if lady else 'Prakash')
 head=pivot('Portrait', (0,-.062,1.566 if lady else 1.663),actor)
 head.scale=(.858,.883,.847) if lady else (.957,.963,.972)
 # Submillimeter analytic sculpt with continuous nose, nasolabial folds, orbital rims and lips.
 import numpy as np
 rows=[(-.163,.002,.002,-.056),(-.159,.036,.041,-.052),(-.15,.056,.059,-.04),(-.128,.086,.084,-.017),(-.106,.101,.098,-.005),(-.081,.111,.105,-.003),(-.046,.113,.113,-.001),(-.014,.123,.118,.003),(.012,.119,.118,.003),(.042,.117,.12,.003),(.074,.12,.126,.005),(.112,.12,.125,.008),(.147,.103,.109,.008),(.172,.064,.067,.004),(.184,.002,.002,0)]
 def base(z,col):
  return np.interp(z,[q[0] for q in rows],[q[col] for q in rows])
 def relief(x,z):
  u=abs(x);gx=np.exp
  def g(a,b,dx,dz):return gx(-((u-a)/dx)**2-((z-b)/dz)**2)
  # Forehead, sockets, zygoma, worn cheek hollows
  h=.011*g(.047,.039-.079*u,.049,.016)-.012*g(.046,.011,.032,.016)+.009*g(.068,-.018,.034,.019)
  h+=.002*g(.046,-.005,.024,.008)-.009*g(.084,-.066,.021,.034)
  # Bridge, dorsum, tip and wings
  h+=.033*g(0,-.008,.015,.045)+.034*g(0,-.033,.021,.017)+.023*g(.021,-.034,.013,.012)
  h+=.007*g(0,.025,.016,.031)-.004*g(.014,-.041,.006,.003)
  # Muscles around the mouth, philtrum, chin
  h+=.019*g(0,-.069,.057,.039)+.019*g(0,-.123,.041,.024)
  h-=.002*g(0,-.052,.005,.012)+.003*g(0,-.098,.032,.004)
  h+=.006*g(.013,-.07,.026,.006)+.009*g(.003,-.082,.033,.006)
  h-=.004*g(.028-.48*(z+.038),-.058,.0034,.026)
  h-=.0018*g(.007-.1*(z-.033),.042,.0024,.018)
  for j in range(4):h-=.00089*g(.025,.056+.010*j+.0021*np.cos(x*101+j)+.003*np.sin(u*30),.052,.00097)
  h-=.0016*g(.047,-.013+8*(u-.047)**2,.028,.0017)
  for j in range(4):h-=.00087*g(.086,.005-(u-.078)*(.42*j-.41)-j*.002,.015,.0011)
  if lady:h=.004*g(.049,-.015,.036,.023)+.74*h+.006*g(.067,-.055,.039,.036)
  h+=.00031*np.sin(x*202+z*51)*np.sin(z*283+x*59)
  return h
 def surface(x,z):
  t=np.maximum(0,1-(x/base(z,1))**2)**.403
  return base(z,3)-base(z,2)*t-relief(x,z)*t
 def front(x,z,dy=.0002):return (x,float(surface(x,z))-dy,z)
 nx=188;nz=181
 theta=np.arange(nx)*2*pi/nx
 zz=np.repeat(np.linspace(-.163,.184,nz)[:,None],nx,axis=1)
 xx=base(zz,1)*np.sin(theta) * (1-.169*np.exp(-((zz+.136)/.052)**2) if lady else 1)
 yy=np.where(np.cos(theta)>=0,surface(xx,zz),base(zz,3)-base(zz,2)*np.cos(theta))
 verts=np.stack((xx,yy,zz),axis=-1).reshape(-1,3).tolist()
 faces=[(j*nx+i,j*nx+(i+1)%nx,(j+1)*nx+(i+1)%nx,(j+1)*nx+i) for j in range(nz-1) for i in range(nx)]
 face=obj(mesh('Portrait sculpt',verts,faces,skin),(0,0,0),head)
 sub=face.modifiers.new('Polish','SUBSURF');sub.levels=1;sub.render_levels=1
 
 face.shape_key_add(name='Rest')
 cheeks=face.shape_key_add(name='Smile • malar lift')
 lift=np.exp(-((abs(xx)-.048)/.031)**2-((zz+.061)/.047)**2)*np.maximum(0,np.cos(theta))
 v=np.stack((xx+.006*np.sign(xx)*lift,yy-.003*lift,zz+.011*lift),axis=-1)
 cheeks.data.foreach_set('co',v.astype('f').ravel())
 for f,k in ([(1,.27),(119,.28),(132,.11),(156,.04),(193,.12),(210,.47),(228,.91),(309,.58),(348,1),(365,.92),(384,.97)] if lady else [(1,.12),(163,0),(198,0),(231,.07),(246,.56),(255,.92),(266,.52),(313,.29),(341,.76),(360,1),(384,1)]):key(cheeks,f,value=k)
 # Movable upper and lower vermilion contours wrap around the snout.
 nx=39;ny=11
 for which in [-1,0,1,2]:
  def lipsurface(smile,opening):
   points=[]
   for j in range(ny):
    t=j/(ny-1)
    for u in np.linspace(-1,1,nx):
     x=u*(.036+.009*smile)
     fade=(1-u*u)**.78
     z0=-.074 + (.002+.013*smile)*u*u+.0015*smile*u
     h=.001+.006*opening+.0028*smile
     if which==1:z=z0+fade*(h*.59+t*(.006+.002*sin(abs(u)*6)))
     elif which==-1:z=z0-fade*(h*1.08+t*.0081)
     elif which==2:z=z0+fade*(h*.62-t*h*(.74 if smile>.3 else .4))
     else:z=z0+fade*h*(.64-1.74*t)
     y=(-.133 if lady else -.14)+.016*u*u+.0025*u**4
     if which in [-1,1]:y+=fade*(-.0035*sin(t*pi)+.0038*t-.0011)
     elif which==2:y-=.00052
     points.append((x,y,z))
   return points
  ff=[(k,k+1,k+nx+1,k+nx) for k in range(nx*(ny-1)) if k%nx!=nx-1]
  if which!=1:ff=[tuple(reversed(l)) for l in ff]
  mouth=obj(mesh('Smile • '+str(which),lipsurface(0,0),ff,deep if not which else ivory if which==2 else lips if lady else lip),(0,0,0),head)
  mouth.shape_key_add(name='Rest')
  for typ in ['Smile','Speak']:
   k=mouth.shape_key_add(name=typ)
   k.data.foreach_set('co',np.array(lipsurface(int(typ=='Smile'),int(typ=='Speak')),dtype='f').ravel())
   if typ=='Smile':track=([(1,.48),(115,.48),(139,.15),(158,.04),(192,.18),(212,.41),(226,.81),(307,.63),(349,.92),(384,1)] if lady else [(1,.12),(163,0),(194,.03),(229,.06),(241,.22),(253,.84),(278,.41),(322,.56),(348,.98),(384,1)])
   else:track=([(1,.18),(123,.04),(161,0),(168,.11),(171,.6),(175,.02),(178,.69),(182,0),(193,.01),(197,.97),(201,.29),(203,.09),(205,.39),(208,.01),(211,.45),(214,.19),(217,.72),(221,0),(231,.41),(330,.42),(341,0),(347,.64),(351,.15),(356,.85),(360,.4),(365,.31),(384,.28)] if lady else [(1,0),(169,.04),(179,.54),(190,.26),(234,.04),(249,.12),(258,.46),(278,.24),(348,.63),(368,.48),(384,.48)])
   for f,v in track:key(k,f,value=v)
 for a in [-1,1]:
  oval((a*.017,-.144 if lady else -.154,-.041),(.0053,.002,.0028),deep,head,(.32,a*.18,0))
  oval((a*.119,.004,-.009),(.028,.019,.047),skin,head,(0,.21*a,0))
  oval((a*.128,-.012,-.007),(.014,.006,.029),lip,head)
  line([(a*.116,-.011,.024),(a*.136,-.011,.031),(a*.141,-.012,.017),(a*.134,-.011,-.016),(a*.128,-.012,-.03)],.0046,skin,head)
  line([(a*.12,-.015,-.016),(a*.128,-.017,.008),(a*.137,-.014,.018)],.0023,skin,head)
  if False:ring((a*.13,-.009,-.055),.012,.0019,brass,head,X)
  for j in range(0 if lady else 3):
   pts=[front(a*u,.005-(u-.078)*(.42*j-.41)-j*.002,.00041) for u in [.07,.078,.086,.092,.099]]
   line(pts,.00049,shade,head,[.06,.73,1,.82,.04])
  for j in range(0 if lady else 3):
   pts=[front(a*u,-.011-.003*j+8*(u-.047)**2,.00049) for u in [.023,.034,.048,.06,.069,.08]]
   line(pts,.00055,shade,head,[.01,.7,1,.73,.61,.02])
  # Eye, tear duct, mobile eyelids, catchlight, iris limbus
  eye=pivot('Blink',(.046*a,-.1045 if lady else -.1015,.008),head);eye.rotation_euler.z=.281*a
  oval((0,0,0),(.026,.013,.012),ivory,eye,n=44)
  direction=pivot('Iris focus',(0,-.012,0),eye)
  oval((0,0,0),(.0104,.003,.0104),pupil,direction)
  oval((0,-.001,0),(.0097,.003,.0097),iris,direction)
  oval((0,-.002,0),(.0058,.003,.006),pupil,direction)
  oval((-.0029,-.005,.0038),.00116,lampW,direction,n=14)
  oval((.003,-.0045,.001),.00058,lampB,direction,n=10)
  for j in [-1,1]:
   pts=[(.028*cos(q*pi/10),-.004-.008*sin(q*pi/10),j*(.0115 if j>0 else .0096)*sin(q*pi/10)+a*.0017*cos(q*pi/10)) for q in range(11)]
   line(pts,.00385,skin,eye,[.26,.69,.98,1,1,1,1,1,.9,.67,.16])
   if j==1:line([(x,y-.0036,z-.0028) for x,y,z in pts],.00138 if lady else .00085,hair,eye)
   line([(x,y+.002,z+j*.0056) for x,y,z in pts],.00076,shade,eye,[.05,.34,.94,1,1,1,1,1,.76,.41,.02])
  arch=pivot('Eyebrow',(a*.047,-.114,.032),head)
  for j in range(23):
   d=ran(-.005,.003);u=ran(-.033,.019)
   line([(a*x,-.01+.26*x+5*x*x,d+.005*cos(x*48)+.002*k) for k,x in enumerate([u,u+.009,u+.015,u+.023])],ran(.00038,.00131),coalhair if lady else pick([hair,hair,grey,brow]),arch,[.45,1,.8,.04])
 
  if lady:
   for j in range(13):
    q=.14+j*.077;x=a*.027*cos(q);z=.011*sin(q)
    line([(x,-.007-.009*sin(q),z),(x+.003*a,-.018,z+.0005),(x+.004*a,-.02,z+.004)],.00043,coalhair,eye,[.92,.66,.03])
  for f,v in ([(1,.94),(52,.99),(121,.91),(132,.97),(145,.89),(151,.06),(154,.88),(164,1.04),(192,1.02),(201,.93),(213,1.04),(225,.74),(306,.88),(328,.83),(340,.72),(353,.055),(358,.77),(384,.83)] if lady else [(1,.82),(56,.61),(69,.1 if a==1 else .74),(86,.12 if a==1 else .68),(112,.84),(164,.56),(172,.046),(175,.77),(182,1.1),(194,.98),(230,.87),(240,.73),(244,.03),(247,.72),(257,.69),(303,.78),(338,.75),(353,.61),(384,.77)]):
   key(eye,f,scale=(1.06 if lady else 1,1,v))
   key(arch,f,location=(a*.047,-.114,.029+(v-.75)*.018+(.004*a if 180<f<244 else 0)),rotation_euler=(0,a*(.183 if v<.79 else -.131),0))
  for f,x,z in ([(1,0,0),(134,.002,.001),(144,-.003,.003),(157,.001,.003),(199,.001,0),(210,-.005,-.002),(221,0,.002),(302,-.005,0),(335,-.005,.002),(352,-.004,.003),(359,0,0),(384,0,0)] if lady else [(1,0,-.003),(78,0,-.003),(115,.001,-.003),(167,.003,-.004),(172,-.002,0),(175,0,.002),(191,.001,.002),(229,0,.001),(238,.004,-.002),(244,.002,-.002),(251,0,.002),(274,0,-.003),(310,.005,.001),(342,.005,.001),(360,.001,.001),(384,0,0)]):
   key(direction,f,location=(x,-.012,z))
  if not lady:
   # Brushed silver moustache
   hairsets=[[],[],[]]
   for j in range(126):
    u=ran(.001,.018);d=ran(-.005,.006);w=ran(-.003,.003)
    hairsets[pick([0,0,1,1,2])].append([(a*u,-.143+w,-.047+d,.22),(a*.021,-.151+w,-.053+d,1),(a*.037,-.14+w,-.061+d,1),(a*ran(.045,.056),-.123+w,-.072+d,.01)])
   for m,ps in zip([brow,grey,salt],hairsets):paths('Moustache',ps,m,.00094,head)
   glasses=pivot('Spectacles',(a*.049,-.14,.006),head);glasses.rotation_euler.z=.156*a
   for r,w,m in [(.041,.00192,bronze),(.0395,.00056,nickel)]:
    o=ring((0,0,0),r,w,m,glasses,X,n=64);o.scale.y=.87
   line([(a*.088,-.134,.008),(a*.114,-.104,.014),(a*.128,.002,.033),(a*.134,.018,.007)],.00215,brass,head)
   oval((a*.091,-.135,.011),(.005,.003,.003),gold,head)
  else:
   gem=pivot('Jhumka',(a*.131,-.021,-.041),head)
   oval((0,0,0),.011,gold,gem)
   oval((0,-.007,0),.007,jade,gem)
   lathe([(.023,-.042),(.023,-.036),(.018,-.024),(.006,-.017),(.001,-.008)],gold,p=gem,n=28)
   for k in range(10):
    t=k*.6283
    oval((.02*sin(t),.02*cos(t),-.045),.0048,pearl,gem,n=12)
   oval((0,0,-.056),(.008,.008,.014),jade,gem)
   for f in range(1,385,4):key(gem,f,rotation_euler=(.057*sin(f*.19),a*.114*sin(f*.18+.7*a),0))
 if not lady:
  line([(-.011,-.146,.011),(0,-.153,.017),(.011,-.146,.011)],.0023,brass,head)
  # Individually rooted stubble
  hairs={m:[] for m in [salt,grey,hair]}
  for j in range(3200):
   z=ran(-.155,-.04);x=ran(-1,1)*base(z,1)*.984
   if abs(x)<.053 and z>-.092 or abs(x)<.066 and z>-.067:continue
   hairs[pick([grey,grey,hair,hair,salt])].append((x,z))
  for m,roots in hairs.items():
   xs,zs=np.array(roots).T;ys=surface(xs,zs)
   vv=[];ff=[]
   for x,y,z in zip(xs,ys,zs):
    n=len(vv);l=ran(.001,.0035)
    vv.extend([(x-.00034,y-.0002,z),(x+.00034,y-.0002,z),(x,y+.00026,z+.00039),(x+.00048,y-l*.43,z-l)])
    ff.extend([(n,n+1,n+3),(n+1,n+2,n+3),(n+2,n,n+3)])
   obj(mesh('Shadow • '+m.name,vv,ff,m),(0,0,0),head)
 # Swept hair rooted along the temples
 oval((0,.028,.113),(.126,.12,.083),coalhair if lady else grey,head,n=42)
 if not lady:
  oval((0,.035,.094),(.126,.124,.113),grey,head,n=54)

 for a in [-1,1]:
  oval((a*.098,.035,.065),(.03,.087,.085),coalhair if lady else grey,head,n=28)
  sets=[[],[],[]]
  for j in range(642):
   x=ran(.001,.122);z=.116-.062*(x/.127)**2+ran(-.017,.014)
   if lady:
    pts=[(a*x,-.119+3.7*x*x,z,.24),(a*(x*.61+.054),-.148+3.8*x*x,z+.056,1.4),(a*(.078+x*.49),-.048,z+.063,1.1),(a*.129,.025,.111,.67),(a*.091,.084,.061,.03)]
   else:
    pts=[(x*a,-.11+4.1*x*x,z-.018+.004*cos(69*x),.041),(x*a-.007,-.132+4.7*x*x,z+.049+ran(-.014,.015),1.17),(x*a*.849-.031,-.072,z+.097+ran(-.011,.02),1.34),(x*a*.87-.021,.041,.191-x*x*2.1,.91),(a*x,.113,.107,.11)]
   sets[pick([0,0,0,1,2,2])].append(pts)
  for m,ps in zip(([coalhair,coalhair,brow] if lady else [grey,salt,hair]),sets):
   trail('Swept strands',m,ps,.00131,head,5)
  if not lady:
   oval((a*.093,.031,.072),(.039,.101,.094),grey,head,(0,a*.141,0),n=30)
   wig=[[],[],[],[]]
   for j in range(610):
    z=ran(.003,.144)+ran(-.014,.011)
    u=(z-.072)/.11
    dx=.103+.026*(1-u*u)-.011*max(0,u)
    ps=[(a*.093,-.071,z+.011,.21),(a*dx,-.046,z+.012,.89),(a*(dx+.009),.011,z+.021,1.14),(a*(dx+.004),.056,z+.001,1.21),(a*(dx-.021),.099,z-.025,.13)]
    wig[pick([0,0,0,1,2,3])].append(ps)
   for m,ps in zip([grey,hair,salt,brow],wig):trail('Comb lines',m,ps,.00094,head,4)
   for m in [salt,hair,grey]:
    paths('Wave', [[(a*.104,-.066,z,.3),(a*.128,-.026,z+.023,1.36),(a*.129,.033,z+.01,1.1),(a*.118,.072,z-.032,.11)] for z in [ran(.023,.136) for _ in range(62)]],m,.00104,head)
  for m in ([coalhair,brow] if lady else [salt,grey]):
   ps=[]
   for k in range(44):
    z=ran(.006,.112)
    ps.append([(a*.098,-.064,z+.034,.24),(a*.119,-.051,z,1.3),(a*.119,-.014,z-.013,.93),(a*.115,.061,z-.012,.026)])
   paths('Temples',ps,m,.00184,head)
 if lady:
  # The veil curves around the hair and hangs down to the shoulders.
  def veil(t,u):
   h=max(0,-sin(t));w=.168+.027*cos(7*t)*u+.082*h**2+.088*u
   return (w*cos(t) if h==0 else (1 if cos(t)>0 else -1)*(.168+.083*h*h+.088*u+.013*sin(9*t)*u)),-.114+.361*u+.012*cos(11*t)+.06*h,.004+.211*max(0,sin(t))-.438*h-.241*u*u+.007*cos(t*12)*u
  vv=[veil(-1.064+5.27*i/110,j/30) for j in range(31) for i in range(111)]
  ff=[(k,k+1,k+112,k+111) for k in range(3330) if k%111!=110]
  obj(mesh('Ghoonghat',vv,ff,wine),(0,0,0),head)
  for u,m,w in [(0,gold,.0048),(.031,pearl,.002),(.087,gold,.006),(.111,pearl,.002)]:
   paths('Zari',[[veil(-1.064+5.27*i/148,u) for i in range(149)]],m,w,head)
  for j in range(2):
   beads('Scallop',pearl if j else gold,[(*veil(-1.064+5.27*i/122,.056 if j else 0),.0038 if j else .0058) for i in range(122)],head)
  oval((0,-.126,.046),(.005,.0025,.006),ruby,head)
  line([(0,-.134,.077),(0,-.149,.134),(0,-.113,.181),(0,-.074,.21)],.004,gold,head)
  for i in range(9):oval((0,-.145+.00062*i*i,.106+.012*i),.0062,pearl,head,n=14)
  oval((0,-.136,.084),(.018,.005,.024),gold,head)
  oval((0,-.14,.084),(.011,.007,.016),jade,head)
  oval((0,-.141,.061),.0049,pearl,head)
  for a in [-1,1]:
   oval((a*.061,-.052,.129),(.066,.054,.041),coalhair,head,(.14,.36*a,.18*a),n=40)
   for k in range(2):
    beads('Pearl hair chain',gold if k else pearl,[(a*.119*t,-.137+.068*t*t,.113-.022*sin(t*pi)+.04*t*t+.008*k,.004) for t in np.linspace(.015,1,27)],head)
   oval((a*.124,-.042,.035),.008,gold,head)
  oval((.02,-.145,-.032),.0042,pearl,head)
  ring((.044,-.147,-.055),.033,.00135,gold,head,X,n=58)
  beads('Nath chain',gold,[(.076+.068*t,-.148+.14*t*t,-.062-.028*sin(t*pi)+.055*t,.00167) for t in np.linspace(0,1,42)],head)
 # Body with shaped neck, pleated silk and a brocade jacket
 neckline=1.4 if lady else 1.46
 lathe([(.091,1.328,.084),(.065,neckline,.073),(.078,neckline+.085,.08,-.006),(.079,neckline+.148,.077,-.019)],skin,p=actor)
 fabric=wine if lady else den
 rows0=[(.258,.5,.187),(.214,.829,.158),(.205,1.081,.152),(.234,1.213,.173),(.252,1.311,.151),(.226,1.371,.128),(.097,1.428,.102)]
 if lady:rows0=[(x*.86,z-.044,y*.88) for x,z,y in rows0]
 lathe(rows0,fabric,p=actor,n=68)
 if not lady:
  lathe([(.102,1.407,.101),(.1,1.475,.093),(.094,1.478,.092),(.09,1.418,.092)],den,p=actor,closed=True)
  for z in [1.47,1.459]:
   o=ring((0,0,z),.1,.0019,gold,actor);o.scale.y=.94
  for i in range(7):
   z=1.443-.074*i;y=-float(np.interp(z,[r[1] for r in rows0],[r[2] for r in rows0]))
   cyl((0,y-.004,z),.011,.008,gold,actor,X);cyl((0,y-.01,z),.004,.005,jade,actor,X)
  line([(0,-y-.002,z) for x,z,y in rows0],.004,bronze,actor)
  for side in [-1,1]:
   for j in range(2):
    line([(side*(.127+j*.019),-.125,1.394),(side*(.145+j*.021),-.148,1.329),(side*(.147+j*.019),-.143,1.223),(side*.114,-.148,1.119)],.013 if j==0 else .0025,leather if j==0 else bronze,actor)
   line([(side*.127,-.125,1.394),(side*.139,-.031,1.417),(side*.158,.075,1.387)],.013,leather,actor)
   box((side*.114,-.153,1.129),(.034,.021,.044),bronze,.008,actor)
 if lady:
  for z in [1.367,1.379]:
   o=ring((0,0,z),.105,.0046,gold,actor);o.scale.y=.932
  for layer in range(4):
   pts=[]
   for j in range(35):
    u=j/34*2-1
    pts.append((.128*u,-.083-.07*sqrt(1-u*u),1.379-(.059+.031*layer)*(1-u*u),.0066 if layer%2==0 else .0048))
   beads('Kundan',pearl if layer%2 else gold,pts,actor,n=12)
  for i in range(9):
   u=(i-4)/4
   oval((.115*u,-.161+.049*u*u,1.216+.116*u*u),(.011,.007,.017),jade,actor)
  oval((0,-.158,1.246),(.028,.013,.037),gold,actor)
  oval((0,-.169,1.244),(.017,.009,.023),ruby,actor)
  lathe([(.431,.01,.413),(.247,.691,.208),(.177,1.036,.159)],wine,p=actor)
  for z in [.05,.087,.113,.197]:ring((0,0,z),.428-.264*z,.011,gold,actor)
 else:
  lathe([(.246,.391,.211),(.215,.814,.168)],den,p=actor)
  for a in [-1,1]:
   cyl((a*.111,0,.29),.091,.532,tan,actor)
   oval((a*.112,-.045,.068),(.092,.175,.065),leather,actor)
 # Tiny embroidered two-colour sprigs
 patterns=[];seeds=[]
 for j in range(17):
  z=.76+.036*j
  rx,ry=[np.interp(z,[r[1] for r in rows0],[r[col] for r in rows0]) for col in (0,2)]
  for i in range(-6,7):
   t=(i+.5*(j%2))*.206
   x,y=(rx+.001)*sin(t),-(ry+.001)*cos(t)
   if abs(x)<.024:continue
   patterns.append([(x+.008*cos(a)*cos(t),y+.008*cos(a)*sin(t),z+.011*sin(a)) for a in np.linspace(0,2*pi,5)])
   seeds.append((x,y,z,.0018))
 paths('Brocade',patterns,gold if lady else bronze,.00086,actor)
 beads('Embroidery',gold if lady else tan,seeds,actor,n=6)
 for a in [-1,1]:
  x=.214*a if not lady else .187*a;z=1.315 if not lady else 1.255
  oval((x*.92,0,z),(.097,.099,.087),fabric,actor)
  arm=pivot('Sleeve',(x,0,z),actor)
  lathe([(.063,-.329),(.077,-.292),(.081,-.235),(.074,-.197),(.087,-.15),(.079,-.138),(.089,-.086),(.085,0)],fabric,p=arm,n=28)
  for k in range(3):ring((0,0,-.24-.014*k),.081,.003,gold if lady else bronze,arm,n=24)
  fore=pivot('Forearm',(0,0,-.292),arm)
  lathe([(.039,-.292),(.042,-.233),(.049,-.133),(.059,-.059),(.063,-.011),(.056,.035)],skin if lady else den,p=fore,n=28)
  oval((0,0,0),.058,skin if lady else den,fore)
  for k in range(10 if lady else 2):
   ring((0,0,-.262+.011*k),.045+.0008*k,.005,[gold,pearl,ruby,ruby,gold][k%5] if lady else bronze,fore,n=28)
  hand=pivot('Palm',(0,0,-.284),fore)
  oval((0,0,-.035),(.047,.029,.059),skin,hand)
  for i in range(4):
   u=(i-1.5)*.022;ll=[.147,.166,.159,.139][i]
   line([(u,0,-.067),(u*1.07,-.004,-.096),(u*1.24,-.016,-ll+.022),(u*1.23,-.033,-ll)],.0117,skin,hand,[1.07,1,.87,.77])
   oval((u*1.23,-.033,-ll),.0091,skin,hand,n=14)
  line([(-a*.029,.004,-.021),(-a*.052,-.014,-.053),(-a*.061,-.028,-.077)],.015,skin,hand)
  if lady and a<0:
   pin(arm,[(1,(-.24,.2,0)),(182,(-.17,.26,0)),(200,(-.54,.407,0)),(211,(-.593,.61,0)),(228,(-.623,.557,0)),(291,(-.413,.15,0)),(333,(-.32,.22,0))])
   pin(fore,[(1,(-1.17,.066,.93)),(175,(-1.12,.077,.72)),(201,(-1.498,.11,.56)),(211,(-1.726,.18,.358)),(226,(-1.48,.24,.771)),(295,(-1.19,.13,.9)),(336,(-1.13,.1,.76))])
   pin(hand,[(1,(0,0,0)),(199,(-.146,0,-.428)),(210,(-.063,.34,-.726)),(221,(-.407,.345,-.386)),(300,(0,0,.11))])
  elif lady:
   arm.rotation_euler=(-.219,-.14,0);fore.rotation_euler=(-1.07,0,-.99)
  else:
   # Solve the camera grip in actor space, then release one hand at a time.
   for q in [arm,fore,hand]:q.animation_data_clear();q.rotation_mode='QUATERNION'
   for f in range(1,385,2):
    release=ease(f,163 if a<0 else 170,191 if a<0 else 197)
    walk=ease(f,255,283)
    A=V(arm.location)
    W=V((a*.134+.015,-.298,1.488)).lerp(V((a*.245,-.363,1.137)),release)
    W=W.lerp(V((a*.286,-.093+.048*sin(f*.33),.782+.039*cos(f*.3))),walk)
    if a>0:W=W.lerp(V((.647,.108,1.284)),ease(f,318,341))
    d=W-A;L=d.length;d.normalize()
    perpendicular=V((a*.41,-.66,-1.))
    perpendicular=(perpendicular-d*perpendicular.dot(d)).normalized()
    E=A.lerp(W,.5)+perpendicular*sqrt(max(.0001,.289**2-(L/2)**2))
    qa=V((0,0,-1)).rotation_difference(E-A)
    qb=V((0,0,-1)).rotation_difference(W-E)
    qc=Euler((-2.93,-a*.25,a*1.49)).to_quaternion().slerp(Euler((-.871,0,-a*.52)).to_quaternion(),release)
    qc=qc.slerp(Euler((-.098,.184*a,-a*1.41)).to_quaternion(),walk)
    if a>0:qc=qc.slerp(Euler((.049,-1.436,.01)).to_quaternion(),ease(f,318,341))
    key(arm,f,rotation_quaternion=qa);key(fore,f,rotation_quaternion=qa.inverted()@qb);key(hand,f,rotation_quaternion=qb.inverted()@qc)
 if lady:
  actor.location=(-.208,-3.235,0);actor.rotation_euler.z=pi
  pin(head,[(1,(.014,.04,.045)),(111,(.067,-.013,.01)),(135,(.029,.057,.006)),(153,(.084,.057,-.043)),(162,(-.034,-.108,-.011)),(176,(-.067,-.094,-.054)),(193,(-.042,-.06,-.028)),(209,(.058,.131,-.197)),(223,(-.065,-.113,.036)),(297,(-.077,-.082,-.424)),(325,(-.093,-.116,-.61)),(347,(-.066,-.156,-.555)),(360,(.005,-.117,.007)),(384,(-.034,-.088,.014))])
 else:
  for f,x,y,z,q in [(1,0,0,-.05,0),(75,-.024,0,-.057,0),(162,-.025,0,-.047,0),(185,.164,.021,0,-.093),(236,.187,.013,0,-.115),(262,.181,.024,.007,-.124),(278,.523,-.332,0,.12),(300,1.14,-2.801,0,2.324),(314,.711,-3.122,.021,2.819),(325,.377,-3.207,.007,3.155),(337,.212,-3.263,-.015,3.271),(353,.171,-3.253,-.036,3.211),(384,.164,-3.255,-.031,3.195)]:
   key(actor,f,location=(x,y,z),rotation_euler=(0,0,q))
  pin(head,[(1,(.166,0,-.072)),(76,(.238,.056,-.071)),(155,(.181,.031,-.023)),(168,(.173,.04,-.056)),(181,(-.034,-.073,.021)),(193,(.004,-.038,.044)),(230,(.016,-.022,.041)),(243,(.114,.014,-.046)),(255,(-.021,-.051,-.019)),(275,(.127,0,.027)),(318,(.074,.042,.416)),(340,(.092,.134,.558)),(356,(.061,.129,.048)),(384,(.009,.094,-.018))])
 return actor,head
dad,dh=person(False)
girl,gh=person(True)
