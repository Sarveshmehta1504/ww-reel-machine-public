from finish import *
import hashlib
video='The-Missing-4000.mp4'
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,duration,nb_frames,sample_rate,channels,r_frame_rate','-of','json',video]))
cap=cv2.VideoCapture(video)
assert cap.isOpened()
def check(im):
 a=np.array(logo(770))[:,:,3];h=a.shape[0];x=155;y=1270-h//2
 patch=im[y-2:y+h+2,x-2:x+772]
 return float(cv2.matchTemplate(cv2.cvtColor(patch,cv2.COLOR_BGR2GRAY),a,cv2.TM_CCOEFF_NORMED).max())
images=[];scores=[];moves=[];prev=None;raw=set()
selected=[18,70,88,126,180,246,340,424,535,586,627,683,747,810,926,987,1033,1100,1181,1355,1420,1511,1555,1641,1702,1799,1883,2022,2133,2258,2353,2440,2481,2571,2699,2717]
i=0
while True:
 ok,im=cap.read()
 if not ok:break
 i+=1
 raw.add(hashlib.sha256(Path(f'frames/{i:04}.jpg').read_bytes()).digest())
 if i>=2646:scores.append(check(im))
 if i in selected:images.append(cv2.resize(im,(189,336),interpolation=cv2.INTER_AREA))
 small=cv2.resize(im[350:1330],(112,102),interpolation=cv2.INTER_AREA)
 if prev is not None:moves.append(float(np.mean(cv2.absdiff(small,prev))))
 prev=small
cover=check(cv2.imread('Web-Wizard-2027-Cover.jpg'))
meta.update(blender_unique=len(raw),logo_min=min(scores),logo_median=float(np.median(scores)),cover=cover,decoded=i,duplicate_pairs=sum(v==0 for v in moves))
print(meta)
Path('checks.json').write_text(json.dumps(meta,indent=2))
cv2.imwrite('Review.jpg',np.vstack([np.hstack(images[j:j+6]) for j in range(0,len(images),6)]))
assert i==len(raw)==2760 and min(scores)>.85 and cover>.85
sp.run(['ffmpeg','-v','error','-xerror','-i',video,'-f','null','-'],check=True)
