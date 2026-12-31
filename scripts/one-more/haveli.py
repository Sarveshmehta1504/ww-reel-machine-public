stage('03   Courtyard • blue hour')
floor=paint('Slate mosaic','223041',.34,.13,tex=5)
box((0,-1,-.084),(23,24,.164),floor)
def arch(x,y,w,z,m):
 pts=[]
 for j in range(101):
  ang=j*pi/100;radius=w*(1-.071*abs(sin(ang*9)))
  pts.append((x+radius*cos(ang),y,z+radius*1.21*sin(ang)))
 paths('Scalloped arch',[pts],m,.064)
 paths('Filigree',[[ (x+(a-x)*1.084,b-.015,z+(c-z)*1.084) for a,b,c in pts]],brass,.016)
 for a in [-1,1]:
  xx=x+a*w
  lathe([(.237,0),(.237,.147),(.191,.18),(.206,.25),(.127,.33),(.119,z-.3),(.166,z-.264),(.166,z-.191),(.12,z-.14),(.193,z-.011),(.216,z+.119)],m,(xx,y,0),n=14)
  for h in [.286,z-.233,z-.03]:cyl((xx,y,h),.186,.051,bronze,n=16)
for a,y in [(1,3.65),(-1,-7.17)]:
 box((0,y+a*.45,3.4),(16,.51,7.4),wall)
 for j in range(-2,3):
  x=j*2.81;arch(x,y,1.392,2.55,wall)
  box((x,y+a*.14,1.69),(2.324,.056,3.42),ink,.027)
  for k in range(9):
   box((x+(k-4)*.245,y+a*.098,1.57),(.041,.05,3.171),wood)
  for k in range(4):box((x,y+a*.096,.43+k*.791),(2.26,.041,.047),wood)
  for k in range(3):
   xx=x+(k-1)*.681
   box((xx,y,5),(.57,.21,1.365),night,.013);box((xx,y-a*.12,5),(.447,.04,1.259),pick([lampY,night,lampY]))
   for l in range(4):box((xx,y-a*.161,4.51+l*.302),(.467,.05,.031),wood)
  box((x,y,4.16),(2.816,.94,.162),wall)
  box((x,y,5.931),(2.816,.99,.124),wall)
for a in [-1,1]:
 box((a*5.1,-1.6,3.14),(.45,13.56,6.3),wall)
 for j in range(6):
  y=2.45-j*1.761
  box((a*4.84,y,1.61),(.18,1.29,3.28),night)
  box((a*4.76,y,1.57),(.04,.991,2.847),wood)
  for k in [-1,1]:
   cyl((a*4.58,y+k*.786,1.81),.118,3.62,pewter)
   box((a*4.71,y+k*.323,1.61),(.064,.021,2.717),brass)
  box((a*4.63,y,2.513),(.25,.224,.391),lampY,.036)
  box((a*4.73,y,3.413),(.84,1.82,.16),wall)
# Pressed silk drapery
def drape(x,y,w,h,m,p=None):
 v=[(x+(u/52-.5)*w*(1-.47*sin(pi*j/24)**2),y+.061*cos(32*pi*u/52)+.127*sin(j*.39+u*.06),h*j/24) for j in range(25) for u in range(53)]
 obj(mesh('Pleated silk',v,[(i,i+1,i+54,i+53) for i in range(24*53) if i%53!=52],m),(0,0,0),p)
def flowers(ps,rad=.042):
 petals=[[],[],[],[]]
 for x,y,z in ps:
  scale=ran(.84,1.18)*rad;k=pick([0,0,1,1,2,3])
  petals[k].append((x,y,z,scale))
  for j in range(4):
   t=j*1.57;petals[k].append((x+cos(t)*scale*.81,y+ran(-.82,.82)*scale,z+sin(t)*scale*.81,scale*.56))
 for m,grp in zip([saffron,ochre,rose,bone],petals):beads('Flower market',m,grp,n=6)
