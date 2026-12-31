from PIL import Image
from pathlib import Path
import sys
base=Path(__file__).resolve().parent
ids=sys.argv[1:]
sheet=Image.new('RGB',(7*171,304*len(ids)))
for n,k in enumerate(ids):
 for j in range(7):
  im=Image.open(base/'output'/k.zfill(2)/f'test{j}.jpg')
  sheet.paste(im.resize((171,304)),(j*171,n*304))
sheet.save('/tmp/films'+ids[0]+'.jpg',quality=93)
