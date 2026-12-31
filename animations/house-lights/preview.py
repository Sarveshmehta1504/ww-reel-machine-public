from PIL import Image
from pathlib import Path
import sys,math
ep=sys.argv[1];shots=sys.argv[2:] or sorted([p.stem.split('-')[1] for p in Path('proof').glob(ep+'-*.jpg')],key=float)
n=min(len(shots),5)
canvas=Image.new('RGB',(n*270,math.ceil(len(shots)/n)*480))
for i,t in enumerate(shots):
 a=Image.open(f'proof/{ep}-{t}.jpg').resize((270,480),Image.Resampling.LANCZOS);canvas.paste(a,(i%n*270,i//n*480))
canvas.save('proof/preview'+ep+'.jpg',quality=94)
