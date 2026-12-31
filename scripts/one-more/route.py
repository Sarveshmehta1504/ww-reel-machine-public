from pathlib import Path
import os,subprocess as sp,sys
os.chdir(Path(__file__).resolve().parent)
def run(*args,env=None):
 sp.run(args,check=True,env=env)
def main(action,times):
 for d in ('proof','frames'):Path(d).mkdir(exist_ok=True)
 def blender(script,**kw):
  run('blender','-b','--factory-startup' if script=='build' else 'One-More.blend','--python-exit-code','1','-P',script+'.py',env=dict(os.environ,**kw))
 if action=='rebuild':blender('build',SAVE='1')
 elif action=='doctor':blender('inspect_scene')
 elif action=='proof':
  frames=[1+int(float(v)*24) for v in times]
  if any(f<1 or f>384 for f in frames):raise ValueError('Time must be inside the film')
  blender('shoot',PROOF=' '.join(map(str,frames or [11,141,187,294,344])))
 elif action=='viewer':run(sys.executable,'review.py')
 elif action=='check':run(sys.executable,'verify.py')
 elif action in ('render','finish'):
  if action=='render':run(sys.executable,'takes.py','--all')
  for s in ['deliver','verify','review']:run(sys.executable,s+'.py')
 else:raise ValueError(action)
if __name__=='__main__':main(sys.argv[1],sys.argv[2:])
