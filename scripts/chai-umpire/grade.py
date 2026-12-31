"""R13 post. Light rolloff and broadcast graphics over complete Blender frames."""
import cv2,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from pathlib import Path
cv2.setNumThreads(2)
W,H=1080,1920
x,y=np.meshgrid(np.linspace(-1,1,W,dtype='f'),np.linspace(-1,1,H,dtype='f'))
edges=(1-.108*x**2-.125*y**2-.043*x**2*y**2)[:,:,None]
del x,y
x2,y2=np.meshgrid(np.linspace(-1,1,270,dtype="f"),np.linspace(-1,1,480,dtype="f"))
v=np.arange(256).astype('f')/255
curves=(np.array([np.interp(v,[0,.074,.32,.67,.91,1],q) for q in [[.032,.106,.339,.649,.854,.959],[.019,.083,.31,.659,.93,.991],[.009,.052,.257,.646,.923,.995]]]).T*255).astype('uint8').reshape(256,1,3)
def grade(raw,f):
 frame=cv2.resize(raw,(W,H),interpolation=cv2.INTER_CUBIC)
 # Restrained blue shadows, warm halation on specular highlights
 base=cv2.LUT(frame,curves)
 gray=cv2.cvtColor(base,cv2.COLOR_BGR2GRAY)
 base=cv2.addWeighted(base,.89,cv2.cvtColor(gray,cv2.COLOR_GRAY2BGR),.11,0)
 # Detail held in the midtones and defocused highlights left intact.
 base=cv2.addWeighted(base,1.22,cv2.GaussianBlur(base,(0,0),1.15),-.22,0)
 if 60<=f<=96:
  # Depth haze under the lamps
  falloff=np.exp(-((x2-.06)**2*1.8+(y2+.14)**2*2.7))
  haze=cv2.resize(falloff,(W,H))[:,:,None]
  base=np.clip(base.astype('f')*(1-haze*.09)+haze*np.array([17,15,9],dtype='f'),0,255).astype('uint8')
 
 thumb=cv2.resize(base,(270,480),interpolation=cv2.INTER_AREA).astype('f')
 m=np.maximum(.0,(cv2.cvtColor(thumb,cv2.COLOR_BGR2GRAY)-159)/90)
 bright=thumb*(m*m)[:,:,None]
 bloom=cv2.GaussianBlur(bright,(0,0),4.1)*.123+cv2.GaussianBlur(bright,(0,0),13)*.257
 bloom[:,:,2]*=1.09
 bloom+=cv2.GaussianBlur(bright,(121,3),29,sigmaY=.55)*.057
 bloom=cv2.resize(bloom,(W,H))
 rgb=base.astype('f')*edges
 rgb+=bloom*(1-rgb/255)
 if f in (14,15,201,202):rgb+=np.array([14,23,32])*(1 if f in (14,201) else .36)
 return np.clip(rgb,0,255).astype('uint8')
@lru_cache(None)
def font(name,pt):return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+name+'.ttf',pt)
ink='#091824';ivory='#fff6dc';yellow='#ffc345';verm='#df341a';sky='#5cd5e8'
def words(d,x,y,msg,ft,col,outline=0,bg=ink):
 l,t,r,b=d.textbbox((0,0),msg,font=ft)
 d.text((x-(l+r)/2,y-(t+b)/2),msg,font=ft,fill=col,stroke_width=outline,stroke_fill=bg)
