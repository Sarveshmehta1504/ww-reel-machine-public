"""Occlude speed trails with IS-Net masks and use AniDoc's sampler for the reverse pickup."""
from pathlib import Path
import numpy as np, cv2 as cv, sys,subprocess
import onnxruntime as rt
S=Path('../../tools/creative_stack').resolve()
sys.path.insert(0,str(S/'AniDoc'))
from process_video_to_14frames import process_videos_and_images
Path('cache/in').mkdir(parents=True,exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i','studio/mount-%02d.jpg','-vf','reverse','-crf','12','-pix_fmt','yuv420p','cache/in/lift.mp4'],check=True)
process_videos_and_images('cache/in','studio/control')
assert len(list(Path('studio/control/lift').glob('*.png')))==14
o=rt.SessionOptions();o.intra_op_num_threads=4
sess=rt.InferenceSession(str(S/'isnetis.onnx'),o,providers=['CPUExecutionProvider'])
for i in range(0,29,4):
    bgr=cv.imread(f'studio/bank-{i:02}.jpg')
    im=np.zeros((1024,1024,3),np.float32)
    im[:,217:807]=cv.resize(bgr[:,:,::-1],(590,1024))/255.
    x=sess.run(None,{sess.get_inputs()[0].name:im.transpose(2,0,1)[None]})[0][0,0,:,217:807]
    mask=cv.resize(x,(480,832))
    out=np.zeros((832,480,4),np.uint8)
    out[:,:,:3]=bgr
    out[:,:,3]=(mask.clip(0,1)*255).astype(np.uint8)
    cv.imwrite(f'studio/mask-{i:02}.png',out)
    print(i,np.mean(mask),flush=True)
