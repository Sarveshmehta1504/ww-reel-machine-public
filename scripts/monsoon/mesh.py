from run import *
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import struct,random,json,functools
random.seed(12)
rng=random.Random(15)
# Material numbers: 0 diffuse, 1 paint, 2 glass, 3 metal, 4 tyre, 5 lamp, 6 road,
# 7 atlas, 8 building, 9 wet curb, 10 start lights, 11 carbon, 12 track signage, 13 tail lights
carbon='101522';black='060912';slate='303740';silver='9ca8b4';amber='ffad39';white='e5f7ff';red='ff1520';blue='41d7ff'
colors=['ff500a','009ed9','c3c9ca'];nums=['07','39','11'];accent=['ffe29e','ebff4e','fb2248']
def atlas():
 out=Image.new('RGB',(2048,2048),'#08101a')
 def label(i,name,fg='ffffff',bg='0a1220',typ='DIN Condensed Bold',pad=28):
  tmp=Image.new('RGB',(2200,380),'#'+bg);d=ImageDraw.Draw(tmp);font=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+typ+'.ttf',240)
  d.text((25,2),name,font=font,anchor='lt',fill='#'+fg,stroke_width=2,stroke_fill='#'+fg)
  mask=Image.new('RGB',tmp.size,'#'+bg)
  from PIL import ImageChops
  pic=tmp.crop(ImageChops.difference(tmp,mask).getbbox()).resize((512-2*pad,256-2*pad),Image.Resampling.LANCZOS)
  x=i%4*512;y=i//4*256;out.paste('#'+bg,(x,y,x+512,y+256));out.paste(pic,(x+pad,y+pad))
 for j,n in enumerate(nums):
  label(j,n,'0a0e18','fff9eb','Arial Black',21)
  label(j+4,['KESTREL','NAMI','ARGENT'][j],accent[j])
 for j,t in enumerate(['MONSOON   GP','APEX','MUMBAI','NIGHT   SERIES','150','100','50','FINISH','START','»»»','‹‹‹','SPLIT   02','H A R B O U R','GT   /   01','PIT  LANE','VOLT','SECTOR   3','LAST  TURN','BRIDGE  01','RACE   CONTROL']):
  bright=j in (1,4,5,6,9,10,15,17)
  label(j+8,t,'10111a' if bright else 'fff6d9','ff7d22' if bright else '121c2a')
 out.save('Atlas.png');Path('cache/atlas.bin').write_bytes(out.convert('RGBA').tobytes())
@functools.lru_cache(None)
def rgb(c):return tuple(k/255 for k in bytes.fromhex(c))
names=[];verts=[];faces=[];off=0;tf=np.eye(4)
def add(p,n,idx,col,k,uv=None):
 global off
 p=np.asarray(p).reshape(-1,3);v=np.zeros((len(p),12),'f');v[:,:3]=p@tf[:3,:3].T+tf[:3,3];v[:,3:6]=np.asarray(n).reshape(-1,3)@tf[:3,:3].T;v[:,6:9]=rgb(col);v[:,9]=k
 if uv is not None:v[:,10:]=uv
 verts.append(v);faces.append(np.asarray(idx).reshape(-1,3)+off);off+=len(v)
def flush(name,group=0,where=-1):
 global off
 v=np.concatenate(verts);f=np.concatenate(faces).astype('I')
 i=len(names);names.append((name,group,where,len(v),len(f)))
 with open('cache/%03d.bin'%i,'wb') as fp:v.tofile(fp);f.tofile(fp)
 off=0;verts.clear();faces.clear()
def quad(a,b,c,d,col,k=0,tag=None):
 n=np.cross(np.subtract(b,a),np.subtract(d,a));n=n/max(np.linalg.norm(n),.000001)
 uv=None
 if tag is not None:uv=(np.array([[.006,.99],[.994,.99],[.994,.01],[.006,.01]])+[tag%4,tag//4])/[4,8]
 add([a,b,c,d],n,[[0,1,2],[0,2,3]],col,k,uv)
axes=np.eye(3)
cube=[];cn=[];ci=[]
for i in range(3):
 for a in [-1,1]:
  n=axes[i]*a;r=axes[(i+1)%3];u=axes[(i+2)%3]*a
  ci.extend(np.array([[0,1,2],[0,2,3]])+len(cube));cn.extend([n]*4);cube.extend([n-r-u,n+r-u,n+r+u,n-r+u])
cube=np.array(cube)/2;cn=np.array(cn)
def box(p,size,c,k=0,R=None):
 x=cube*size;n=cn
 if R is not None:x=x@R.T;n=n@R.T
 add(x+p,n,ci,c,k)
def grid(p,c,k=1):
 p=np.array(p);r,l,_=p.shape
 n=np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0));n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),.00000001)
 ar=np.arange(r*l).reshape(r,l)[:-1,:-1].ravel()[:,None,None]+np.array([[0,1,l+1],[0,l+1,l]])
 add(p,n,ar,c,k)
