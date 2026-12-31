"""Native Blender/EEVEE film route. Commands run inside the episode."""
from pathlib import Path
import sys,os,subprocess as sp
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
BLEND='Third-Umpire.blend'
def blender(script,**env):
 flags=['--factory-startup'] if script=='assemble' else [BLEND]
 sp.run(['blender','-b',*flags,'--python-exit-code','1','-P',script+'.py'],env={**os.environ,**env},check=True)
def main(action,args):
 for directory in ('proof','frames'):Path(directory).mkdir(exist_ok=True)
 if action=='doctor':
  blender('validate_scene')
  for binary in ['ffmpeg','ffprobe']:sp.run([binary,'-version'],stdout=sp.DEVNULL,check=True)
 elif action=='proof':
  frames=[1+int(float(t)*24) for t in args]
  if not all(1<=i<=300 for i in frames):raise ValueError('Time outside film')
  blender('shoot',PROOF=' '.join(map(str,frames or [14,94,138,203,275])))
 elif action=='render':
  # Render the active scene, preserving edits in the blend.
  blender('shoot',TAKE='1-96',PCT='100',SAMPLES='8')
  blender('shoot',PATCH='31 33 36 37 51 52 55 56',PCT='100',SAMPLES='8')
  blender('close',TAKE='97-213',PCT='100',SAMPLES='9')
  blender('lean',TAKE='214-300',PCT='100',SAMPLES='9')
  sp.run([sys.executable,'deliver.py'],check=True)
 elif action=='check':
  sp.run([sys.executable,'verify.py'],check=True)
 elif action=='viewer':
  from viewer import create
  create()
  print(ROOT/'Watch.html')
 elif action=='rebuild':
  # Explicit source regeneration, only use on a separate copy.
  blender('assemble',SAVE='1')
  blender('pack')
 else:raise ValueError(action)
if __name__=='__main__':main(sys.argv[1],sys.argv[2:])
