"""Photochemical finish for One More. Inputs are full-frame native 3D exposures."""
import cv2, numpy as np, math,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
from functools import lru_cache
cv2.setNumThreads(2)
W,H=1080,1920
x,y=np.meshgrid(np.linspace(-1,1,270,dtype='f'),np.linspace(-1,1,480,dtype='f'))
edges=cv2.resize((1-.11*x*x-.112*y*y-.058*x*x*y*y),(W,H))[:,:,None]
v=np.arange(256).astype('f')/255
curves=np.array([np.interp(v,[0,.065,.18,.35,.66,.91,1],q) for q in [[.046,.092,.185,.322,.599,.818,.939],[.02,.063,.161,.325,.663,.912,.996],[.01,.034,.113,.286,.711,.949,.998]]]).T
curves=(curves*255).astype('uint8').reshape(256,1,3)
# Cooler shadows. The top light falls off toward the lower right.
tonecurve=np.array([np.interp(np.arange(256),[0,16,38,73,125,186,232,255],z) for z in [[2,17,39,71,117,178,227,255],[0,16,39,68,115,182,235,255],[0,11,29,58,112,177,236,255]]]).T.astype('uint8').reshape(256,1,3)
lum=np.exp(-((x+.41)**2*1.5+(y+.26)**2*1.27))
power=cv2.resize(-.23+.32*lum+.04*(1-y*y),(W,H))[:,:,None]
def grade(raw,f):
 if raw.shape!=(H,W,3):raw=cv2.resize(raw,(W,H),interpolation=cv2.INTER_CUBIC)
 base=cv2.LUT(raw,curves)
 gray=cv2.cvtColor(base,cv2.COLOR_BGR2GRAY)
 base=cv2.addWeighted(base,.837,cv2.cvtColor(gray,cv2.COLOR_GRAY2BGR),.163,0)
 # Remove some stochastic noise but retain the character's stubble and textile weave
 base=cv2.addWeighted(base,.72,cv2.GaussianBlur(base,(5,5),1.14),.28,0)
 thumb=cv2.resize(base,(270,480),interpolation=cv2.INTER_AREA).astype('f')
 m=np.maximum(0,(cv2.cvtColor(thumb,cv2.COLOR_BGR2GRAY)-152)/98)
 light=thumb*(m*m)[:,:,None]
 glow=cv2.GaussianBlur(light,(0,0),3.6)*.165+cv2.GaussianBlur(light,(0,0),13.9)*.38
 glow[:,:,2]*=1.12
 glow+=cv2.GaussianBlur(light,(111,3),28,sigmaY=.63)*.036
 rgb=base.astype('f')*edges
 rgb+=cv2.resize(glow,(W,H))*(1-rgb/255)
 if 89<=f<=125 or 278<=f<336:
  veil=cv2.resize(np.exp(-((x-.49)**2*1.8+(y+.29)**2*5.1)),(W,H))[:,:,None]
  rgb+=veil*(1-rgb/255)*np.array([11,19,26],dtype='f')
 rgb=cv2.LUT(np.clip(rgb,0,255).astype('uint8'),tonecurve).astype('f')
 rgb*=1+power*(1-rgb/255)
 if f in (26,27,28,51,52,53,54,365,366,367,368,369):
  weight={26:.21,27:.68,28:.16,51:.16,52:.49,53:.15,54:.034,365:.44,366:.88,367:.47,368:.25,369:.1}[f]
  rgb=rgb*(1-weight)+np.array([255,255,255],dtype='f')*weight
 return np.clip(rgb,0,255).astype('uint8')
@lru_cache(None)
def font(name,pt):return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+name,pt)
def center(d,x,y,label,ft,col,stroke=0,outline='#0a0e18'):
 l,t,r,b=d.textbbox((0,0),label,font=ft)
 d.text((x-(l+r)*.5,y-(t+b)*.5),label,font=ft,fill=col,stroke_width=stroke,stroke_fill=outline)
cream='#fff1cf';silver='#fbf9ef';dark='#141821';amber='#ffd07b'
def paste(im,pic,x,y,alpha=1):
 a=np.asarray(pic)
 t=a[:,:,3:].astype('f')*(alpha/255)
 h,w=a.shape[:2];result=im[y:y+h,x:x+w]
 result[:]=result*(1-t)+a[:,:,2::-1]*t
