from pathlib import Path
import cv2,numpy as np,math,subprocess as sp,json,sys,time
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
cv2.setNumThreads(2)
caps=json.load(open('caps.json'))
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
 for n,(x,y,t0) in enumerate([(270,330,61.48),(879,487,62.68),(582,232,64.00),(145,536,65.49)]):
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
from caption import cues
def final(src,f):
 t=(f-1)/24
 v=cv2.resize(src,(1080,1920),interpolation=cv2.INTER_CUBIC)
 end=f>=1474 or 1249<=f<=1264
 if end or 1366<=f<=1473:
  z=np.zeros_like(v);fireworks(t if t>=61.37 else t+9.64 if t<53 else t+4.63,z);v=cv2.add(v,z)
 im=Image.fromarray(cv2.cvtColor(v,cv2.COLOR_BGR2RGB));im.paste((4,10,29),(0,0,w,h),endshade if end else shade)
 d=ImageDraw.Draw(im)
 if end:
  if f>=1474:brand(im,770,1378)
  return im
 def msg(line,y=212,sz=55,c='#ffdf91',fill='#08182a'):
  ft=font(sz)
  while ft.getlength(line)>875:sz-=1;ft=font(sz)
  a=ft.getlength(line)/2+36
  if fill:d.rounded_rectangle((540-a,y-sz*.93,540+a,y+sz*.93),radius=22,fill=fill)
  d.text((540,y),line,anchor='mm',font=ft,fill=c,stroke_width=0 if fill else 6,stroke_fill=fill or '#141123')
 if t<2.6:
  msg('4,000 VISITS GAYAB?',221,84,'#ffdd85')
  msg('NEW YEAR SALE',337,44,'white',None)
 elif t<4.79:
  msg('10,000 CLICKS',162,56,'white')
  msg('6,000 VISITS',283,59,'#ffcf6b')
 elif 7.46<t<9.94:msg('31 DEC   /   11:59 PM',181,46)
 elif 13.62<t<15.28:msg('TAP  01',166,45)
 elif 15.28<=t<16.3:msg('TAP  02',166,45)
 elif 16.3<=t<19.61:
  msg('2 CLICKS    /    0 VISITS',169,50)
  msg('Stop aa gaya. Page nahi.' if t>=18.46 else 'Abhi bhi loading…',1487,56,'white',None)
 elif 29.42<=t<31.935:
  msg('25 MB    /    AUTO-PLAY',175,51)
  msg('12 SEC',1666,54,'white')
 elif 31.99<t<34.39:msg('CLICK AAYA, VISIT NAHI',182,53)
 elif 37.82<t<40.63:msg('NEW YEAR PLAN',178,52)
 elif 40.69<=t<46.83:
  y=191 if t<42.62 else 359
  d.rounded_rectangle((145,y-101,935,y+101),radius=26,fill='#071321');brand(im,658,y)
 elif 49.916<=t<52:msg('11:59:'+('57' if t<50.75 else '58' if t<51.42 else '59'),166,49)
 elif 53.6<t<55:msg('01 JAN 2027    /    12:00 AM',164,48)
 for a,b,l in cues:
  if a<=t<b:
   y=1668 if 12.94<=t<15 or 29.42<t<31.94 or 49.91<t<52 or 53.58<t<55 else 1466
   if 29.42<=t<31.94:y=1476
   ft=font(60);z=60
   while ft.getlength(l)>921:z-=1;ft=font(z)
   n=int((t-a)/(b-a)*len(l.split()));x=540-ft.getlength(l)/2
   for j,word in enumerate(l.split()):
    d.text((x,y),word,font=ft,anchor='lm',fill='#ffdb65' if j==n else 'white',stroke_width=7,stroke_fill='#0b1019')
    x+=ft.getlength(word+' ')
   break
 return im
if __name__=='__main__':
 cmd='ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -i mix.wav -c:v libx264 -crf 16 -threads 4 -preset veryfast -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 224k -movflags +faststart First-Order-2027.mp4'
 proc=sp.Popen(cmd.split(),stdin=sp.PIPE)
 for f in range(1,1609):
  path=Path(f'frames/{f:04}.jpg')
  while not path.exists() or path.stat().st_size<5000 or time.time()-path.stat().st_mtime<1:
   if not path.exists() and 'Blender quit' in Path('render.log').read_text():raise RuntimeError(path)
   time.sleep(1)
  im=final(cv2.imread(str(path)),f)
  if f==1526:im.save('Web-Wizard-2027-Cover.jpg',quality=98)
  proc.stdin.write(im.tobytes())
  if f%48==1:print(f,flush=True)
 proc.stdin.close();assert proc.wait()==0
