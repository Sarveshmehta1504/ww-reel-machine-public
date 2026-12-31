import mediapipe as mp
import numpy as np,json
from pathlib import Path
with mp.tasks.vision.FaceLandmarker.create_from_options(mp.tasks.vision.FaceLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path='/tmp/face4.task'),num_faces=1,min_face_detection_confidence=.38)) as tracker:
 img=mp.Image.create_from_file('Family.png').numpy_view()
 h,w=img.shape[:2]
 print(w,h)
 data=[]
 for i in range(4):
  a=np.ascontiguousarray(img[i//2*h//2:(1+i//2)*h//2,i%2*w//2:(1+i%2)*w//2,:3])
  out=tracker.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=a))
  pts=np.array([(p.x,p.y,p.z) for p in out.face_landmarks[0]])
  print(i,len(pts),np.round(pts[[10,152,234,454,1,33,263,468,473,13,14,61]],3))
  data.append(pts.tolist())
 Path('points.json').write_text(json.dumps(data))
