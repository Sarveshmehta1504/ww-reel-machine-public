from pathlib import Path
import sys,subprocess as sp,json,os
import numpy as np
from PIL import Image
from story import *
sys.path.insert(0,'../..')
from reelmachine import quality,config

def qc(i):
    src=Path(f'out/{i}.mp4');d=json.loads(Path(f'out/{i}.json').read_text())
    if Path(f'audio/mix{i}.wav').stat().st_mtime>src.stat().st_mtime or Path(f'proof/remix{i}').exists():
        sp.run([sys.executable,'remux.py',str(i)],check=True)
        Path(f'proof/remix{i}').unlink(missing_ok=True)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,r_frame_rate,width,height,nb_frames,duration,channels,sample_rate','-of','json',src]))['streams']
    v,a=info;length=lengths[i-1]
    assert v['codec_name']=='h264' and a['codec_name']=='aac' and v['r_frame_rate']=='30/1'
    assert all(abs(float(s['duration'])-length)<.034 for s in info)
    assert int(v['nb_frames'])==d['frames']==len(d['env'])
    assert all(0<=l['start']<=l['speech']<l['stop']<=l['end']<=length+.001 for l in d['lines'])
    assert all(l['end']==n['start'] for l,n in zip(d['lines'],d['lines'][1:]))
    scale='192:108' if i==3 else '108:192'
    import re
    decoded=sp.run(['ffmpeg','-threads','3','-filter_threads','2','-xerror','-v','info','-i',src,'-an','-vf','scale='+scale+',format=gray,freezedetect=n=-60dB:d=2','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True,check=True)
    raw=decoded.stdout
    freezes=[float(y) for y in re.findall(rb'freeze_start: ([0-9.]+)',decoded.stderr)]
    if b'freezedetect' not in decoded.stderr and b'frame=' not in decoded.stderr: raise ValueError('Video decode incomplete')
    arr=np.frombuffer(raw,np.uint8).reshape(d['frames'],-1)
    def sample(p,t):
        assert Path(p)==src
        return arr[round(t*30)]
    cfg=dict(config.load_client('web-wizard'),target_aspect='16:9' if i==3 else '9:16',min_duration_sec=length-.04,max_duration_sec=length+.04,end_card_sec=3 if i==3 else 0)
    q=quality.run_gate(src,config.load_settings(),cfg,frame_sampler=sample,freeze_times=freezes)
    q['motion']=quality.visual_rubric(src,length,frame_sampler=sample)
    q.update(streams=info,decoded_frames=len(arr),lowest_contrast=min(float(y.std()) for y in np.array_split(arr,len(arr))),voice_provider='ElevenLabs',timeline_checked=True)
    Path(f'out/{i}-checks.json').write_text(json.dumps(q,indent=2))
    print(i,q['failed'],q['checks']['loudness'],q['motion'],flush=True)
    # One frame at each spoken beat from the encoded master.
    import cv2
    cap=cv2.VideoCapture(str(src))
    w,h,n=(384,216,3) if i==3 else (180,320,5)
    pics=Image.new('RGB',(w*n,h*((len(d['lines'])+n-1)//n)))
    for j,l in enumerate(d['lines']):
        t=l['start']+.445*(l['end']-l['start'])
        cap.set(cv2.CAP_PROP_POS_FRAMES,int(t*30))
        ok,f=cap.read();assert ok
        if (j==0 if i!=3 else j==6):cv2.imwrite(f'out/{i}-cover.jpg',f)
        pics.paste(Image.fromarray(cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA)[:,:,::-1]),(w*(j%n),h*(j//n)))
    if i==3:
        sp.run(['ffmpeg','-y','-nostdin','-v','error','-ss','20.3','-i',src,'-i','brand/web-wizard.png',
                '-filter_complex','[0:v]drawbox=x=1350:y=48:w=492:h=170:color=black@0.82:t=fill[base];[1:v]crop=1000:252:42:420,scale=416:104[logo];[base][logo]overlay=1388:82',
                '-frames:v','1','-q:v','1','-pix_fmt','yuvj420p','out/3-cover.jpg'],check=True)
    cap.release();pics.save(f'out/{i}-shots.jpg',quality=93)
    assert q['pass'] and q['motion']['ok'] and q['lowest_contrast']>6
if __name__=='__main__':
    for arg in sys.argv[1:] or ['1','2','3']:qc(int(arg))
