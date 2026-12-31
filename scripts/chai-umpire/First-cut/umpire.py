stage('06   •   Salim / tea master')
skin=paint('Sun-worn skin','aa5b38',.53,tex=87,contrast=.14)
for a in [skin]:
 bs=a.node_tree.nodes['Principled BSDF'].inputs
 bs['Subsurface Weight'].default_value=.071;bs['Subsurface Scale'].default_value=.004
lip=paint('Lower lip','87402c',.53)
crease=paint('Creases','703626',.61)
hair=paint('Pepper','211c21',.64,tex=49,contrast=.8)
salt=paint('Salt','a4a3a0',.57,tex=54)
grey=paint('Smoke','4b4541',.71,tex=61)
brow=paint('Dark brown','2b1c18',.62,tex=51)
iris=paint('Hazel','77421c',.23)
pupil=paint('Pupil','140c0b',.18)
den=paint('Blockprint kurta','163e53',.74,tex=51,contrast=.64)
apron=paint('Ochre canvas','ae6125',.68,tex=64,contrast=.56)
head=pivot('Eye line',(0,-.039,1.683))
# Continuous loft from chin through cheekbones and temples.
prof=[(.005,-.171,.006,-.037),(.042,-.167,.054,-.052),(.075,-.151,.071,-.034),(.102,-.119,.088,-.012),(.113,-.081,.106,-.009),(.117,-.043,.116,-.005),(.129,-.019,.12,0),(.134,.007,.124,0),(.127,.031,.119,.002),(.131,.059,.131,.002),(.133,.097,.134,.006),(.128,.128,.128,.008),(.106,.156,.104,.008),(.062,.174,.067,.009),(.003,.179,.002,0)]
face=lathe(prof,skin,p=head,n=62)
sub=face.modifiers.new('Sculpt smoothing','SUBSURF');sub.levels=1;sub.render_levels=2
oval((0,-.096,-.118),(.055,.023,.036),skin,head,n=36)
oval((0,-.119,-.083),(.044,.018,.014),lip,head)
line([(-.052,-.124,-.071),(-.024,-.136,-.079),(0,-.14,-.078),(.028,-.136,-.077),(.052,-.123,-.068)],.0028,crease,head,[.3,1,1,1,.2])
# Nose bridge and nostril wings
lathe([(.003,-.047,.008,-.138),(.016,-.039,.026,-.151),(.023,-.029,.032,-.155),(.022,-.017,.033,-.151),(.015,.011,.026,-.129),(.014,.055,.023,-.115),(.001,.076,.003,-.104)],skin,p=head,n=38)
for k in range(3):
 h=.074+k*.012
 line([(x,-.132*sqrt(1-(x/.131)**2)+.005,h+.002*cos(x*69+k)) for x in [-.071,-.043,-.018,.012,.043,.069]],.00067,crease,head,[.1,.8,1,1,.8,.1])
for a in [-1,1]:
 oval((a*.021,-.141,-.03),(.015,.019,.012),skin,head)
 oval((a*.017,-.158,-.038),(.009,.006,.004),crease,head,(0,.13*a,0))
 oval((a*.129,.009,-.009),(.032,.019,.051),skin,head,(0,.21*a,0))
 oval((a*.137,-.008,-.007),(.015,.007,.029),lip,head)
 line([(a*.122,-.01,.025),(a*.145,-.01,.034),(a*.155,-.008,.017),(a*.145,-.009,-.016),(a*.14,-.011,-.03)],.0046,skin,head)
 if a<0:ring((a*.142,-.008,-.057),.014,.0026,brass,head,X)
 # Eyes seated in sculpted almond lids
 eye=pivot('Blink',(.054*a,-.104,.012),head)
 eye.rotation_euler.z=.291*a
 oval((0,0,0),(.038,.021,.024),white,eye,n=36)
 direction=pivot('Track delivery',(0,-.02,0),eye)
 oval((0,0,0),(.0155,.005,.016),iris,direction)
 oval((0,-.0032,0),(.009,.003,.011),pupil,direction)
 oval((-.004,-.006,.005),.0027,lampW,direction,n=14)
 for j in [-1,1]:
  line([(.039*cos(q*pi/8),-.006-.01*sin(q*pi/8),j*(.021 if j>0 else .018)*sin(q*pi/8)) for q in range(9)],.0057,skin,eye,[.33,.75,1,1,1,1,1,.75,.33])
  line([(.036*cos(q*pi/8),-.005-.008*sin(q*pi/8),j*(.029 if j>0 else .026)*sin(q*pi/8)) for q in range(9)],.0014,crease,eye,[.15,.6,.7,.8,1,.7,.5,.32,.1])
  if j==1:line([(.037*cos(q*pi/8),-.01-.011*sin(q*pi/8),.018*sin(q*pi/8)) for q in range(9)],.0017,hair,eye)
 for k in range(4):
  line([(a*.091,-.088,.009),(a*.104,-.073,.012-.006*k),(a*.112,-.06,.016-.011*k)],.0009,crease,head,[.1,1,.1])
 arch=pivot('Eyebrow',(a*.057,-.117,.055),head)
 for j in range(19):
  d=ran(-.008,.006)
  line([(-a*.04,-.012,d),(-a*.019,-.012,.003+d),(a*.014,.003,.011+d),(a*.05,.036,-.001+d)],ran(.0008,.0027),pick([hair,hair,grey,brow]),arch,[.36,1,1,.04])
 # brass wire spectacles
 glass=pivot('Reading glasses',(a*.057,-.139,.002),head);glass.rotation_euler.z=.207*a
 ring((0,0,0),.048,.00285,brass,glass,X,68)
 ring((0,.0007,0),.0457,.0007,nickel,glass,X,68)
 line([(a*.101,-.126,.01),(a*.126,-.094,.015),(a*.134,.006,.033),(a*.137,.027,.004)],.0026,brass,head)
 line([(a*.033,-.125,-.035),(a*.055,-.115,-.049),(a*.065,-.101,-.087)],.0016,crease,head,[.2,1,.15])
 # Hair strands follow the handlebar curl
 for j in range(67):
  d=ran(-.011,.01);z=ran(-.009,.009)
  line([(a*.0001,-.15+d*.33,-.05+z),(a*.024,-.151+d,-.054+z),(a*.057,-.134+d,-.064+z),(a*.079,-.116+d,-.063+z),(a*(.095+d*.39),-.119,-.038+z)],ran(.00063,.00238),pick([hair,grey,hair,brow,salt if j%5==0 else hair]),head,[.5,1,1,.58,.021],3)
 for j in range(33):
  z=ran(.006,.138)
  line([(a*.089,-.068,z+.014),(a*.124,-.044,z),(a*.127,.018,z-.046)],.0042,pick([grey,salt,hair,grey]),head,[.3,1,.26])
 for f,q in [(1,.84),(108,.81),(116,.055),(119,.77),(128,.79),(139,1.11),(206,1.1),(219,.75),(243,.84),(256,.93),(275,.82),(281,.06 if a<0 else .9),(288,.89),(300,.84)]:
  key(eye,f,scale=(1,1,q))
  key(arch,f,location=(a*.057,-.117,.052+max(0,q-.84)*.04+(.009 if f>=256 and a>0 else 0)),rotation_euler=(0,a*(.14 if f<132 else -.073),0))
 for f,x,z in [(1,0,-.008),(121,0,-.007),(127,-.005,.006),(164,-.006,.004),(204,-.009,-.007),(225,-.009,-.008),(235,.002,.002),(300,0,.001)]:
  key(direction,f,location=(x,-.02,z))
