from PIL import Image,ImageDraw
from pathlib import Path
import sys
times=sys.argv[1:] or sorted([x.stem for x in Path('proof').glob('*.jpg')],key=float)
n=min(len(times),7);w=190;h=338
out=Image.new('RGB',(n*w,h*((len(times)+n-1)//n)))
for i,f in enumerate(times):
    im=Image.open('proof/'+f+'.jpg').resize((w,h),Image.Resampling.LANCZOS)
    draw=ImageDraw.Draw(im);draw.text((5,5),str(f),stroke_width=2,stroke_fill='black')
    out.paste(im,(i%n*w,i//n*h))
out.save('proof/board.png')
