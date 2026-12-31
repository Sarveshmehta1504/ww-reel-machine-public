"""R7 visible corner cleanup for these 720p Flow clips, before titles and final encode."""
from pathlib import Path
import json,sys,subprocess as sp
sys.path.insert(0,'../..')
from reelmachine.watermark import clean_video
test='--sample' in sys.argv
for f in ['proof','flow']:Path(f).mkdir(exist_ok=True)
source='flow/unclean.mp4'
def run(*args):sp.run(['ffmpeg','-y','-v','error',*args],check=True)
# The native 720p tool centres the stencil at x=1184, y=624. These takes have
# the sparkle at 1160,600. Align only a temporary plate. Keep full framing.
sampling=['-vf','select=not(mod(n\\,120)),pad=1304:744:24:24,crop=1280:720:0:0,setpts=N/(30*TB)','-r','30'] if test else ['-vf','pad=1304:744:24:24,crop=1280:720:0:0']
run('-i',source,*sampling,'-c:v','libx264','-crf','10','-preset','veryfast','proof/aligned.mp4')
r=clean_video('proof/aligned.mp4','proof/fixed.mp4',backend='wmr',force=True,variant='720p-1',timeout=620)
print(r['backend'],r['ok'],flush=True)
if test:
 run('-i','proof/fixed.mp4','-vf','crop=196:138:1084:554,tile=5x2','-frames:v','1','proof/check.png')
 sys.exit()
Path('proof/cleanup.json').write_text(json.dumps({k:r[k] for k in ['backend','pre_probe','post_probe','ok']},indent=2))
# Clean isolated ringing at the contour after inversion, retaining the image inside.
import cv2 as cv,numpy as np
cv.setNumThreads(1)
src=cv.VideoCapture(source)
clean=cv.VideoCapture('proof/fixed.mp4')
proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-an','-c:v','libx264','-crf','12','-preset','veryfast','-pix_fmt','yuv420p','flow/edit.mp4'],stdin=sp.PIPE)
count=0
y,x=np.mgrid[:80,:80]
d=np.hypot(abs(x-39.5)-32,abs(y-39.5)-32)
border=np.uint8((abs(d-33)<2.0)&(abs(x-39.5)<26)&(abs(y-39.5)<26))*255
while True:
 ok,v=src.read()
 if not ok:break
 if count>=1154:
  proc.stdin.write(v.tobytes());count+=1;continue
 ok,f=clean.read()
 assert ok
 roi=f[584:664,1144:1224].copy()
 soft=cv.inpaint(roi,border,3,cv.INPAINT_NS)
 v[560:640,1120:1200]=cv.GaussianBlur(soft,(5,5),.86)
 proc.stdin.write(v.tobytes())
 count+=1
proc.stdin.close()
assert proc.wait()==0 and count==1226
src.release();clean.release()
