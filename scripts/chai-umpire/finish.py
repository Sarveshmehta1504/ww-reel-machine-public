stage('07   •   The catch')
bowl=pivot('Channi')
ring((0,0,0),.102,.0061,nickel,bowl,n=68)
ring((0,0,-.009),.099,.004,brass,bowl,n=68)
for k in range(1,17):
 a=k*pi/34;ring((0,0,-.081*cos(a)),.099*sin(a),.00112,pewter,bowl,n=48)
for j in range(40):
 a=pi*j/20
 line([(.1*cos(a)*sin(t*pi/14),.1*sin(a)*sin(t*pi/14),-.08*cos(t*pi/14)) for t in range(8)],.0012,nickel,bowl,res=2)
for a in [-1,1]:
 rod((-.097,.028*a,-.007),(-.199,.014*a,-.006),.006,nickel,bowl)
cyl((-.225,0,-.006),.022,.142,wood,bowl,Y)
for x in [-.165,-.174,-.267,-.274]:ring((x,0,-.006),.022,.002,brass,bowl,Y)
line([(.094,-.031,0),(.128,0,0),(.094,.031,0)],.004,nickel,bowl)
def pose(f):
 sw=ease(f,149,175);recoil=math.exp(-((f-207)/3)**2);lift=ease(f,212,242)
 x=-.187+.047*sw+.051*lift-.173*sin(pi*sw)
 y=-.49-.05*sw+.094*lift
 z=1.206+.218*sw-.061*recoil+.067*lift+.087*sin(pi*sw)
 return V((x,y,z)),Euler((.08*(1-sw)+.191*lift,-.106*(1-sw)-.62*sin(pi*sw),-.689+.689*sw-.29*lift))
left=pivot('Grip',(-.222,0,0),bowl)
oval((0,.016,-.012),(.056,.032,.056),skin,left)
for j in range(4):
 x=(j-1.5)*.023
 line([(x,.025,-.027),(x,-.001,-.039),(x,-.03,-.024),(x,-.032,.004),(x,-.014,.013)],.013,skin,left,[1.07,1,.92,.89,.78])
 oval((x,-.013,.013),(.009,.012,.008),skin,left)
line([(-.028,.023,.011),(-.002,.004,.034),(.032,-.017,.028),(.042,-.023,.014)],.017,skin,left,[1.24,1,.92,.75])
right=pivot('Appeal')
oval((0,0,0),(.051,.034,.066),skin,right)
for j in range(3):
 x=.005+.022*j
 line([(x,.006,.017),(x,-.022,.047),(x,-.052,.032),(x,-.049,.013)],.0138,skin,right,[1,1,.94,.76])
 oval((x,-.048,.013),.011,skin,right)
line([(-.041,-.011,-.014),(-.052,-.033,.019),(-.016,-.055,.025),(.014,-.058,.012)],.017,skin,right,[1.14,1,.97,.67])
finger=pivot('Out',(-.028,0,.034),right)
line([(0,0,0),(-.001,-.005,.042),(.003,-.009,.086),(.002,-.014,.126)],.0147,skin,finger,[1.19,1,.899,.781])
oval((.002,-.014,.126),.0115,skin,finger)
for j in range(2):
 line([(-.011,-.018-.004*j,.042+.043*j),(0,-.02-.004*j,.041+.043*j),(.009,-.017-.004*j,.042+.043*j)],.0006,crease,finger)
arms={}
for a in [-1,1]:
 arms[a]=[cyl((0,0,0),1,1,m) for m in [den,skin,den,brass]]
 arms[a].append(oval((0,0,0),.056,skin))
 old=arms[a][1];B.objects.remove(old,do_unlink=True)
 arms[a][1]=lathe([(.44,-.56),(.88,-.515),(1.05,-.48),(1.19,-.39),(1.23,-.27),(1.19,-.163),(1.04,.049),(.87,.261),(.836,.426),(.897,.504),(.613,.549),(.061,.56)],skin,n=36)
 old=arms[a][0];B.objects.remove(old,do_unlink=True)
 arms[a][0]=lathe([(.747,-.59),(.99,-.421),(1.14,-.249),(1.161,-.07),(1.102,.024),(1.154,.082),(1.109,.125),(1.073,.253),(1.15,.271),(1.07,.313),(.954,.42),(.82,.5)],den,n=36)
