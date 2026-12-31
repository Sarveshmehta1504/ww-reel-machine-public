from pathlib import Path
from PIL import Image
import sys,json
i=int(sys.argv[1]);d=json.load(open(f'out/{i}.json'))
ts=[round(f*d['frames']/30,2) for f in [.004,.04,.12,.24,.38,.53,.67,.78,.89,.966]]
imgs=sorted(Path('proof').glob(f'{i}-*.jpg'),key=lambda p:float(p.stem[2:])) if len(sys.argv)>2 else [Path(f'proof/{i}-{t:g}.jpg') for t in ts]
w,h,col=(320,180,3) if i==3 else (162,288,5)
a=Image.new('RGB',(col*w,((len(imgs)+col-1)//col)*h))
for j,p in enumerate(imgs):
 b=Image.open(p);b.thumbnail((w,h));a.paste(b,(j%col*w,j//col*h))
a.save(f'/tmp/sg{i}.jpg',quality=95)
