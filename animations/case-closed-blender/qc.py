from finish import *
video='Web-Wizard-2027-Blender.mp4'
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,duration,nb_frames,sample_rate,channels,r_frame_rate','-of','json',video]))
cap=cv2.VideoCapture(video)
assert cap.isOpened()
def check(im,f):
 w,y=(455,1597) if f<73 else (465,160) if f<693 else (770,1270)
 a=np.array(logo(w))[:,:,3];h=a.shape[0];x=540-w//2;y-=h//2
 patch=im[y-2:y+h+2,x-2:x+w+2]
 return float(cv2.matchTemplate(cv2.cvtColor(patch,cv2.COLOR_BGR2GRAY),a,cv2.TM_CCOEFF_NORMED).max())
images=[];scores=[];moves=[];prev=None
i=0
while True:
 ok,im=cap.read()
 if not ok:break
 i+=1;scores.append(check(im,i))
 if i in [13,45,83,117,173,225,257,295,333,385,431,479,513,583,625,669,712,734,773,815]:
  images.append(cv2.resize(im,(198,352),interpolation=cv2.INTER_AREA))
 if i%2:
  small=cv2.resize(im[390:1300],(90,75))
  if prev is not None:moves.append(float(np.mean(cv2.absdiff(small,prev))))
  prev=small
cover=check(cv2.imread('Web-Wizard-2027-Cover.jpg'),775)
meta.update(logo_min=min(scores),worst_frame=int(np.argmin(scores)+1),logo_median=float(np.median(scores)),cover=cover,decoded=i,static_pairs=sum(v<.17 for v in moves))
print(meta)
Path('checks.json').write_text(json.dumps(meta,indent=2))
assert i==828 and min(scores)>.85 and cover>.85
cv2.imwrite('Review.jpg',np.vstack([np.hstack(images[j:j+5]) for j in range(0,20,5)]))
sp.run(['ffmpeg','-v','error','-xerror','-i',video,'-f','null','-'],check=True)
