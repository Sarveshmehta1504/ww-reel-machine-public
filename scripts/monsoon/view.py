from run import *
import cv2, subprocess as sp,sys,time
from pathlib import Path
cv2.setNumThreads(2)
W=int(sys.argv[1]);H=W*16//9; proof=W<1080
base=Path('proof' if proof else 'frames');base.mkdir(exist_ok=True)
def file(i):return base/('%04d.jpg'%i)
seq=list(map(int,sys.argv[2:])) if len(sys.argv)>2 else ([(a+b)//2 for a,b in zip(starts,starts[1:])] if proof else [i for i in range(N) if not file(i).exists()])
if seq:
 start=time.time()
 with sp.Popen(['./runner',str(W),*map(str,seq)],stdout=sp.PIPE) as p:
  for j,i in enumerate(seq):
   buf=p.stdout.read(W*H*4)
   if len(buf)!=W*H*4:raise RuntimeError(p.wait())
   a=np.frombuffer(buf,np.uint8).reshape(H,W,4)[:,:,:3]
   dest=file(i);tmp=dest.with_suffix('.tmp.jpg')
   assert cv2.imwrite(str(tmp),a,[1,98,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
   tmp.replace(dest)
   if j%40==0 or j==len(seq)-1:print(i,round(time.time()-start,2),flush=True)
  assert p.wait()==0
 if proof and len(seq)>10:
  sheet=np.zeros((320*((len(seq)+5)//6),1080,3),np.uint8)
  for j,i in enumerate(seq):
   a=cv2.resize(cv2.imread(str(file(i))),(180,320),interpolation=3)
   cv2.putText(a,str(i),(6,302),0,.51,(255,255,255),1,16)
   x=j%6*180;y=j//6*320;sheet[y:y+320,x:x+180]=a
  cv2.imwrite('/tmp/monproof.jpg',sheet)
