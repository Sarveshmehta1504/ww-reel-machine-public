"""Make native image conditioning inputs. No generative checkpoint needed."""
from pathlib import Path
import sys
from PIL import Image,ImageOps
here=Path(__file__).resolve().parent
stack=here.parents[1]/'tools/creative_stack'
sys.path.insert(0,str(stack/'FramePack'))
from diffusers_helper.bucket_tools import find_nearest_bucket
out=here/'handoff'
im=Image.open(out/'headlight.jpg')
h,w=find_nearest_bucket(im.height,im.width)
ImageOps.fit(im,(w,h),Image.Resampling.LANCZOS).save(out/'FramePack.png')
print('FramePack bucket',w,h,flush=True)
from ltx_video.inference import load_image_to_tensor_with_resize_and_crop
from safetensors.torch import save_file
result=load_image_to_tensor_with_resize_and_crop(im,768,448)
assert tuple(result.shape)==(1,3,1,768,448)
save_file({'conditioning':result.contiguous()},out/'LTX.safetensors')
print('LTX input',result.shape)
