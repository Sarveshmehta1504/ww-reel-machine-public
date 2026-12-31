stage('06   •   Salim / tea master')
saved=R.getstate()
skin=paint('Sun-worn skin','a16544',.5)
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
head=pivot('Eye line',(0,-.039,1.683))
# Submillimeter analytic sculpt with continuous nose, nasolabial folds, orbital rims and lips.
import numpy as np
rows=[(-.163,.002,.002,-.056),(-.159,.036,.041,-.052),(-.15,.066,.059,-.04),(-.128,.091,.084,-.017),(-.106,.106,.098,-.005),(-.081,.111,.105,-.003),(-.046,.113,.113,-.001),(-.014,.123,.118,.003),(.012,.119,.118,.003),(.042,.117,.12,.003),(.074,.12,.126,.005),(.112,.12,.125,.008),(.147,.103,.109,.008),(.172,.064,.067,.004),(.184,.002,.002,0)]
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
 h+=.00054*np.sin(x*202+z*51)*np.sin(z*283+x*59)
 return h
def surface(x,z):
 t=np.maximum(0,1-(x/base(z,1))**2)**.403
 return base(z,3)-base(z,2)*t-relief(x,z)*t
def front(x,z,dy=.0002):return (x,float(surface(x,z))-dy,z)
nx=224;nz=215
theta=np.arange(nx)*2*pi/nx
zz=np.repeat(np.linspace(-.163,.184,nz)[:,None],nx,axis=1)
xx=base(zz,1)*np.sin(theta)
yy=np.where(np.cos(theta)>=0,surface(xx,zz),base(zz,3)-base(zz,2)*np.cos(theta))
verts=np.stack((xx,yy,zz),axis=-1).reshape(-1,3).tolist()
faces=[(j*nx+i,j*nx+(i+1)%nx,(j+1)*nx+(i+1)%nx,(j+1)*nx+i) for j in range(nz-1) for i in range(nx)]
face=obj(mesh('Salim • portrait sculpt',verts,faces,skin),(0,0,0),head)
sub=face.modifiers.new('Polish','SUBSURF');sub.levels=1;sub.render_levels=1
# Lips, an opening mouth, and a single knowing smile.
mouth=pivot('Appeal breath',(0,-.1375,-.076),head)
oval((0,0,0),(.0315,.003,.0046),deep,mouth,n=40)
line([(x,.002+4*x*x,-.0038+2.6*x*x) for x in [-.038,-.022,0,.022,.038]],.0037,lip,mouth,[.12,.93,1,.93,.12])
for f,k in [(1,.32),(111,.35),(126,.41),(137,1.07),(175,.76),(200,.63),(226,.22),(246,.27),(254,1.58),(261,.53),(269,.27),(300,.24)]:key(mouth,f,scale=(1,1,k))
for a in [-1,1]:
 oval((a*.017,-.154,-.041),(.0068,.003,.0032),deep,head,(.32,a*.18,0))
 oval((a*.119,.004,-.009),(.028,.019,.047),skin,head,(0,.21*a,0))
 oval((a*.128,-.012,-.007),(.014,.006,.029),lip,head)
 line([(a*.116,-.011,.024),(a*.136,-.011,.031),(a*.141,-.012,.017),(a*.134,-.011,-.016),(a*.128,-.012,-.03)],.0046,skin,head)
 line([(a*.12,-.015,-.016),(a*.128,-.017,.008),(a*.137,-.014,.018)],.0023,skin,head)
 if a<0:ring((a*.13,-.009,-.055),.012,.0019,brass,head,X)
 for j in range(3):
  pts=[front(a*u,.005-(u-.078)*(.42*j-.41)-j*.002,.00041) for u in [.07,.078,.086,.092,.099]]
  line(pts,.00049,shade,head,[.06,.73,1,.82,.04])
 for j in range(3):
  pts=[front(a*u,-.011-.003*j+8*(u-.047)**2,.00049) for u in [.023,.034,.048,.06,.069,.08]]
  line(pts,.00055,shade,head,[.01,.7,1,.73,.61,.02])
 # Eye, tear duct, mobile eyelids, catchlight, iris limbus
 eye=pivot('Blink',(.046*a,-.1015,.008),head);eye.rotation_euler.z=.281*a
 oval((0,0,0),(.026,.013,.012),ivory,eye,n=44)
 direction=pivot('Track delivery',(0,-.012,0),eye)
 oval((0,0,0),(.0104,.003,.0104),pupil,direction)
 oval((0,-.001,0),(.0097,.003,.0097),iris,direction)
 oval((0,-.002,0),(.0058,.003,.006),pupil,direction)
 oval((-.0029,-.005,.0038),.00116,lampW,direction,n=14)
 oval((.003,-.0045,.001),.00058,lampB,direction,n=10)
 for j in [-1,1]:
  pts=[(.027*cos(q*pi/10),-.004-.008*sin(q*pi/10),j*(.0115 if j>0 else .0096)*sin(q*pi/10)+a*.0017*cos(q*pi/10)) for q in range(11)]
  line(pts,.00385,skin,eye,[.26,.69,.98,1,1,1,1,1,.9,.67,.16])
  if j==1:line([(x,y-.0036,z-.0028) for x,y,z in pts],.00085,hair,eye)
  line([(x,y+.002,z+j*.0056) for x,y,z in pts],.00076,shade,eye,[.05,.34,.94,1,1,1,1,1,.76,.41,.02])
 arch=pivot('Eyebrow',(a*.047,-.114,.032),head)
 for j in range(42):
  d=ran(-.005,.003);u=ran(-.033,.019)
  line([(a*x,-.01+.26*x+5*x*x,d+.005*cos(x*48)+.002*k) for k,x in enumerate([u,u+.009,u+.015,u+.023])],ran(.00038,.00131),pick([hair,hair,grey,brow]),arch,[.45,1,.8,.04])
 for f,q in [(1,.84),(108,.78),(115,.025),(119,.8),(125,.71),(135,1.1),(153,1.01),(193,.91),(206,.61),(214,.82),(229,.72),(240,.56),(251,.75),(275,.82),(281,.03 if a<0 else .9),(288,.88),(300,.79)]:
  key(eye,f,scale=(1,1,q))
  key(arch,f,location=(a*.047,-.114,.03+max(0,q-.78)*.041+(.008 if f>=242 and a>0 else 0)),rotation_euler=(0,a*(.141 if f<132 or 229<=f<249 else -.091),0))
 for f,x,z in [(1,0,-.003),(122,-.002,-.003),(127,-.005,.003),(164,-.004,.001),(202,-.004,-.003),(225,-.004,-.002),(233,.002,.001),(300,0,.001)]:
  key(direction,f,location=(x,-.012,z))
 # Individually curved hairs taper along the cheek
 for j in range(130):
  x0=ran(.001,.018);off=ran(-.006,.006);d=ran(-.008,.006);bend=ran(-.006,.007)
  pts=[(a*x0,-.146+off*.41,-.055+d),(a*(.025+x0*.34),-.149+off,-.059+d),(a*.055,-.131+off,-.068+d),(a*.077,-.114+off,-.071+d*.79),(a*(.085+bend),-.108+off,-.052+d)]
  line(pts,ran(.00037,.00153),pick([hair,hair,hair,brow,grey,salt if j%5==0 else grey]),head,[.4,1,.96,.47,.018],3)
 for j in range(68):
  z=ran(-.028,.103)
  line([(a*.102,-.051,z+.031),(a*.115,-.036,z),(a*.117,.018,z-.016)],ran(.00076,.0029),pick([grey,salt,brow,grey]),head,[.2,1,.13])
