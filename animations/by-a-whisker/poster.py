from titles import get,comp,cv2
cv2.setNumThreads(2)
cv2.imwrite('By-a-Whisker-Poster.jpg',comp(get(25,False),360,False),[1,98])
