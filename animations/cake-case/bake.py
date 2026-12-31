from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess as sp, sys
base = Path(__file__).resolve().parent
cache=base/'cache'
cache.mkdir(exist_ok=True)
exe=cache/'stage'
sp.run(['clang++','-std=c++20','-ffast-math','-O3',str(base/'stage.cpp'),'-o',str(exe)],check=True)
def bake(i):
    target=cache/f'{i}.mp4'
    temp=cache/f'{i}.tmp.mp4'
    proc=sp.Popen([str(exe),'810',str(i),str(i),'90'],stdout=sp.PIPE)
    sp.run(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','810x1440','-r','30','-i','-','-threads','2','-pix_fmt','yuv420p','-c:v','libx264','-preset','ultrafast','-crf','12',str(temp)],stdin=proc.stdout,check=True)
    if proc.wait(): raise RuntimeError(i)
    temp.replace(target)
    print('shot',i,flush=True)
with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(bake,map(int,sys.argv[1:]) if len(sys.argv)>1 else range(20)))
