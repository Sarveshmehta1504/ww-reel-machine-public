from carriage import cabin
from captions import subs
import cv2 as c,numpy as n,subprocess as sp,os,sys
from math import *
from PIL import Image,ImageFont,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H=1920,1080
c.setNumThreads(3)
arts=[]
for name in 'ab':
 a=c.imread(name+'.png')
 for y in (0,470):
  for x in (0,836):arts.append(a[y+6:y+464,x+6:x+830].copy())
logo=Image.open('../../clients/web-wizard/brand/tm_logo.png').convert('RGBA')
logo=logo.crop(logo.getbbox())
def mark(w):return logo.resize((w,round(w*logo.height/logo.width)),Image.Resampling.LANCZOS)
def patch(img,p,x,y,alpha=1):
 h,w=p.shape[:2];dst=img[y:y+h,x:x+w]
 m=p[:,:,3:4].astype('float32')*(alpha/255)
 dst[:]=dst*(1-m)+p[:,:,2::-1]*m
def card():
 a=Image.new('RGBA',(1400,680));d=ImageDraw.Draw(a)
 d.text((700,110),'H A P P Y   N E W   Y E A R',font=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',64),fill='#fff0ce',anchor='mm')
 d.text((700,303),'2027',font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Baskerville.ttc',325),fill='#ffda94',anchor='mm')
 for x in [420,725]:d.line((x,477,x+255,477),'#dea356',3)
 d.polygon([(700,466),(711,477),(700,488),(689,477)],'#ffe4a2')
 a.alpha_composite(mark(552),(424,530))
 return n.array(a)
title=card();bug=n.array(mark(263))
rng=n.random.default_rng(27)
snow=rng.random((240,4));paper=rng.random((32,5))
def smooth(u):
 u=min(1,max(0,u));return u*u*(3-2*u)
def jet(im,x,y,s,angle,bank):
 b=sin(bank);q=cos(bank)
 def point(l,h,z):
  r=h*b+z*q
  return round(x+s*(l*cos(angle)-r*sin(angle))),round(y+s*(l*sin(angle)+r*cos(angle)))
 tip=point(.65,0,0);mid=point(-.45,0,0);base=point(-.42,0,.19)
 for edge,col in [(base,(110,148,195)),(point(-.59,-.49,-.05),(190,219,255)),(point(-.59,.49,-.05),(230,249,255))]:
  pts=n.int32([tip,mid,edge]);c.fillConvexPoly(im,pts,col,c.LINE_AA);c.polylines(im,[pts],True,(68,64,103),max(1,int(s/140)),c.LINE_AA)
def train(a,t):
 def rail(x):return int(n.interp(x,[0,96,180,300,440,590,740,824],[445,387,360,341,325,310,291,276]))
 x0=int(175+(t-18)*69)
 for j in range(8):
  x=x0-j*48
  if x<0:continue
  y=rail(x);z=rail(x-46)
  c.fillConvexPoly(a,n.int32([[x,y],[x-46,z],[x-46,z-15],[x,y-15]]),(61,32,33))
  c.line(a,(x-46,z-15),(x,y-15),(115,89,94),2)
  for i in range(5):c.rectangle(a,(x-8*i-8,rail(x-8*i)-11),(x-8*i-4,rail(x-8*i)-6),(96,187,255),-1)
 c.circle(a,(x0,rail(x0)-6),3,(180,246,255),-1)
 for j in range(27):
  f=(j/27+t*.62)%1
  x=int(x0-10-155*f);y=int(rail(x0)-16-56*f+4*sin(f*26+t*3));r=int(3+17*f)
  if x<r or x>=a.shape[1]+r:continue
  roi=a[y-r:y+r,x-r:x+r];layer=roi.copy();c.circle(layer,(r,r),r,(238,220,229),-1,c.LINE_AA);c.addWeighted(layer,.43*(1-f),roi,.57+.43*f,0,roi)
cuts=[0,3.6,5.82,8.12,11.4,13.65,17.2,19.95,28]
moves=[(1.06,.51,.49,1.42,.59,.36),(1.34,.53,.49,1.04,.5,.5),(1.37,.38,.49,1.02,.5,.5),(1.04,.5,.5,1.33,.61,.5),(1.26,.49,.53,1.04,.5,.5),(1.05,.5,.5,1.28,.49,.4),(1.24,.41,.49,1.03,.5,.5),(1.21,.45,.56,1.01,.5,.5)]
def frame(t):
 k=n.searchsorted(cuts,t,side='right')-1;dt=t-cuts[k];u=dt/(cuts[k+1]-cuts[k])
 z,x,y,Z,X,Y=moves[k];f=.42*u+.58*smooth(u);z+=(Z-z)*f;x+=(X-x)*f;y+=(Y-y)*f
 a=arts[k].copy()
 if k==7:train(a,t)
 shake=11*exp(-dt*4) if k in [1,2] else 0
 scale=z*W/814
 im=c.warpAffine(a,n.float32([[scale,0,W/2-x*824*scale+shake*sin(50*t)],[0,scale,H/2-y*458*scale+shake*cos(46*t)]]),(W,H),borderMode=c.BORDER_REPLICATE)
 layer=im.copy()
 for i,(p,q,r,b) in enumerate(snow[:220 if k<6 else 60]):
  h=(q*1150+t*(60+225*r))%1150-30;w=(p*2100-t*(80+190*r)+38*sin(b*9+t*2))%2100-80
  c.circle(layer,(int(w),int(h)),int(1+6*r**5),(255,249,243),-1,c.LINE_AA)
 c.addWeighted(layer,.48,im,.52,0,im)
 if 5.6<t<8.23:
  for p,q,r,b,m in paper:
   v=t-5.6-m*.58
   if v<0:continue
   x=1310+v*(p*2200-1620);y=871-v*(800+q*1550)+540*v*v
   pts=c.boxPoints(((x,y),(float(65+175*r),float(8+abs(110*r*sin(v*6+b*9)))),float(v*230+b*360))).astype('int32')
   c.fillConvexPoly(im,pts,(175+49*b,196+40*b,230+24*b),c.LINE_AA)
   c.polylines(im,[pts],True,(124,105,109),2,c.LINE_AA)
 if 15.04<=t<17.2:
  im=cabin(arts[7],t-15.04)
 if k==6:
  jet(im,1300+dt*287,237-72*sin(dt*2),190-40*dt,-.16*cos(dt*2),.7+dt*2)
 if k==7 and dt<3.6:
  jet(im,-280+dt*770,520-65*dt+106*sin(dt*2.1),405-93*dt,.29*cos(dt*2.1)-.1,dt*2.6+.5)
 flash=max(0,1-abs(t-5.82)*5,1-abs(t-19.95)*4)
 if flash:c.convertScaleAbs(im,im,1,flash*132)
 fade=smooth((t-22.2)/1.25)
 if fade:c.addWeighted(im,1-.79*fade,n.full_like(im,(37,15,10)),.79*fade,0,im)
 for start,end,sub in subs:
  if start<=t<end:patch(im,sub,180,897)
 if fade==0:
  c.rectangle(im,(52,48),(357,145),(36,20,18),-1)
  patch(im,bug,73,65)
 if fade:patch(im,title,260,round(170+50*(1-fade)),fade)
 if fade:
  for j in range(68):
   phase=t*2.4+j*11
   px=int(960+900*sin(j*176.5));py=int((j*173-41*t)%1080)
   if abs(px-960)<465:continue
   r=int((2+2*sin(phase))*fade)
   if r:
    for dx,dy in [(r,0),(0,r*2)]:c.line(im,(px-dx,py-dy),(px+dx,py+dy),(138,197,245),1,c.LINE_AA)
 return im
if __name__=='__main__':
 if 'proof' in sys.argv:
  c.imwrite('board.jpg',n.vstack([n.hstack([c.resize(frame(t),(480,270),interpolation=c.INTER_AREA) for t in row]) for row in [[0,4],[5,6.7],[10,13],[15.25,18],[20.5,25]]]))
 else:
  p=sp.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 24 -i - -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p scene.mp4'.split(),stdin=sp.PIPE)
  for i in range(672):
   if i%72==0: print(i,flush=True)
   p.stdin.write(frame(i/24).tobytes())
  p.stdin.close();assert p.wait()==0
