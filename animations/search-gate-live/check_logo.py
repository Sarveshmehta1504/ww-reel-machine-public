"""Check the supplied alpha silhouette against representative decoded video frames."""
from pathlib import Path
import cv2 as cv
import json, numpy as np, sys
cv.setNumThreads(1)
alpha=cv.imread('brand/web-wizard.png',cv.IMREAD_UNCHANGED)[420:672,42:1042,3]
def match(frame, x,y,width):
    height=int(round(width*.252))
    x1,y1=round(x-width/2),round(y-height/2)
    sample=frame[y1-5:y1+height+5,x1-5:x1+width+5]
    reference=cv.resize(alpha,(width,height),interpolation=cv.INTER_AREA)
    score=cv.matchTemplate(cv.cvtColor(sample,cv.COLOR_BGR2GRAY),reference,cv.TM_CCOEFF_NORMED)
    return round(float(score.max()),4)
def check(n):
    duration=json.loads(Path(f"out/{n}.json").read_text())["frames"]/30
    positions=([(0.5,902,1752,156),(round(duration*.53,2),902,1752,156),(round(duration*.86,2),902,1752,156)] if n!=3 else [(39.75,960,540,970)])
    if n==2:positions.append((duration-.61,540,716,786))
    f=cv.VideoCapture(f'out/{n}.mp4')
    checks={}
    for t,*position in positions:
        f.set(cv.CAP_PROP_POS_FRAMES,round(t*30))
        ok,frame=f.read()
        if not ok:raise RuntimeError('Could not decode frame at '+str(t))
        checks[str(t)]=match(frame,*position)
    f.release()
    checks['cover']=match(cv.imread(f'out/{n}-cover.jpg'),*positions[0][1:]) if n!=3 else match(cv.imread('out/3-cover.jpg'),1596,133,416)
    print(n,checks,flush=True)
    if min(checks.values())<.87:raise ValueError('Check placement or artwork')
    path=Path(f'out/{n}-checks.json')
    report=json.loads(path.read_text())
    report['logo']={'source':'brand/web-wizard.png','silhouette_match':checks}
    path.write_text(json.dumps(report,indent=2))
if __name__=='__main__':
    for n in sys.argv[1:] or [1,2,3]:check(int(n))
