import cv2,numpy as np,json
motion=json.load(open('motion.json'))
def talk(a,j):
 imgs=[]
 for i in range(a,a+32,2):
  img=cv2.imread(f'frames/{i:04}.jpg')
  h,w=img.shape[:2]
  im=img[int(.29*h):int(.597*h),int(.22*w):int(.79*w)]
  imgs.append(cv2.resize(im,(174,174),interpolation=cv2.INTER_AREA))
 cv2.imwrite(f'Speaking-{j}.jpg',np.vstack([np.hstack(imgs[n:n+4]) for n in range(0,16,4)]))
talk(114,0)
talk(166,1)
