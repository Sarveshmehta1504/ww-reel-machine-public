stage('02   Prakash Photo Works • 1978')
rig=pivot('Portrait camera',(0,-.29,1.532))
metal=paint('Gunmetal','262632',.3,.67,tex=124)
black=paint('Bellows','17171a',.5,tex=141)
leather=paint('Grain leather','251918',.51,tex=103)
weather(leather,18,511,.51,[(.22,'110c0e'),(.7,'423334')],.0006)
glass=paint('Coated lens','0c233a',.091,.34)
glass.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.83
box((0,0,0),(.247,.106,.151),metal,.018,rig)
box((0,-.009,0),(.25,.099,.107),leather,.012,rig)
for z in [-.067,.067]:box((0,0,z),(.245,.112,.019),nickel,.006,rig)
box((0,0,.08),(.104,.107,.058),metal,.014,rig)
box((0,-.054,.085),(.096,.008,.033),black,.003,rig)
text('P R A K A S H',(0,-.059,.085),.016,pearl,rig)
for a in [-1,1]:
 for j in range(3):cyl((a*.083,0,.078+j*.005),.027-.002*j,.005,nickel if j!=1 else black,rig)
 for j in range(29):
  t=j*2*pi/29;cyl((a*.083+.024*cos(t),.024*sin(t),.086),.0014,.011,pewter,rig,n=8)
 ring((a*.125,0,.031),.013,.002,brass,rig,X)
 for z in [-.046,.046]:cyl((a*.111,-.058,z),.004,.004,nickel,rig,X)
cyl((-.092,-.033,.081),.01,.014,brass,rig)
cyl((-.092,-.033,.09),.008,.005,red,rig)
for j,(r,y,w,m) in enumerate([(.071,.066,.026,metal),(.068,.084,.012,nickel),(.061,.094,.01,black),(.062,.103,.007,brass),(.066,.12,.028,black),(.063,.139,.011,metal),(.061,.149,.008,nickel),(.059,.155,.008,black)]):
 cyl((0,-y,0),r,w,m,rig,X,n=86)
for k in range(92):
 t=2*pi*k/92;box((.066*cos(t),-.12,.066*sin(t)),(.0038,.021,.0027),metal,.0009,rig,(0,-t,0))
for k,r in enumerate([.058,.055,.046,.044,.042,.04,.037]):
 ring((0,-.159,0),r,.00084,brass if k in [0,2] else pewter,rig,X,n=88)
for label,start in [('PRAKASH    OPTICAL',-.96),('1 : 1.4     f  50 mm',2.11)]:
 for j,c in enumerate(label):
  t=start+j*.115;text(c,(.05*sin(t),-.16,.05*cos(t)),.0087,pearl,rig,(pi/2,t,0))
oval((0,-.157,0),(.038,.007,.038),glass,rig,n=64)
for a,m in [(1,lampB),(-1,lampY)]:
 line([(a*.031*cos(t),-.1615,.031*sin(t)) for t in [.24,.49,.68,.9,1.02]],.00048,m,rig,[.01,.43,1,.52,.01])
for j in range(2):
 oval((-.012+j*.004,-.164,.013+j*.004),(.0024-.001*j,.00053,.0037-.001*j),lampW,rig,(0,-.4,0))
for a in [-1,1]:
 line([(a*.123,0,.028),(a*.139,-.021,-.103),(a*.105,-.031,-.35),(a*.03,-.021,-.408),(0,-.021,-.411)],.009,leather,rig)
cyl((0,0,-.13),.037,.11,pewter,rig);cyl((0,0,-.206),.048,.058,black,rig)
for j in range(3):
 t=2*pi*j/3;rod((0,0,-.208),(.45*cos(t),.45*sin(t),-1.519),.017,pewter,rig)
for z in [.045,-.045]:box((0,.06,z),(.216,.014,.012),ink,.005,rig)
box((0,.06,0),(.207,.018,.083),black,.004,rig)
box((0,.065,.08),(.048,.031,.041),black,.006,rig)
box((0,.083,.08),(.037,.005,.026),glass,.003,rig)
diode=paint('Timer','ff2b19',.21,.01,1)
cyl((.092,-.058,.022),.011,.007,brass,rig,X);oval((.092,-.063,.022),.007,diode,rig)
ds=diode.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f in [1,260,263,266,268,271,273,276,278,351,360,365]:
 ds.default_value=22 if f in [263,268,273,278,360] else .12;ds.keyframe_insert(data_path='default_value',frame=f)
