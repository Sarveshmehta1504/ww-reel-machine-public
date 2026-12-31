"""Encode the distribution copy, inspect the actual bitstream and check the edit."""
import json,subprocess,sys,os,re
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
def ff(*args):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-xerror',*args],check=True)
master='Churchill-ARK.mp4'
delivery='Churchill-ARK-Reel.mp4'
ff('-i',master,'-map','0:v','-map','0:a','-c:v','libx264','-preset','fast','-threads','6',
   '-crf','18','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-profile:v','high','-level:v','4.1','-c:a','copy',
   '-movflags','+faststart',delivery)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
    'stream=codec_name,width,height,nb_frames,duration,avg_frame_rate,sample_rate,channels,pix_fmt','-of','json',delivery]))
print(info,flush=True)
v,a=info['streams']
assert (v['width'],v['height'],v['nb_frames'],v['avg_frame_rate'],v['pix_fmt'])==(1080,1920,'1638','30/1','yuv420p')
assert a['channels']==2 and a['sample_rate']=='48000' and a['codec_name']=='aac'
assert all(abs(float(s['duration'])-54.6)<.035 for s in (v,a))
audio=subprocess.run(['ffmpeg','-hide_banner','-xerror','-i',delivery,'-af','ebur128=peak=true','-vf',
    'blackdetect=d=0.09:pix_th=0.06','-f','null','-'],capture_output=True,text=True,check=True).stderr
assert 'black_start:' not in audio
info['loudness']=audio.split('Summary:')[-1].strip()
print(info['loudness'],flush=True)
ff('-i',delivery,'-vf','fps=1/1.56,scale=180:320,tile=7x5','-frames:v','1','Storyboard.jpg')
ff('-ss','54.28','-i',master,'-frames:v','1','-q:v','2','Cover.jpg')
caption=json.loads(Path('captions.json').read_text())
def srt(t):
    ms=round(1000*t)
    return f'00:00:{ms//1000:02d},{ms%1000:03d}'
for i,(start,end,line) in enumerate(caption):
    assert start<end<=54.6 and (not i or start>=caption[i-1][1]) and line
Path('Churchill-ARK.srt').write_text(''.join(f'{i+1}\n{srt(start)} --> {srt(end)}\n{line}\n\n' for i,(start,end,line) in enumerate(caption)))
info['caption_cues']=len(caption)
if (base.parents[1]/'reelmachine'/'quality.py').exists():
    sys.path.insert(0,str(base.parents[1]))
    from reelmachine.quality import run_gate
    from reelmachine.config import load_settings
    info['project']=run_gate(delivery,load_settings(),{'min_duration_sec':54.56,'max_duration_sec':54.64,'end_card_sec':3.1})
    print('Project checks',info['project']['failed'],flush=True)
Path('checks.json').write_text(json.dumps(info,indent=2))
if 'project' in info:assert info['project']['pass']