def pipe(a,b,r,c,k=3,n=8,rb=None):
 a,b=np.array(a),np.array(b);v=b-a;v=v/np.linalg.norm(v);x=np.cross(v,[0,0,1] if abs(v[2])<.9 else [0,1,0]);x/=np.linalg.norm(x);y=np.cross(v,x)
 theta=np.linspace(0,2*np.pi,n+1)[:,None];u=x*np.cos(theta)+y*np.sin(theta)
 grid([a+r*u,b+(r if rb is None else rb)*u],c,k)
def panel(pos,right,up,tag,k=12):
 p=np.array(pos);r=np.array(right)*.5;u=np.array(up)*.5
 quad(p-r-u,p+r-u,p+r+u,p-r+u,white,k,tag)
def wheel(i):
 a=np.linspace(0,2*np.pi,65)
 def lathe(profile,c,k):
  grid([np.stack([np.full_like(a,x),r*np.cos(a),r*np.sin(a)],1) for x,r in profile],c,k)
 lathe([(-.158,.23),(-.167,.305),(-.155,.342),(-.136,.355),(.136,.355),(.157,.343),(.169,.31),(.16,.252)],'191b20',4)
 for j in range(5):lathe([(-.103+.05*j,.356),(-.094+.05*j,.356)],black,4)
 for side in [-1,1]:
  def ring(p,c,k):lathe([(side*x,r) for x,r in p],c,k)
  ring([(.155,.248),(.17,.252),(.169,.267),(.145,.266),(.09,.25),(.094,.02)],'323740',3)
  ring([(.17,.25),(.17,.259)],accent[i],1)
  ring([(.123,.211),(.12,.214),(.12,.011)],'89867d',3)
  ring([(.17,.057),(.193,.051),(.193,0)],'bd7737',3)
  ring([(.17,.314),(.17,.318)],'666970',4)
  for j in range(12):
   b=j*np.pi/6;R=mat([0,0,0],0,b,0)[:3,:3]
   box((side*.149,.147*cos(b),.147*sin(b)),(.039,.226,.022),'49505c',3,R)
   for r in [.157,.188]:
    box((side*.124,r*cos(b+.24),r*sin(b+.24)),(.004,.011,.012),black,0,R)
   if j%3!=1:
    box((side*.17,.29*cos(b),.29*sin(b)),(.002,.014,.074),'bfa468',0,R)
