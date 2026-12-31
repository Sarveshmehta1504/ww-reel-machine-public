from pathlib import Path
from PIL import Image
import sys
im=Image.new('RGB',(198*min(5,len(sys.argv)-1),352*((len(sys.argv)+3)//5)))
for i,p in enumerate(sys.argv[1:]):
 im.paste(Image.open(p).resize((198,352)),(198*(i%5),352*(i//5)))
im.save('/tmp/mac4.jpg',quality=94)
