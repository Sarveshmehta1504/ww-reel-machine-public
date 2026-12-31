import cv2,numpy as np,sys
def mosaic(frames,file='proof/pass.jpg',cols=5,w=216):
 cv2.setNumThreads(2);h=round(w*16/9)
 canvas=np.zeros((h*((len(frames)+cols-1)//cols),w*cols,3),np.uint8)
 for j,(f,img) in enumerate(frames):
  y,x=divmod(j,cols)
  if img is None:continue
  pic=cv2.resize(img,(w,h),interpolation=3)
  cv2.putText(pic,str(f),(8,22),0,.45,(240,240,240),1,16)
  canvas[y*h:(y+1)*h,x*w:(x+1)*w]=pic
 cv2.imwrite(file,canvas,[1,95])
if __name__=='__main__':mosaic([(i,cv2.imread('frames/%04d.jpg'%i)) for i in map(int,sys.argv[1:])])
