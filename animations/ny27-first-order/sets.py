def sofa(p,x,y,z):
 a=obj('Sunday Sofa',parent=p,q=(x,y,z))
 box(a,(0,0,0),(.84,.24,.34),'20786d',.102)
 for i in [-1,1]:
  box(a,(i*.192,-.104,.098),(.377,.105,.261),'43af8d',.053)
  box(a,(i*.193,-.222,-.041),(.381,.22,.108),'4dbb96',.049)
  box(a,(i*.416,-.16,-.022),(.124,.323,.295),'258872',.051)
  box(a,(i*.342,-.15,-.2),(.053,.12,.129),gold)
  box(a,(i*.283,-.204,.094),(.142,.079,.154),'ff9e38',.032).rotation_euler.y=.31*i
 return a
def sparkle(p):
 box(p,(0,1.27,2.4),(8,.14,7),'09142d')
 for i in range(73):
  x=random.uniform(-2.2,2.2);z=random.uniform(.42,4.75)
  ball(p,(x,.99,z),random.choice([.006,.008,.014,.023]),random.choice(['ffbd5b+','ff8545+','76d5fa+']))
def phone(k):
 global f
 p=stage(k,'Phone '+str(k));sparkle(p)
 shell=obj('Phone in hand',parent=p,q=(0,0,2.47))
 box(shell,(0,.024,0),(1.366,.17,2.48),gold,.083)
 box(shell,(0,-.026,0),(1.343,.117,2.45),black,.057)
 box(shell,(0,-.097,0),(1.246,.032,2.337),'ffedca',.016)
 box(shell,(0,-.126,1.056),(.32,.036,.067),black,.017)
 txt(shell,(0,-.128,.832),'SHARMA & SON',.847,wine)
 txt(shell,(0,-.128,.592),'NEW YEAR SALE',.969,'0c4951')
 if k==6:
  spin=obj('Buffer',parent=shell,q=(0,-.17,.038))
  for j in range(12):
   o=ball(spin,(.166*sin(j*pi/6),0,.166*cos(j*pi/6)),(.018,.018,.046),('%02x'%int(28+15*j))*3,rot=j*pi/6)
  for f in range(300,832,2):spin.rotation_euler.y=f*.27;key(spin,'rotation_euler')
  txt(shell,(0,-.14,-.37),'Loading...',.757,wine)
 else:
  sofa(shell,0,-.193,.16);txt(shell,(0,-.14,-.246),'THE SUNDAY SOFA',.87,'14535a')
  box(shell,(0,-.145,-.549),(1.072,.039,.255),'006551',.019)
  txt(shell,(0,-.177,-.549),{5:'SHOP NOW',7:'BOOK SOFA',8:'CONFIRMED'}[k],.854,'fff9de+')
  txt(shell,(0,-.14,-.824),'ORDER  #0001' if k==8 else '31 DEC    /    11:59 PM',.771,'803827')
  if k in (5,7):
   tip=ball(shell,(.61,-.394,-.85),(.167,.147,.449),'bc6946',rot=-.67)
   for a in ([12.85,13.24,13.58] if k==5 else [50.99,51.66,51.98]):
    f=round(a*24)+1;tip.location=(.412,-.327,-.807) if a in [13.24,51.66] else (.787,-.49,-1.19);key(tip,'location')
 for f in range(1,1609,12):shell.rotation_euler=(.061*sin(f*.023),.044*sin(f*.014),.134*sin(f*.012));key(shell,'rotation_euler')
for k in range(5,9):phone(k)
p=stage(9,'Countdown');sparkle(p)
ring(p,(0,0,2.69),.713,.713,.037,gold)
for j in range(60):
 u=j*pi/30;ball(p,(.617*sin(u),0,2.69+.617*cos(u)),(.011,.017,.051 if j%5==0 else .014),bulb,rot=u)
