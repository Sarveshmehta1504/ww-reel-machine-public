"""LTX's conditioning path produces a portrait coastal backdrop for the running cels."""
from PIL import Image
from ltx_video.inference import load_image_to_tensor_with_resize_and_crop
import numpy as np
src=Image.open('art/road.png').convert('RGB')
x=load_image_to_tensor_with_resize_and_crop(src,1216,704)
print(x.shape)
Image.fromarray(np.rint((x[0,:,0].permute(1,2,0).numpy()+1)*127.5).clip(0,255).astype('uint8')).save('studio/gallery.png')
