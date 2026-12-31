import subprocess as sp,os,sys
from pathlib import Path
i=int(sys.argv[1]);p=Path(f'out/{i}.mp4');q=Path(f'proof/audio{i}.mp4')
sp.run(['ffmpeg','-v','error','-y','-i',p,'-i',f'audio/mix{i}.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',q],check=True)
os.replace(q,p)
