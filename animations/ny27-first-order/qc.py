from finish import *
import hashlib
video='First-Order-2027.mp4'
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,duration,nb_frames,sample_rate,channels,r_frame_rate','-of','json',video]))
def logo_score(im,w,y):
 a=np.array(logo(w))[:,:,3];h=a.shape[0];x=(1080-w)//2;y-=h//2
 patch=im[y-2:y+h+2,x-2:x+w+2]
 return float(cv2.matchTemplate(cv2.cvtColor(patch,cv2.COLOR_BGR2GRAY),a,cv2.TM_CCOEFF_NORMED).max())
cap=cv2.VideoCapture(video)
shots=[.98,3.4,5.1,6.46,8.3,10.48,11.58,12.62,13.26,14.5,15.88,16.73,18.7,21.2,23.47,24.85,26.48,27.73,30.47,32.48,35.3,38.55,41.2,43.62,46.4,47.3,48.75,51.68,52.31,53.12,54.44,55.86,57.73,58.98,60.62,63.54]
select={round(t*24)+1 for t in shots}
images=[];hashes=set();prev=None;dups=[];scores=[];i=0
while True:
 ok,im=cap.read()
 if not ok:break
 i+=1;t=(i-1)/24
 hashes.add(hashlib.sha256(Path(f'frames/{i:04}.jpg').read_bytes()).digest())
 if i>=1474:scores.append(logo_score(im,770,1378))
 elif 40.69<=t<46.83:scores.append(logo_score(im,658,191 if t<42.62 else 359))
 if i in select:images.append(cv2.resize(im,(234,416),interpolation=cv2.INTER_AREA))
 small=cv2.resize(im,(170,302),interpolation=cv2.INTER_AREA)
 if prev is not None and np.array_equal(prev,small):dups.append(i)
 prev=small
cover=logo_score(cv2.imread('Web-Wizard-2027-Cover.jpg'),770,1378)
meta.update(blender_unique=len(hashes),branded_frames=len(scores),logo_min=min(scores),cover=cover,decoded=i,duplicates=dups)
print(meta)
Path('checks.json').write_text(json.dumps(meta,indent=2))
cv2.imwrite('Review.jpg',np.vstack([np.hstack(images[j:j+6]) for j in range(0,len(images),6)]))
assert i==len(hashes)==1608 and min(scores)>.85 and cover>.85 and not dups
sp.run(['ffmpeg','-v','error','-xerror','-i',video,'-f','null','-'],check=True)