txt(p,(0,-.02,2.924),'31 DEC',.62,'fff3cf')
txt(p,(0,-.02,2.657),'11:59',.969,'ffce6c+')
txt(p,(0,-.02,2.372),'PM',.273,'fff3cf')
sofa(p,0,-.04,1.579)
p=stage(10,'Web Wizard repair');sparkle(p)
box(p,(0,0,2.51),(1.77,.205,1.419),'253856',.092)
box(p,(0,-.13,2.51),(1.664,.069,1.296),'07182e',.03)
box(p,(0,-.331,1.777),(1.839,.77,.098),'b7c8cb*')
for j in range(13):
 for i in range(4):box(p,((j-6)*.115,-.225-i*.106,1.835),(.101,.092,.032),night,.009)
for j,(n,col) in enumerate([('PHOTO FIRST','ffce74+'),('VIDEO ON TAP','7bf6db+'),('CHAT ONLINE','7bf6db+'),('VISIT LOGGED','7bf6db+')]):
 z=2.961-j*.298;txt(p,(.077,-.19,z),n,1.05,col)
 led=ball(p,(-.613,-.235,z),.062,'33ffc3+')
 for t,q in [(42.85+j*1.12,.01),(43.12+j*1.12,.082),(43.33+j*1.12,.055)]:
  f=int(t*24);led.scale=(q,)*3;key(led,'scale')
p=stage(11,'Midnight');sparkle(p)
txt(p,(0,-.015,2.907),'HAPPY NEW YEAR',1.572,'fff0cc+',.017)
year=txt(p,(0,-.076,2.453),'2027',1.685,'ffbb48*',.046)
for f in range(1230,1611,6):year.rotation_euler.z=sin(f*.045)*.113;key(year,'rotation_euler')
p=stage(12,'Fan');sparkle(p)
fan=obj('Waiting',parent=p,q=(0,0,2.51))
for j in range(3):
 arm=obj('Rotor',parent=fan);arm.rotation_euler.y=j*2*pi/3
 box(arm,(0,0,.485),(.205,.066,.86),'b7894e',.029)
ball(fan,(0,-.068,0),(.204,.102,.204),gold)
for f in range(320,446,2):fan.rotation_euler.y=.253*f;key(fan,'rotation_euler')
for v in [(0,9,2.52,2.13),(2.61,1,2.31,2.44,0,0,-.83),(4.81,1,2.553,1.79,.037,0,1.14),(7.41,1,2.444,2.113,0,0,.52),(9.97,2,2.51,1.91,-.054,0,-.76),(12.07,1,2.414,2.24),(12.94,5,2.47,1.887),(13.61,6,2.47,1.861),(15.28,12,2.5,2.18),(16.3,4,2.423,2.205,-.074,0,-.6),(18.46,4,2.553,1.803),(19.62,1,2.469,2.22,0,0,.69),(22.71,1,2.57,1.846,.035,0,.89),(24.06,2,2.37,2.407,0,0,-.47),(25.95,2,2.58,1.824,-.04,0,-1.17),(27.45,3,2.443,2.217,0,0,.77),(29.42,6,2.47,1.939),(31.94,3,2.518,1.867,.02,0,.69),(34.4,1,2.464,2.126,0,0,-1.02),(37.79,3,2.336,2.364),(40.68,3,2.53,1.827),(42.62,10,2.513,2.333,0,0,.46),(46.84,3,2.471,2.06),(48.42,4,2.49,2.215),(49.92,7,2.47,1.91),(52,11,2.52,2.227),(52.68,1,2.467,2.169),(53.6,8,2.46,1.884),(55.04,2,2.461,2.015,0,0,-.58),(56.86,3,2.421,2.152),(58.4,1,2.456,2.029,0,0,.814),(59.86,2,2.382,2.34),(61.37,11,2.568,2.217),(67,11,2.568,2.05)]:shot(*v)
s.frame_set(1)
seq=s.sequence_editor_create();seq.strips.new_sound('Hindi | ElevenLabs',os.path.abspath('mix.wav'),1,1)
s.render.use_sequencer=False
b.ops.file.pack_all()
