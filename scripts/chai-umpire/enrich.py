# Replace the striker's sleeves with articulated elbows and leather gloves.
for o in list(G.objects):
 if o.parent==player and o.type=='MESH' and len(o.data.polygons)==60:
  B.objects.remove(o,do_unlink=True)
# Personal stitched pads and buckles.
for i,boot in enumerate([o for o in s.objects if o.name.startswith('Leather high top')]):
 box((0,-.082,.406),(.307,.051,.454),denim,.023,boot)
 box((0,-.102,.411),(.295,.054,.428),white,.021,boot)
 for j in range(7):
  box(((j-3)*.041,-.131,.405),(.038,.041,.383),bone,.017,boot)
 for z in [.249,.529,.589]:
  box((0,-.152,z),(.313,.023,.029),teal,.011,boot)
  box((.106,-.169,z),(.039,.011,.024),brass,.003,boot)
 box((0,.004,.031),(.192,.37,.049),coal,.022,boot)
 oval((0,.066,.125),(.095,.112,.118),denim,boot)
 for a in (-1,1):
  for j in range(3):line([(a*.076,-.01+j*.041,.156),(a*.094,-.061+j*.041,.078)],.008,saffron,boot)
 for j in range(4):ring((0,.005,.688+j*.029),.119,.009,teal,boot)
tobacco=paint('Athlete','733b22',.48)
for a in [-1,1]:
 sleeve=cyl((0,0,0),1,1,teal);skinarm=cyl((0,0,0),1,1,tobacco)
 band=cyl((0,0,0),1,1,saffron);join=oval((0,0,0),.085,teal)
 for f in range(1,49):
  ang=-.82*(1-ease(f,-4,14))+1.09*ease(f,14,28)
  wr=V((0,-19+.066*sin(ang),.862+.04*cos(ang)))+Euler((ang,.06,.039)).to_matrix()@V((0,0,.142+a*.066))
  top=V((.316+a*.227,-19.307,1.394))
  mid=lerp(top,wr,.51)+V((a*.139,-.116,-.038))
  for o,start,end,r in [(sleeve,top,mid,.099),(skinarm,mid,wr,.063),(band,mid.lerp(wr,.801),mid.lerp(wr,.891),.066)]:
   vec=end-start
   key(o,f,location=lerp(start,end,.5),rotation_euler=vec.to_track_quat('Z','Y').to_euler(),scale=(r,r,vec.length))
  key(join,f,location=mid)
 for k in range(4):
  box((.021,.072,.129+a*.064+(k-1.5)*.027),(.105,.025,.024),white,.01,bat)
 cyl((0,0,.127+a*.063),.071,.015,teal,bat)
 oval((-.106+a*.047,.256,.869),(.031,.013,.025),white,player)
 oval((-.106+a*.047,.27,.87),(.013,.007,.017),ink,player)
oval((-.11,.231,.91),(.174,.114,.026),denim,player)
oval((-.106,.134,.832),(.142,.136,.159),tobacco,player)
cyl((-.094,.129,.69),.099,.155,tobacco,player)
text('47',(.018,.271,.34),.24,bone,player,(pi/2,0,pi))
s.frame_set(1)
