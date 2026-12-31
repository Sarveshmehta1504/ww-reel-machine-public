# An amber butterfly on the stall side, a narrow blue kicker from the street.
for li in list(s.objects):
 if li.type=='LIGHT' and li.users_collection[0].name.startswith('05'):
  li.data.energy*=.19 if li.location.y>-1 else .63
stage('10  •  Portrait lighting')
lamp((-.583,-.305,1.962),(0,-.11,1.613),10,'ffd59e',.278,shadow=True)
lamp((.432,.156,1.892),(0,-.07,1.61),19,'7acaff',.321,shadow=True)
lamp((.54,-.565,1.69),(0,-.11,1.58),1.83,'91c3de',.48,shadow=True)
lamp((-.341,.172,2.021),(0,0,1.71),14,'ffb463',.23,shadow=True)
lamp((-.255,-.591,1.199),(0,-.25,1.43),1.08,'ffce91',.29)
stage('01c   •   Distant windows')
for yy in [7]:
 for j in range(-3,4):
  xi=j*2.53
  for k in range(6):
   z=.78+k*1.663
   for u in (-.67,-.19,.19,.67):
    box((xi+u,yy-1.095,z),(.052,.067,1.178),wood)
   for u in (-.531,.26,.531):
    box((xi,yy-1.091,z+u),(1.421,.079,.042),wood)
   box((xi,yy-1.165,z-.582),(1.512,.343,.118),plaster[0])
for a in [-1,1]:
 lamp((a*2.17,-.041,4.39),(a*2.94,1.75,3.31),312,'6bb8e2',1.75,shadow=True)
 lamp((a*1.713,-1.21,1.89),(a*1.521,-2.07,1.04),23,'ffc17b',.417,typ='POINT')
for o in list(G.objects):
 if o.type=='LIGHT':
  d=o.data;en=d.energy;key(d,1,energy=0);key(d,59,energy=0);key(d,60,energy=en);key(d,96,energy=en);key(d,97,energy=0)
