"""Continuous director's cut. Keep chapter hooks, remove the first two end cards."""
import json,subprocess as sp,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
N=[1067,1021,1200]
def srt(ms):
 m,remain=divmod(round(ms*1000),60000)
 return f'00:{m:02}:{remain//1000:02},{remain%1000:03}'
tab=[];now=0
for caps,n in zip(json.load(open('subs.json')),N):
 for (a,line),(b,_) in zip(caps,caps[1:]):
    if a>=n/30:break
    tab.append((a+now,now+min(n/30,b),line))
 now+=n/30
Path('House-Lights.srt').write_text(''.join(f'{i+1}\n{srt(a)} --> {srt(b)}\n{line}\n\n' for i,(a,b,line) in enumerate(tab)))
args=['ffmpeg','-nostdin','-y','-v','error']
filt=[];maps=''
for i,n in enumerate(N):
 args+=['-i',f'Part-{i+1}.mp4']
 filt+=[f'[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]']
 filt+=[f'[{i}:a]atrim=end_sample={n*1600},asetpts=PTS-STARTPTS,afade=t=in:d=0.018,afade=t=out:st={n/30-.132:.6f}:d=0.132[a{i}]']
 maps+=f'[v{i}][a{i}]'
filt.append(maps+'concat=n=3:v=1:a=1[v][a]')
sp.run(args+['-filter_complex',';'.join(filt),'-map','[v]','-map','[a]','-c:v','h264_videotoolbox','-b:v','11M','-profile:v','high','-pix_fmt','yuv420p','-r','30','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart','House-Lights.mp4'],check=True)
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=duration,codec_name,nb_frames,width,height,r_frame_rate,sample_rate,channels','-of','json','House-Lights.mp4']))['streams']
assert int(info[0]['nb_frames'])==sum(N) and all(abs(float(s['duration'])-now)<.034 for s in info)
sp.run(['ffmpeg','-loglevel','error','-xerror','-i','House-Lights.mp4','-f','null','-'],check=True)
Path('Checks-Film.json').write_text(json.dumps(dict(chapter_frames=N,streams=info,decode='passed'),indent=2))
print(info)