def build(i):
 global tf
 c=colors[i];ac=accent[i]
 # swept body panels; the wheel cut line is a semi-circle
 Y=np.unique(np.r_[np.linspace(-2.34,2.34,125),[z+.401*cos(j*np.pi/32) for z in [-1.44,1.44] for j in range(33)]])
 def interp(*p):return CubicSpline(p[::2],p[1::2],bc_type='natural')
 width=interp(-2.34,.946,-1.55,1.06,-.3,.984,.54,.965,1.46,1.045,2,.992,2.34,.875)
 top=interp(-2.34,.734,-1.73,.794,-.92,.787,.08,.725,.92,.712,1.42,.617,1.97,.536,2.34,.465)
 def shell(y,u):
  bulge=math.exp(-((abs(y)-1.45)/.63)**2)
  return [u*width(y),y,float(top(y))-.056*u*u+(.061+.207*bulge*(.52 if y<0 else 1))*math.exp(-((abs(u)-.807)/.166)**2)]
 grid([[shell(y,u) for u in np.linspace(-1,1,45)] for y in Y],c)
 for a in [-1,1]:
  rows=[]
  for y in Y:
   w=width(y);h=shell(y,a)[2];d=abs(abs(y)-1.44);low=.139
   if d<=.402:low=.356+math.sqrt(max(0,.403**2-d**2))
   elif d<.44:low=.139+.217*((.44-d)/.038)
   h=max(h,low+.017)
   rows.append([(a*w,y,h),(a*(w+.012),y,.82*h+.18*low),(a*(w-.004),y,low+.07*(h-low)),(a*(w-.028),y,low),(a*(w-.16),y,low-.004)])
  grid(rows,c)
  for y in [-1.44,1.44]:
   grid([[(a*(width(y+r*cos(u))+.012),y+r*cos(u),.356+r*sin(u)) for u in np.linspace(0,np.pi,48)] for r in [.379,.403]],black,11)
   pipe((a*.67,y,.355),(a*.878,y,.355),.37,black,0,40)
  box((a*.974,0,.124),(.155,2.05,.126),carbon,11)
  box((a*1.055,0,.123),(.012,2.02,.031),ac,1)
  for j in range(3):
   y=-.85+.079*j
   box((a*1.036,y,.456),(.035,.042,.41),black,11,mat([0]*3,0,-.26)[:3,:3])
  panel((a*1.01,.17,.467),(0,a*.648,0),(0,0,.394),i,7)
  panel((a*1.012,.17,.227),(0,a*.756,0),(0,0,.079),i+4,7)
  pipe((a*.76,.684,.77),(a*1.065,.668,.899),.024,carbon)
  box((a*1.092,.646,.916),(.193,.127,.089),c,1)
  box((a*1.09,.577,.917),(.17,.008,.056),silver,2)
 # Canopy and glass
 ys=np.linspace(-1.8,1.254,49)
 zz=interp(-1.8,.774,-1.12,1.025,-.65,1.201,-.14,1.244,.22,1.207,.72,1.026,1.254,.68)
 def dome(y,u):
  h=max(.001,zz(y)-.712)
  return (u*(.813-.144*h*u**2),y,.714+h*(1-.083*u**2-.92*u**8))
 grid([[dome(y,u) for u in np.linspace(-1,1,39)] for y in ys],'122331',2)
 def cap(y,u):x,yy,z=dome(y,u);return x*1.006,yy,z+.009
 grid([[cap(y,u) for u in np.linspace(-.69,.69,31)]for y in np.linspace(-.859,.256,21)],carbon,11)
 for a in [-1,1]:
  for edge in [0,1]:
   grid([[cap(y,a*(u+(.1*max(y-.3,0) if edge==1 else 0))) for u in np.linspace(.635,.703,6)]for y in np.linspace(-1.72,1.22,32)],c)
  grid([[cap(y,a*u) for u in np.linspace(.61,1,13)]for y in np.linspace(-1.7,-.81,18)],c)
  for y in [.23,-.59]:
   grid([[cap(y+dy+a*0,a*u) for u in np.linspace(.659,1,15)] for dy in [0,.051]],carbon,11)
  for y in [-1.69,-1.57,-1.45,-1.33,-1.21,-1.09]:
   box((0,y,zz(y)+.027),(.936,.049,.021),carbon,11)
  pipe((a*.27,1.097,.774),(a*.012,.458,1.153),.008,black,11)
 # graphics down the spine
 for y1,y2 in [(1.255,2.339),(-2.339,-1.819)]:
  for u,v,m in [(-.159,.159,carbon),(-.094,-.067,ac),(.17,.195,ac)]:
   grid([[np.add(shell(y,z),(0,0,.009 if m==ac else .004)) for z in np.linspace(u,v,5)] for y in np.linspace(y1,y2,32)],m,1)
 for a in [-1,1]:
  for u,v,m in [(.395,.503,carbon),(.523,.542,ac)]:
   grid([[np.add(shell(y,a*(z-.16*(y-1.3))),(0,0,.009)) for z in np.linspace(u,v,7)]for y in np.linspace(1.28,2.33,20)],m,1)
  for u in [.215,.32]:
   pipe((a*u,-2.39,.518),(a*u,-2.423,.518),.016,silver,3,12,.005)
  for x in [.351,.39,.429]:
   yy=1.494
   pipe((a*x,yy,shell(yy,x)[2]+.023),(a*(x-.046),yy+.289,shell(yy+.289,x-.046)[2]+.023),.014,carbon,11,6)
  for j in range(4):
   box((a*1.04,-.899+j*.086,.201),(.032,.039,.13),ac,1,mat([0]*3,0,-.26)[:3,:3])
 panel((0,-.284,1.265),(.652,0,0),(0,.577,0),i,7)
 # nose, ducts and lamp blades
 for y in [2.338,-2.338]:
  grid([[np.add(shell(y,u),[0,0,.001]) for u in np.linspace(-1,1,45)],[(u*width(y),y,.12) for u in np.linspace(-1,1,45)]],c)
 box((0,0,.21),(1.52,4.54,.25),carbon,11)
 box((0,2.182,.109),(1.903,.457,.064),carbon,11)
 box((0,2.409,.116),(1.81,.009,.017),ac,1)
 box((0,2.35,.27),(1.02,.031,.25),black,11)
 for j in range(-11,12):box((j*.043,2.372,.269),(.009,.009,.217),'343940',3)
 panel((0,2.381,.298),(-.57,0,0),(0,0,.107),i+4,7)
 for a in [-1,1]:
  box((a*.7,2.357,.27),(.299,.07,.197),black,11)
  for j in range(3):box((a*.699,2.398,.2+.064*j),(.292,.027,.013),slate,3)
  def lamp(u,v,h):
   y=2.334-.12*v-.28*u*v-.05*u
   x=.496+u*.438+v*.062
   return np.add(shell(y,a*x),(0,.003,h))
  def patch(u0,u1,v0,v1,h,col,k):
   grid([[lamp(u,v,h) for u in np.linspace(u0,u1,17)]for v in np.linspace(v0,v1,8)],col,k)
  patch(0,1,0,1,.014,black,11)
  for d in [.143,.54]:
   patch(.055,.962,d,d+.129,.024,'b8e9ff' if i!=1 else 'fff0ad',5)
  patch(.901,.966,.21,.916,.029,amber,5)
  box((a*.69,2.344,.424),(.369,.019,.042),black,11)
  box((a*.69,2.357,.424),(.324,.012,.015),white,5)
  for z in [.183,.235]:box((a*.959,2.094,z),(.132,.386,.02),carbon,11)
  for j in range(4):
   y=1.17+.083*j
   box((a*.814,y,shell(y,.81)[2]+.009),(.232,.044,.012),carbon,11)
 # diffuser, centre exhausts, spoiler
 box((0,-2.361,.458),(1.86,.065,.471),carbon,11)
 box((0,-2.396,.591),(1.81,.018,.024),red,13)
 for a in [-1,1]:
  for z in [.49,.535]:box((a*.661,-2.397,z),(.46,.018,.021),red,13)
  pipe((a*.265,-2.38,.304),(a*.265,-2.48,.303),.079,silver,3,24)
  pipe((a*.265,-2.39,.304),(a*.265,-2.49,.303),.064,black,0,24)
  box((a*.517,-2.091,.903),(.044,.149,.41),carbon,3,mat([0]*3,0,.32)[:3,:3])
  box((a*1.046,-2.18,1.1),(.034,.475,.196),c,1)
  box((a*1.066,-2.19,1.13),(.009,.434,.034),ac,1)
 for x in np.arange(-.84,.86,.168):box((x,-2.236,.148),(.031,.452,.188),black,11)
 panel((0,-2.401,.45),(.357,0,0),(0,0,.161),i,7)
 box((0,-2.182,1.104),(2.102,.374,.061),carbon,11,mat([0]*3,0,-.11)[:3,:3])
 box((0,-2.368,1.143),(2.108,.024,.033),ac,1)
 panel((0,-2.19,1.148),(1.501,0,0),(0,.258,-.029),i+4,7)
 pipe((.189,-.627,1.198),(.189,-.745,1.565),.006,carbon)
 flush('GT '+nums[i]+' | coachwork',1+5*i)
 for j in range(4):wheel(i);flush('GT '+nums[i]+' | wheel '+str(j+1),2+5*i+j)
