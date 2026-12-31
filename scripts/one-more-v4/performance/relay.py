"""Finish the revised shots as the Blender exposures arrive."""
from pathlib import Path
from finish import prepare,subtitles,encode,schedule
from render import path
import time,subprocess as sp,sys
def run(src,*args):
 sp.run([sys.executable,src+'.py',*args],check=True)
subtitles()
def ready():
 return sum(1 for t,s,f in schedule() if path(s,f).is_file())
while True:
 n=ready()
 print(n,'of 1200 ready',flush=True)
 if n==1200:
  time.sleep(6)
  prepare(False)
  break
 if n>0:prepare(True)
 time.sleep(90)
run('route','assemble')
encode()
run('verify')
run('review')
run('archive')
