from pathlib import Path
import os,subprocess as sp,sys
os.chdir(Path(__file__).resolve().parent)
for a,b in [(27,52),(89,165),(195,228),(278,384),(1,26),(53,88),(166,194),(229,277)]:
 def needed(f):
  p=Path('frames/%04d.jpg'%f)
  return not p.is_file() or p.stat().st_size<30000 or not p.read_bytes().endswith(b'\xff\xd9')
 f=next((f for f in range(a,b+1) if '--all' in sys.argv or needed(f)),None)
 if f is None:continue
 print('Take',f,b,flush=True)
 sp.run(['blender','-b','One-More.blend','--python-exit-code','1','-P','shoot.py'],check=True,env=dict(os.environ,TAKE=f'{f}-{b}',SAMPLES='8',PCT='100'))
