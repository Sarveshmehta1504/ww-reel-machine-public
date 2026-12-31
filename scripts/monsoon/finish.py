from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from pathlib import Path
from lines import lines
import numpy as np,cv2,sys,json,subprocess as sp,time,os
cv2.setNumThreads(1)
W,H=1080,1920
def font(n,s):return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+n+'.ttf',s)
def din(s):return font('DIN Condensed Bold',s)
def bold(s):return font('Arial Bold',s)
ivory='#fff8e7';orange='#ff651a';navy='#070e1d'
brand=Image.open('../../clients/web-wizard/brand/tm_logo.png').convert('RGBA')
brand=brand.crop(brand.getbbox())
timed=json.load(open('timed.json'))
def label(im,xy,t,f,c=ivory,anchor='mm',outline=0):
 ImageDraw.Draw(im).text(xy,t,font=f,anchor=anchor,fill=c,stroke_fill='#060d14',stroke_width=outline)
def logo(im,y,w):
 pic=brand.resize((w,round(w*brand.height/brand.width)),Image.Resampling.LANCZOS)
 im.alpha_composite(pic,((im.width-w)//2,y))
def bytes4(im):return cv2.cvtColor(np.asarray(im),cv2.COLOR_RGBA2BGRA)
def put(pic,tile,x=0,y=0,opacity=1):
 h,w=tile.shape[:2];roi=pic[y:y+h,x:x+w]
 u=tile[:,:,3:4].astype('f')*(opacity/255)
 roi[:]=roi+(tile[:,:,:3].astype('f')-roi)*u
def dark(im,start,end,up=False,strength=.78):
 a=np.arange(start,end);u=np.linspace(0,1,len(a)) if up else np.linspace(1,0,len(a))
 im[start:end]=im[start:end]*(1-u[:,None,None]**1.4*strength)
def wedge(im,x,y,w,h,c):
 d=ImageDraw.Draw(im);dx=int(h*.198);d.polygon([(x+dx,y),(x+w+dx,y),(x+w,y+h),(x,y+h)],c)
def title():
 im=Image.new('RGBA',(980,244))
 a=Image.new('RGBA',(900,213))
 f=font('Impact',218)
 label(a,(0,8),'LAST',f,ivory,'lt')
 w=round(f.getlength('LAST'))
 label(a,(w+24,8),'TURN',f,orange,'lt')
 a=a.crop(a.getbbox());a=a.resize((869,180),Image.Resampling.LANCZOS)
 a=a.transform((918,180),Image.Transform.AFFINE,(1,.195,-38,0,1,0),Image.Resampling.BICUBIC)
 im.alpha_composite(a,(31,36))
 return im
@lru_cache(None)
def card(kind):
 im=Image.new('RGBA',(1080,720))
 if kind=='cover':
  logo(im,138,296);label(im,(540,284),'M O N S O O N    G P     /     M U M B A I',bold(27))
  im.alpha_composite(title(),(50,288))
  for j in range(3):wedge(im,457+j*55,548,43,12,orange)
 if kind=='end':
  label(im,(540,205),'M O N S O O N    G P      /      M U M B A I',bold(25))
  im.alpha_composite(title(),(50,225));logo(im,487,298)
 if kind=='grid':
  wedge(im,70,192,84,40,orange);label(im,(116,214),'GT',bold(27),navy)
  label(im,(177,216),'MUMBAI',din(54),ivory,'lm')
  label(im,(75,265),'M O N S O O N    G P',bold(21),ivory,'lm')
 if kind in ('P1','P2','P3'):
  wedge(im,68,203,90,61,orange);label(im,(120,239),'07',din(56),navy)
  wedge(im,163,203,115,61,navy);label(im,(225,239),kind,din(54))
  wedge(im,283,203,7,61,orange)
 return bytes4(im)
@lru_cache(None)
def cap(n):
 im=Image.new('RGBA',(1080,216))
 text=timed[n][3];f=bold(51)
 sections=[text] if f.getlength(text)<820 else ['One car left.','Number eleven. Again.']
 for j,line in enumerate(sections):label(im,(540,107+(2*j+1-len(sections))*31),line,f,'#ffffff',outline=5)
 shadow=im.getchannel('A').filter(ImageFilter.GaussianBlur(8))
 base=Image.new('RGBA',im.size,(0,0,0,0));base.putalpha(shadow);base.alpha_composite(im)
 return bytes4(base)
def timecode(s):
 return '00:00:%02d,%03d'%divmod(round(s*1000),1000)
def subs():
 for j,l in enumerate(('hi','en')):
  Path('Last-Turn.'+l+'.srt').write_text(''.join(str(i+1)+'\n'+timecode(row[0])+' --> '+timecode(row[1])+'\n'+row[2+j]+'\n\n' for i,row in enumerate(timed)))
def read(f):
 p=Path('frames/%04d.jpg'%f)
 for _ in range(420):
  if p.exists():break
  time.sleep(1)
 src=cv2.imread(str(p))
 assert src is not None and src.shape==(2880,1620,3),str(p)
 return cv2.resize(src,(W,H),interpolation=cv2.INTER_AREA)
def cover(f=220):
 src=cv2.imread('cache/hero.jpg') if Path('cache/hero.jpg').exists() else read(f);dark(src,0,858,strength=.85);put(src,card('cover'))
 return src
def frame(f,pic):
 t=f/24
 for a,b,key in [(0,2.47,'grid'),(2.75,3.82,'P3'),(17.15,19.0,'P2'),(39.13,40.99,'P1'),(42.24,43.52,'P2'),(43.72,45.63,'P1'),(45.67,48,'end')]:
  if a<=t<b:
   alpha=min(1,(t-a)*6 if a else 1,(b-t)*7 if b<48 else 1)
   if key in ('grid','end'):dark(pic,0,800,strength=.79*alpha)
   put(pic,card(key) if key=='end' else card(key)[:300,:500],0,0,alpha)
 out=pic
 for j,(a,b,_,__) in enumerate(timed):
  if a<=t<=b:
   out=pic.copy();put(out,cap(j),0,1244,min(1,(t-a)*22,(b-t)*23));break
 if t>47.67:
  u=(48-t)/.33;out=cv2.convertScaleAbs(out,alpha=u);pic=cv2.convertScaleAbs(pic,alpha=u)
 return out,pic
def mux(file):
 return sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-video_size','1080x1920','-framerate','24','-i','-','-i','Mix.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','h264_videotoolbox','-profile:v','high','-b:v','22500k','-g','24','-c:a','aac','-b:a','256k','-movflags','+faststart',file],stdin=sp.PIPE)
def finish():
 subs()
 cv2.imwrite('Cover.jpg',cover(),[1,98])
 names=['Last-Turn','Last-Turn-Clean'];pipes=[mux(n+'.part.mp4') for n in names]
 for f in range(1152):
  pair=frame(f,read(f))
  for proc,im in zip(pipes,pair):proc.stdin.write(im.data)
  if f%48==0:print(f,flush=True)
 for proc,n in zip(pipes,names):
  proc.stdin.close();assert proc.wait()==0
  os.replace(n+'.part.mp4',n+'.mp4')
 sp.run(['ffmpeg','-v','error','-y','-i','Last-Turn-Clean.mp4','-i','International.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','Last-Turn-Engines.mp4'],check=True)
if __name__=='__main__':
 if 'preview' in sys.argv:
  samples=[cover(),frame(8,read(8))[0],frame(76,read(76))[0],frame(1108,read(225))[0]]
  cv2.imwrite('/tmp/mon-type.jpg',np.hstack([cv2.resize(x,(292,519),interpolation=3) for x in samples]))
 else:finish()
