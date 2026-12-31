from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2 as cv
from math import sin,cos
def build():
 a=Image.new('RGBA',(1920,1080),'#2a1521');d=ImageDraw.Draw(a)
 for x in range(0,1920,96):
  for k,color in enumerate(['#110f20','#91504a','#502332','#361c28']):
   d.rectangle((x+k*3,0,x+95-k*3,1080),fill=color)
 for y in [45,62,970,990]:
  d.rectangle((0,y,1920,y+6),'#b07648')
 for i,color in enumerate(['#120e1d','#71383b','#bf7348','#794038','#381826','#ebac60','#ffe39f','#a66240','#4a1d22','#180f20','#100f20','#00000000']):
  r=7*i
  d.rounded_rectangle((98+r,48+r,1822-r,984-r),172-r,color)
 for x in (165,1755):
  for y in (120, 911):
   d.ellipse((x-11,y-11,x+11,y+11),'#ffce80',outline='#472128',width=4)
   d.line((x-4,y+4,x+4,y-4),'#54232a',3)
 d.rounded_rectangle((770,28,1150,156),35,'#251726','#e2a55a',7)
 d.text((960,90),'2 0 2 7',font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Baskerville.ttc',78),fill='#ffe8ac',anchor='mm')
 for x in [810,1110]:d.ellipse((x-6,88,x+6,100),'#fac97c')
 for y,col,h in [(905,'#ffdc90',6),(911,'#bd6843',20),(931,'#873534',15),(946,'#170e19',21)]:
  d.rectangle((80,y,1840,y+h),col)
 return cv.cvtColor(np.array(a),cv.COLOR_RGBA2BGRA)
wall=build()
def cabin(a,t):
 # View through the carriage, from distant ranges to passing trackside pines.
 im=cv.resize(a[:272],(2950,977),interpolation=cv.INTER_CUBIC)
 x=int(125+t*212);im=im[:,x:x+1920].copy()
 for layer in range(2):
  b=im.copy()
  for j in range(27):
   xx=int((157*j-t*(865+layer*1035))%4239-160)
   if xx>2100:continue
   h=int(165+104*sin(j*47)+layer*154);y=945-h
   for k in range(6):
    w=int(h*(.055+.029*k));p=y+int(h*.143*k)
    cv.fillConvexPoly(b,np.int32([(xx,p),(xx-w,p+int(.33*h)),(xx+w,p+int(.33*h))]),[(100,74,80),(63,36,41)][layer],cv.LINE_AA)
  im=cv.blur(b,(9+layer*15,1))
 for j in range(3):
  x=int(2400-((t*2950+j*2350)%7050))
  if -70<x<1990:cv.rectangle(im,(x-31,0),(x+31,975),(48,27,31),-1)
 im=cv.blur(im,(6,1))
 b=im.copy()
 for x,w in [(700,158),(890,31),(1800,280)]:
  cv.fillConvexPoly(b,np.int32([(x,0),(x+w,0),(x+w-540,977),(x-540,977)]),(234,245,255))
 im=cv.addWeighted(b,.12,im,.88,0)
 out=wall[:,:,:3].copy();cv.copyTo(im,255-wall[:977,:,3],out[:977])
 z=1.01+.11*t*t
 return cv.warpAffine(out,cv.getRotationMatrix2D((960,510),.21*sin(t*8),z),(1920,1080),borderMode=cv.BORDER_REPLICATE)