def segment(o,f,a,b,r):
 v=V(b)-V(a)
 o.rotation_mode='QUATERNION'
 key(o,f,location=(V(a)+V(b))*.5,rotation_quaternion=v.to_track_quat('Z','Y'),scale=(r,r,v.length))
for f in range(1,301):
 pos,rot=pose(f);key(bowl,f,location=pos,rotation_euler=rot)
 grip=pos+rot.to_matrix()@V((-.238,.038,-.028))
 lift=ease(f,224,254);sw=sin(lift*pi)
 rt=V((.253-.049*lift+.1*sw,-.332+.059*lift-.041*sw,1.189+.432*lift))
 rr=Euler((1.26*(1-lift),-.13+.094*lift,.026+.31*(1-lift)))
 key(right,f,location=rt,rotation_euler=rr)
 key(finger,f,rotation_euler=(.61*(1-ease(f,232,252)),.039,0))
 for a in [-1,1]:
  A=V((a*.208,.011,1.322))
  C=grip if a<0 else rt+rr.to_matrix()@V((.008,0,-.044))
  E=(A+C)*.5+V((a*.113,.063,-.093-.051*lift))
  upper,lower,cuff,brace,joint=arms[a]
  segment(upper,f,A,E,.084);segment(lower,f,E,C,.049)
  segment(cuff,f,A.lerp(E,.801),A.lerp(E,.996),.089)
  segment(brace,f,E.lerp(C,.802),E.lerp(C,.859),.044)
  key(joint,f,location=E)
 if f>201:
  z=.041*abs(sin((f-201)*.344))*max(0,1-(f-201)/16)**2 if f<=217 else 0
  key(ball,f,location=pos+rot.to_matrix()@V((0,0,-.031+z)),rotation_euler=(22.11+.64*ease(f,201,219),9.162+.31*lift,46.23+.55*lift))
 if f>=97 and f<=122:
  u=(f-97)/25
  lens(f,(.523-u*.54,-1.521,1.246),(.131,-.361,1.319+.168*u),45+u*5,-3+5*u,3.1,.927+.386*ease(f,103,120))
 if 123<=f<149:
  u=(f-123)/25
  lens(f,(-.294+.147*u,-.847+.196*u,1.611+.089*u),(0,-.116,1.659),56+u*3,2-u*4,4.85,.723-.246*u)
 if 149<=f<176:
  u=(f-149)/26
  track(f,pos,(-.403+.21*u,-.526,.27+.035*u),(-.089,0,-.008),48,-6+u*11,5)
 if 176<=f<214:
  u=(f-176)/37
  focus=flight(f) if f<=201 else V(ball.location)
  target=focus.lerp(pos,.36+.46*ease(f,178,204))
  camoff=V((.536,-.244,.168)).lerp(V((.251,-.421,.238)),u)
  lens(f,target+camoff,target,47+u*14,-9+13*u,6,(target+camoff-focus).length)
 if 214<=f<246:
  u=(f-214)/31
  lens(f,(-.443+.283*u,-1.201-.248*u,1.65-.22*u),(-.05,-.16,1.509),46-3*u,5-7*u,5.4,.816+.434*ease(f,219,237))
 if 246<=f<270:
  u=(f-246)/23
  lens(f,(.029-.032*u,-1.51+.196*u,1.433+.113*u),(-.017,-.21,1.569),44+u*3,-2+u*2,6.5,1.195-.135*u)
 if f>=270:
  u=(f-270)/30
  lens(f,(-.073+.112*u,-1.61+.098*u,1.418+.091*u),(0,-.174,1.624),43+2*u,0,7,1.297-.111*u)
for obj0 in list(bounce.children):
 d=obj0.data;en=d.energy
 key(d,1,energy=en);key(d,95,energy=en);key(d,126,energy=en*.14)
for obj0 in B.objects:
 if obj0.type=='LIGHT' and obj0.users_collection[0].name.startswith('01'):
  d=obj0.data;en=d.energy;key(d,1,energy=en);key(d,96,energy=en);key(d,97,energy=0)
