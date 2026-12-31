import os
from pathlib import Path
exec(open('studio.py').read())
s.name='Paper   Two photographs'
s.timeline_markers.clear()
s.frame_end=281
stage('02   At the writing desk')
plank=paint('Rosewood','652815',.41)
weather(plank,3.2,160,.2,[(.19,'241419'),(.33,'48211d'),(.69,'925131'),(.85,'492316')],.001,(.9,18,3))
paper=paint('Ilford','ffefd2',.67,tex=123,contrast=.058)
pale=paint('Album','162735',.56,tex=101)
punch=paint('Painted cedar','d41815',.31,tex=107,contrast=.13)
lead=paint('Carmine','bc0911',.78,0,.41,tex=125,contrast=.24)
stationery=paint('Sage','598d83',.66,tex=70)
for j in range(12):
 box((0,(j-5)*.422,-.085),(7,.42,.16),plank,.006)
for j in range(4):
 box((-.756,.75+j*.015,.012+j*.019),(.719,.638,.018),[pale,stationery,bone,pale][j],.008,r=(0,0,-.19-j*.038))
album=pivot('Photo album',(-.813,.906,.11))
album.rotation_euler.z=-.27
for z,w in [(.011,.381),(.021,.341)]:
 for a in (-1,1):
  box((0,a*w*.69,z),(.62,.004,.003),gold,.001,album)
text('PHOTOGRAPHS',(0,-.058,.024),.082,gold,album,(0,0,0))
for i in range(5):
 for j in range(3):
  box((.878,.589,.012+.038*i+.009*j),(.576,.376,.013),[ink,bone,bronze][j],.003,r=(0,0,.212))
for j in range(18):
 t=j*2*pi/18
 box((.876+.232*sin(t),.622+.118*cos(t),.221),(.029,.029,.039),pewter,.003)
# The photo finish is a texture on a bevelled paper model. All inserts come from this production.
def printcard(title,file,word,x,y,z,angle):
 root=pivot(title,(x,y,z));root.rotation_euler.z=angle
 box((0,-.031,0),(.596,1.079,.011),paper,.005,root)
 box((0,0,.0055),(.554,.981,.002),bronze,.002,root)
 card=paint(title,'fff5e8',.47,0,.28)
 nodes=card.node_tree.nodes;ln=card.node_tree.links.new
 tex=nodes.new('ShaderNodeTexImage');tex.image=B.images.load(os.path.abspath(file))
 xyz=nodes.new('ShaderNodeTexCoord')
 ln(xyz.outputs['Generated'],tex.inputs['Vector'])
 bs=nodes['Principled BSDF'].inputs
 ln(tex.outputs[0],bs['Base Color']);ln(tex.outputs[0],bs['Emission Color'])
 geom=mesh(title,[(-.274,-.487,.008),(.274,-.487,.008),(.274,.487,.008),(-.274,.487,.008)],[(0,1,2,3)],card,False)
 obj(geom,(0,0,0),root)
 text(word,(0,-.525,.007),.045,ink,root,(0,0,0),'Bradley Hand Bold')
 return root
photo=printcard('Before','frames/M0331.jpg' if Path('frames/M0331.jpg').exists() else 'proof/2007330.jpg','Me + Papa     2007',0,0,.008,.064)
new=printcard('After','frames/V0364.jpg' if Path('frames/V0364.jpg').exists() else '../one-more/frames/0364.jpg','Me + Papa     2026',1.85,-.071,.032,-.146)
for f,x,y,z,r in [(1,1.845,0,.036,-.117),(144,1.845,0,.036,-.117),(145,.371,-.422,.044,-.017),(177,.29,-.431,.024,-.14),(188,.279,-.434,.024,-.155),(281,.279,-.434,.024,-.155)]:key(new,f,location=(x,y,z),rotation_euler=(0,0,r))
for f,x,y,r in [(1,0,0,.064),(144,0,0,.064),(145,-.174,.404,.131),(281,-.174,.404,.131)]:key(photo,f,location=(x,y,.009),rotation_euler=(0,0,r))
def pencil(x,y,z,m):
 p=pivot('Coloured pencil',(x,y,z))
 cyl((0,0,.453),.021,.71,m,p,n=6)
 for j in range(6):
  t=j*pi/3
  cyl((.0201*cos(t),.0201*sin(t),.45),.00064,.703,bronze,p,n=8)
 lathe([(.005,.017),(.021,.098),(.021,.102)],bone,p=p,n=16)
 lathe([(.0008,0),(.006,.029)],m,p=p,n=22)
 for j in range(7):cyl((0,0,.808+j*.009),.022,.0091,brass if j%2 else gold,p,n=24)
 cyl((0,0,.888),.019,.052,rose,p,n=24)
 return p
for j,m in enumerate([saffron,jade,ink]):
 p=pencil(-.344-j*.078,-.254+j*.09,.021,m);p.rotation_euler=(pi*.5,-.14,.125-j*.49)
for j in range(7):
 x=ran(.295,.609);y=ran(-.13,.369)
 for i in range(2):oval((x+.008*i,y,.003+i*.002),(.041,.017,.003),pick([ochre,wine,rose]),r=(0,.06,ran(0,6)),n=16)
for j in range(7):
 x=ran(-.476,-.385);y=ran(.21,.461)
 line([(x+.026*cos(t),y+.026*sin(t),.014+.017*t) for t in [0,.861,1.69,2.54,3.412]],.008,wood,taper=[.006,.59,1,.81,.01])
