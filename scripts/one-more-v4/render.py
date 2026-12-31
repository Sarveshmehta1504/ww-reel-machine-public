from pathlib import Path
import sys,os,subprocess as sp
os.chdir(Path(__file__).resolve().parent)
Path('frames').mkdir(exist_ok=True)
def blender(file,script='lens',**kw):
 sp.run(['blender','-b',file,'--python-exit-code','1','-P',script+'.py'],env=dict(os.environ,**kw),check=True)
def path(src,f):
 if src=='V' and not Path('frames/V%04d.jpg'%f).exists():return Path('../one-more/frames/%04d.jpg'%f)
 return Path('frames/%s%04d.jpg'%(src,f))
def render(src,force=False):
 file,n,step={'M':('Memory',360,1),'D':('Albums',281,1),'V':('Wedding',384,1),'W':('Wedding-pickups',177,1)}[src]
 start=next((f for f in range(1,n+1,step) if force or not path(src,f).exists() or not path(src,f).read_bytes().endswith(b'\xff\xd9')),None)
 if start is not None:blender(file+'.blend',RANGE=f'{start} {n} {step}',CLIP=src)
if __name__=='__main__':
 for src in sys.argv[1]:render(src,'--all' in sys.argv)
