from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2,math
from functools import lru_cache
from pathlib import Path
F='/System/Library/Fonts/Supplemental/'
def font(name,n):return ImageFont.truetype(F+name+'.ttf',n)
ink='#10172E';milk='#fff3ce';gold='#ffc330';red='#d43818'
def slant(im,shear=.19,angle=3):
 w,h=im.size
 im=im.transform((int(w+h*shear),h),Image.Transform.AFFINE,(1,shear,-h*shear,0,1,0),Image.Resampling.BICUBIC)
 im=im.rotate(angle,Image.Resampling.BICUBIC,expand=1)
 return im.crop(im.getbbox())
def logo():
 im=Image.new('RGBA',(1750,650));d=ImageDraw.Draw(im)
 def line(x,y,t,ft,col,sw=0,c=ink):
  d.text((x,y),t,font=ft,fill=col,anchor='mm',stroke_width=sw,stroke_fill=c)
 big=font('Impact',344);sm=font('Arial Black',114)
 for x in (-1,1):
  for j in range(3):
   u=868+x*(198+j*35);v=105+j*28
   d.polygon([(u,v),(u+x*(294-j*64),v-1),(u+x*(257-j*64),v+8),(u,v+17)],gold,outline=ink,width=2)
 for j in range(25,0,-3):line(880,382+j,'WHISKER',big,ink,28)
 for j in range(24,0,-2):line(880,382+j,'WHISKER',big,red,13,ink)
 line(880,382,'WHISKER',big,gold,9)
 # The ivory face gets a thin golden lower bevel.
 line(880,374,'WHISKER',big,milk,1,milk)
 line(880,136,'BY A',sm,red,11)
 line(880,128,'BY A',sm,gold,9)
 return slant(im,.17,4)
def tag(i):
 txt,num,accent=[('MONSOON','07','#36e3d6'),('MIRCHI','21','#ff542f')][i]
 im=Image.new('RGBA',(1310,322));d=ImageDraw.Draw(im)
 ft=font('DIN Condensed Bold',214);nf=font('Impact',185)
 w=d.textlength(txt,font=ft)+376
 d.polygon([(20,65),(w+50,65),(w-3,277),(20,277)],ink)
 d.rectangle((15,41,284,275),ink);d.rectangle((22,48,278,269),accent)
 d.text((147,155),num,anchor='mm',fill=ink,font=nf)
 d.text((321,177),txt,anchor='lm',fill=milk,font=ft)
 for j in range(3):d.polygon([(w+71+j*38,65),(w+95+j*38,65),(w+47+j*38,262),(w+21+j*38,262)],accent)
 d.rectangle((287,259,w,276),accent)
 return slant(im,.15,1)
a,b,c=tag(0),tag(1),logo()
def place(f,wide):
 if 28<=f<52 or 52<=f<76:
  i=int(f>=52);dt=f-(28+24*i);g=min(1,(dt+1)/5,(24-dt)/4)
  w=(641 if not i else 515)*(.887 if wide else 1)
  x=(350 if not i else 1564) if wide else 519
  return (b if i else a),w,x+(-1 if not i else 1)*872*(1-g)**3,839 if wide else 1350
 if f>=329:
  k=min(1,(f-328)/8)
  w=(758 if wide else 872)*(1+.075*math.sin(k*math.pi)-(1-k)**3*.62)
  return c,w,456 if wide else 523,522 if wide else 391
def comp(pic,f,wide):
 cfg=place(f,wide)
 if cfg:
  art,w,x,y=cfg;w=int(w);h=int(w*art.height/art.width)
  bgr=np.asarray(art.resize((w,h),Image.Resampling.LANCZOS))
  x,y=round(x-w/2),round(y-h/2)
  H,W=pic.shape[:2]
  dx,dy=max(x,0),max(y,0);ex,ey=min(x+w,W),min(y+h,H)
  if dx>=ex or dy>=ey:return pic
  q=bgr[dy-y:ey-y,dx-x:ex-x];r=q[:,:,3:4].astype(np.float32)/255
  pic[dy:ey,dx:ex]=q[:,:,2::-1]*r+pic[dy:ey,dx:ex]*(1-r)
 return pic
def get(f,wide):
 src=Path('wide' if wide else 'frames')/('%03d.jpg'%f)
 pic=cv2.imread(str(src))
 if pic is None:raise RuntimeError(str(src))
 return comp(cv2.resize(pic,(1920,1080) if wide else (1080,1920),interpolation=cv2.INTER_AREA),f,wide)
if __name__=='__main__':
 for wide in [0,1]:
  for f in (35,64,347):
   if f==347 and wide and not Path('wide/347.jpg').exists():continue
   cv2.imwrite(f'proof/card{wide}-{f}.jpg',cv2.resize(get(f,wide),None,fx=.5,fy=.5,interpolation=3),[1,94])
