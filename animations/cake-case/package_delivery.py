"""Package checked assets only. Never recursively archive the workspace."""
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
import sys, json, subprocess as sp,os
here=Path(__file__).resolve().parent
os.chdir(here)
sys.path.insert(0,str(here.parents[1]))
from reelmachine.director import local_episode_bundle
files=[Path('Posts.txt')]
for ep,title in enumerate(['Missing-Cake','Seven-Letters','Just-One-Post'],1):
    decision=Path('decisions')/str(ep)
    doc=json.loads((decision/'decision.json').read_text())
    assert doc['client']=='web-wizard' and local_episode_bundle(decision,doc)['gate_pass']
    video=Path(title+'.mp4')
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames,duration','-of','json',str(video)]))
    v,a=info['streams']
    assert [v['codec_name'],v['width'],v['height'],v['nb_frames'],v['r_frame_rate']]==['h264',1080,1920,'900','30/1']
    assert a['codec_name']=='aac' and abs(float(a['duration'])-30)<.06
    print(video,v['nb_frames'],a['duration'],video.stat().st_size,flush=True)
    files.extend([video,Path(title+'-Cover.jpg'),Path(title+'.srt')])
assert all(f.is_file() and not f.is_symlink() and f.stat().st_size>0 for f in files)
name='Web-Wizard-Reels.zip'
with ZipFile(name,'w',ZIP_STORED) as z:
    for f in files:z.write(f,f.name)
with ZipFile(name) as z:
    assert len(z.namelist())==10 and z.testzip() is None
print(name,Path(name).stat().st_size)
