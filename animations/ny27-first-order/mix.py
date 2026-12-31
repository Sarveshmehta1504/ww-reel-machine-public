import numpy as np, soundfile as sf,json,subprocess as sp
from scipy.ndimage import gaussian_filter1d
R=48000;N=67*R
# track, start, lead, stop, character, bilabial closures, rounded vowels
lines=[(1,.17,0,5,0,[],[]),(2,4.86,0,6,1,[.24,1,1.35,2.66,3.03],[.61,1.77,3.84,4.23,4.56]),(3,10.17,0,2,2,[.45],[1.1]),(4,12.21,0,2.9,1,[.33],[.19,.88,1.68,2.02]),(4,19.66,3,8,1,[.71,3.36],[.25,2.27,3.72]),(5,24.18,0,4,2,[.53,2.14],[.87,2.55]),(6,27.58,0,7,3,[.02,.2,.81,1.43,1.62,2.56,2.91,3.61,4.34,4.57,5.11],[1.94,2.35,3.06,4.42,4.94]),(7,34.55,0,4,1,[.46,.97],[.82,2.29]),(8,37.91,0,11,3,[1.23,1.48,3.29,4.33,6.39,7.53],[.12,2.29,3.63,5,7.65,8.12]),(12,48.6,0,4,4,[.04],[.48,2.46]),(9,52.45,0,3,1,[1.69,2.12],[1.23,1.79]),(10,55.18,0,1.2,2,[.44],[]),(11,56.91,0,9,0,[],[])]
y=np.zeros(N); rng=np.random.default_rng(33);mot={}
for id,t,a,b,k,press,rounds in lines:
 v,s=sf.read('takes/%d.wav'%id);assert s==R
 if v.ndim>1:v=v.mean(1)
 v=v[int(a*R):int(b*R)];v*=.107/np.mean(v**2)**.5;v[:140]*=np.linspace(0,1,140);v[-350:]*=np.linspace(1,0,350)
 h=int(t*R);y[h:h+len(v)]+=v
 if not k:continue
 for f in range(int(t*24)-2,int((t+len(v)/R)*24)+3):
  u=f/24-t; ix=int((u+.035)*R);z=v[max(0,ix-1440):max(0,ix+1440)]
  amp=bright=0
  if len(z)>16:
   power=abs(np.fft.rfft(z*np.hanning(len(z))))**2;freq=np.fft.rfftfreq(len(z),1/R)
   amp=min(1,(np.mean(z*z)**.5/.205)**.75)
   bright=sum(power[freq>1650])/(sum(power)+1e-8)
  def bell(ls,w):return max([np.exp(-((u-v)/w)**2) for v in ls]+[0])
  p=bell(press,.046);o=bell(rounds,.092)
  mot[f+1]=[k,amp*(1-p)*(1-.52*bright),o,bright*amp,p]
def fx(t,d,hz,vol,noise=0):
 a=np.arange(round(R*d))/R;n=int(t*R);v=(np.sin(6.283*a*hz)+noise*rng.normal(size=len(a)))*np.exp(-5*a/d)*np.minimum(1,220*a)
 y[n:n+len(a)]+=vol*v
for t in [1.06,2.48,12.9,15.1,16.1,17.1,18.1,19.1,30.5,37.8,43.48,45.1,46.3,49.98,50.93,51.7,55.65]:
 fx(t,.115,117 if t==55.65 else 620,.083,.58)
for t in [52,53.8,57,60.2,61.7,63.25,65]:
 fx(t,1.25,59,.11,.52);fx(t+.24,.77,4300,.012,1)
for h in [0,1]:fx(52.06+.135*h,.69,990+330*h,.084)
bg,r=sf.read('score.wav');print(bg.shape,r)
from scipy.signal import resample_poly
bg=resample_poly(bg,R,r,axis=0);bg=bg[:,None] if bg.ndim==1 else bg
bed=np.zeros((N,2));bg*=.021/np.mean(bg**2)**.5
for t in [0,24,43]:
 a=int(t*R);v=bg[:N-a].copy();v[:R]*=np.linspace(0,1,R)[:,None];v[-3*R:]*=np.linspace(1,0,3*R)[:,None];bed[a:a+len(v)]+=v
mix=np.tanh((y[:,None]+bed)*1.29)*.916
sf.write('mix.wav',mix,R)
json.dump(mot,open('mouth.json','w'))
