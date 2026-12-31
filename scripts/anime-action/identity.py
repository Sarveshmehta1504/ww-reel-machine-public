"""Use the adapter's ViT-H reference encoder and real projection weights for continuity comparison."""
from pathlib import Path
import sys,torch,json
from PIL import Image
from safetensors.torch import load_file
from transformers import CLIPImageProcessor,CLIPVisionModelWithProjection
stack=Path(__file__).resolve().parents[2]/'tools/creative_stack'
sys.path.insert(0,str(stack/'IP-Adapter'))
from diffusers.pipelines import controlnet
if not hasattr(controlnet,'MultiControlNetModel'):
    from diffusers.models.controlnets.multicontrolnet import MultiControlNetModel
    controlnet.MultiControlNetModel=MultiControlNetModel
from ip_adapter.ip_adapter import ImageProjModel
torch.set_grad_enabled(False)
model=ImageProjModel(768,1024,4)
model.load_state_dict({k[11:]:v for k,v in load_file(stack/'ip-adapter_sd15.safetensors').items() if k.startswith('image_proj.')})
encoder=CLIPVisionModelWithProjection.from_pretrained(stack/'clip-h',local_files_only=True,dtype=torch.float16).eval().to('mps')
processor=CLIPImageProcessor()
def emb(img):
    inputs=processor(images=img,return_tensors='pt').pixel_values.half().to('mps')
    return model(encoder(pixel_values=inputs).image_embeds.cpu().float()).flatten()
ref=emb(Image.open('art/reference.png').convert('RGB'))
scores={}
for name in ['bank','skid']:
    sheet=Image.open('art/'+name+'.png').convert('RGB')
    w,h=sheet.width//4,sheet.height//2
    for i in range(8):
        x,y=i%4*w,i//4*h
        v=emb(sheet.crop((x,y,x+w,y+h)))
        scores[f'{name}-{i*4:02}']=round(torch.cosine_similarity(ref,v,dim=0).item(),5)
Path('studio/reference.json').write_text(json.dumps(scores,indent=2))
print(scores)
