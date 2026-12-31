"""Circuit, cars and shot blocking. Distances in metres and time in seconds."""
import numpy as np, math
from math import sin,cos,radians,atan2
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.integrate import cumulative_trapezoid
fps=24; duration=48; N=fps*duration
def spl(*x):return PchipInterpolator(x[::2],x[1::2])
speed=spl(-1,0,4.8,0,6.5,16,9,34,11.7,46,14.2,33,16.3,40,19,54,22,58,24,47,26,39,29,55,31,59,32.6,40,33.5,25,34.6,20,36,25,37,33,40.5,57,42,61,43,31,43.7,9,44.6,10,45.6,40,49,50)
travel=speed.antiderivative()
def S(t):return float(travel(t)-travel(0))
finish=S(44)+2.37
T=np.arange(-400,2150,.25)
def ease(u):
 u=np.clip(u,0,1);return u*u*(3-2*u)
def arc(a,b):return ease((T-S(a))/(S(b)-S(a)))
ang=np.radians(35*arc(10,15)-54*arc(17,22)+31*arc(22,26)-17*arc(26,29)+69*arc(32.1,37.9))
spline=CubicSpline(T,np.column_stack([cumulative_trapezoid(np.sin(ang),T,initial=0),cumulative_trapezoid(np.cos(ang),T,initial=0),ang]))
def road(s,x=0,z=0):
 a,b,h=spline(s);return np.array([a+cos(h)*x,b-sin(h)*x,z])
def mat(pos,h=0,pitch=0,roll=0):
 a,b=cos(h),sin(h);u,v=cos(pitch),sin(pitch);m,n=cos(roll),sin(roll)
 out=np.eye(4);out[:3,3]=pos
 out[:3,:3]=np.array([[a,b,0],[-b,a,0],[0,0,1]])@np.array([[1,0,0],[0,u,-v],[0,v,u]])@np.array([[m,0,n],[0,1,0],[-n,0,m]])
 return out
def track(s,x=0,z=0):return mat(road(s,x,z),spline(s)[2])
def move(M,x=0,y=0,z=0):return M[:3,:3]@np.array([x,y,z])+M[:3,3]
gap=[lambda t:0,spl(0,5.8,5,5.8,9,7.6,12,6.7,14,5.92,16,1.9,17,0,19,-6,24,-22,31,-32,38,-19,43,-24,49,-29),spl(0,11.6,5,11.6,10,16,15,17,19,13,23,8.5,28,5.7,31,5.9,33,10,34,12,35,10.4,36.5,6.9,38,3.4,39,0,40.7,-3.6,42,-.21,43,.49,44,-.48,45,-1.74,48,-10)]
lane=[spl(0,-1.8,5,-1.8,9,-.55,12,-2.65,15,1.67,17,2.15,19,.4,21,-2.15,25,1.4,29,-.8,31,-2.45,32,-2.6,34,1.5,35.6,3.75,37.9,2.36,40,1.82,44.5,1.74,48,.35),spl(0,1.8,5,1.8,10,.65,13,2.45,14,-1.5,16,-2.62,19,-3.11,23,1,28,2.4,35,1.4,41,-.44,48,2),spl(0,-1.8,5,-1.8,9,-.51,12,2.56,15,-1.3,19,-2.25,22,.3,25,1.2,29,-.76,31,-1.9,33,1.5,34.6,2.76,36.2,-3.5,38.8,-2.7,42,-1.5,45,-1.56,48,-1.93)]
def car(t,i):
 s=S(t)+float(gap[i](t));x=float(lane[i](t));a=road(s,x);ds=max(.5,float(speed(t))*.04)
 d=road(s+ds,float(lane[i](t+.04)))-road(s-ds,float(lane[i](t-.04)))
 h=atan2(d[0],d[1])
 if i==2:h+=.18*math.exp(-((t-35.9)/.62)**2)
 return mat(a,h)
