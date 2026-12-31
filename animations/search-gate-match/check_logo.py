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
    pos=(540,960,792) if n!=3 else (960,540,970)
    enter=[73,120.58,38.45][n-1]
    f=cv.VideoCapture(f'out/{n}.mp4')
    checks={};scores=[]
    for t in list(np.arange(0,enter-.02,.8))+[enter-.1,enter+.42,duration-.07]:
        f.set(cv.CAP_PROP_POS_FRAMES,round(t*30))
        ok,frame=f.read()
        if not ok:raise RuntimeError('Could not decode frame at '+str(t))
        if t<enter:
            scores.extend([match(frame,*pos),match(frame,902,1752,156) if n!=3 else match(frame,1596,133,416)])
        else:checks[str(round(t,3))]=match(frame,*pos)
    f.release()
    if max(scores)>.78:raise ValueError('Unexpected early branding')
    print(n,checks,flush=True)
    if min(checks.values())<.87:raise ValueError('Check placement or artwork')
    path=Path(f'out/{n}-checks.json')
    report=json.loads(path.read_text())
    report['logo']={'source':'brand/web-wizard.png','silhouette_match':checks,'first_frame':int(np.ceil(30*enter)),'max_earlier_match':max(scores)}
    path.write_text(json.dumps(report,indent=2))
if __name__=='__main__':
    for n in sys.argv[1:] or [1,2,3]:check(int(n))
