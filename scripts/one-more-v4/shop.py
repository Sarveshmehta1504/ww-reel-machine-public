stage('07   Prakash Photo Works')
panel=paint('Peacock blue','155a66',.62,tex=26)
weather(panel,3,103,.21,[(.22,'12323a'),(.49,'0b535f'),(.81,'317779')],.00045)
lac=paint('Walnut','5c2c16',.46)
weather(lac,5,110,.21,[(.21,'231718'),(.57,'7a4322'),(.75,'9a5734')],.00054,(2,1,10))
for j in range(12):box((0,-3.8+.518*j,-.058),(8,.513,.116),lac,.004)
for y in [1.31,-3.58]:
 box((0,y,2.704),(7,.08,5.56),panel,.007)
 sign=pivot('Studio sign',(0,y+(.103 if y<0 else -.103),2.04));sign.rotation_euler.z=pi if y<0 else 0
 for j in (-1,1):box((0,-.014,j*.165),(1.857,.008,.009),gold,.003,sign)
 text('P R A K A S H',(0,-.024,.039),.207,bone,sign)
 text('P H O T O     W O R K S',(0,-.024,-.094),.065,gold,sign)
 for a in [-1,1]:
  for j in range(4):box((a*(1.06+.046*j),-.017,0),(.017,.023,4.288),gold if not j else lac,.005,sign)
  for j in range(3):
   z=1.64-.387*j
   box((a*.724,-.003,z-2.04),(.361,.081,.342),lac,.012,sign)
   box((a*.724,-.048,z-2.04),(.322,.016,.306),bone,.009,sign)
   box((a*.724,-.061,z-2.04),(.271,.009,.261),ink,.008,sign)
   for k in [-1,1]:
    oval((a*.724+k*.05,-.071,z-2.01),(.043,.011,.052),bronze,sign)
    oval((a*.724+k*.05,-.073,z-2.123),(.065,.011,.058),bronze,sign)
  for j in range(7):
   x=a*(.46+.15*j);z=2.41+.31*x*x
   oval((x,-.184,z-2.04),.031,lampW if j%2 else lampY,sign)
  for j in range(8):
   x=a*(.508+ran(-.023,.023));z=.59+.21*j
   oval((x,-.091,z-2.04),.012 if j%2 else .008,lampY,sign)
  # Curved pleated velvet curtains
  for i in range(11):
   x=a*(1.43+.109*i);cyl((x,-.26+sin(i*1.87)*.066,-.39),.101,3.4,wine if i%3 else red,sign)
  box((a*.75,-.185,-1.48),(.59,.309,.77),lac,.011,sign)
  for k in range(4):
   box((a*.75,-.353,-1.182-.192*k),(.543,.032,.17),wood,.01,sign)
   oval((a*.75,-.394,-1.182-.192*k),.031,brass,sign)
  lathe([(.091,.962),(.104,1.034),(.051,1.224),(.047,1.285)],brass,(a*.75,-.191,-2.04),sign)
  for k in range(5):
   x=a*.75+ran(-.117,.117);z=ran(1.316,1.431)
   rod((a*.75,-.191,-.774),(x,-.221,z-2.04),.006,jade,sign)
   for j in range(8):
    t=j*.785
    oval((x+.025*sin(t),-.231,z-2.04+.025*cos(t)),.021,ochre if k%2 else saffron,sign,n=10)
 for j in range(17):
  x=-1.18+j*.147;z=1.02+.13*x*x
  if y>0:z+=.039*j
  oval((x,-.109,z-2.04),.017,lampY,sign)
for a in (-1,1):
 box((2.514*a,-1.35,1.654),(.061,6,3.4),wood)
 for j in range(4):
  for k in range(5):box((a*2.46,-2.58+.49*j,.57+.47*k),(.044,.447,.429),lampW if a<0 else lampB,.01)
for a,y in [(1,0),(-1,-2.39)]:
 lamp((-.86*a,y-.827*a,2.181),(0,y,1.338),62,'ffcd88',1.09,shadow=True)
 lamp((.697*a,y+.66*a,2.166),(0,y,1.327),92,'ffbd66',.582,shadow=True)
 lamp((1.089*a,y-1.46*a,1.636),(0,y,1.52),37,'92d5ff',1.7)
 lamp((-.57,y+.71*a,1.516),(0,y+1.09*a,1.11),26,'78bfff',1.04)
lamp((0,-1.4,3.073),(0,-1.4,0),59,'76a8dc',2)
# Shoe-height stool
cyl((-.168,-2.39,.126),.31,.13,lac)
for z in [.081,.168]:ring((-.168,-2.39,z),.31,.008,gold)
# Airborne dust visible against the dark cloth
for i in range(88):
 x=ran(-1.36,1.36);y=ran(-3.17,.65);z=ran(.58,2.56)
 m=oval((x,y,z),ran(.00061,.0022),pick([lampY,pearl,brass]),n=8)
 for f in [1,110,250,360]:key(m,f,location=(x+.08*sin(f*.018+i),y+.066*cos(f*.021),z+.00061*f))
