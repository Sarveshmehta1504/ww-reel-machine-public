"""Composite original character IDs and title. Output video range BT.709 at 24 fps."""
import os,sys,subprocess as sp,cv2
from pathlib import Path
from titles import get,comp
os.chdir(Path(__file__).resolve().parent)
cv2.setNumThreads(3)
def encode(wide):
 name='By-a-Whisker-'+('Cinema' if wide else 'Reel')
 size='1920x1080' if wide else '1080x1920'
 ff=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',size,'-r','24','-i','pipe:0','-i','mix.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','5','-crf','15','-maxrate','23M','-bufsize','36M','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=By a Whisker','-metadata','comment=An original 3D short • Reel Machine R12',name+'.tmp.mp4'],stdin=sp.PIPE)
 for f in range(1,385):
  frame=get(f,wide)
  if f==349:cv2.imwrite(name+'-Cover.jpg',frame,[1,97])
  if f%48==0:print(name,f,flush=True)
  ff.stdin.write(memoryview(frame))
 ff.stdin.close()
 if ff.wait():raise RuntimeError('FFmpeg encode failed')
 os.replace(name+'.tmp.mp4',name+'.mp4')
for aspect in sys.argv[1:] or ['reel','cinema']:encode(aspect=='cinema')
