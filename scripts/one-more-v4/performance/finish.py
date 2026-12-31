from edit import cuts
from grade import *
from render import path
from lines import lines
import subprocess as sp,sys,os
os.chdir(Path(__file__).resolve().parent)
names=['One-More-V4','One-More-V4-Clean','One-More-V4-No-VO']
starts=[.132,2.435,5.21,7.69,10.783,13.983,16.159,18.56,20.611,22.934,26.021,28.543,31.78,33.256,35.106,37.55,40.31,42.431,45.19,46.859]
ends=[2.396,4.67,6.94,9.81,13.38,15.92,18.06,19.85,22.89,25.57,28.4,31.34,32.78,34.73,37.04,38.42,42.26,44.28,46.71,49.68]
def stamp(t):return '00:00:%02d,%03d'%divmod(round(t*1000),1000)
def subtitles():
 for j,l in enumerate(['hi','en']):
  Path(names[0]+'.'+l+'.srt').write_text('\n'.join(str(i+1)+'\n'+stamp(a)+' --> '+stamp(b)+'\n'+lines[i][2+j]+'\n' for i,(a,b) in enumerate(zip(starts,ends))),encoding='utf-8')
@lru_cache(None)
def caption4(txt):
 ft=font('Arial Bold.ttf',53)
 def width(t):return ft.getlength(t)
 words=txt.split()
 options=[(' '.join(words[:n]),' '.join(words[n:])) for n in range(1,len(words))]
 lines0=[txt] if width(txt)<860 else min(options,key=lambda p:max(map(width,p)))
 assert max(map(width,lines0))<885
 def marks(d,shadow):
  for j,t in enumerate(lines0):
   center(d,493,85+(j-.5*(len(lines0)-1))*68,t,ft,shadow or silver,6 if shadow else 2)
 return underlay((986,172),marks,6)
@lru_cache(None)
def years(year):
 def marks(d,shadow):
  center(d,208,48,year,font('Baskerville.ttc',72),shadow or cream,4 if shadow else 0)
  for k in [-1,1]:
   d.line((208+k*100,48,208+k*159,48),fill=shadow or amber,width=2)
 return underlay((416,112),marks,7)
@lru_cache(None)
def title4():
 def marks(d,shadow):
  center(d,206,81,'One More',font('Baskerville.ttc',84),shadow or cream,5 if shadow else 0)
  center(d,206,148,'E K   A U R',font('Arial Bold.ttf',25),shadow or cream,4 if shadow else 0)
 return underlay((412,194),marks,8)
def finish(raw,source,t,local):
 if source=='V' and (28<local<51 or 88<local<365):v=local
 else:v=0
 z=grade(raw,v)
 if source=='M':
  # Shift the studio flashback toward warm print stock.
  lut=np.stack([np.interp(np.arange(256),[0,41,105,172,255],q) for q in [[10,44,100,160,241],[4,42,104,175,254],[7,48,115,182,255]]],axis=1).astype('uint8').reshape(256,1,3)
  z=cv2.LUT(z,lut)
  z=cv2.addWeighted(z,.934,cv2.cvtColor(cv2.cvtColor(z,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR),.066,0)
 if source=='V' and (27<=local<=52 or 262<=local<278):z=focus_overlay(z,local)
 for n,strength in [(26,.67),(120,.68),(480,.84),(625,.48),(1064,.89)]:
  if abs(t-n)<=4:
   a=strength*math.exp(-.5*((t-n)/1.24)**2)
   z=cv2.addWeighted(z,1-a,np.full_like(z,(217,243,255)),a,0)
 if 124<=t<173 or 653<=t<=685:
  start,end,lab=(124,172,'2007') if t<173 else (653,685,'2026')
  paste(z,years(lab),331,271,min(1,(t-start)/6,(end-t)/5))
 if t>=1120:
  paste(z,title4(),592,386,min(1,(t-1120)/12))
 if t>1194:z=cv2.convertScaleAbs(z,alpha=1-.87*((t-1194)/6)**2)
 if t==996:cv2.imwrite('Cover.jpg',cover(z),[1,98])
 pic=z.copy()
 for j,(a,b) in enumerate(zip(starts,ends)):
  if a<=(t-.5)/24<=b:
   card=caption4(lines[j][3])
   paste(pic,card,27,1306 if t<1117 else 1353)
   break
 return pic,z
def schedule():
 for t,n,src,f,title in cuts():
  for j in range(n):
   index=f+j
   yield t+j,src,index
def file_at(kind,t):
 return Path('conform',kind,'%04d.jpg'%t)
def prepare(allow_missing=False):
 for k in ['film','clean']:Path('conform',k).mkdir(parents=True,exist_ok=True)
 stamp=max(Path(f).stat().st_mtime for f in ['grade.py','finish.py','lines.py'])
 made=0;prev=None
 for t,src,i in schedule():
  p=path(src,i);targets=[file_at(k,t) for k in ['film','clean']]
  if not p.exists() or p.stat().st_size<12000:
   if allow_missing:continue
   raise Exception(p)
  if all(v.exists() and v.stat().st_mtime>max(stamp,p.stat().st_mtime) for v in targets):continue
  if p!=prev:
   if not p.read_bytes().endswith(b'\xff\xd9') and allow_missing:continue
   raw=cv2.imread(str(p));prev=p
  if raw is None:raise Exception(str(p))
  for dst,frame in zip(targets,finish(raw,src,t,i)):
   tmp=dst.with_suffix('.work.jpg')
   assert cv2.imwrite(str(tmp),frame,[1,98])
   os.replace(tmp,dst)
  made+=1
  if made%100==0:print('Graded',made,flush=True)
 print(made,'new frames prepared',flush=True)
af='volume=-2.2dB,aresample=192000,alimiter=limit=0.74:attack=5:release=65:level=false:latency=true,aresample=48000'
def encode():
 for idx,name in enumerate(names):
  temp=name+'.work.mp4';file=name+'.mp4'
  audio='Score-FX.wav' if idx==2 else 'Hindi.wav'
  if idx==2 or '--remix' in sys.argv:
   v=['-i',names[1]+'.mp4' if idx==2 else file,'-i',audio,'-map','0:v','-map','1:a','-c:v','copy']
  else:
   v=['-framerate','24','-start_number','1','-i','conform/'+['film','clean'][idx]+'/%04d.jpg','-i',audio,'-vf','scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','6','-preset','fast','-crf','16','-maxrate','24M','-bufsize','48M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
  sp.run(['ffmpeg','-v','error','-y',*v,'-af',af,'-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=One More | Ek Aur','-metadata','comment=R13 | V4 | The red pencil',temp],check=True)
  os.replace(temp,file)
  print(file,flush=True)
if __name__=='__main__':
 subtitles()
 if '--remix' not in sys.argv:prepare('--cache' in sys.argv)
 if '--cache' not in sys.argv:encode()
