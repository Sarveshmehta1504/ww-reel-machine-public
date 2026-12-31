"""Keep the original Flow downloads separate from the picture-only source package."""
import subprocess as sp
from pathlib import Path
import json
for j in range(1,6):
    p=Path(f'flow/take{j}.mp4')
    if not p.exists(): continue
    original=Path(f'proof/download{j}.mp4')
    if not original.exists():
        temp=Path(f'proof/picture{j}.mp4')
        sp.run(['ffmpeg','-v','error','-y','-i',p,'-map','0:v:0','-c:v','copy','-an','-map_metadata','-1',temp],check=True)
        p.rename(original)
        temp.rename(p)
    ss=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams']
    assert len(ss)==1 and ss[0]['codec_type']=='video'
    print(j,ss[0]['duration'],ss[0]['nb_frames'])
