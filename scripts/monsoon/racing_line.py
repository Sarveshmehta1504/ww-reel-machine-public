"""Check separation of the three oriented bounding rectangles at each rendered frame."""
import numpy as np,json
from run import *
from pathlib import Path
poses=np.fromfile('cache/poses.bin','f').reshape(-1,276)
cars=poses[:,4:].reshape(-1,17,4,4)[:,[2,7,12]].transpose(0,1,3,2)
clear=[]
for ai,bi in ((0,1),(0,2),(1,2)):
 a,b=cars[:,ai],cars[:,bi];cols=[]
 for v in [a[:,:2,0],a[:,:2,1],b[:,:2,0],b[:,:2,1]]:
  proj=lambda w:abs(np.sum(v*w,axis=1))
  width=lambda c:proj(c[:,:2,0])*1.204+proj(c[:,:2,1])*2.49
  cols.append(proj(b[:,:2,3]-a[:,:2,3])-width(a)-width(b))
 z=np.max(cols,axis=0)
 clear.append({'pair':[[7,39,11][j] for j in [ai,bi]],'frame':int(z.argmin()+1),'separation_m':round(float(z.min()),3)})
print(clear)
assert min(x['separation_m'] for x in clear)>0
p=road(finish);normal=track(finish)[:3,1]
lead={}
for j,name in enumerate(['07','39','11']):
 nose=cars[:,j,:3,3]+cars[:,j,:3,1]*2.414
 d=(nose-p)@normal
 f=np.flatnonzero(d>=0)[0];t=(f-1-d[f-1]/(d[f]-d[f-1]))/24
 lead[name]=round(float(t),4)
print(lead)
assert lead['07']<lead['11']<lead['39']
Path('track.json').write_text(json.dumps({'separation':clear,'crossing_seconds_in_edit':lead,'finish_m':round(finish,3)},indent=2))
