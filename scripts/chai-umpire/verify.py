import os,sys,subprocess as sp,json
from pathlib import Path
import cv2,numpy as np
from preview import mosaic
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,str(Path('.').resolve().parents[1]))
def inspect(file):
 info=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_entries','stream=width,height,r_frame_rate,duration,nb_frames,codec_name,channels,sample_rate',file]))
 v,a=info['streams']
 assert v['codec_name']=='h264' and a['codec_name']=='aac' and int(a['sample_rate'])==48000
 assert (v['width'],v['height'],int(v['nb_frames']),v['r_frame_rate'])==(1080,1920,300,'24/1')
 assert abs(float(a['duration'])-12.5)<.04 and float(v['duration'])==12.5
 source=cv2.VideoCapture(file);prev=None;motion=[];contrast=[];gallery=[]
 for f in range(1,301):
  ok,x=source.read()
  if not ok:raise RuntimeError('Decode failure at frame '+str(f))
  r=cv2.resize(x,(108,192))
  contrast.append(r.std())
  if prev is not None:motion.append(cv2.absdiff(r,prev).mean())
  prev=r
  if f in [3,14,18,42,67,89,106,123,138,160,183,199,206,219,235,255,266,274,284,295]:gallery.append((f,cv2.resize(x,(261,464),interpolation=3)))
 assert not source.read()[0]
 source.release()
 if file=='Third-Umpire.mp4':mosaic(gallery,'Shot-sheet.jpg',5,261)
 info.update(minimum_contrast=float(min(contrast)),minimum_frame_change=float(min(motion)),frames_decoded=300)
 assert min(contrast)>10 and min(motion)>.015
 pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',file,'-vn','-f','f32le','-']),np.float32)
 info.update(peak_db=float(20*np.log10(abs(pcm).max())),rms_db=float(20*np.log10(pcm.std())))
 assert info['peak_db']<-.25 and -30<info['rms_db']<-12
 if (Path('../../reelmachine/quality.py')).is_file():
  from reelmachine.quality import run_gate
  from reelmachine.config import load_settings
  script={'beats':[{'lines':['6 TO WIN','1 BALL','THIRD UMPIRE']}]}
  if file=='Third-Umpire.mp4':
   from grade import lines
   script['beats'][0]['lines'] += [l for _,_,l in lines]
  info['project']=run_gate(file,load_settings(),{'min_duration_sec':12.45,'max_duration_sec':12.55,'end_card_sec':1.22},script=script)
 print(file,info['frames_decoded'],'frames',round(info['peak_db'],1),'dB peak',info.get('project',{}).get('failed',[]),flush=True)
 return info
if __name__=='__main__':
 m=inspect('Third-Umpire.mp4');m['international']=inspect('Third-Umpire-International.mp4')
 Path('checks.json').write_text(json.dumps(m,indent=2))
 assert all(i.get('project',{}).get('pass',True) for i in [m,m['international']])
