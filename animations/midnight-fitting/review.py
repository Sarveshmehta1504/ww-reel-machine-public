from PIL import Image
from pathlib import Path
import sys, math
i=sys.argv[1]
p=sorted(Path('proof').glob(i+'-*.jpg'),key=lambda x:float(x.stem[2:]))
w,h,cols=(170,302,6) if i!='3' else (365,205,3)
a=Image.new('RGB',(cols*w,math.ceil(len(p)/cols)*h))
for j,f in enumerate(p):a.paste(Image.open(f).resize((w,h)),(w*(j%cols),h*(j//cols)))
a.save('/tmp/r'+i+'.jpg',quality=92)
