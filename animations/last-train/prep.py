import sys,subprocess as sp
from pathlib import Path
sys.path.insert(0,'../..')
from reelmachine.watermark import clean_video
for stem in sys.argv[1:]:
 f=stem+'.mp4'
 sp.run(['ffprobe','-v','error','-show_entries','stream=width,height,codec_name,r_frame_rate,duration',f])
 sp.run(['ffmpeg','-loglevel','error','-y','-i',f,'-vf','fps=1,scale=302:-2,tile=3x5','-frames:v','1',stem+'.jpg'],check=True)
 print('sheet ready',flush=True)
 clean_video(f,stem+'c.mp4',backend='gwt',force=True)
