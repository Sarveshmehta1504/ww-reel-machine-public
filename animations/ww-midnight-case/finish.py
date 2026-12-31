from pathlib import Path
import cv2,numpy as np,math,subprocess as sp,json,sys,time
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
cv2.setNumThreads(2)
caps=json.load(open('caps.json'))

def stamp(v):
 n=round(v*1000)
 return '00:%02d:%02d,%03d'%(n//60000,n//1000%60,n%1000)
Path('Web-Wizard-2027.srt').write_text(''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n' for i,(a,b,t) in enumerate(caps)))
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
 for n,(x,y,t0) in enumerate([(270,330,110.24),(879,487,111.44),(582,232,112.81),(145,536,114.04)]):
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
 v=cv2.convertScaleAbs(v,alpha=1.045,beta=-5)
 if f>=2646:
  z=np.zeros_like(v);fireworks(t,z);v=cv2.add(v,z)
 im=Image.fromarray(cv2.cvtColor(v,cv2.COLOR_BGR2RGB))
 im.paste((4,12,23),(0,0,w,h),endshade if f>=2646 else shade)
 d=ImageDraw.Draw(im)
 if f>=2646:
  brand(im,770,1270)
  return im
 def title(t1,t2='',tone='#ffcf33'):
  h=191 if t2 else 112
  d.rounded_rectangle((104,119,976,119+h),radius=14,fill='#10131a')
  d.text((540,177),t1,font=font(58),fill='white',anchor='mm')
  if t2:d.text((540,258),t2,font=font(54),fill=tone,anchor='mm')
 if f<83:
  d.rounded_rectangle((83,99,997,303),radius=16,fill='#fffdf1')
  d.text((540,155),'4,000 GRAHAK',font=font(69),fill='#171419',anchor='mm')
  d.text((540,241),'GAYAB KAISE HUE?',font=font(64),fill='#ae1c14',anchor='mm')
 elif 9.26<=t<13.55 or 16.95<=t<19.55:
  title('10,000 CLICKS','6,000 VISITS' if t>=11.52 else 'KITNE VISITS?', '#71f3ba' if t>=11.52 else '#ffc423')
 elif 24.5<=t<31.88:title(f'{t-24.5:.1f} sec')
 elif 33.74<=t<34.5:title('2 CLICKS','0 VISITS','#ff8f71')
 elif 36.25<=t<39.96:title('1 CUSTOMER','2 CLICKS   /   0 VISITS','#ffcf33')
 elif 53.62<=t<57.86:title('24 MB VIDEO','AUTO-PLAY ON')
 elif 62.38<=t<63.53:title('CUSTOMER KA SAFAR')
 elif 65.55<=t<69.62:title(f'{t-65.5:.1f} sec')
 elif 78.14<=t<80.03:title('CLICK VS VISIT')
 elif 91.61<=t<95.6:title('PHOTO FIRST','VIDEO ON PLAY','#71f3ba')
 elif 104.45<=t<106:title('CASE CLOSED')
 for a,b,line in caps:
  if a<=t<b:
   words=line.split();sz=60
   while font(sz).getlength(line)>915:sz-=1
   face=font(sz);x=540-face.getlength(line)/2
   y=1590 if any(a1<=t<b1 for a1,b1 in [(24.1,25.45),(33.2,34.46),(65.45,67.39),(96.78,98.82),(101.17,102.1)]) else 1510 if f<83 else 1425
   pos=min(len(words)-1,int((t-a)/(b-a)*len(words)))
   for i,wrd in enumerate(words):
    if wrd.startswith('₹'):
     d.text((x,y-3),'₹',font=rupee(sz),anchor='lm',fill='#ffdb28' if i==pos else 'white',stroke_width=7,stroke_fill='#100f13')
     x+=rupee(sz).getlength('₹')+3;wrd=wrd[1:]
    d.text((x,y),wrd,font=face,anchor='lm',fill='#ffdb28' if i==pos else 'white',stroke_width=6,stroke_fill='#100f13')
    x+=face.getlength(wrd+' ')
   break
 return im
if __name__=='__main__':
 cmd='ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -i mix.wav -c:v libx264 -crf 16 -threads 4 -preset veryfast -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 224k -movflags +faststart The-Missing-4000.mp4'
 proc=sp.Popen(cmd.split(),stdin=sp.PIPE)
 for f in range(1,2761):
  path=Path(f'frames/{f:04}.jpg')
  while not path.exists() or path.stat().st_size<5000 or time.time()-path.stat().st_mtime<2:
   if not path.exists() and 'Blender quit' in Path('render.log').read_text():raise RuntimeError(path)
   time.sleep(2)
  src=cv2.imread(str(path))
  im=final(src,f)
  if f==2717:im.save('Web-Wizard-2027-Cover.jpg',quality=98)
  proc.stdin.write(im.tobytes())
  if f%48==1:print(f,flush=True)
 proc.stdin.close();assert proc.wait()==0
