from lib.kinematics import solve_chain,smooth
from math import sin,cos
import json
frames=[]
for f in range(960):
    t=f/30
    lift=smooth((t-6.94)/.47) if t<12 else 0
    scoop=(1+sin(5.4*t))/2
    left=(-144+32*cos(5.4*t),103-60*scoop)
    right=(144-39*lift,135-163*lift)
    joints=[solve_chain((-78,66),left,68,73,1),solve_chain((78,66),right,68,73,-1)]
    for (_,p),q in zip(joints,[left,right]):assert sum((a-b)**2 for a,b in zip(p,q))<.0001
    frames.append(joints)
json.dump(frames,open('arms.json','w'))
