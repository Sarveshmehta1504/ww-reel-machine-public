from pathlib import Path
import sys,os,subprocess as sp,json
os.chdir(Path(__file__).resolve().parent)
from render import blender,render
from edit import cuts
def run(file,*args):sp.run([sys.executable,file+'.py',*args],check=True)
def main(action,times):
 Path('proof').mkdir(exist_ok=True)
 if action=='doctor':
  import cv2,scipy,numpy,PIL
  blender('One-More-V4.blend','check_blend')
 elif action=='proof':
  frames=[1+int(float(t)*24) for t in times or [2.9,8.3,21.7,39.9,48.6]]
  assert all(0<f<=1200 for f in frames)
  blender('One-More-V4.blend',PROOFS=' '.join(map(str,frames)))
 elif action=='check':run('verify')
 elif action=='viewer':run('review')
 elif action=='assemble':blender('--factory-startup','assembly');main('doctor',[])
 elif action in ['finish','render','resume']:
  if action!='finish':
   for code in 'VMWD':render(code,action=='render')
  for q in ['finish','verify','review']:run(q)
 else:raise ValueError(action)
if __name__=='__main__':main(sys.argv[1],sys.argv[2:])