def logo():
 pic=Image.new('RGBA',(1510,563));d=ImageDraw.Draw(pic)
 d.polygon([(140,193),(1386,193),(1312,485),(64,485)],ink)
 d.polygon([(117,480),(1312,480),(1308,493),(92,493)],yellow)
 d.polygon([(413,37),(1132,37),(1089,209),(367,209)],ink)
 d.polygon([(422,49),(1119,49),(1083,190),(385,190)],verm)
 for a in [-1,1]:
  for i in range(3):
   x=753+a*(381+i*26);y=92+i*35
   d.polygon([(x,y),(x+a*(230-i*32),y),(x+a*(176-i*32),y+12),(x,y+17)],yellow)
 words(d,747,117,'T H I R D',font('Arial Black',109),ivory)
 f=font('Impact',302)
 tmp=Image.new('RGBA',(1350,350));draw=ImageDraw.Draw(tmp)
 for j in range(9,0,-1):words(draw,675,165+j,'UMPIRE',f,'#c06125')
 words(draw,675,165,'UMPIRE',f,ivory)
 tmp=tmp.crop(tmp.getbbox()).resize((1112,242),Image.Resampling.LANCZOS)
 tmp=tmp.transform((1175,242),Image.Transform.AFFINE,(1,.20,-53,0,1,0),Image.Resampling.BICUBIC)
 pic.alpha_composite(tmp,(128,220))
 pic=pic.rotate(3,Image.Resampling.BICUBIC,expand=True)
 return pic.crop(pic.getbbox())
def badge():
 pic=Image.new('RGBA',(576,108));d=ImageDraw.Draw(pic)
 d.polygon([(15,4),(573,4),(551,104),(0,104)],ink)
 d.polygon([(334,4),(573,4),(551,104),(312,104)],yellow)
 words(d,166,54,'6  TO  WIN',font('DIN Condensed Bold',76),ivory)
 words(d,443,54,'1  BALL',font('DIN Condensed Bold',69),ink)
 return pic
def label(message):
 img=Image.new('RGBA',(1080,145));d=ImageDraw.Draw(img)
 ft=font('Arial Bold',52)
 words(d,540,75,message,ft,'#121316',4,'#121316')
 words(d,540,70,message,ft,'#fffdf0',2,'#111520')
 return img
def overlay(bgr,art,x,y,w):
 w=int(w);h=int(w*art.height/art.width)
 if w<4:return
 x=round(x-w/2);y=round(y-h/2)
 rgba=np.asarray(art.resize((w,h),Image.Resampling.LANCZOS))
 assert 0<=x<=W-w and 0<=y<=H-h
 a=rgba[:,:,3:].astype('f')/255
 dst=bgr[y:y+h,x:x+w]
 dst[:]=rgba[:,:,2::-1]*a+dst*(1-a)
def smooth(f,a,b):
 u=min(1,max(0,(f-a)/(b-a)));return u*u*(3-2*u)
title=logo();bug=badge()
lines=[(1,49,'Last ball. Six to win.'),(61,92,"That’s a six!"),(111,136,'Chacha, duck!'),(208,245,'Caught in a tea strainer?!'),(254,267,'OUT!')]
subs=[(a,b,label(t)) for a,b,t in lines]
def typography(frame,f,poster=False):
 if f<=58 and not poster:
  w=(406+12*math.sin(f*.47)*max(0,1-f/12))*(1-smooth(f,52,59))
  overlay(frame,bug,521,287,w)
 if f>=267 or poster:
  u=smooth(f,266,273)
  w=(852 if poster else (813+39*math.sin((f-270)*.5)*max(0,1-(f-270)/11))*u)
  overlay(frame,title,525,1261 if not poster else 1422,w)
 return frame
def subtitle(frame,f):
 for a,b,art in subs:
  if a<=f<=b:overlay(frame,art,525,1425,1080-36)
 return frame
def source(f):
 raw=cv2.imread('frames/%04d.jpg'%f)
 if raw is None:raise IOError(f'Missing frame {f}')
 return grade(raw,f)
def still(f):
 pic=typography(source(f),f)
 return subtitle(pic,f)
if __name__=='__main__':
 import sys
 for n in sys.argv[1:]:
  f=int(n);pic=still(f)
  cv2.imwrite('proof/grade-%d.jpg'%f,cv2.resize(pic,(495,880),interpolation=3),[1,95])