# A child's pencil drawing. Render the moving stroke front and the sharpened pencil in 3D.
p=pencil(0,0,0,punch)
p.parent=photo
def loop(x,y,w,h,n=19):
 return [(x+w*cos(k*2*pi/n),y+h*sin(k*2*pi/n)) for k in range(n+1)]
tracks=[
 (17,36,loop(-.112,.159,.071,.079)),
 (36,42,[(-.182,.188),(-.189,.235),(-.174,.219),(-.17,.263),(-.156,.236),(-.14,.267),(-.127,.231),(-.099,.26),(-.077,.222),(-.052,.245),(-.045,.179)]),
 (43,48,loop(-.143,.158,.023,.019)),
 (48,49,[(-.12,.158),(-.108,.163),(-.103,.157)]),
 (49,54,loop(-.082,.159,.021,.018)),
 (55,58,[(-.147,.129),(-.121,.134),(-.112,.129),(-.102,.135),(-.075,.127)]),
 (59,63,[(-.132,.114),(-.115,.105),(-.102,.106),(-.088,.116)]),
 (64,69,[(-.115,.08),(-.116,.017),(-.104,-.102),(-.109,-.164)]),
 (70,75,[(-.185,-.312),(-.173,-.314),(-.106,-.16),(-.052,-.296),(-.027,-.296)]),
 (76,80,[(-.11,.024),(-.179,-.018),(-.222,-.111)]),
 (81,87,[(-.113,.03),(-.057,.062),(.004,.066),(.047,.03)]),
 (88,100,[(.011,.23),(-.012,.252),(-.018,.279),(-.002,.286),(.011,.272),(.034,.291),(.054,.273),(.052,.256),(.011,.23)])]
def loc(x,y):return (x,y,.012)
poses=[(1,(-.029,.31,.113)),(14,(-.056,.181,.039))]
for idx,(a,b,pts) in enumerate(tracks):
 if idx==0:
  # add the eyes under the lenses
  for x in [-.143,-.081]:
   eye=oval((x,.16,.012),.005,lead,photo)
   key(eye,41,scale=(0,0,0));key(eye,45,scale=(.0042,.005,.0019))
 stroke=line([loc(*q) for q in pts],.0042 if idx<11 else .005,lead,photo,[ran(.76,1.21) for v in pts],res=3)
 for f,k in [(a,0),(b,1)]:
  stroke.data.bevel_factor_end=k;stroke.data.keyframe_insert(data_path='bevel_factor_end',frame=f)
 arr=np.array(pts)
 for f in range(a,b+1):
  u=(f-a)/(b-a)*(len(arr)-1);j=min(int(u),len(arr)-2)
  v=arr[j]+(arr[j+1]-arr[j])*(u-j);poses.append((f,loc(*v)))
poses.extend([(108,(.17,.22,.145)),(118,(.367,.157,.076)),(134,(.351,.048,.031)),(144,(.351,.048,.031)),(145,(-.322,-.38,.036)),(281,(-.322,-.38,.036))])
for f,pt in poses:key(p,f,location=pt,rotation_euler=(.556+cos(f*.121)*.06,.924+sin(f*.11)*.094,-.026) if f<118 else (1.57,.04,.119 if f<145 else .56))
# Soft lamp pool and skylight
lamp((-.53,.12,1.579),(0,0,.01),34,'ffda9b',.731,shadow=True)
lamp((.841,.653,.86),(.078,.13,.008),12,'9ac4ff',.651,shadow=True)
lamp((-.039,-1.247,1.076),(0,-.4,0),10,'ffc881',.59)
for f in range(1,282):
 if f<=30:
  u=(f-1)/30;eye=(.232-.28*u,-.466+.12*u,.497+.029*u);t=(-.089,.141,.025);mm=72;ap=5
 elif f<=92:
  u=(f-31)/62;eye=(-.263+.192*u,-.229-.065*u,.603+u*.137);t=(-.079+.053*u,.198-.221*u,.019);mm=73-16*u;ap=6.3
 elif f<=144:
  u=(f-93)/52;eye=(.081-.156*u,-.235+.134*u,.991+.487*u);t=(.011,.093-.139*u,.014);mm=63+8*u;ap=7
 elif f<197:
  u=(f-145)/52;eye=(.055+.362*u,-.866+.127*u,.789+.437*u);t=(.277,-.313-.097*u,.033);mm=72-10*u;ap=6
 else:
  u=(f-197)/84;eye=(.014+.102*u,-.518+.415*u,1.897+.629*u);t=(.057,-.033-.042*u,.021);mm=52+3*u;ap=10
 v=V(t)-V(eye);front=v.normalized()
 right=front.cross(V((0,1,0))).normalized();up=right.cross(front)
 from mathutils import Matrix
 q=Matrix([right,up,-front]).transposed().to_euler()
 q.rotate_axis('Z',deg((-4+u*7 if f<145 else 4-u*4)))
 key(cam,f,location=eye,rotation_euler=q)
 key(lens,f,lens=mm)
 key(lens.dof,f,aperture_fstop=ap,focus_distance=v.length)
for f,label in [(1,'Pencil'),(31,'Drawing Papa'),(93,'2007'),(145,'Wedding print'),(197,'Two photographs')]:s.timeline_markers.new(label,frame=f)
s.render.resolution_percentage=100;s.eevee.taa_render_samples=6
bpy.context.preferences.filepaths.save_version=0
s.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Albums.blend'),compress=True)
if os.getenv('PROOFS'):exec(open('lens.py').read())
