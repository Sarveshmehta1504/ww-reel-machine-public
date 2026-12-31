import numpy as np,json
from pathlib import Path
verts=np.array([[float(x) for x in l.split()[1:]] for l in open('canonical.obj') if l.startswith('v ')])
faces=[[int(x.split('/')[0])-1 for x in l.split()[1:]] for l in open('canonical.obj') if l.startswith('f ')]
samples=np.array(json.load(open('points.json')))
from collections import Counter
edges=Counter(tuple(sorted((x,y))) for v in faces for x,y in zip(v,v[1:]+v[:1]))
outline=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
Ltop=[33,246,161,160,159,158,157,173,133]
Lbottom=[33,7,163,144,145,153,154,155,133]
Rtop=[362,398,384,385,386,387,388,466,263]
Rbottom=[362,382,381,380,374,373,390,249,263]
mt=[78,191,80,81,82,13,312,311,310,415,308]
mb=[78,95,88,178,87,14,317,402,318,324,308]
if __name__=='__main__':
 print(len(faces),sum(v==1 for v in edges.values()))
 for group in [outline,Ltop,Lbottom,Rtop,Rbottom,mt,mb]:
  print(len(group),sum(edges[tuple(sorted((a,b)))]==1 for a,b in zip(group,group[1:])))
 for i in [0,2]:
  print(np.round(samples[i,[10,338,297,332,284,251,389,356,454,152,1,168,4,9,199,78,291,13,14,33,133,159,145]],3))
 print(verts[[10,152,234,1,33,13,14]])