# Each shot has its own camera move, focus point, field of view and roll.
cut=[
(0,'Rain on the grid'),(1.34,'Numbers'),(2.75,'The field'),(3.8,'Five red lights'),(4.8,'Release'),
(6.22,'The chase'),(8.4,'Beneath the bridge'),(10.1,'Flypast'),(11.33,'Corner one'),(13.37,'Opening'),
(15.4,'Neck and neck'),(17.05,'Clear'),(18.93,'Sector two'),(20.38,'Under the viaduct'),(22.26,'Eleven'),
(24.2,'Closing in'),(26.36,'Reflections'),(28.04,'Slipstream'),(30,'The braking boards'),(31.45,'Brake lights'),
(32.84,'Falling back'),(34.26,'Eleven runs wide'),(36.27,'The switchback'),(38.04,'Inside line'),(39.65,'All in'),
(41.16,'Side by side'),(42.65,'Photo finish'),(44.48,'The stand'),(45.68,'First light')]
starts=[round(t*fps) for t,_ in cut]+[N]
def shot(f):return min(len(cut)-1,int(np.searchsorted(starts,f,side='right')-1))
def camera(f):
 t=f/fps;j=shot(f);q=(f-starts[j])/(starts[j+1]-starts[j]);w=1-q;s=S(t)
 A,B,C=[car(t,i) for i in range(3)]
 def rig(R,e,l,d,tilt=0,U=None):return move(R,*e),move(R if U is None else U,*l),d,tilt
 def tr(r,x,z,y,X,Z,d,b=0):return road(s+r,x,z),road(s+y,X,Z),d,b
 if j==0:v=rig(A,(1.74-.69*q,3.91,.55+.36*q),(.63,2.01,.49),37,-6+4*q)
 if j==1:v=rig(A,(-2.7,-1.7+2.88*q,.64),(-.85,-.3+q,.52),55,4)
 if j==2:v=tr(-8,1.64-2*q,6+5*q,4,0,0,42,-5)
 if j==3:v=tr(5,0,1.65,19,0,5.15,28-5*q)
 if j==4:v=rig(A,(1.36*w,-5.35-q,.57+.4*q),(0,0,.67),44,-4*w)
 if j==5:v=tr(-7,-2.6+4*q,2.5+2*q,4,0,.4,38,-4+8*q)
 if j==6:v=rig(A,(-3.55+2.42*q,5.53,.37+.5*q),(0,.2,.63),34,6-7*q)
 if j==7:v=road(S(10.85),-5.0,.71),move(A,0,1.6,.53),45,4
 if j==8:v=tr(-9,1.65-3*q,14-4*q,4,0,0,39,12*w)
 if j==9:v=rig(A,(-.53,1.18,1.16),(0,2,.52),61,-3,B)
 if j==10:v=tr(8,1.6-3*q,.78+2*q,0,0,.48,51,3)
 if j==11:v=tr(-2,0,16+4*q,0,0,0,28,8-17*q)
 if j==12:v=rig(A,(3.45,4.9+1.7*q,.46),(.1,.5,.73),39,-6)
 if j==13:v=tr(-9,-2+3*q,1+2*q,6,0,.25,34,4)
 if j==14:v=rig(C,(-1.83+3*q,-5.55,.76),(0,-.25,.76),35,0)
 if j==15:v=tr(-6,3*w,5.8,7,.1,.2,41,-6)
 if j==16:v=rig(A,(2.15,2.95-3.8*q,.36),(.88,1.35,.41),49,-5)
 if j==17:v=rig(A,(0,-5.9,1.46+1.86*q),(0,2,.42),35,2)
 if j==18:v=tr(14,-2+2*q,2+2*q,4,-1,.5,28,-5)
 if j==19:v=rig(A,(-.93,-4.55,.74),(-.36,-1.8,.68),38,-3)
 if j==20:v=tr(-5,-1,5+5*q,8,.4,.54,39,7)
 if j==21:v=tr(13,2.7*q,17+3*q,6,0,.22,39,-14+24*q)
 if j==22:v=tr(-8,2-3*q,6.5-3*q,5,0,.6,46,-5)
 if j==23:v=tr(9,1.64-2*q,1.12,0,0,.68,46,3)
 if j==24:v=rig(A,(3.74,4.94,.48+q),(.17,.48,.62),39,6-7*q)
 if j==25:v=tr(-6,0,8+5*q,2,0,0,38,-6+9*q)
 if j==26:v=tr(-1.17,0,17-2*q,0,.15,0,31,0)
 if j==27:v=tr(12,2+2*q,1.76,0,0,.71,35,-4)
 if j==28:v=rig(A,(2.8*w+.88,6.3+1.46*q,1.19+.87*q),(0,0,.75),36,-3*w)
 e,l,F,b=v
 e=e+np.array([sin(71*t),0,cos(58*t)])*.005*min(speed(t)/28,1)
 z=e-l;dist=np.linalg.norm(z);z/=dist;x=np.cross([0,0,1],z);x/=np.linalg.norm(x);y=np.cross(z,x);b=radians(b)
 m=np.eye(4);m[:3,:3]=np.column_stack([x*cos(b)+y*sin(b),y*cos(b)-x*sin(b),z]);m[:3,3]=e
 return m,1/math.tan(radians(F/2)),dist
if __name__=='__main__':
 print('finish',finish)
 for j,(a,b) in enumerate(cut):print(j,b,round(S(a),1))
 for a,b in [(0,1),(0,2),(1,2)]:
  print('clearance',min((max(abs(float(gap[a](t)-gap[b](t)))/4.85,abs(float(lane[a](t)-lane[b](t)))/2.16),t) for t in np.arange(0,48,.02)))
