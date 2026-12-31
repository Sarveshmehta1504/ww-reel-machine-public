import sys,cv2,numpy as np
from pathlib import Path
root=Path(__file__).parent
def sheet(images,out,columns=6,width=225):
 h=round(width*16/9)
 pic=np.zeros((h*((len(images)+columns-1)//columns),columns*width,3),np.uint8)
 for j,(n,frame) in enumerate(images):
  y,x=divmod(j,columns)
  b=cv2.resize(frame,(width,h),interpolation=cv2.INTER_AREA)
  cv2.putText(b,str(n),(6,19),0,.45,(240,240,240),1,cv2.LINE_AA)
  pic[y*h:(y+1)*h,x*width:(x+1)*width]=b
 cv2.imwrite(str(root/out),pic,[1,94])
if __name__=='__main__':
 nums=[1,23,33,62,88,113,139,178,195,214,224,235,245,258,293,312,347,377]
 sheet([(x,cv2.imread('proof/%03d.jpg'%x)) for x in nums],'proof/contact.jpg')
