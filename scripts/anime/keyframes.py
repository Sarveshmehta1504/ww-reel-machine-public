"""Size the two original keyframes using ToonCrafter's 64-pixel grid."""
import sys
from pathlib import Path
from PIL import Image,ImageOps
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'tools/creative_stack/ToonCrafter'))
from utils.utils import resize_numpy_image
out=here/'handoff/ToonCrafter'
for cel,index in [(0,1),(8,3)]:
    source=Image.open(here/f'cels/bike{cel}.png')
    padded=ImageOps.pad(source,(960,600),color='white')
    frame=resize_numpy_image(np.array(padded),resize_short_edge=320)
    assert frame.shape==(320,512,3)
    Image.fromarray(frame).save(out/f'ignition_frame{index}.png')
    print(index,frame.shape)
