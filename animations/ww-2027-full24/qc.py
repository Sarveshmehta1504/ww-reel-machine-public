from finish import *
video='Web-Wizard-2027-24fps.mp4'
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,duration,nb_frames,sample_rate,channels,r_frame_rate','-of','json',video]))
cap=cv2.VideoCapture(video)
assert cap.isOpened()
def check(im,f):
 w,y=(455,1597) if f<66 else (465,160) if f<1057 else (770,1270)
 a=np.array(logo(w))[:,:,3];h=a.shape[0];x=540-w//2;y-=h//2
 patch=im[y-2:y+h+2,x-2:x+w+2]
 return float(cv2.matchTemplate(cv2.cvtColor(patch,cv2.COLOR_BGR2GRAY),a,cv2.TM_CCOEFF_NORMED).max())
images=[];scores=[];moves=[];prev=None
i=0
while True:
 ok,im=cap.read()
 if not ok:break
 i+=1;scores.append(check(im,i))
 if i in [20,57,78,109,149,184,238,275,331,387,409,432,464,505,574,653,687,753,836,905,946,993,1032,1103,1136]:
  images.append(cv2.resize(im,(198,352),interpolation=cv2.INTER_AREA))
 if True:
  small=cv2.resize(im[390:1300],(90,75))
  if prev is not None:moves.append(float(np.mean(cv2.absdiff(small,prev))))
  prev=small
cover=check(cv2.imread('Web-Wizard-2027-Cover.jpg'),1136)
import hashlib
raw=[hashlib.sha256(Path(f'frames/{x:04}.jpg').read_bytes()).digest() for x in range(1,1177)]
assert len(set(raw))==1176
meta.update(blender_frames=len(set(raw)),logo_min=min(scores),worst_frame=int(np.argmin(scores)+1),logo_median=float(np.median(scores)),cover=cover,decoded=i,static_pairs=sum(v<.17 for v in moves))
print(meta)
Path('checks.json').write_text(json.dumps(meta,indent=2))
assert i==1176 and min(scores)>.85 and cover>.85
cv2.imwrite('Review.jpg',np.vstack([np.hstack(images[j:j+5]) for j in range(0,len(images),5)]))
sp.run(['ffmpeg','-v','error','-xerror','-i',video,'-f','null','-'],check=True)
