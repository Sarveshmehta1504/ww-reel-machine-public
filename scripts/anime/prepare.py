"""Build reusable cels with the installed ComfyUI, waifu2x, RIFE and IS-Net models."""
import sys,json
from pathlib import Path
import numpy as np
import cv2 as cv
import torch
import torch.nn.functional as F

BASE=Path(__file__).resolve().parent
STACK=BASE.parents[1]/'tools/creative_stack'
A=BASE/'assets'
OUT=BASE/'cels'
OUT.mkdir(exist_ok=True)
sys.path[:0]=[str(STACK/p) for p in ['ComfyUI','Practical-RIFE','rife426']]
from comfy.utils import common_upscale
torch.set_grad_enabled(False)
torch.set_num_threads(4)
device='mps' if torch.backends.mps.is_available() else 'cpu'
def read(name):
    return cv.imread(str(A/f'{name}.png'))
def write(name,im):
    assert cv.imwrite(str(OUT/f'{name}.png'),im)
    print(name,im.shape,flush=True)

def enhance():
    # The original Torch7 VGG-7 art_y model takes 2x bicubic luminance.
    model=json.loads((STACK/'waifu2x/models/vgg_7/art_y/scale2.0x_model.json').read_text())
    layers=[(torch.tensor(l['weight'],device=device),torch.tensor(l['bias'],device=device)) for l in model]
    for name in ['start','end','bridge']:
        sheet=read(name)
        if sheet is None: continue
        h,w=np.array(sheet.shape[:2])//2
        for j in range(4):
            y,x=j//2*h,j%2*w
            im=sheet[y+6:y+h-6,x+6:x+w-6]
            b=common_upscale(torch.tensor(im.transpose(2,0,1)[None],dtype=torch.float32)/255,im.shape[1]*2,im.shape[0]*2,'bicubic','disabled')
            rgb=b[0].permute(1,2,0).clamp(0,1).contiguous().numpy()
            yc=cv.cvtColor(rgb,cv.COLOR_BGR2YCrCb)
            src=F.pad(torch.tensor(yc[:,:,0])[None,None],(7,7,7,7),mode='replicate')
            for offset in range(0,len(rgb),192):
                v=src[:,:,offset:offset+206].to(device)
                for k,(weights,bias) in enumerate(layers):
                    v=F.conv2d(v,weights,bias)
                    if k<len(layers)-1:v=F.leaky_relu(v,.1)
                yc[offset:offset+192,:,0]=v[0,0].cpu().numpy()
            write(name+str(j),np.clip(cv.cvtColor(yc,cv.COLOR_YCrCb2BGR)*255+.5,0,255).astype('uint8'))

def matte():
    import onnxruntime as rt
    opts=rt.SessionOptions()
    opts.intra_op_num_threads=4
    session=rt.InferenceSession(str(STACK/'isnetis.onnx'),opts,providers=['CPUExecutionProvider'])
    for name,i in [('start',1),('start',3),('end',0),('end',3),('bridge',2)]:
        frame=cv.imread(str(OUT/f'{name}{i}.png'))
        if frame is None:continue
        rgb=cv.resize(frame,(1024,1024))[:,:,::-1].transpose(2,0,1)[None].astype('float32')/255
        mask=session.run(None,{session.get_inputs()[0].name:rgb})[0][0,0]
        write(f'mask{name}{i}',cv.resize((mask.clip(0,1)*255).astype('uint8'),frame.shape[1::-1]))

def rider():
    from train_log.RIFE_HDv3 import Model
    net=Model()
    net.load_model(str(STACK/'rife426/train_log'),-1)
    net.eval()
    im=read('cycle')
    poses=[]
    for i,(x,y,w,h) in enumerate([(0,0,768,532),(789,0,747,532),(5,483,763,541),(803,497,733,527)]):
        p=im[y:y+h,x:x+w].copy()
        if i==1:p[510:,210:470]=255
        if i==2:p[:70,:300]=255
        if i==3:p[:42,:215]=255
        # Align the rear axle across changes in posture.
        ax,ay=[(139,422),(139,422),(139,422),(153,414)][i]
        p=cv.warpAffine(p,np.float32([[1,0,140-ax],[0,1,430-ay]]),(768,576),borderValue=(255,255,255))
        write('bike'+str(i*4),p)
        poses.append(torch.from_numpy(p.transpose(2,0,1).copy())[None].float()/255)
    for i in range(3):
        for j in [1,2,3]:
            mid=net.inference(poses[i],poses[i+1],j/4)[0].permute(1,2,0).numpy()
            write(f'bike{i*4+j}',(mid.clip(0,1)*255).astype('uint8'))
if __name__=='__main__':
    for f in sys.argv[1:] or ['rider','enhance','matte']:
        {'rider':rider,'enhance':enhance,'matte':matte}[f]()
