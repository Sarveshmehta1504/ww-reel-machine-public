layer('Old city • rain washed asphalt')
road=mat('Bitumen','424555',.22,.29,grain=8)
n=road.node_tree.nodes;l=road.node_tree.links.new
tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=1.75;tex.inputs['Detail'].default_value=6
l(n.new('ShaderNodeTexCoord').outputs['Object'],tex.inputs['Vector'])
ramp=n.new('ShaderNodeValToRGB');rr=ramp.color_ramp.elements;rr[0].position=.38;rr[1].position=.62
rr[0].color=(.115,)*4;rr[1].color=(.51,)*4
l(tex.outputs['Fac'],ramp.inputs[0]);l(ramp.outputs[0],n.get('Principled BSDF').inputs['Roughness'])
box((0,41,-.09),(14,132,.18),road)
walls=[mat('Limewash '+str(i),h,0,.8,grain=1.6) for i,h in enumerate(['43778a','c19073','6e8798','426075','886a6f','4c887c','b18e63'])]
wood=mat('Wood','743d2c',.05,.52);concrete=mat('Stone','887d78',.08,.62,grain=3)
window=mat('Glass','162238',.37,.19);lightwin=mat('Lamplit','ffb457',0,.5,1.65)
leaves=mat('Pothos','186048');shadow=mat('Ink blue','12243d')
for a in [-1,1]:
 box((a*4.29,40,.077),(2.2,110,.155),concrete)
 for j in range(110):
  box((a*3.187,j-12,.081),(.19,.982,.165),black if j%2 else yellow,.016)
 for j in range(27):
  box((a*2.85,j*4-11,.003),(.069,3.97,.005),cream)
for j in range(29):box((0,j*3.5+1.84,.002),(.078,1.1,.003),cream)
for i in range(24):
 for j in range(3):box(((i-11.5)*.263,(j-1)*.263,.006),(.263,.264,.009),cream if (i+j)%2 else black)
for a in [-1,1]:
 cyl((a*3.12,0,2.51),.075,5.02,gold)
 box((a*3.12,0,.36),(.42,.52,.72),red,.044)
box((0,0,4.31),(6.46,.2,1.05),gold,.08)
box((0,-.093,4.31),(6.34,.1,.925),red,.04)
label('F I N I S H',(0,-.163,4.31),1.05,cream)
label('F I N I S H',(0,.12,4.31),1.05,cream,None,(pi/2,0,pi))
for j in range(-14,15):
 for z in [3.86,4.755]:ball((j*.213,-.144,z),.041,beam,n=12)
for a in [-1,1]:
 for i in range(5):
  for j in range(3):
   box((a*(1.91+i*.22),-.164,4.31+(j-1)*.22),(.22,.032,.22),cream if (i+j)%2 else black)
