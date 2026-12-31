"""Local Monsoon GP route. No network operations or posting."""
import sys,subprocess as sp,os,shutil
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
action=sys.argv[1]
def py(s,*args):sp.run([sys.executable,s+'.py',*map(str,args)],check=True)
def blender(source,script):sp.run(['blender','-b',source,'--python-exit-code','1','-P',script+'.py'],check=True)
if action=='doctor':
 import cv2,numpy,PIL,scipy
 blender('Last-Turn.blend','inspect_scene')
elif action=='viewer':py('review')
elif action=='check':py('verify')
elif action in ('proof','render','resume','edit'):
 Path('cache').mkdir(exist_ok=True)
 if action!='resume' or not Path('cache/poses.bin').is_file():py('mesh')
 sp.run(['sh','compile.sh'],check=True)
 if action=='proof':
  py('view',540,*[min(1151,int(float(t)*24)) for t in sys.argv[2:]])
 else:
  if action=='edit':blender('Last-Turn.blend','extract_animation')
  if action=='render':blender('--factory-startup','native')
  if action!='resume' and Path('frames').exists():
   import time
   Path('frames').rename('previous-'+str(time.time_ns()))
  py('view',1620);py('poster');py('finish');py('verify')
else:raise ValueError(action)