# Individually rooted stubble
hairs={m:[] for m in [salt,grey,hair]}
for j in range(2650):
 z=ran(-.155,-.04);x=ran(-1,1)*base(z,1)*.984
 if abs(x)<.053 and z>-.092 or abs(x)<.066 and z>-.067:continue
 hairs[pick([grey,grey,hair,hair,salt])].append((x,z))
for m,roots in hairs.items():
 xs,zs=np.array(roots).T;ys=surface(xs,zs)
 vv=[];ff=[]
 for x,y,z in zip(xs,ys,zs):
  n=len(vv);l=ran(.001,.0047)
  vv.extend([(x-.00034,y-.0002,z),(x+.00034,y-.0002,z),(x,y+.00026,z+.00039),(x+.00048,y-l*.43,z-l)])
  ff.extend([(n,n+1,n+3),(n+1,n+2,n+3),(n+2,n,n+3)])
 obj(mesh('Shadow • '+m.name,vv,ff,m),(0,0,0),head)
for f,x,y,z in [(1,.201,-.042,-.24),(109,.27,.012,-.25),(122,.24,.02,-.2),(139,-.197,-.043,-.057),(158,-.121,-.014,-.12),(188,.08,.012,-.18),(205,.269,.044,-.16),(222,.186,.048,-.181),(241,-.021,-.126,.026),(258,.006,-.077,.06),(277,.086,.095,.036),(292,-.07,.002,0),(300,-.056,.004,0)]:
 key(head,f,rotation_euler=(x,y,z),location=(.015*sin(f*.044),-.052-(.056 if f>=242 else 0),1.679+.028*cos(f*.043)))