line([(-.012,-.146,.008),(0,-.154,.017),(.012,-.146,.008)],.0026,brass,head)
# Weathered swept silver quiff
oval((0,.009,.126),(.138,.148,.085),grey,head,n=40)
for j in range(114):
 x=ran(-.117,.117);z=.104-.039*(x/.119)**2+ran(-.009,.011)
 line([(x,-.109+2.96*x*x,z),(x-.019,-.137+2.3*x*x,z+.045),(x*.82-.034,-.056,z+.112+ran(-.005,.014)),(x*.92-.011,.041,.186-2*x*x),(x*.87,.117,.127-2*x*x)],ran(.0014,.0069),pick([grey,hair,grey,salt,grey]),head,[.3,1,1,.72,.06],4)
for j in range(195):
 z=ran(-.138,-.077);x=ran(.057,.102)
 y=-.012-.1*sqrt(max(0,1-(x/.106)**2))
 if z<-.118 and x>.083:continue
 a=pick([-1,1]);line([(x*a,y,z),(x*a+.001,y-.002,z-.004)],.00076,pick([grey,hair,salt]),head,[1,.18])
for f,x,y,z in [(1,.201,-.042,-.24),(109,.27,.012,-.25),(122,.24,.02,-.2),(139,-.197,-.043,-.057),(158,-.121,-.014,-.12),(188,.08,.012,-.18),(205,.269,.044,-.16),(222,.186,.048,-.181),(241,-.021,-.126,.026),(258,.006,-.077,.06),(277,.086,.095,.036),(292,-.07,.002,0),(300,-.056,.004,0)]:
 key(head,f,rotation_euler=(x,y,z),location=(.015*sin(f*.044),-.052-(.056 if f>=242 else 0),1.679+.028*cos(f*.043)))
# Mandarin collar and apron
cyl((0,0,1.469),.084,.251,skin)
lathe([(.192,.771,.14),(.206,1.04,.14),(.191,1.22,.142),(.241,1.343,.127),(.19,1.408,.111),(.094,1.455,.084)],den,n=48)
lathe([(.098,1.41,.107),(.11,1.423,.114),(.101,1.48,.11),(.098,1.48,.103),(.09,1.449,.102)],den,n=40,closed=True)
box((0,-.133,1.148),(.34,.038,.392),apron,.018)
box((.005,-.16,1.181),(.247,.019,.131),jade,.006)
text('NIGHT OWL',(.005,-.174,1.184),.058,bone)
for a in [-1,1]:
 line([(a*.135,-.146,1.286),(a*.128,-.125,1.38),(a*.131,-.017,1.433),(a*.126,.086,1.362)],.018,apron)
 cyl((a*.133,-.156,1.315),.014,.013,brass,r=X)
 oval((a*.222,.002,1.308),(.107,.125,.118),den)
for i in range(3):
 ring((0,.001,1.43+i*.013),.114,.024 if i!=1 else .018,red if i!=1 else saffron,r=(.122,.117-i*.08,0))
for j in range(9):
 line([(-.098,-.08,1.446),(-.152,-.133,1.373),(-.177,-.15,1.258),(-.186,-.16,1.098+j*.004)],.005,pick([red,saffron]) if j==1 else red,taper=[1,1,1,1.12]).location.x=j*.006
