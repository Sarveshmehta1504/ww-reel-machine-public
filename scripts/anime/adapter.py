"""Test upstream image-projection weights independently of the SD sampler."""
from pathlib import Path
import sys
stack=Path(__file__).resolve().parents[2]/'tools/creative_stack'
sys.path.insert(0,str(stack/'IP-Adapter'))
import torch
from safetensors.torch import load_file
from diffusers.pipelines import controlnet
if not hasattr(controlnet,'MultiControlNetModel'):
    from diffusers.models.controlnets.multicontrolnet import MultiControlNetModel
    controlnet.MultiControlNetModel=MultiControlNetModel
from ip_adapter.ip_adapter import ImageProjModel
weights=load_file(stack/'ip-adapter_sd15.safetensors')
state={k.removeprefix('image_proj.'):v for k,v in weights.items() if k.startswith('image_proj.')}
out,incoming=state['proj.weight'].shape
model=ImageProjModel(out//4,incoming,4)
model.load_state_dict(state)
with torch.inference_mode():
    tokens=model(torch.zeros(1,incoming))
    assert torch.isfinite(tokens).all() and tokens.shape==(1,4,out//4)
print('Projection only',tokens.shape)