layer('Market • shutters, balconies and signs')
shops=['IRANI  CAFE','RADIO  HOUSE','ROYAL  CUTS','SODA  POP','KALA  TAXI','CUTTING  CHAI','BOMBAY  TYRES','TAJ  CYCLES','MASALA  CO.','HOTEL  TARA','SILK  BAZAAR','FAMOUS  FALUDA']
for side in [-1,1]:
 for j in range(21):
  y=5.25*j-9.5+side*.42;z=pick([7.1,10.1,10.1,13.1,16.1])
  front=rig('Haveli',(side*ran(4.26,4.94),y,0));front.rotation_euler.z=-side*pi/2
  wall=pick(walls);acc=pick([red,teal,navy,wood,purple,shadow]);bulb=pick([amber,aqua,rose,beam])
  def B(pos,size,m,b=0):return box(pos,size,m,b,front)
  B((0,2.67,z/2),(5.24,5.34,z),wall)
  B((0,-.09,1.46),(4.61,.18,2.9),pick([wood,window,teal,steel]))
  for k in range(16):B((0,-.194,.27+.154*k),(4.5,.045,.038),steel)
  for a in [-1,1]:
   B((a*2.367,-.163,1.47),(.334,.441,2.94),wall)
   B((a*2.367,-.163,.318),(.433,.525,.641),concrete)
   B((a*2.367,-.163,2.71),(.438,.547,.163),cream)
  B((0,-.345,3.145),(4.76,.298,.826),acc,.018)
  label(shops[(j*7+side)%len(shops)],(0,-.509,3.15),.535,bulb,front)
  for a in [-1,1]:B((0,-.509,3.145+a*.323),(4.58,.041,.025),gold)
  for k in range(13):
   x=(k-6)*.352
   box((x,-.667,2.663),(.35,1.067,.055),acc if k%2 else cream,0,front,(.298,0,0))
   B((x,-1.17,2.443),(.349,.033,.13),acc if k%2 else cream)
  if j%2:
   B((1.87,-.671,4.99),(.18,1.298,1.77),acc)
   for a in [-1,1]:
    for k,c in enumerate(pick(['TEA','BAR','INN','TAX'])):label(c,(1.87+a*.107,-.695,5.54-.52*k),.564,bulb,front,(pi/2,0,a*pi/2))
  for f in range(int(z//3)-1):
   base=3.65+f*3
   B((0,-.181,base),(5.25,.69,.183),wall)
   for x in [-1.57,0,1.57]:
    B((x,-.086,base+1.32),(1.255,.157,2.135),acc)
    B((x,-.176,base+1.32),(1.086,.047,1.946),pick([window,lightwin,window,window]))
    B((x,-.219,base+1.32),(.061,.076,1.966),acc)
    B((x,-.211,base+1.654),(1.114,.072,.078),acc)
    B((x,-.22,base+2.406),(1.469,.517,.126),wall)
   if f==0 or ran(0,1)>.43:
    B((0,-.444,base),(4.926,.957,.152),concrete)
    B((0,-.902,base+.881),(4.916,.074,.067),steel)
    B((0,-.902,base+.265),(4.916,.056,.056),steel)
    for k in range(19):B(((k-9)*.27,-.9,base+.44),(.041,.041,.879),steel)
    for k in range(3 if f==0 else 1):
     x=ran(-2.2,2.2);cyl((x,-.68,base+.271),.18,.38,wood,front,n=10)
     for _ in range(4):ball((x+ran(-.18,.18),-.69,base+ran(.441,.72)),(.112,.138,.267),leaves,front,(0,ran(-1,1),0),10)
  B((0,-.18,z),(5.267,.6,.312),wall)
  cyl((.8,1.37,z+.72),.91,1.43,navy,front)
  for k in range(4):ring((.8,1.37,z+.26+.351*k),.914,.037,steel,front)
  if j%2==0:
   cyl((3.414*side,y,3.706),.063,7.412,steel)
   tube([(3.414*side,y,4.31),(3.413*side,y,5.63),(2.682*side,y,5.94),(2.61*side,y,5.73)],.049,steel)
   cyl((2.61*side,y,5.71),.246,.12,black);ball((2.61*side,y,5.631),(.193,.193,.144),beam)
   lamp((2.61*side,y,5.46),(1.4*side,y,0),355,'ffb259' if side<0 else '91dfff',1.55)
  if j%3:
   for k in range(3):box((side*3.801,y-.88,.221+.318*k),(.627,.911,.302),wood,.023)
for side in [-1,1]:
 for j in range(5):
  tube([(side*(3.145+.124*j),k*5.25-10,6.62+.27*j-(k%2)*ran(.71,1.04)) for k in range(21)],.022,black)
layer('Mela • catenaries')
for j in range(24):
 y=j*4.173-5.01;z=5.57+ran(-.21,.81);sl=ran(-.4,.4)
 def coord(x):return (x,y+sl*x,z-1.06*(1-(x/4.7)**2))
 tube([coord(k*.47) for k in range(-10,11)],.015,black)
 for k in range(-11,12):
  x=k*.367;u,v,w=coord(x)
  if j%3!=1:
   cyl((u,v,w-.046),.024,.093,black,n=8)
   ball((u,v,w-.116),(.054,.054,.076),pick([amber,amber,aqua,rose,beam]),n=12)
  else:
   obj('Pennant',mesh('Pennant',[coord(x-.172),coord(x+.172),(x+.076,v-.076,w-.49)],[(0,1,2)],pick([teal,red,cream,yellow,peach])),(0,0,0))
for j in range(11):
 lamp((-.66,8.6*j+1,4.22),(0,8.6*j,0),175,'ffb05d',2.2)
s.world=D.worlds.new('Blue hour');s.world.color=(.131,.286,.572)
sun=D.lights.new('Moon','SUN');sun.energy=1.75;sun.color=(.49,.721,1);sun.angle=.23
obj('Moon',sun,(0,0,11),None,(rad(-29),rad(-13),rad(7)))
for i in range(2):
 lamp(((-1)**i*1.63,-3.21,3.35),(0,0,.98),285,'ffe0ae' if not i else 'ffe1cb',3.71,cars[i])
 lamp(((-1)**(i+1)*1.27,2.7,2.18),(0,0,1.1),283,'ff893d' if i else '65d8ff',2.26,cars[i])
s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.056,.153,.35,1)