bulbs=[[],[],[]]
for a,y in [(1,2.51),(-1,-5.67)]:
 for k in [-1,1]:
  drape(k*2.83,y,1.68,3.73,wine)
  drape(k*3.36,y-a*.25,.88,3.95,teal)
  for j in range(3):
   x=k*(2.079+j*.139)
   flowers([(x+.046*sin(i*.21),y-a*.25,i*.081+.39) for i in range(41)],.05)
  for j in range(24):
   x=k*(j+.55)*.182
   for i in range(13):
    if ran(0,1)<.65:bulbs[pick([0,1,1,2])].append((x,y-a*.062,.51+i*.237+ran(-.064,.064),ran(.008,.023)))
  for j in range(2):
   flowers([(k*(i*.05+.021),y-a*.27,3.55+.22*j-.64*sin(pi*i/55)) for i in range(56)],.039)
 for k in range(3):
  t=1.28+k*.65
  for side in [-1,1]:
   x=t*side
   rod((x,y-a*.49,4.64),(x,y-a*.49,2.29+.23*k),.009,bronze)
   z=2.27+.23*k
   lathe([(.01,-.221),(.108,-.148),(.108,.112),(.011,.192)],lampY,(x,y-a*.49,z),n=8)
   for dz in [-.153,.115]:cyl((x,y-a*.49,z+dz),.131,.042,bronze,n=8)
   for j in range(8):
    cyl((x+.109*cos(j*pi/4),y-a*.49+.109*sin(j*pi/4),z-.021),.006,.295,brass,n=8)
for i in range(9):
 yy=3.16-i*1.173;z=3.13+ran(-.18,.39);sl=ran(-.32,.29)
 def string(x):return (x,yy+sl*x,z+.053*x*x)
 line([string(x) for x in range(-5,6)],.008,coal)
 for k in range(-16,17):
  x,y,h=string(k*.294)
  cyl((x,y,h-.054),.021,.105,black,n=8)
  bulbs[pick([0,0,1,1,1,2])].append((x,y,h-.128,.039))
for m,items in zip([lampW,lampY,lampB],bulbs):beads('Fairy lights',m,items,n=8)
# A garland arch around the family
for a in [-1,1]:
 x=2.13*a
 cyl((x,-5.03,1.546),.058,3.092,brass)
 for j in range(4):
  beads('Brass chains',gold,[(a*(1.76+j*.077),-5.003,2.961-i*.036,.009) for i in range(46)],n=6)
 for u in [1.21,1.61,2.006]:
  x=a*u
  lathe([(.13,0),(.131,.035),(.035,.071),(.024,.641),(.147,.691),(.147,.735),(.02,.754)],brass,(x,-4.35,.01))
  oval((x,-4.35,.813),(.033,.033,.081),lampW,n=12)
flowers([(2.07*cos(i*.038),-5.027,1.754+1.365*sin(i*.038)) for i in range(84)],.082)
for a in [-1,1]:
 for j in range(6):
  x=ran(1.05,2.1)*a;y=ran(-4.3,-3.86)
  lathe([(.067,.002),(.133,.121),(.087,.205),(.106,.231)],brass,(x,y,0),n=16)
  for k in range(4):oval((x+ran(-.11,.11),y,.32),(.049,.068,.19),jade,r=(0,ran(-1,1),0),n=12)
  flowers([(x+ran(-.141,.141),y+ran(-.102,.102),ran(.38,.698)) for i in range(12)],.043)
# Backlight, soft portrait key, cool fill, warm floor.
for a,y in [(1,0),(-1,-3.21)]:
 lamp((-a*1.38,y-a*.856,2.32),(0,y,1.49),73,'ffcb90',.944,shadow=True)
 lamp((a*1.184,y+a*.63,2.42),(0,y,1.65),118,'78cfff',.873,shadow=True)
 lamp((a*.838,y-a*1.981,1.782),(0,y,1.48),10,'a6c9eb',1.56)
 lamp((-a*1.51,y+a*.69,2.34),(0,y,1.76),64,'ff9145',.689)
 for k in [-1,1]:
  lamp((k*2.1,y+a*.81,2.21),(k*2.4,y+a*2.88,1.872),72,'ff994a',.43,typ='POINT')
lamp((1,1,7),(0,-1,0),.71,'80b1ef',1,typ='SUN')
