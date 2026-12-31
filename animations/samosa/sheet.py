from PIL import Image
import sys,math
frames=sys.argv[1:]
n=min(5,len(frames))
im=Image.new('RGB',(n*270,480*math.ceil(len(frames)/n)))
for j,i in enumerate(frames):
 im.paste(Image.open('proof/'+i+'.jpg').resize((270,480)),(j%n*270,j//n*480))
im.save('proof/layout.jpg',quality=91)