def circuit():
 global tf
 def span(d,x,w,h,z,c,k=0,delta=0):
  p=[road(d,x-w/2,z),road(d,x+w/2,z),road(d+h,x+w/2,z+delta),road(d+h,x-w/2,z+delta)]
  quad(*p,c,k)
 def gantry(d,tag,light=False):
  global tf
  tf=track(d)
  for a in [-7.48,7.48]:
   for b in [-.46,.46]:box((a,b,3),(.22,.21,6.6),slate,3)
   for z in range(6):pipe((a,-.46,z),(a,.46,z+1),.05,silver)
  for b in [-.49,.49]:
   box((0,b,6.22),(15.27,.18,1.64),black,11)
   box((0,b,7.11),(15.32,.12,.071),amber,5)
   for a in [-1,1]:
    panel((a*5.84,b*1.21,6.21),(-a*0+(-3.25 if b>0 else 3.25),0,0),(0,0,1.28),9)
   panel((0,b*1.215,6.22),(-8.14 if b>0 else 8.14,0,0),(0,0,1.39),tag)
  for a in [-5,0,5]:box((a,0,5.413),(3,.52,.04),white,5)
  if light:
   box((0,0,4.995),(4.6,.38,.916),black,11)
   for j in range(5):
    for rr in [.351,.292]:
     pipe(((j-2)*.84,-.165,5),((j-2)*.84,-.26,5),rr,slate,3,32,.001)
    pipe(((j-2)*.84,-.26,5),((j-2)*.84,-.29,5),.287,red,10,40,.001)
  tf=np.eye(4)
 for s in range(-240,2000,40):
  isl=(530<=s<=708 or 901<s<1010);city=(s<305 or 475<s<860 or s>1140)
  stand=(s in (-40,0,40,1240,1560,1600,1640,1680))
  for d in range(s,s+40,4):
   span(d,0,18,4,0,'394355',6)
   for a in [-1,1]:
    span(d,a*5.82,.122,4,.009,white,9)
    span(d,a*6.32,.77,4,.016,red if d%8==0 else white,9)
    span(d,a*2.34,.069,1.7,.008,'e5dfc5',9)
    p=road(d,a*7.04,0);q=road(d+4,a*7.04,0)
    quad(p,q,q+[0,0,1.03],p+[0,0,1.03],'768095',0)
    tf=track(d+2)
    box((a*7.31,0,1.065),(.57,4.19,.103),slate,3)
    if d%8==0 or stand:
     box((a*6.94,0,.556),(.085,3.87,.802),black,11)
     panel((a*6.883,0,.553),(0,-a*3.8,0),(0,0,.727),[8,9,10,23,11,11][(d//4)%6])
    box((a*7.02,0,1.105),(.044,4.033,.042),amber if a<0 else blue,5)
    box((a*7.42,0,1.896),(.077,.093,1.85),silver,3)
    for z in [1.41,1.85,2.28,2.72]:box((a*7.42,0,z),(.023,4.12,.025),slate,3)
    if isl:
     box((a*7.81,0,3.7),(.27,4.1,7.3),'2a3343')
     box((a*7.56,0,3.5),(.254,.71,7.2),slate,3)
     box((a*7.47,0,3.22),(.1,3.8,.242),amber if a==1 else blue,5)
    if d%20==0:
     pipe((a*7.67,0,0),(a*7.67,0,7.31),.107,slate,3,9,.073)
     pipe((a*7.67,0,7.24),(a*4.32,0,7.84),.066,silver)
     box((a*4.49,0,7.77),(1.46,.56,.15),slate)
     box((a*4.49,0,7.677),(1.363,.49,.057),'ffe2a7' if a==1 else 'b6e6ff',5)
     if not isl:
      box((a*7.4,0,4.05),(.083,1.48,2.7),black)
      panel((a*7.34,0,4.05),(0,-a*1.37,0),(0,0,2.43),9 if a==1 else 23)
    if stand:
     for row in range(4):
      x=a*(8.4+row*1.04);z=1.11+row*.61
      box((x,0,z/2),(1.1,4,z),slate)
      for m in range(5):
       dx=m*.8-1.63+rng.uniform(-.119,.12);h=z+rng.uniform(.74,1.09)
       shirt=rng.choice([amber,slate,white,'1ebcb9','c03938',carbon,'8a4f83']);skin=rng.choice(['914f36','c17f54','8c594b','e0a27f'])
       pipe((x,dx,h-.73),(x,dx,h),.196,shirt,0,6,.241)
       pipe((x,dx,h),(x,dx,h+.302),.121,skin,0,7,.145)
       box((x,dx,h+.286),(.3,.25,.12),carbon)
       for b in [-1,1]:
        pipe((x,dx+.19*b,h-.083),(x-.33*a,dx+.33*b,h+rng.uniform(-.25,.48)),.059,skin,14,5)
       if rng.random()<.16:box((x-.32*a,dx,h+.1),(.08,.12,.076),white,5)
    tf=np.eye(4)
   tf=track(d+2)
   if isl:
    box((0,0,7.93),(16.1,4.2,.36),slate)
    box((0,0,7.38),(15,.57,.29),black)
    for a in [-1,1]:box((a*3.95,0,7.206),(5.1,.189,.05),white if d%12 else amber,5)
   if stand:
    for a in [-1,1]:
     box((a*12.43,0,4),(.16,.18,8),slate)
     box((a*10.52,0,8.2),(5.85,4,.221),'16202b')
     box((a*7.7,0,8.13),(.19,3.91,.178),amber,5)
   tf=np.eye(4)
  for a in [-1,1]:
   for m in range(4 if city else 2):
    tf=track(s+rng.uniform(0,40))
    x=a*(rng.uniform(18,41) if city else rng.uniform(40,65))
    w=rng.uniform(7.2,14.3);l=rng.uniform(9,15.7);h=rng.uniform(10,54)
    if abs(s-1240)<125 and a>0:x=17;w=7.2;h=11
    box((x,0,h/2),(w,l,h),rng.choice(['263142','20293c','303b48','383b49']),8)
    for u in [-.405,-.24,.24,.405]:
     box((x+w*u,0,h/2),(.146,l+.17,h),slate,3)
     box((x,l*u,h/2),(w+.18,.14,h),slate,3)
    for b in range(3,int(h),4):box((x,0,b),(w+.12,l+.12,.126),slate,3)
    box((x,0,h+.57),(w*.75,l*.69,1.6),slate)
    for z in [h-.54,h*.56]:
     box((x,0,z),(w+.23,l+.21,.155),silver,3)
     if m%2:box((x,0,z+.12),(w+.19,l+.19,.065),rng.choice([red,amber,blue]),5)
    pipe((x,0,h),(x,0,h+4),.061,silver)
    box((x,0,h+4),(.19,.19,.31),red,5)
    if m==0:
     panel((x-a*(w*.5+.023),0,7.7),(0,-a*8,0),(0,0,3.64),rng.choice([8,9,10,11,23]))
   if not city and not isl:
    tf=track(s+20)
    box((a*10.1,0,6),(.78,.851,13),'858891')
    for o in [-14,-10,-6,6,10,14]:pipe((a*10,0,12.21),(a*8.83,o,1),.051,white)
    box((0,0,12.6),(21,.75,.59),slate)
    box((0,0,12.26),(19.5,.13,.12),blue,5)
  tf=np.eye(4)
  flush('Sector '+str(s),0,s+20)
 gantry(19,16,True)
 for s,j in [(96,26),(267,8),(467,10),(544,19),(716,11),(868,8),(1012,24),(1165,25),(1345,9),(1530,8),(finish+25,15),(1698,10)]:gantry(s,j)
 for d in [0,5.8,11.6]:
  x=1.8 if d==5.8 else -1.8
  span(d+2.56,x,2.71,.17,.023,white,9)
  for a in [-1,1]:span(d+1.4,x+a*1.297,.115,1.28,.024,white,9)
 for j in range(3):
  tf=track(1089+j*50)
  for a in [-1,1]:
   box((a*6.93,0,2.8),(.15,.112,3.99),slate)
   panel((a*6.43,-.11,3.62),(1.56,0,0),(0,0,.867),12+j)
 tf=np.eye(4)
 for j in range(26):
  for k in range(3):span(finish-.681+.454*k,(j-12.5)*.454,.455,.456,.026,white if (j+k)%2==0 else '090b12',9)
 flush('Gates and finish stripe',0,-1)
def bake():
 # model matrices keyed on every frame; the same tables supply the native scene and Metal passes
 allframes=[]
 for f in range(N):
  t=f/fps;m,F,D=camera(f);s=S(t);ms=[np.eye(4)]
  for j in range(3):
   a=car(t,j);rock=sin(t*38+j)*.0016*min(speed(t)/28,1)
   b=a@mat((0,0,rock),0,float(speed.derivative()(t))*.00092,sin(t*1.53+j)*.006)
   ms.append(b)
   curv=(spline(s+2)[2]-spline(s-2)[2])*.72
   for z in range(4):
    x=.887*(1 if z%2 else -1);y=1.44*(1 if z>1 else -1)
    ms.append(a@mat((x,y,.355),curv if y>0 else 0,-(s+float(gap[j](t)))/.355))
  allframes.append(np.concatenate([[F,D,s,t],m.T.ravel(),np.transpose(ms,(0,2,1)).ravel()]))
 np.array(allframes,'f').tofile('cache/poses.bin')
 Path('cache/shots').write_text(' '.join(map(str,starts)))
 Path("cache/markers.json").write_text(json.dumps([(a,b[1]) for a,b in zip(starts,cut)]))
if __name__=='__main__':
 atlas()
 for i in range(3):build(i)
 circuit();print('geometry',sum(n[3] for n in names),flush=True)
 Path('cache/meshes.json').write_text(json.dumps(names))
 Path('cache/list').write_text('\n'.join(' '.join(map(str,n[1:])) for n in names))
 bake()
