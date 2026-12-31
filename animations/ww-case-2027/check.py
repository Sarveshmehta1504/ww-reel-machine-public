import cv2,numpy as np,json,subprocess as sp
from pathlib import Path
movie=Path('Web-Wizard-2027-Case-Closed.mp4')
def stamp(t):
 m=round(t*1000)
 return f'00:00:{m//1000:02d},{m%1000:03d}'
Path('Dialogue.srt').write_text(''.join(f"{i+1}\n{stamp(l['start'])} --> {stamp(l['stop'])}\n{l['c']}\n\n" for i,l in enumerate(json.loads(Path('caps.json').read_text()))))
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,duration,nb_frames,sample_rate,channels,r_frame_rate','-of','json',str(movie)]))
print(meta,flush=True)
logo=cv2.imread('maps/logo.png',-1)[410:680,30:1050,3]
def score(im,w,y):
 h=round(w*270/1020)
 patch=im[y-h//2-6:y+h//2+7,540-w//2-6:540+w//2+7]
 return float(cv2.matchTemplate(cv2.cvtColor(patch,cv2.COLOR_BGR2GRAY),cv2.resize(logo,(w,h)),cv2.TM_CCOEFF_NORMED).max())
cap=cv2.VideoCapture(str(movie));frames=[];scores=[];i=0;best=-1
while True:
 ok,im=cap.read()
 if not ok:break
 if i in [18,63,108,180,240,303,351,420,498,582,654,717,786,814,851,899]:frames.append(cv2.resize(im,(225,400),interpolation=cv2.INTER_AREA))
 scores.append(max(score(im,500,165) if i<770 else 0,score(im,765,1195) if i>740 else 0))
 if i in range(800,909,3):
  a=im[130:690,:,2].mean()+im[:460,:,1].mean()
  if a>best:best=a;cover=im.copy();ci=i
 i+=1
cv2.imwrite('Web-Wizard-2027-Cover.jpg',cover,[1,98])
cv2.imwrite('Scenes.jpg',np.vstack([np.hstack(frames[j:j+4]) for j in range(0,16,4)]))
meta.update(frames=i,cover_frame=ci,logo_min=min(scores),weakest=int(np.argmin(scores)),logo_median=float(np.median(scores)))
Path('checks.json').write_text(json.dumps(meta,indent=2))
print(meta)
assert i==930 and min(scores)>.7
sp.run(['ffmpeg','-v','error','-xerror','-i',str(movie),'-f','null','-'],check=True)
