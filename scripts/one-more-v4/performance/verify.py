from pathlib import Path
import os,sys,json,re,subprocess as sp
import cv2,numpy as np
from lines import lines
from edit import cuts
from finish import names
beats=[(t,t+n//2) for t,n,*_ in cuts()]
os.chdir(Path(__file__).resolve().parent)
cv2.setNumThreads(2)
sys.path.insert(0,str(Path('../../..').resolve()))
def inspect(file,collect=False):
 info=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_entries','stream=width,height,r_frame_rate,duration,nb_frames,codec_name,channels,sample_rate,color_space',file]))
 v,a=info['streams']
 assert v['codec_name']=='h264' and a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2
 assert (v['width'],v['height'],int(v['nb_frames']),v['r_frame_rate'],v['color_space'])==(1080,1920,1200,'24/1','bt709')
 assert abs(float(a['duration'])-50)<.04 and float(v['duration'])==50
 source=cv2.VideoCapture(file);prev=None;motion=[];contrast=[]
 if collect:Path('review').mkdir(exist_ok=True)
 stills=[b[1] for b in beats]
 for f in range(1,1201):
  ok,x=source.read()
  if not ok:raise RuntimeError('Decode failure at frame '+str(f))
  r=cv2.resize(x,(108,192),interpolation=cv2.INTER_AREA)
  contrast.append(r.std())
  if prev is not None:motion.append(cv2.absdiff(r,prev).mean())
  prev=r
  if collect and f in stills:
   cv2.imwrite('review/%02d.jpg'%(stills.index(f)+1),cv2.resize(x,(450,800),interpolation=3),[1,96])
 assert not source.read()[0]
 source.release()
 info.update(minimum_contrast=float(min(contrast)),minimum_frame_change=float(min(motion)),frames_decoded=1200)
 assert min(contrast)>5 and min(motion)>.02
 pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',file,'-vn','-f','f32le','-']),np.float32)
 info.update(peak_db=float(20*np.log10(abs(pcm).max())),rms_db=float(20*np.log10(pcm.std())))
 assert info['peak_db']<-.18 and -32<info['rms_db']<-11
 metering=sp.run(['ffmpeg','-hide_banner','-nostats','-i',file,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True,text=True).stderr.split('Summary:')[-1]
 info['true_peak_dbtp']=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',metering)[-1])
 info['loudness_lufs']=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',metering)[-1])
 assert info['true_peak_dbtp']<=-1
 if Path('../../../reelmachine/quality.py').is_file():
  from reelmachine.quality import run_gate
  from reelmachine.config import load_settings
  text=['One More','Ek Aur','Self Timer']
  if collect:text+=[t for _,_,__,t in lines]
  info['project']=run_gate(file,load_settings(),{'min_duration_sec':49.95,'max_duration_sec':50.05,'end_card_sec':.79},script={'beats':[{'lines':text}]})
 print(file,info['frames_decoded'],'frames',round(info['peak_db'],2),'dB peak',info.get('project',{}).get('failed',[]),flush=True)
 return info
if __name__=='__main__':
 info={k:inspect(k+'.mp4',k==names[0]) for k in names}
 Path('checks.json').write_text(json.dumps(info,indent=2))
 assert all(i.get('project',{}).get('pass',True) for i in info.values())