def underlay(size,marks,r=8):
 darklayer=Image.new('RGBA',size);marks(ImageDraw.Draw(darklayer),'#0b0c16')
 darklayer=darklayer.filter(ImageFilter.GaussianBlur(r))
 marks(ImageDraw.Draw(darklayer),None)
 return darklayer
lines=[(3,34,'Three hundred weddings.'),(38,88,'Not one photo of Papa.'),(96,130,'Always behind the camera.'),(135,164,'Even at my wedding?'),(168,191,'Papa?'),(197,226,'Your turn. Come here.'),(332,365,'Just one more.')]
@lru_cache(None)
def subtitle(label):
 def marks(d,col):
  center(d,508,68,label,font('Arial Bold.ttf',52),col or silver,6 if col else 2)
 return underlay((1016,142),marks,6)
def caption(im,f):
 for a,b,label in lines:
  if a<=f<=b:paste(im,subtitle(label),16,1340)
 return im
@lru_cache(None)
def heading():
 def marks(d,m):
  center(d,490,107,'One More',font('Baskerville.ttc',196),m or cream)
  for j in [-1,1]:
   d.line((490+j*199,245,490+j*363,245),fill=m or amber,width=2)
   x=490+j*194
   d.polygon([(x-5,245),(x,239),(x+5,245),(x,251)],fill=m or amber)
  center(d,490,245,'E K   A U R',font('Arial Bold.ttf',39),m or amber)
 return underlay((980,301),marks,10)
def focus_overlay(im,f):
 # Optical finder, used only on the first family pose and the timer.
 if 27<=f<=52:
  c=(231,238,240)
  for sx in [-1,1]:
   for sy in [-1,1]:
    X,Y=535+sx*386,884+sy*496
    cv2.line(im,(X,Y),(X-60*sx,Y),c,3,16);cv2.line(im,(X,Y),(X,Y-60*sy),c,3,16)
  dx=int(133-26*min(1,(f-27)/12))
  centerx=540+int(159*min(1,(f-27)/15));cy=839
  for sx in [-1,1]:
   for sy in [-1,1]:
    X,Y=centerx+sx*dx,cy+sy*119
    color=(198,237,148) if f>=42 else c
    cv2.line(im,(X,Y),(X-27*sx,Y),color,3,16);cv2.line(im,(X,Y),(X,Y-27*sy),color,3,16)
  cv2.putText(im,'1/125    F 2.8       ISO 400',(335,1514),cv2.FONT_HERSHEY_SIMPLEX,.874,c,2,cv2.LINE_AA)
 if 262<=f<278:
  n=3 if f<267 else 2 if f<272 else 1
  msg=Image.new('RGBA',(421,161));d=ImageDraw.Draw(msg)
  center(d,210,43,'S E L F   T I M E R',font('Arial Bold.ttf',28),cream,1)
  center(d,210,103,'0'+str(n),font('DIN Condensed Bold.ttf',101),silver,2)
  paste(im,msg,325,1266)
 if f>=366:
  # A warm paper border and title over the exposed portrait
  cv2.rectangle(im,(43,50),(1037,1870),(203,229,249),17,16)
  cv2.rectangle(im,(63,70),(1017,1850),(203,229,249),2,16)
  lower=im[1140:].astype('f');t=np.interp(np.arange(lower.shape[0]),[0,262,615,780],[0,.47,.39,.12]).astype('f')[:,None,None]
  im[1140:]=(1-t)*lower+t*np.array([17,12,7],dtype='f')
  paste(im,heading(),50,1233,min(1,(f-365)/4))
 return im
def cover(im):
 z=im.copy()
 v=np.interp(np.arange(H),[0,160,430,745,H],[.74,.7,.42,0,0]).astype('f')[:,None,None]
 z[:]=z*(1-v)+np.array([22,15,12],dtype='f')*v
 paste(z,heading(),50,232)
 return z
if __name__=='__main__':
 import sys
 for k in sys.argv[1:]:
  i=int(k);p=Path('frames/%04d.jpg'%i)
  raw=cv2.imread(str(p if p.exists() else Path('proof')/p.name))
  im=grade(raw,i)
  if i==344:cv2.imwrite('proof/cover.jpg',cv2.resize(cover(im),(369,656),interpolation=3))
  cv2.imwrite('proof/v%04d.jpg'%i,cv2.resize(caption(focus_overlay(im,i),i),(315,560),interpolation=3))
