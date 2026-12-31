stage('06   Relatives and friends')
silks=[paint('Silk '+str(j),col,.56,tex=74) for j,col in enumerate(['0e716a','a13a56','b75e30','233e68','bd7727','315247','6c2645','ac5640'])]
complexions=[paint('Guest '+str(j),col,.49,tex=116,contrast=.12) for j,col in enumerate(['944b30','ab6c49','a25636','7f4932','c28457'])]
groomface=[next(o.data for o in h.children if o.type=="MESH" and o.data.name.startswith("Portrait sculpt")) for h in [dh,gh]]
def relative(i,x,y,scale,gown,az,role):
 phase=ran(0,6);speed=ran(.62,.96);lag=R.randint(0,17)
 adult=pivot(role+' %02d'%i,(x,y,0));adult.scale=(scale,)*3
 adult.rotation_euler.z=az
 silk=silks[(i*3+1)%len(silks)] if role!='Brother' else tan
 accent=gold if i%3 else pearl
 complexion=pick(complexions)
 coat=pick([wine,silks[4],red,tan])
 torso=pivot('Sway',(0,0,.953),adult)
 sh=.178 if gown else .202
 lathe([(.182,-.18,.139),(.179,.098,.142),(.209,.274,.15),(.223,.34,.13),(.174,.405,.103),(.087,.463,.085)],silk,p=torso,n=26)
 if gown:
  lathe([(.318,0,.276),(.216,.77,.167),(.18,1.026,.148)],silk,p=adult,n=26)
  for z in [.055,.087,.76]:ring((0,0,z),.319-z*.127,.009,accent,adult,n=24)
  for j in range(3):line([(-.177+j*.022,-.068,.419),(-.041+j*.022,-.158,.245),(.146+j*.022,-.102,.02)],.028 if j==1 else .012,accent if j!=1 else coat,torso)
  for k in range(2):
   beads('Wedding necklace',accent,[(u*.111,-.146+.061*u*u,.287+.022*k+.111*u*u,.006) for u in np.linspace(-1,1,28)],torso,n=6)
 else:
  lathe([(.218,.44,.193),(.198,.841,.148),(.185,1.036,.143)],silk,p=adult,n=24)
  for k in [-1,1]:
   cyl((k*.105,0,.328),.086,.57,night,adult,n=14)
   oval((k*.105,-.042,.068),(.084,.143,.062),leather,adult,n=14)
  for j in range(5):oval((0,-.153+.042*max(0,(j-3)),.123+j*.066),.011,accent,torso,n=10)
  for h in [.419,.446]:ring((0,0,h),.099,.006,gold,torso,n=28)
  for k in [-1,1]:
   line([(k*.112,.033,.437),(k*.121,-.109,.388),(k*.131,-.14,.17),(k*.137,-.139,-.249)],.027,coat,torso)
   for j in range(3):cyl((k*.137,-.14,-.221+.016*j),.028,.008,gold,torso,n=14)
 cyl((0,0,.471),.066,.153,complexion,torso)
 g=pivot('Turn to camera',(0,-.018,.617),torso)
 # Variation of the lead sculpt on each wedding guest. Use local instancing for skin sets.
 shape=groomface[int(gown)]
 rep=obj(shape,(0,0,0),g);rep.scale=(ran(.815,.882),.911,.839)
 rep.material_slots[0].link='OBJECT';rep.material_slots[0].material=complexion
 if not gown and i in [0,3,6,8,13]:
  # short beard along jawline
  for a in (-1,1):
   for k in range(6):
    line([(a*.098,-.027,.024),(a*.095,-.043,-.028),(a*.077,-.07,-.081),(a*.04,-.098,-.109+k*.002),(0,-.099,-.116+k*.003)],.004,brow,g,[.48,1.21,1.55,1.44,1])
   line([(a*.001,-.133,-.044),(a*.013,-.134,-.047),(a*.041,-.111,-.055)],.006,hair,g,[.7,1,.11])
 oval((0,.009,.083),(.112,.119,.084),coalhair,g,n=24)
 if gown:
  for a in (-1,1):
   oval((a*.056,-.067,.103),(.065,.059,.059),coalhair,g,(0,.416*a,a*.38),n=20)
  oval((0,.122,.049),.091,coalhair,g,n=18)
  oval((0,-.115,.042),.005,red,g,n=10)
  beads('Jasmine',pearl,[(.124*cos(v),.029,.023+.118*sin(v),.016) for v in np.linspace(-.57,3.76,23)],g,n=6)
 else:
  if i%3!=1:
   oval((0,0,.13),(.139,.134,.073),coat,g,n=22)
   for k in range(3):
    ring((0,0,.099+.021*k),.117,.022,coat,g,(0,.174*(-1)**k,.1),n=32)
    ring((0,0,.088+.021*k),.135,.0023,gold,g,(0,.174*(-1)**k,.1),n=32)
   oval((.026,-.135,.132),(.013,.009,.025),gold,g,n=14)
  else:oval((0,-.048,.113),(.108,.099,.079),brow,g,(0,.24,.17),n=22)
  if i%2:line([(-.049,-.103,-.053),(-.016,-.132,-.046),(0,-.134,-.049),(.016,-.132,-.046),(.049,-.103,-.053)],.007,hair,g,[.16,1,.6,1,.16])
 smile= line([(-.038,-.105,-.056),(-.017,-.124,-.066),(0,-.124,-.067),(.017,-.124,-.066),(.038,-.105,-.056)],.0043,lip,g,[.17,1,1,1,.17])
 mouth=oval((0,-.125,-.064),(.024,.003,.006),deep,g,n=14)
 teeth=oval((0,-.127,-.062),(.019,.002,.0027),ivory,g,n=12)
 eyes=[]
 for a in [-1,1]:
  oval((a*.105,-.001,-.008),(.02,.017,.036),complexion,g,n=12)
  oval((a*.1,.015,.048),(.018,.078,.058),coalhair,g,n=14)
  e=pivot('Blink',(a*.039,-.096,.007),g);e.rotation_euler.z=a*.31;eyes.append(e)
  oval((0,0,0),(.021,.01,.009),ivory,e,n=16)
  oval((0,-.009,0),(.0085,.003,.009),pupil,e,n=14)
  oval((-.002,-.011,.003),.001,lampW,e,n=8)
  line([(-.023,-.003,.001),(0,-.005,.008),(.023,-.003,.001)],.0018,coalhair,e)
  line([(-a*.021,-.007,.021),(a*.002,-.009,.028),(a*.026,.003,.019)],.0038,hair,e,[.71,1,.19])
  if gown:oval((a*.114,-.017,-.041),(.013,.01,.023),gold,g,n=14)
 beads('Sherwani piping',accent,[(a*.087,-.115,.314+.088*k/10,.0037) for a in [-1,1] for k in range(11)],torso)
 for side in [-1,1]:
  if gown:
   # Draped chunri
   oval((side*.079,-.039,.084),(.042,.062,.069),hair,g,(0,.43*side,.32),n=20)
   line([(side*.121,.012,.078),(side*.137,.023,.011),(side*.141,.037,-.121),(side*.182,.056,-.23)],.021,silk,g)
   oval((side*.111,-.02,-.059),.008,pearl,g,n=10)
  else:
   for k in range(2):
    line([(side*.131,-.133,.343),(side*.155,-.157,.212),(side*.143,-.158,-.08),(side*.152,-.134,-.262)],.009 if k==0 else .002,coat if k==0 else gold,torso)
   if i%3!=1:
    for k in range(3):
     o=ring((0,0,.098+.019*k),.137,.0037,accent,g,(0,.181*(-1)**k,.1),n=32)
 if gown:
  line([(-.122,.014,.041),(-.108,-.05,.123),(0,-.072,.194),(.108,-.05,.123),(.122,.014,.041)],.013,silk,g)
  oval((0,-.102,.081),(.009,.01,.017),gold,g)
  beads('Pearls',gold,[(.106*t,-.114+.066*t*t,.082+.019*t*t,.0048) for t in np.linspace(-1,1,30)],g,n=6)
 else:
  box((-.081,-.141,.316),(.069,.011,.033),coat,.005,torso,(0,-.23,0))
  box((-.082,-.149,.304),(.074,.014,.016),silk,.005,torso)
 # Inlaid embroidery on the dress
 points=[];ps=[]
 for j in range(9):
  z=.005+j*.042
  for k in range(-3,4):
   x=(k+.5*(j%2))*.043
   y=-float(np.interp(z,[.0,.106,.27,.34,.405],[.141,.143,.15,.132,.104]))*sqrt(1-(x/.202)**2)-.004
   points.append((x,y,z,.0036))
   if j%2:ps.append([(x,y,z-.011),(x-.012,y-.002,z),(x,y,z+.011),(x+.012,y-.002,z),(x,y,z-.011)])
 beads('Bouquet',accent,points,torso,n=6)
 paths('Paisley',ps,gold,.001,torso)
 # Choreography includes a quiet pose, staggered double takes, applause, then settling.
 for f in range(1,385,4):
  wave=ease(f,211+lag,252+lag)*(1-ease(f,317+lag,358+lag));sway=sin(phase+f*.083)
  key(torso,f,rotation_euler=(.021*sway,.029*sway+wave*.055*sin(f*.21+phase),.031*cos(phase+f*.071)+wave*.099*sway))
  key(g,f,rotation_euler=(.046*sway+wave*.107*sin(phase+f*.201),.043*cos(f*.129+phase),.17*(1 if x<0 else -1)*wave+.088*sway))
  key(mouth,f,scale=(.024,.003,.0035+wave*(.007+.006*cos(phase+f*.33))))
 for e in eyes:
  for f in [29+lag*5,163+lag*4,311+lag]:
   for h,v in [(-3,1),(0,.043),(3,1)]:key(e,f+h,scale=(1,1,v))
 # Reaction close-up. Offset the guests' laughs and soften their eyes on a smile.
 if i in (0,2,4,6,8):
  for f in range(277,304):
   w=ease(f,277,280)*(1-ease(f,300,303))
   k=.5+.5*sin(f*.31+phase)
   key(smile,f,scale=(1+.108*w,1+.014*w,1+.24*w),location=(0,-.002*w,.017*w))
   key(teeth,f,scale=(.019+.007*w,.002+.002*w,.0027+.0013*w),location=(0,-.127-.006*w,-.062+.001*w))
   if 278<=f<=302:
    key(mouth,f,scale=(.024+.004*w,.003+.004*w,.004+.005*k+.004*w),location=(0,-.125-.004*w,-.064))
    for e in eyes:key(e,f,scale=(1,1,1-w*(.15+.222*k)))
   elif f==277 or f==303:
    key(mouth,f,location=(0,-.125,-.064))
    for e in eyes:key(e,f,scale=(1,1,1))
 for a in [-1,1]:
  shoulder=V((a*sh,.003,.343))
  oval(shoulder,(.076,.093,.081),silk,torso,n=14)
  arm=pivot('Upper arm',shoulder,torso)
  lathe([(.051,-.289),(.069,-.223),(.071,-.068),(.068,0)],silk,p=arm,n=14)
  ring((0,0,-.203),.071,.006,accent,arm,n=18)
  fore=pivot('Applause',(0,0,-.27),arm)
  oval((0,0,0),.056,silk,fore,n=12)
  lathe([(.033,-.25),(.043,-.148),(.05,0)],complexion if gown else silk,p=fore,n=14)
  for j in range(2):ring((0,0,-.21-j*.016),.039,.005,accent,fore,n=16)
  hand=pivot('Palm',(0,0,-.24),fore)
  oval((0,0,-.031),(.023,.042,.058),complexion,hand,n=14)
  for k in range(4):
   u=(k-1.5)*.016
   oval((0,u,-.083),(.013,.009,.048-abs(u)*.37),complexion,hand,n=10)
  oval((a*.015,-.035,-.032),(.013,.017,.036),complexion,hand,(0,-a*.36,0),n=10)
  for o in [arm,fore,hand]:o.rotation_mode='QUATERNION'
  prev=[None]*3
  for f in sorted(set([1,203]+list(range(218,364,3))+list(range(278,303))+[384])):
   w=ease(f,233+lag,267+lag)*(1-ease(f,320+lag,357+lag))
   phase0=speed*f+phase
   rest=V((a*.112,-.22,.011))
   if i%4==1:
    action=V((a*(.258+.063*sin(phase0*.39)),-.14,.699+.069*cos(f*.34+phase)))
   elif i%4==3 and a<0:
    action=V((-.32,-.147,.67+.08*cos(f*.24+phase)))
   else:
    action=V((a*(.021+.147*(.5+.5*cos(phase0))),-.282,.361+.063*sin(phase0*.22)))
   # At 24 fps a three-frame interval can entirely miss a clap.
   # Resolve the wrist targets and elbow triangle on every exposure of the close-up.
   clap=278<=f<=302 and i%2==0
   if clap:
    period=[9,8,11,10,9,7,10][i//2]
    strike=[281,278,285,284,283,280,279][i//2]
    cycle=(f-strike)*2*pi/period
    radius=(.5-.5*cos(cycle))**.72
    width=.021+(.149+.023*cos(f*.39+phase))*radius
    action=V((a*width+.018*sin(.27*f+phase),-.301+.015*radius+a*.003,.382+.045*sin(.153*f+phase)+a*.009))
    w=1
   wrist=rest.lerp(action,w)
   d=wrist-shoulder;L=d.length;d.normalize()
   normal=V((a*.76,-.38,-1));normal=(normal-d*normal.dot(d)).normalized()
   E=shoulder.lerp(wrist,.5)+normal*sqrt(max(.0001,.254**2-(L*.5)**2))
   if clap:
    # The upper arm and forearm are different lengths.
    along=(.27**2-.24**2+L*L)/(2*L)
    E=shoulder+d*along+normal*sqrt(max(.0001,.27**2-along**2))
   qr=V((0,0,-1)).rotation_difference(E-shoulder);qt=V((0,0,-1)).rotation_difference(wrist-E)
   palm=Euler((-1.52,-a*.69,0)).to_quaternion().slerp(Euler((-2.82,a*.023,0)).to_quaternion(),w)
   if clap:palm=Euler((-2.82+.14*sin(cycle)+.073*a,a*(.008+.28*radius),a*.079*radius)).to_quaternion()
   for ix,(o,q) in enumerate([(arm,qr),(fore,qr.inverted()@qt),(hand,qt.inverted()@palm)]):
    if prev[ix] and q.dot(prev[ix])<0:q.negate()
    key(o,f,rotation_quaternion=q);prev[ix]=q
 return adult
for i,(x,y,h,gown,theta,role) in enumerate([
 (-.954,-3.64,1.08,0,.17,'Brother'),(.951,-3.711,1.036,1,-.196,'Aunt'),
 (-1.526,-3.771,1.006,1,.24,'Friends'),(1.528,-3.765,1.095,0,-.22,'Friends'),
 (-1.93,-3.202,.99,0,.523,'Friends'),(1.99,-3.38,1.015,1,-.58,'Family'),
 (-1.277,-4.208,1.15,0,.148,'Friends'),(1.282,-4.224,1.143,1,-.32,'Friends'),
 (-2.43,-2.765,1.132,0,.91,'Guests'),(2.46,-2.714,1.03,1,-.95,'Guests'),
 (-2.812,-2.131,1.07,1,1.31,'Guests'),(2.887,-2.12,1.1,0,-1.19,'Guests'),
 (-3.14,-1.4,.993,1,1.51,'Guests'),(3.1,-1.423,1.03,0,-1.51,'Guests')]):
 relative(i,x,y,h,gown,pi-theta,role)
# Children of the arch drop a shower of fresh rose petals.
for j in range(111):
 x=ran(-2.03,2.01);y=ran(-4.12,-3.61) if abs(x)<.48 else ran(-4.12,-2.39);speed=ran(.021,.04);phase=ran(0,6)
 petal=oval((0,0,0),(.022,.014,.003),pick([rose,ochre,saffron,rose,bone]),n=10)
 start=ran(264,351)
 for f in range(249,398,7):
  t=max(0,f-start)
  key(petal,f,location=(x+.167*sin(t*.13+phase),y+.12*cos(t*.17),max(.01,3.242-speed*t)),rotation_euler=(phase+t*.23,t*.144,phase+t*.084),scale=(.022,.014,.003) if t>0 else (0,0,0))
# Back of the head and the moving footfalls in the approach
oval((0,.067,.029),(.116,.061,.109),grey,dh,n=44)
paths('Nape', [[(.113*sin(u),.041+.066*cos(u),.135),(.123*sin(u),.059+.077*cos(u),.067),(.119*sin(u),.053+.072*cos(u),-.02),(.092*sin(u),.049+.062*cos(u),-.065)] for u in np.linspace(-1.61,1.61,175)],hair,.00078,dh)
for a in [-1,1]:
 leg=pivot('Step',(a*.111,0,.542),dad)
 for ob in list(dad.children):
  if ob.type=='MESH' and abs(ob.location.x-a*.111)<.002 and ob.location.z<.361:
   ob.parent=leg;ob.location-=leg.location
 for f in range(283,337):
  phi=(f-297)*pi/10;stop=1-ease(f,318,334)
  key(leg,f,location=(a*.111+.115*a*sin(phi)*stop,0,.542+.062*max(0,a*cos(phi))*stop),rotation_euler=(.18*a*sin(phi)*stop,.129*a*sin(phi)*stop,0))
# Backstage lamps light faces from the sides and pick up gold trim
for x in [-1.49,1.49]:
 lamp((x,-2.717,2.157),(x,-3.726,1.376),11,'ffba7c',.726,shadow=True)
 lamp((x*1.133,-4.485,2.24),(x,-3.57,1.462),59,'87cffe',.615)
# Draw them together from the ribcage. Correct roll in local space.
for root,a in [(girl,-1)]:
 for f,q in [(1,0),(320,0),(333,.26),(346,.79),(357,1),(373,1),(384,.97)]:

  key(root,f,rotation_euler=(0,a*.037*q,root.rotation_euler.z))
# Preserve all previous rotation keys on Prakash
for f,z,k in [(325,3.155,0),(337,3.271,.017),(353,3.211,.039),(384,3.195,.038)]:key(dad,f,rotation_euler=(.014*k/.039,k,z))
# Richer edge and a lined inner veil instead of a bare back
lathe([(.108,1.355,.096),(.108,1.375,.097),(.09,1.39,.091),(.068,1.387,.072)],wine,p=girl,n=46)
for a in [-1,1]:
 line([(a*.124,-.057,1.349),(a*.196,-.074,1.306),(a*.234,-.056,1.16),(a*.266,-.023,.836),(a*.341,.043,.25)],.022,wine,girl)
 line([(a*.124,-.072,1.356),(a*.195,-.092,1.31),(a*.231,-.082,1.139),(a*.269,-.046,.827),(a*.346,.023,.25)],.004,gold,girl)
for k in range(33):
 u=k*2*pi/33
 line([(.423*cos(u),.406*sin(u),.036),(.329*cos(u),.321*sin(u),.38),(.228*cos(u),.192*sin(u),.773)],.0032,bronze,girl)
for k in range(4):
 z=.156+k*.033
 beads('Gold thread',gold,[((.437-z*.265)*sin(t),-(.42-z*.27)*cos(t),z+.012*cos(t*44),.0045) for t in np.linspace(-1.48,1.48,160)],girl,n=6)
# Round silver-white crop at back, silver tufts follow neck movement
strands=[]
for j in range(240):
 t=ran(-1.23,1.23);x=.123*sin(t);u=cos(t)
 strands.append([(x,.063+.072*u,.137,.48),(x,.052+.092*u,.071,1),(x,.052+.085*u,.014,.88),(x,.051+.062*u,-.046+ran(-.012,.014),.14)])
paths('Hair at nape',strands,salt,.00079,dh)
