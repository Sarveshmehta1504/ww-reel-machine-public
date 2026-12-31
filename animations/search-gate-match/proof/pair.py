import cv2 as cv,numpy as np,json
for i in [1,2,3]:
 d=json.load(open(f'out/{i}.json'))
 ref=cv.imread('/tmp/wizstudy.jpg')
 w,h=(125,222) if i<3 else (250,140)
 pairs=[]
 for j,f in enumerate([.004,.04,.12,.24,.38,.53,.67,.78,.89,.966]):
  t=round(f*d['frames']/30,2)
  x,y=(j*w,(i-1)*230) if i!=3 else (j%5*w,460+140*(j//5))
  a=ref[y:y+h,x:x+w]
  p=f'proof/{i}-{t:g}.jpg'
  b=cv.imread(p)
  if b is None:break
  pairs.append(np.hstack((a,cv.resize(b,(w,h),interpolation=cv.INTER_AREA),np.zeros((h,6,3),'uint8'))))
 if len(pairs)==10:
  n=5 if i!=3 else 2
  cv.imwrite(f'/tmp/against{i}.jpg',np.vstack([np.hstack(pairs[k:k+n]) for k in range(0,10,n)]))
