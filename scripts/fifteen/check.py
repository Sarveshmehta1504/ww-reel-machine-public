"""Verify the exported vertical masters and sample the actual encoded footage."""
import json,subprocess,sys
from pathlib import Path
from PIL import Image
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]))
from reelmachine.quality import run_gate
from reelmachine.config import load_settings
for n in sys.argv[1:] or range(1,16):
 folder=root/'output'/str(n).zfill(2)
 mp=folder/'final.mp4'
 if not mp.exists():continue
 if (folder/'qc.json').exists() and (folder/'qc.json').stat().st_mtime>mp.stat().st_mtime:continue
 d=json.loads((folder/'edit.json').read_text())
 data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(mp)]))['streams']
 report=run_gate(mp,load_settings(),dict(min_duration_sec=10,max_duration_sec=45,end_card_sec=0))
 diff=abs(float(data[0]['duration'])-float(data[1]['duration']))
 if diff>.085 or int(data[0]['nb_frames'])!=d['frames']:report['failed'].append('sync')
 report['av_diff']=diff
 raw=subprocess.check_output(['ffmpeg','-threads','2','-v','error','-xerror','-i',str(mp),'-filter_threads','1','-vf','fps=4,scale=180:320','-f','rawvideo','-pix_fmt','rgb24','-'])
 frames=np.frombuffer(raw,np.uint8).reshape(-1,320,180,3)
 samples=[min(len(frames)-1,round((x+.36*(y-x))*4)) for x,y in zip(d['times'],d['times'][1:]+[d['d']])]
 sheet=Image.fromarray(np.hstack(frames[samples]));sheet.save(folder/'shots.jpg',quality=93)
 report['pass']=report['approved_ready']=not report['failed']
 print(n,d['title'],report['duration_sec'],report['failed'],flush=True)
 (folder/'qc.json').write_text(json.dumps(report,indent=2))
