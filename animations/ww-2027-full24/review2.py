import cv2,numpy as np,json
from finish import final
def frame(f):return cv2.imread(f'frames/{f:04}.jpg')
ims=[]
for f in [276,328,383,434,475,513]:
 im=final(frame(f),f)
 ims.append(cv2.resize(cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR),(214,380)))
cv2.imwrite('Second.jpg',np.vstack([np.hstack(ims[:3]),np.hstack(ims[3:])]))
d=json.load(open('motion.json'))
a=[]
for f in range(359,383,2):
 im=frame(f);a.append(cv2.resize(im[365:693,175:560],(200,170)))
cv2.imwrite('Reply.jpg',np.vstack([np.hstack(a[i:i+4]) for i in [0,4,8]]))
print(np.array(d['tracks'][1][358:382:2])[:,0])
