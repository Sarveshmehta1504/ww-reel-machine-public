"""Check every frame and the decoded audio, then produce review stills."""
import json
import subprocess
from pathlib import Path
import cv2
import numpy as np

movie = 'saltwind.mp4'
streams = json.loads(subprocess.check_output([
    'ffprobe','-v','error','-show_streams','-of','json',movie]))['streams']
v = next(x for x in streams if x['codec_type']=='video')
a = next(x for x in streams if x['codec_type']=='audio')
capture = cv2.VideoCapture(movie)
samples = [1,40,95,109,145,190,193,237,294]
panels,brightness,motion = [],[],[]
previous=None
while True:
    ok, frame = capture.read()
    if not ok:
        break
    i = len(brightness)
    if i in samples:
        panels.append(cv2.resize(frame,(270,480),interpolation=cv2.INTER_AREA))
    if i==193:
        cv2.imwrite('cover.jpg',frame,[cv2.IMWRITE_JPEG_QUALITY,96])
    small=cv2.cvtColor(cv2.resize(frame,(144,256),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    brightness.append(float(np.mean(small)))
    if previous is not None:
        motion.append(float(np.mean(cv2.absdiff(small,previous))))
    previous=small
capture.release()
audio=np.frombuffer(subprocess.check_output([
    'ffmpeg','-v','error','-i',movie,'-map','0:a:0','-f','f32le','-']),dtype='<f4')
peak=float(abs(audio).max())
tests={
    'vertical': (v['width'],v['height'])==(1080,1920),
    'fps':v['avg_frame_rate']=='30/1',
    'runtime':all(abs(float(s['duration'])-10)<.05 for s in [v,a]),
    'codecs':v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and a['codec_name']=='aac',
    'decoded':len(brightness)==300,
    'no_blank_frames':min(brightness)>10 and max(brightness)<245,
    'no_frozen_frames':min(motion)>.1,
    'stereo_audio':a['channels']==2 and .05<peak<1.0,
}
report={'pass':all(tests.values()),'tests':tests,'frames':len(brightness),'fps':v['avg_frame_rate'],
        'seconds':v['duration'],'peak':peak,'min_frame_difference':min(motion),
        'largest_changes':np.argsort(motion)[-5:].tolist(),'review_frames':samples}
Path('checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
if not report['pass']:
    raise SystemExit('Review checks.json')
cv2.imwrite('shots.jpg',np.vstack([np.hstack(panels[i:i+3]) for i in range(0,9,3)]),[cv2.IMWRITE_JPEG_QUALITY,94])
