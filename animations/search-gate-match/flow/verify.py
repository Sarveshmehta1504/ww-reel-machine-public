"""Confirm the delivered film carries actual movement from each of the five Flow takes."""
import cv2 as cv, numpy as np, json
from pathlib import Path
cv.setNumThreads(1)
def read(p):
 v=cv.VideoCapture(p)
 frames=[]
 while True:
  ok,img=v.read()
  if not ok:break
  frames.append(cv.cvtColor(cv.resize(img,(96,54),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)[:18]) # exclude titles, clock and subtitle band
 v.release()
 return np.asarray(frames,np.float32)
master=read('out/3.mp4')
assert len(master)==1226
report=[]
for i,(a,b,start,finish) in enumerate([(0,34,0,40),(145,216,296,427),(97,216,564,683),(96,240,855,1034),(0,120,1034,1154)],1):
 take=read(f'flow/take{i}.mp4')
 segment=take[a:b]
 if i==1:segment=segment[:,:,::-1]
 scores=[]
 for f in [.17,.41,.72,.93]:
  pic=master[round(start+f*(finish-start))]
  j=round(f*len(segment))
  scores.append(max(float(np.corrcoef(pic.ravel(),p.ravel())[0,1]) for p in segment[max(j-4,0):j+4]))
 change=float(np.mean(np.abs(np.diff(master[start:finish],axis=0))))
 print('Take',i,'lowest correlation',round(min(scores),3),'motion',round(change,3),flush=True)
 assert change>.2 and min(scores)>.80
 report.append(dict(take=i,compared_frames=4,minimum_correlation=round(min(scores),4),mean_frame_difference=round(change,3)))
p=Path('out/3-checks.json')
d=json.loads(p.read_text())
d['moving_footage']=dict(provider='Google Flow',resolution='1280x720',fps=24,takes=report)
p.write_text(json.dumps(d,indent=2))
