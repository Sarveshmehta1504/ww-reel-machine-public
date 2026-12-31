import sys,json,subprocess as sp,cv2,numpy as np,re,tempfile,os
from pathlib import Path
from review import beats,sheet,viewer
from lines import lines
cv2.setNumThreads(1)
sys.path.insert(0,str(Path('../..').resolve()))
names=['Last-Turn','Last-Turn-Clean','Last-Turn-Engines']
def verify(idx):
 file=names[idx]+'.mp4'
 info=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_entries','stream=width,height,codec_name,duration,r_frame_rate,channels,sample_rate,nb_frames,pix_fmt,color_space',file]))
 v,a=info['streams']
 assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==('h264',1080,1920,'24/1',1152)
 assert a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2
 assert abs(float(v['duration'])-48)<.01 and abs(float(a['duration'])-48)<.04
 assert v['pix_fmt']=='yuv420p' and v['color_space']=='bt709'
 with open(file,'rb') as reader:
  header=reader.read(262144);assert 0<header.index(b'moov')<header.index(b'mdat')
 stills=[int(row[1])-1 for row in beats];tiny=[];prev=None;delta=[];ends=[]
 Path('review').mkdir(exist_ok=True)
 with tempfile.TemporaryFile() as log:
  cmd=['ffmpeg','-nostats','-hide_banner','-xerror','-threads','4','-i',file,'-an','-filter_threads','3','-vf','freezedetect=n=-60dB:d=2,scale=360:640:flags=bilinear','-pix_fmt','bgr24','-f','rawvideo','-']
  with sp.Popen(cmd,stdout=sp.PIPE,stderr=log) as p:
   for f in range(1152):
    buf=p.stdout.read(360*640*3)
    if not buf:break
    pic=np.frombuffer(buf,np.uint8).reshape(640,360,3)
    r=cv2.resize(pic,(108,192),interpolation=3)
    tiny.append(cv2.cvtColor(r,cv2.COLOR_BGR2GRAY))
    if prev is not None:delta.append(cv2.absdiff(prev,r).mean())
    prev=r
    if idx==0 and f in stills:
     cv2.imwrite('review/%02d.jpg'%stills.index(f),pic,[1,96])
    if f==1120:cv2.imwrite('review/end%d.jpg'%idx,pic,[1,99])
   assert not p.stdout.read(1)
   p.wait()
  log.seek(0);txt=log.read().decode(errors='replace')
  assert p.returncode==0 and len(tiny)==1152,txt[-450:]
 freezes=[float(x) for x in re.findall(r'freeze_start:\s*([\d.]+)',txt)]
 info['frames']=len(tiny);info['min_contrast']=float(min(z.std() for z in tiny));info['min_change']=float(min(delta))
 assert not freezes and min(delta)>.01 and info['min_contrast']>3
 meter=sp.run(['ffmpeg','-nostats','-hide_banner','-i',file,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
 info['lufs']=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',meter)[-1])
 info['dbtp']=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',meter)[-1]);assert -19<info['lufs']<-11 and info['dbtp']<=-1.
 if Path('../../reelmachine/quality.py').exists():
  from reelmachine.quality import run_gate
  from reelmachine.config import load_settings
  captions=['Last Turn','Mumbai','Monsoon GP']+([l[-1] for l in lines] if idx==0 else [])
  info['project']=run_gate(file,load_settings(),{'min_duration_sec':47.94,'max_duration_sec':48.06,'end_card_sec':2.3},script={'beats':[{'lines':captions}]},frame_sampler=lambda _,t:tiny[min(len(tiny)-1,round(t*24))],freeze_times=freezes)
 print(file,info['frames'],info['lufs'],info['dbtp'],info['min_change'],info.get('project',{}).get('failed',[]),flush=True)
 if idx==0:sheet();viewer()
 return info
if __name__=='__main__':
 results={}
 for j,name in enumerate(names):
  results[name]=verify(j);Path('checks.json').write_text(json.dumps(results,indent=2))
 assert all(x.get('project',{}).get('pass',True) for x in results.values())
