"""Queue the three local picture passes as soon as their 3D shots are on disk."""
from pathlib import Path
import sys,subprocess as sp,time
for n in (3,1,2):
    if n!=3:
        while not all(Path(f'cache/{i}.mp4').is_file() for i in range(10*n-10,10*n)):
            time.sleep(5)
    sp.run([sys.executable,'finish.py',str(n),'--picture'],check=True)
    print('Picture ready',n,flush=True)
