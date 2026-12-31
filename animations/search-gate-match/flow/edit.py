"""Conform moving Flow takes at observed source cuts. Video only, no generated audio."""
from pathlib import Path
import subprocess as sp,json
# (take, in-frame, out-frame exclusive, end in 30 fps frames, flip for phone continuity)
shots=[(1,0,76,89,True),(1,81,120,144,False),
       (2,0,74,240,False),(2,74,216,427,False),
       (3,0,97,564,False),(3,97,216,683,False),
       (4,0,96,810,False),(4,96,240,1034,False),(5,0,120,1154,False)]
cmd=['ffmpeg','-loglevel','error','-y','-filter_complex_threads','4']
for j in range(1,6):
 src=f'flow/take{j}.mp4'
 stream=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',src]))['streams'][0]
 assert stream['r_frame_rate']=='24/1' and int(stream['nb_frames'])==max(b for k,a,b,t,f in shots if k==j)
 cmd+=['-i',src]
filters=[];last=0
for n,(k,a,b,end,flip) in enumerate(shots):
 length=end-last
 chain=[f'trim=start_frame={a}:end_frame={b}',f'setpts=(PTS-STARTPTS)*{length*24}/{(b-a)*30}']
 # Apply phone continuity flip at encode, after the original corner is cleaned.
 chain+=['fps=30','tpad=stop_mode=clone:stop_duration=0.2',f'trim=end_frame={length}','setpts=N/(30*TB)','setsar=1']
 filters.append(f'[{k-1}:v]'+','.join(chain)+f'[s{n}]')
 last=end
filters.append(''.join(f'[s{n}]' for n in range(len(shots)))+f'concat=n={len(shots)}:v=1:a=0,tpad=stop_mode=add:stop=72:color=black,format=yuv420p[v]')
sp.run(cmd+['-filter_complex',';'.join(filters),'-map','[v]','-an','-r','30','-c:v','libx264','-preset','veryfast','-crf','13','flow/unclean.mp4'],check=True)
