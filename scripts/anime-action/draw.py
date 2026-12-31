"""Turn the new action drawings into clean, temporally sampled animation cels."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
STACK=ROOT.parents[1]/'tools/creative_stack'
sys.path[:0]=[str(STACK/p) for p in ['ComfyUI','Practical-RIFE','rife426','FramePack','ToonCrafter']]
import torch, numpy as np, cv2 as cv
from train_log.RIFE_HDv3 import Model
from diffusers_helper.bucket_tools import find_nearest_bucket
import runpy
resize_numpy_image=runpy.run_path(str(STACK/'ToonCrafter/utils/utils.py'))['resize_numpy_image']
from comfy.utils import common_upscale
import torch.nn.functional as F
torch.set_grad_enabled(False)
torch.set_num_threads(4)
device='mps' if torch.backends.mps.is_available() else 'cpu'
net=Model()
net.load_model(str(STACK/'rife426/train_log'),-1)
net.eval()
net.flownet.to(device)
model=json.loads((STACK/'waifu2x/models/vgg_7/art_y/scale2.0x_model.json').read_text())
layers=[(torch.tensor(l['weight'],device=device),torch.tensor(l['bias'],device=device)) for l in model]
def refine(img):
    # Full-resolution luma pass on key drawings, temporal synthesis at half resolution.
    h,w=find_nearest_bucket(960,540)
    b=common_upscale(img,w,h,'bicubic','disabled')
    rgb=b[0].permute(1,2,0).clamp(0,1).contiguous().cpu().numpy()
    yc=cv.cvtColor(rgb,cv.COLOR_BGR2YCrCb)
    v=F.pad(torch.tensor(yc[:,:,0])[None,None],(7,7,7,7),mode='replicate').to(device)
    for k,(weights,bias) in enumerate(layers):
        v=F.conv2d(v,weights,bias)
        if k<len(layers)-1:v=F.leaky_relu(v,.1)
    yc[:,:,0]=v[0,0].cpu().numpy()
    return np.clip(cv.cvtColor(yc,cv.COLOR_YCrCb2BGR)*255+.5,0,255).astype('uint8')
for name in ['mount','bank','skid']:
    sheet=cv.imread('art/'+name+'.png')
    h,w=sheet.shape[0]//2,sheet.shape[1]//4
    poses=[]
    for i in range(8):
        x,y=(i%4)*w,(i//4)*h
        cell=sheet[y+7:y+h-7,x+6:x+w-6]
        # Maintain all of the rider during the bank by overscanning both ends.
        if name=='bank':
            cell=cv.copyMakeBorder(cell,52,52,0,0,cv.BORDER_REPLICATE)
        cell=resize_numpy_image(cell,resize_short_edge=384)
        a=torch.tensor(cell.transpose(2,0,1).copy()[None],device=device,dtype=torch.float32)/255
        a=common_upscale(a,320,576,'bicubic','center').clamp(0,1)
        poses.append(a)
    print(name,'drawing',flush=True)
    for i in range(29):
        target=ROOT/'studio'/f'{name}-{i:02}.jpg'
        if target.exists():continue
        idx,phase=divmod(i,4)
        tensor=poses[idx] if not phase else net.inference(poses[idx],poses[idx+1],phase*.25)
        im=refine(tensor)
        assert cv.imwrite(str(target),im,[cv.IMWRITE_JPEG_QUALITY,98])
        if i%4==0:print(target.name,im.shape,flush=True)
