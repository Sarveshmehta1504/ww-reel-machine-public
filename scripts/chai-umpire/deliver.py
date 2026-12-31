"""Conform Blender frames once, then encode both versions."""
import os,sys,time,subprocess as sp
from pathlib import Path
import cv2
from grade import source,typography,subtitle,lines
os.chdir(Path(__file__).resolve().parent)
def srt(t):
 m=round(1000*t);return '00:00:%02d,%03d'%(m//1000,m%1000)
def with_callout(frame,f):
 if 254<=f<=267:
  from grade import Image,ImageDraw,words,font,overlay,ivory,ink,verm,yellow
  art=Image.new('RGBA',(630,192))
  d=ImageDraw.Draw(art)
  d.polygon([(32,0),(630,0),(600,192),(0,192)],ink)
  d.polygon([(44,10),(614,10),(588,171),(13,171)],verm)
  d.polygon([(13,171),(588,171),(584,180),(11,180)],yellow)
  words(d,310,92,'OUT!',font('Impact',154),ivory)
  overlay(frame,art,565,1406,398)
  return frame
 return subtitle(frame,f)
def prepare(f):
 src=Path('frames/%04d.jpg'%f)
 if not src.exists():raise FileNotFoundError(src)
 outputs=[Path('timing/'+name+'/%04d.jpg'%f) for name in ['main','clean']]
 date=max(src.stat().st_mtime,Path('grade.py').stat().st_mtime)
 if 254<=f<=267:date=max(date,Path(__file__).stat().st_mtime)
 if all(x.exists() and x.stat().st_mtime>date for x in outputs):return
 z=source(f)
 if f in (136,138,259,287):
  cv2.imwrite('proof/poster-%d.jpg'%f,typography(z.copy(),f,True),[1,98])
 if f==136:cv2.imwrite('Cover.jpg',typography(z.copy(),f,True),[1,98])
 panel=typography(z,f)
 for out,img in [(outputs[0],with_callout(panel.copy(),f)),(outputs[1],panel)]:
  temp=out.with_suffix('.partial.jpg')
  if not cv2.imwrite(str(temp),img,[1,99]):raise RuntimeError(temp)
  os.replace(temp,out)
def process():
 for folder in ('main','clean'):Path('timing/'+folder).mkdir(parents=True,exist_ok=True)
 for f in range(1,301):
  if '--cache' in sys.argv and not Path('frames/%04d.jpg'%(f+1)).exists():continue
  prepare(f)
  if f%25==0:print('Grade',f,flush=True)
 if '--cache' in sys.argv:return
 Path('Third-Umpire.en.srt').write_text('\n'.join(f'{j}\n{srt((a-1)/24)} --> {srt(b/24)}\n{label}\n' for j,(a,b,label) in enumerate(lines,1)))
 for folder,sound,title in [('main','mix','Third-Umpire'),('clean','international','Third-Umpire-International')]:
  sp.run(['ffmpeg','-v','error','-y','-framerate','24','-start_number','1','-i','timing/'+folder+'/%04d.jpg','-i',sound+'.wav','-vf','scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','5','-preset','fast','-crf','15','-maxrate','28M','-bufsize','48M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=Third Umpire','-metadata','comment=R13 | A Blender short',title+'.tmp.mp4'],check=True)
  os.replace(title+'.tmp.mp4',title+'.mp4')
  print(title,'encoded',flush=True)
 sp.run([sys.executable,'verify.py'],check=True)
if __name__=='__main__':process()
