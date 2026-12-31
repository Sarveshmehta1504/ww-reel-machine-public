from pathlib import Path
import cv2 as cv,json,numpy as np,sys
cv.setNumThreads(1)
for arg in sys.argv[1:]:
 i=int(arg)
 d=json.load(open(f'out/{i}.json'))
 cap=cv.VideoCapture(f'out/{i}.mp4')
 ref=cv.imread('review/study.jpg')
 w,h=(125,222) if i<3 else (250,140)
 pairs=[]
 for j,f in enumerate([.004,.04,.12,.24,.38,.53,.67,.78,.89,.966]):
  cap.set(cv.CAP_PROP_POS_FRAMES,round(f*d['frames']))
  ok,img=cap.read()
  assert ok
  x,y=(j*w,(i-1)*230) if i!=3 else (j%5*w,460+140*(j//5))
  a=ref[y:y+h,x:x+w]
  pair=np.hstack((a,cv.resize(img,(w,h),interpolation=cv.INTER_AREA)))
  label=np.full((29,w*2,3),25,np.uint8)
  for text,left in [('REFERENCE',5),('WEB WIZARD',w+5)]:
   cv.putText(label,text,(left,19),cv.FONT_HERSHEY_DUPLEX,.45,(190,229,183) if left>6 else (231,231,231),1,cv.LINE_AA)
  pairs.append(np.hstack((np.vstack((label,pair)),np.zeros((h+29,10,3),'uint8'))))
 cap.release()
 n=5 if i!=3 else 2
 cv.imwrite(f'review/{i}.jpg',np.vstack([np.hstack(pairs[k:k+n]) for k in range(0,10,n)]),[cv.IMWRITE_JPEG_QUALITY,95])
