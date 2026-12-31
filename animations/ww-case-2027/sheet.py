import cv2,numpy as np
def sheet(files):
 frames=[cv2.resize(cv2.imread(f'proof/{i}.jpg'),(234,416)) for i in files]
 cv2.imwrite('/tmp/wwsheet.jpg',np.vstack([np.hstack(frames[:4]),np.hstack(frames[4:])]))
sheet([.4,3.5,6,8,16.5,19.8,24,27])
