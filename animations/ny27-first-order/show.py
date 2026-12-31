from finish import *
for t in sys.argv[1:]:
 f=round(float(t)*24)+1
 path=Path(f'frames/{f:04}.jpg')
 im=final(cv2.imread(str(path) if path.exists() else 'p'+t+'.jpg'),f)
 im.resize((450,800)).save('pq'+t+'.jpg',quality=94)
