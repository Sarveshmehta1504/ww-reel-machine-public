stage('03   Sunshine on College Road')
yellow=paint('School tunic','ef9825',.61,tex=75,contrast=.17)
ribbon=paint('Red hair ribbons','d51621',.36,tex=47)
chalk=paint('Ivory cotton','fcf4d0',.62,tex=72,contrast=.15)
plum=paint('Skirt','0b304d',.56,tex=52)
def childbody(p,h,skin):
 p.location=(-.168,-2.39,.192);p.rotation_euler.z=pi;p.scale=(.68,)*3
 h.location.z=1.563
 for a in (-1,1):
  # Ribbons, gathered plaits, side curls and warm stud earrings
  oval((a*.126,-.022,-.042),(.009,.01,.009),gold,h)
  oval((a*.128,.04,.069),(.055,.064,.055),coalhair,h)
  pivot0=pivot('Braid',(a*.148,.018,.064),h)
  for j in range(11):
   u=j/10
   oval((a*(.02*sin(3*u)+.011*(-1)**j),.006*cos(j*pi/2),-.024*j),(.031-.015*u,.034-.013*u,.037-.012*u),coalhair if j%3 else hair,pivot0,(0,a*(-1)**j*.54,0),n=18)
  for v in [0,-.223]:
   for k in [-1,1]:
    oval((k*.028,-.031,v+.005),(.035,.014,.023),ribbon,pivot0,(.04,.57*k,0))
    oval((k*.021,-.022,v-.028),(.013,.009,.045),ribbon,pivot0,(.07,-.39*k,0))
   oval((0,-.04,v),.015,rose,pivot0)
  for f in range(1,362,3):key(pivot0,f,rotation_euler=(.2+.084*sin(f*.08),a*(-.18+.09*cos(f*.13)+.28*ease(f,122,137)*(1-ease(f,139,169))),0))
  for j in range(6):line([(a*(.048+j*.006),-.101,.136),(a*(.109+j*.002),-.06,.071),(a*.118,-.056,.018+.005*j)],.0011,coalhair,h,[.1,1,.05])
  oval((a*.063,-.054,.136),(.069,.077,.048),coalhair,h,(.063,.38*a,0),n=30)
 lathe([(.082,1.31,.074),(.071,1.429,.072),(.093,1.51,.095,-.033)],skin,p=p)
 lathe([(.224,.683,.178),(.199,1.051,.15),(.21,1.22,.144),(.236,1.291,.134),(.198,1.326,.119),(.09,1.357,.093)],yellow,p=p,n=58)
 for j in range(5):oval((0,-.152,1.244-j*.085),(.012,.008,.012),chalk,p)
 for a in [-1,1]:
  oval((a*.076,-.114,1.295),(.089,.028,.066),chalk,p,(.39,.34*a,0))
  cyl((a*.115,0,.41),.081,.62,skin,p)
  cyl((a*.115,0,.235),.085,.27,chalk,p)
  for z in [.321,.345]:ring((a*.115,0,z),.086,.007,plum,p)
  oval((a*.115,-.042,.081),(.098,.175,.078),plum,p)
  oval((a*.112,-.151,.119),(.072,.021,.012),chalk,p)
 for j in range(24):
  t=j*pi/12
  verts=[(rx*cos(t+q),rx*.845*sin(t+q),z) for z,rx in [(.584,.317),(.973,.211)] for q in [-.172,-.046,.097,.172]]
  obj(mesh('Pleat',verts,[(0,1,5,4),(1,2,6,5),(2,3,7,6)],plum,False),(0,0,0),p)
 oval((0,0,.781),(.278,.23,.239),plum,p)
 o=ring((0,0,.956),.21,.024,plum,p);o.scale.y=.81
 # An engraved gold cup on a wooden base, held with both hands
 cup=pivot('First place',(0,-.353,1.066),p)
 for z,w,m in [(0,.117,wood),(.035,.099,wood),(.055,.089,brass)]:
  box((0,0,z),(2*w,w*1.73,.045),m,.009,cup)
 box((0,-.103,.014),(.16,.009,.057),gold,.004,cup)
 text('  1ST  ',(0,-.109,.016),.035,ink,cup)
 lathe([(.082,.065),(.071,.091),(.026,.102),(.019,.176),(.063,.193),(.104,.255),(.112,.344),(.106,.35),(.098,.339),(.088,.264),(.039,.209),(0,.2)],gold,p=cup,n=56)
 for z,r in [(.097,.048),(.13,.024),(.253,.101),(.347,.112)]:ring((0,0,z),r,.007,brass,cup)
 text('1',(0,-.11,.299),.087,ink,cup)
 for a in [-1,1]:
  line([(a*.109,0,.317),(a*.19,0,.321),(a*.179,0,.26),(a*.084,0,.218)],.012,gold,cup)
 for f in range(1,362,2):
  excitement=ease(f,59,85)*(1-ease(f,110,140));down=ease(f,191,279)
  lift=.974+.102*excitement-.08*down+.009*sin(f*.14)
  key(cup,f,location=(.025*cos(f*.057),-.37,lift),rotation_euler=(.064*cos(f*.093),.076*sin(f*.049),.053*sin(f*.048)))
 for a in [-1,1]:
  A=V((a*.199,0,1.252))
  upper=pivot('Upper sleeve',A,p);fore=pivot('Elbow',(0,0,-.268),upper);hand=pivot('Hold',(0,0,-.248),fore)
  oval((0,0,-.092),(.087,.088,.166),yellow,upper)
  cyl((0,0,-.183),.081,.042,chalk,upper)
  cyl((0,0,-.224),.059,.092,skin,upper)
  oval((0,0,0),.056,skin,fore)
  lathe([(.039,-.263),(.05,-.173),(.057,0)],skin,p=fore)
  ring((0,0,-.214),.046,.004,ribbon,fore)
  oval((0,0,0),(.041,.061,.053),skin,hand)
  for j in range(4):
   line([(a*.012,-.039,.027-.021*j),(-a*.034,-.067,.032-.021*j),(-a*(.078-.003*j),-.08,.036-.021*j)],.012,skin,hand,[1,1,.82])
   oval((-a*(.078-.003*j),-.08,.036-.021*j),.01,skin,hand,n=12)
  oval((-.017*a,-.002,.044),(.021,.043,.026),skin,hand,(0,.27*a,.43))
  for f in range(1,362,2):
   z=.976+.102*ease(f,59,85)*(1-ease(f,110,140))-.08*ease(f,191,279)+.009*sin(f*.14)
   W=V((.025*cos(f*.057)+a*.129,-.403,z+.018))
   d=W-A;L=d.length;d.normalize()
   v=V((a*.436,-.19,-1));v=(v-v.dot(d)*d).normalized()
   u=(.268**2-.248**2+L*L)/(2*L);E=A+d*u+v*sqrt(max(0,.268**2-u*u))
   qa=V((0,0,-1)).rotation_difference(E-A);qb=V((0,0,-1)).rotation_difference(W-E)
   for o,q in zip((upper,fore,hand),(qa,qa.inverted()@qb,qb.inverted())):
    o.rotation_mode='QUATERNION';key(o,f,rotation_quaternion=q)
