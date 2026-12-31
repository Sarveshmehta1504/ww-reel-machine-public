from pathlib import Path
import cv2,numpy as np,math,subprocess as sp,json,sys,time
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
cv2.setNumThreads(2)
caps=json.load(open('caps.json'))

def stamp(v):
 n=round(v*1000)
 return '00:00:%02d,%03d'%(n//1000,n%1000)
Path('Case-Closed.srt').write_text(''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n' for i,(a,b,t) in enumerate(caps)))
master=Image.open('tm_logo.png').convert('RGBA')
mark=master.crop(master.getbbox())
@lru_cache(None)
def font(size):
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Black.ttf',size)
@lru_cache(None)
def rupee(sz):
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf',sz)
@lru_cache(None)
def logo(w):
 return mark.resize((w,round(w*mark.height/mark.width)),Image.Resampling.LANCZOS)
def brand(im,w,y):
 m=logo(w);im.paste(m,((1080-w)//2,y-m.height//2),m)
def fireworks(t,img):
 for n,(x,y,t0) in enumerate([(270,330,28.88),(879,487,30.24),(582,232,31.68),(145,536,33.08)]):
  u=t-t0
  if not 0<u<1.8:continue
  rng=np.random.default_rng(n+33)
  for j in range(118):
   ang=rng.random()*6.28;r=rng.uniform(128,360);dur=rng.uniform(.73,1.82)
   if u>dur:continue
   def pt(v):return int(x+math.cos(ang)*r*(1-math.exp(-2.8*v))),int(y+math.sin(ang)*r*(1-math.exp(-2.8*v))+v*v*83)
   k=(1-u/dur)**.8
   cv2.line(img,pt(max(0,u-.17)),pt(u),(int(k*58),int(k*(142+j%68)),int(k*255)),3,cv2.LINE_AA)
   cv2.circle(img,pt(u),4,(int(k*255),int(k*239),int(k*201)),-1)
h,w=1920,1080
yy,xx=np.ogrid[-1:1:1920j,-1:1:1080j]
mask0=np.uint8(np.clip(255*(.12*xx**2+.14*yy**2+.43*np.maximum(0,(yy-.2)/.8)**1.4+.67*np.maximum(0,(-yy-.46)/.54)),0,244))
shade=Image.fromarray(mask0)
endshade=Image.fromarray(np.uint8(np.clip(255*(.13*xx**2+.1*yy**2+.7*np.clip((yy-.07)/.31,0,1)),0,225)))
def final(src,f):
 t=(f-1)/24
 v=cv2.resize(src,(1080,1920),interpolation=cv2.INTER_CUBIC)
 v=cv2.convertScaleAbs(v,alpha=1.065,beta=-7)
 if f>=693:
  z=np.zeros_like(v);fireworks(t,z);v=cv2.add(v,z)
 im=Image.fromarray(cv2.cvtColor(v,cv2.COLOR_BGR2RGB))
 im.paste((4,12,23),(0,0,w,h),endshade if f>=693 else shade)
 d=ImageDraw.Draw(im)
 if f>=693:
  brand(im,770,1270)
  return im
 if f<73:
  d.rounded_rectangle((58,66,1022,225),radius=20,fill='#fffdf0')
  label='50,000 KA ORDER GAYAB?'
  x=560-font(56).getlength(label)/2
  d.text((x-3,144),'₹',font=rupee(58),fill='#1a1013',anchor='rm',stroke_width=1)
  d.text((x,146),label,font=font(56),fill='#1a1013',anchor='lm')
  d.rounded_rectangle((272,1519,808,1676),radius=28,fill='#081423')
  brand(im,455,1597)
 else:
  d.rounded_rectangle((265,79,815,241),radius=28,fill='#081423')
  brand(im,465,160)
 if 3<=t<4:
  d.rounded_rectangle((140,290,940,468),radius=10,fill='#0a161c')
  d.text((540,343),'31 DECEMBER',font=font(58),fill='white',anchor='mm')
  d.text((540,420),'11:59 PM',font=font(62),fill='#ffd031',anchor='mm')
 if 27.59<t<28.834:
  d.rounded_rectangle((295,1174,785,1290),radius=8,fill='#aa1826')
  d.text((540,1232),'CASE CLOSED',font=font(55),fill='white',anchor='mm')
 for a,b,line in caps:
  if a<=t<b:
   words=line.split();sz=68
   while font(sz).getlength(line)>915:sz-=1
   face=font(sz);x=540-face.getlength(line)/2
   y=1400 if f<73 else 1450
   pos=min(len(words)-1,int((t-a)/(b-a)*len(words)))
   for i,wrd in enumerate(words):
    if wrd.startswith('₹'):
     d.text((x,y-3),'₹',font=rupee(sz),anchor='lm',fill='#ffdb28' if i==pos else 'white',stroke_width=7,stroke_fill='#100f13')
     x+=rupee(sz).getlength('₹')+3;wrd=wrd[1:]
    d.text((x,y),wrd,font=face,anchor='lm',fill='#ffdb28' if i==pos else 'white',stroke_width=8,stroke_fill='#100f13')
    x+=face.getlength(wrd+' ')
   break
 return im
if __name__=='__main__':
 if 'test' in sys.argv:
  for i in [35,85,121,173,225,391,563,603,665,755]:
   final(cv2.imread(f'test{i}.jpg'),i).resize((270,480)).save(f'proof{i}.jpg',quality=95)
  quit()
 cmd='ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -i mix.wav -c:v libx264 -crf 16 -threads 4 -preset veryfast -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 224k -movflags +faststart Web-Wizard-2027-Blender.mp4'
 proc=sp.Popen(cmd.split(),stdin=sp.PIPE)
 for f in range(1,829,2):
  path=Path(f'frames/{f:04}.jpg')
  while not path.exists() or path.stat().st_size<5000 or time.time()-path.stat().st_mtime<2:
   if not path.exists() and 'Blender quit' in Path('render.log').read_text():raise RuntimeError(path)
   time.sleep(2)
  src=cv2.imread(str(path))
  for k in [f,f+1]:
   im=final(src,k)
   if k==773:im.save('Web-Wizard-2027-Cover.jpg',quality=98)
   proc.stdin.write(im.tobytes())
  if f%48==1:print(f,flush=True)
 proc.stdin.close();assert proc.wait()==0
