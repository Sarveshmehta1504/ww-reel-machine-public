from run import *
from finish import cover
import tempfile,subprocess as sp,cv2
from pathlib import Path
cv2.setNumThreads(1)
data=np.fromfile('cache/poses.bin','f').reshape(N,276)
indices=[217,219,221,223]
for j,i in enumerate(indices):
 for k in [i-1,i]:
  m=data[k,4:].reshape(17,4,4);a=m[2].T
  eye=move(a,-4.15+.49*j,5.92,.898+.12*j)
  z=eye-move(a,0,.607,1.036)
  dist=np.linalg.norm(z);z/=dist
  x=np.cross([0,0,1],z);x/=np.linalg.norm(x);y=np.cross(z,x)
  m[0,:3,:3]=np.array([x,y,z]);m[0,3,:3]=eye
  data[k,:2]=1/math.tan(radians(43/2)),dist
tmp=Path('cache/portrait');tmp.mkdir(exist_ok=True);sub=tmp/'cache';sub.mkdir(exist_ok=True)
for file in Path('cache').iterdir():
 if file.is_file() and file.name!='poses.bin' and not (sub/file.name).is_symlink():(sub/file.name).symlink_to(file.resolve())
if not (tmp/'race.metal').exists():(tmp/'race.metal').symlink_to(Path('race.metal').resolve())
data.tofile(sub/'poses.bin')
pics=[]
with sp.Popen([str(Path('runner').resolve()),'1620',*map(str,indices)],stdout=sp.PIPE,cwd=tmp) as pr:
 for j in indices:
  x=np.frombuffer(pr.stdout.read(1620*2880*4),np.uint8).reshape(2880,1620,4)[:,:,:3]
  pic=cv2.resize(x,(1080,1920),interpolation=3)
  cv2.imwrite('cache/hero.jpg',pic,[1,99])
  cv2.imwrite('cache/car%d.jpg'%j,pic,[1,99])
  pics.append(cv2.resize(cover(),(252,448),interpolation=3))
cv2.imwrite('cache/posters.jpg',np.hstack(pics))
from shutil import copyfile
copyfile('cache/car221.jpg','cache/hero.jpg')
cv2.imwrite('Cover.jpg',cover(),[1,98])
