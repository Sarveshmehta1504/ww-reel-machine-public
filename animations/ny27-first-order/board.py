import sys,cv2,numpy as np
files=sys.argv[1:];A=[cv2.resize(cv2.imread('p'+n+'.jpg'),(225,400)) for n in files];cv2.imwrite('/tmp/nylook.jpg',np.vstack([np.hstack(A[i:i+min(4,len(A))])for i in range(0,len(A),4)]))