# Mandarin collar and apron
# Hand-wrapped cotton safa with a diagonal woven border
safa=paint('Madder check','9a3821',.79,tex=98)
weather(safa,44,280,.41,[(.21,'552015'),(.42,'87311a'),(.59,'ac4625'),(.74,'bc6a32')],.00042)
hemp=paint('Woven flax','e0b778',.78,tex=96)
thread=paint('Gold silk','d68e32',.59,tex=135)
turban=pivot('Safa',(.003,.006,.11),head);turban.rotation_euler.y=-.081
oval((0,.014,.037),(.136,.146,.073),safa,turban,n=56)
def band(i,t,h):
 a=cos(t);b=sin(t);w=.132+.003*i+.008*cos(h*61)
 return (w*a,(w+.01)*b,.012*i-.008+.024*a*(-1 if i%2 else 1)+.009*b+ .004*sin(t*3+i)+h)
def pipe(pts,w,m,p):
 d=B.curves.new('Embroidery','CURVE');d.dimensions='3D';d.bevel_depth=w;d.bevel_resolution=1;d.materials.append(m)
 q=d.splines.new('POLY');q.points.add(len(pts)-1)
 for j,v in enumerate(pts):q.points[j].co=tuple(v)+(1,)
 q.use_cyclic_u=True;return obj(d,(0,0,0),p)
for i in range(4):
 nx=144;nh=19
 pts=[band(i,2*pi*k/nx,(j-9)*.0026) for j in range(nh) for k in range(nx)]
 ff=[(j*nx+k,j*nx+(k+1)%nx,(j+1)*nx+(k+1)%nx,(j+1)*nx+k) for j in range(nh-1) for k in range(nx)]
 ob=obj(mesh('Cotton fold',pts,ff,safa), (0,0,0),turban)
 for h,w,m in [(-.021,.0015,hemp),(-.018,.0009,thread),(-.013,.001,thread),(.01,.0015,thread),(.013,.00063,hemp),(.021,.001,hemp)]:
  pipe([band(i,k*2*pi/nx,h) for k in range(nx)],w,m,turban)
 if i==3:
  for k in range(57):
   theta=2*pi*k/57
   pipe([band(i,theta+.042*cos(q*pi/2),-.002+.006*sin(q*pi/2)) for q in range(4)],.00092,hemp,turban)
   oval(band(i,theta,-.002),.00148,thread,turban,n=10)
for j in range(5):
 oval((-.132,-.031,.009+j*.009),(.027,.026,.014),safa,turban,(.4,.12,j*.42))
for a in [-1,1]:
 line([(a*.114,-.018,.094),(a*.117,-.039,.072),(a*.116,-.039,.031),(a*.117,-.015,-.006)],.013,grey,head,[1,1,.86,.14])
# Undershirt, rolled collar and curved apron
lathe([(.109,1.388,.091),(.079,1.478,.086),(.073,1.554,.093),(.084,1.612,.096)],skin)
lathe([(.192,.771,.14),(.206,1.04,.14),(.191,1.22,.142),(.241,1.343,.127),(.19,1.408,.111),(.094,1.455,.084)],den,n=64)
lathe([(.093,1.41,.106),(.102,1.423,.117),(.096,1.473,.108),(.092,1.48,.106),(.088,1.449,.101)],den,n=60,closed=True)
for z in (1.465,1.471):
 o=ring((0,0,z),.097,.0016,hemp);o.scale.y=1.14
for z in [1.447,1.41,1.373]:
 cyl((0,-.119,z),.011,.009,brass,r=X);cyl((0,-.125,z),.006,.002,ink,r=X)
def bib(x,z):return (x,-.153+1.35*x*x+.003*sin(x*43+z*27)+.003*sin(z*37+2*x),z)
verts=[bib((i-32)*.0055,.9+j*.0098) for j in range(47) for i in range(65)]
ff=[(i,i+1,i+66,i+65) for i in range(2990) if i%65!=64]
obj(mesh('Canvas bib',verts,ff,apron),(0,0,0))
for z in [1.341,1.345,1.202]:
 line([bib((k-8)*.0218,z) for k in range(17)],.0018,hemp)
for a in [-1,1]:
 line([(a*.135,-.136,1.311),(a*.128,-.119,1.38),(a*.131,-.017,1.433),(a*.126,.086,1.362)],.016,apron)
 line([(a*.136,-.153,1.314),(a*.128,-.135,1.38),(a*.131,-.024,1.448)],.0015,hemp)
 cyl((a*.132,-.151,1.322),.012,.009,brass,r=X)
 oval((a*.222,.002,1.308),(.107,.125,.118),den)
 for i in range(35):
  z=1.337-i*.011
  p=bib(a*.164,z);line([p,(p[0],p[1]-.002,p[2]-.005)],.00082,hemp)
# Enamel pin
for r,m,y in [(.036,brass,-.156),(.032,jade,-.159)]:cyl((.085,y,1.278),r,.005,m,r=X,n=48)
for a in [-1,1]:
 ring((.085+.011*a,-.164,1.279),.009,.0022,hemp,r=X)
 oval((.085+.011*a,-.165,1.279),.003,thread,n=12)
line([(.067,-.164,1.299),(.085,-.164,1.287),(.103,-.164,1.299)],.003,hemp)
R.setstate(saved)
