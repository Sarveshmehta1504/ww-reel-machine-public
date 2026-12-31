from finish import *
def review(ns,path):
 imgs=[]
 for i in ns:
  file=f'frames/{i:04}.jpg'
  if Path(file).exists():source=cv2.imread(file)
  else:source=cv2.imread(f'shot{i}.jpg');i=round(i*24)+1
  imgs.append(cv2.resize(cv2.cvtColor(np.array(final(source,i)),cv2.COLOR_RGB2BGR),(230,409),interpolation=cv2.INTER_AREA))
 cv2.imwrite(path,np.vstack([np.hstack(imgs[j:j+4]) for j in range(0,len(imgs),4)]))
if __name__=='__main__':review([21,89,5.4,14.1,24.3,37.9,48.55,112.3],'Test.jpg')
