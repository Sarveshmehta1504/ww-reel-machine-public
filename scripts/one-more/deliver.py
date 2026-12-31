"""Grade the native frames, add English translation and finish audio in Rec.709."""
from pathlib import Path
import os,subprocess as sp,sys,time
import cv2,numpy as np
from grade import grade,caption,focus_overlay,lines,cover
os.chdir(Path(__file__).resolve().parent)
for p in ('film','clean'):Path('conform',p).mkdir(exist_ok=True,parents=True)
def stamp(t):
 ms=round(t*1000);return '00:00:%02d,%03d'%divmod(ms,1000)
def prepare(i):
 src=Path('frames/%04d.jpg'%i)
 targets=[Path('conform',d,src.name) for d in ('film','clean')]
 if not src.exists():return False
 if min((p.stat().st_mtime if p.exists() else 0) for p in targets)>max(src.stat().st_mtime,Path('grade.py').stat().st_mtime,Path(__file__).stat().st_mtime):return True
 if not src.read_bytes().endswith(b'\xff\xd9'):return False
 raw=cv2.imread(str(src))
 assert raw.shape==(1920,1080,3)
 frame=grade(raw,i)
 if i==344:cv2.imwrite('Cover.jpg',cover(frame),[1,99])
 z=focus_overlay(frame,i)
 for p,pic in zip(targets,[caption(z.copy(),i),z]):
  tmp=p.with_suffix('.tmp.jpg')
  assert cv2.imwrite(str(tmp),pic,[1,100]);os.replace(tmp,p)
 return True
def finish():
 hi=['तीन सौ शादियाँ।','और पापा की एक भी तस्वीर नहीं।','हमेशा कैमरे के पीछे।','मेरी शादी में भी?','पापा?','आज आप इधर।','बस, एक और।']
 assert len(hi)==len(lines)
 for language,words in [('en',[t for _,_,t in lines]),('hi',hi)]:
  Path('One-More.'+language+'.srt').write_text('\n'.join(f'{n}\n{stamp((a-1)/24)} --> {stamp(b/24)}\n{words[n-1]}\n' for n,(a,b,_) in enumerate(lines,1)),encoding='utf-8')
 for name,folder,wav in [('One-More','film','mix'),('One-More-Clean','clean','mix'),('One-More-International','clean','ambience')]:
  target=Path(name+'.mp4');temp=Path(name+'.tmp.mp4')
  if '--audio-only' in sys.argv:
   v=['-i',str(target),'-i',wav+'.wav','-map','0:v','-map','1:a','-c:v','copy']
  elif folder=='clean' and wav=='ambience':
   v=['-i','One-More-Clean.mp4','-i','ambience.wav','-map','0:v','-map','1:a','-c:v','copy']
  else:
   v=['-framerate','24','-start_number','1','-i','conform/'+folder+'/%04d.jpg','-i',wav+'.wav','-vf','scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','5','-preset','fast','-crf','15','-maxrate','27M','-bufsize','54M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
  sp.run(['ffmpeg','-v','error','-y',*v,'-af','volume=-1.6dB,aresample=192000,alimiter=limit=0.79:attack=5:release=65:level=false:latency=true,aresample=48000','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=One More | Ek Aur','-metadata','comment=R13 Cinema • V3',str(temp)],check=True)
  os.replace(temp,target);print(target,flush=True)
if __name__=='__main__':
 if '--audio-only' in sys.argv:finish();sys.exit()
 for i in range(1,385):
  if not prepare(i) and '--cache' not in sys.argv:raise RuntimeError('Missing frame '+str(i))
  if i%48==0:print('Conform',i,flush=True)
 if '--cache' not in sys.argv:finish()
