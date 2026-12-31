from pathlib import Path
import os,sys,json,cv2,subprocess as sp,numpy as np
from sheet import sheet
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,str(Path('.').resolve().parents[1]))
from reelmachine.quality import run_gate
from reelmachine.config import load_settings
cfg=load_settings()
def check(edition):
 vertical=edition=='Reel'
 stem='By-a-Whisker-'+edition
 file=stem+'.mp4'
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,r_frame_rate,codec_name,nb_frames,sample_rate,channels,duration','-of','json',file]))
 v,a=info['streams']
 assert v['codec_name']=='h264' and a['codec_name']=='aac'
 assert (v['width'],v['height'])==((1080,1920) if vertical else (1920,1080))
 assert v['r_frame_rate']=='24/1' and int(v['nb_frames'])==384 and float(v['duration'])==16
 assert abs(float(a['duration'])-16)<.05 and a['channels']==2
 cap=cv2.VideoCapture(file)
 sel=[6,24,35,59,81,106,132,169,196,214,237,253,285,314,349,375]
 diff=[];contrast=[];images=[];prev=None
 for n in range(1,385):
  ok,arr=cap.read()
  assert ok,n
  small=cv2.resize(arr,(72,128) if vertical else (128,72),interpolation=cv2.INTER_LINEAR)
  contrast.append(float(small.std()))
  if prev is not None:diff.append(float(cv2.absdiff(small,prev).mean()))
  prev=small
  if n in sel:images.append((n,cv2.resize(arr,(234,416) if vertical else (416,234),interpolation=3)))
 assert not cap.read()[0]
 cap.release()
 assert min(contrast)>12 and min(diff)>.1
 if vertical:sheet(images,stem+'-Shots.jpg',4,234)
 else:cv2.imwrite(stem+'-Shots.jpg',np.vstack([np.hstack([m for _,m in images[i:i+4]]) for i in range(0,len(images),4)]))
 info.update(contrast_min=round(min(contrast),2),minimum_motion=round(min(diff),2),frames_checked=384)
 if vertical:
  report=run_gate(file,cfg,dict(min_duration_sec=15.95,max_duration_sec=16.05,end_card_sec=.5),script={'beats':[dict(lines=['07 MONSOON','21 MIRCHI','BY A WHISKER'])]})
  info['reel_machine']=report
 Path(stem+'-checks.json').write_text(json.dumps(info,indent=2))
 if vertical:print('Gate:',report['pass'],report['failed'],report['checks']['loudness']);assert report['pass']
 print(edition,info['streams'],info['minimum_motion'])
for e in sys.argv[1:] or ['Reel','Cinema']:check(e)
