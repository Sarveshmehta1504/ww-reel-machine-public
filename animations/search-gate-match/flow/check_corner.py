"""Measure any residual four-point mark before titles, and check the final export."""
from pathlib import Path
import cv2 as cv,numpy as np,json,sys,subprocess as sp
cv.setNumThreads(1)
def corners(src,final):
    vf=("hflip=enable=lt(n\\,67)+between(n\\,144\\,239),crop=120:120:1680:840,scale=80:80:flags=area" if final else 'crop=80:80:1120:560')
    raw=sp.check_output(['ffmpeg','-v','error','-threads','3','-i',src,'-an','-vf',vf,'-frames:v','1154','-pix_fmt','gray','-f','rawvideo','-'])
    x=np.frombuffer(raw,dtype=np.uint8).reshape(-1,80,80)
    assert len(x)==1154
    return x.astype('float32')
def inspect(x):
    median=np.median(x,axis=0)
    mat=median-cv.GaussianBlur(median,(0,0),7)
    return round(float(np.mean(mat[29:51,29:51])-np.mean(mat[20:29,20:29])),3)
base=corners('flow/unclean.mp4',False)
result=corners('flow/edit.mp4',False)
inputs=[base,result]
if '--source' not in sys.argv:inputs.append(corners('out/3.mp4',True))
# High pass against an empirical stamp from the before and after plates.
pat=np.median(base-result,axis=0)
pat-=cv.GaussianBlur(pat,(0,0),4)
pat/=np.sqrt(np.sum(pat**2))
scores=[]
for item in inputs:
    scores.append([round(float(np.sum(pat*np.median(chunk,axis=0))),3) for chunk in np.split(item,[144,427,683,1034])])
print('Per shot visible sparkle response before, after and in the release',scores,flush=True)
assert min(scores[0])>40
assert max(abs(float(b/a)) for r in scores[1:] for a,b in zip(scores[0],r))<.2
ids=[23,102,195,350,440,609,743,859,977,1110]
sheet=np.vstack([np.hstack([a[i] for i in ids]) for a in inputs])
cv.imwrite('proof/pixel-check.png',np.uint8(np.clip(sheet,0,255)))
if len(inputs)==3:
    p=Path('out/3-checks.json')
    data=json.loads(p.read_text())
    data['visible_corner_check']=dict(checked_frames=len(result),method='R7 wmr 720p-1, geometry aligned, inspected both orientations',source=scores[0],clean=scores[1],master=scores[2])
    p.write_text(json.dumps(data,indent=2))
