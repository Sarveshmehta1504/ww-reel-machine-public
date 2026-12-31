"""Wait for the per-scene local takes and finished pictures before running the gate."""
from pathlib import Path
import subprocess as sp, sys, time
from finish import names,mux
for ep in (3,1,2):
    title=names[ep-1]
    picture=Path('cache')/(title+'-picture.mp4')
    while not (all(Path(f'voice/{ep}-{n}.wav').exists() for n in range(10)) and picture.exists() and Path(title+'.srt').exists()):
        time.sleep(4)
    time.sleep(2)
    frames=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(picture)],text=True).strip()
    if frames!='900': raise ValueError((ep,frames))
    try:
        mux(ep)
        print('Passed',title,flush=True)
    except Exception as exc:
        print('Check failed',title,exc,flush=True)
