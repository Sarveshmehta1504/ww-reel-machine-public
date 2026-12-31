import numpy as n
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
r=48000
m=n.zeros((25*r,2)); rng=n.random.default_rng(7)
def note(s,f,d,a=.2,p=0,k='bell'):
 t=n.arange(int(d*r))/r
 x=6.283185*f*t
 y=n.sin(x+.3*n.sin(2*x))*n.exp(-5*t/d)
 if k=='bell':y+=(.44*n.sin(x*2.006)+.21*n.sin(x*3.99))*n.exp(-10*t/d)
 if k=='kick':y=n.sin(x+36*(1-n.exp(-42*t)))*n.exp(-14*t)
 if k in ('hat','burst','swish'):
  y=sosfilt(butter(2,4800 if k=='hat' else 850,fs=r,btype='highpass',output='sos'),rng.normal(size=len(t)))*n.exp(-6*t/d)
  if k=='swish':y=y[::-1]
 y*=a*n.minimum(1,t*400)*n.minimum(1,(d-t)*90)
 i=round(s*r);w=m[i:i+len(y)];w+=y[:len(w),None]*[1-p,1+p]
for b in range(50):
 s=b*.5
 root=[50,46,53,48,50,46,53,48,53,48,50,46,53][b//4]
 hz=lambda j:440*2**((root+j-69)/12)
 if b<28 or b>=32:
  if b%4==0:
   for i,j in enumerate([0,7,15 if root==50 else 16,26]): note(s+i*.046,hz(j),2.55,.13,(-1)**i*.33,'keys')
  note(s,55,.38,.36 if b>31 else .18,0,'kick')
  note(s+.25,0,.105,.05,.27,'hat')
  if b%2:note(s,0,.18,.113,-.22,'burst')
  if b>=32 or b%2==0:note(s+.032,hz(-12),.62,.26,0,'bass')
  if b>=32 or b<12:
   for h in [0,1]:
    j=[12,19,24,26,31,26,24,19][(b*2+h)%8]
    note(s+h*.25,hz(j),.58,.11 if b>=32 else .06,(-1)**h*.35)
for s in [2.34,7.38,9.42,11.48,20.12]:
 note(s,830,.37,.21);note(s+.115,1244,.51,.16)
for s in [14,14.66,15.32]:note(s,660,.31,.27);note(s,66,.4,.45,0,'kick')
for s in [2.25,7.2,13.9,16,20]:note(s-.42,0,.42,.09,0,'swish')
for s in [16,16.65,17.9,19.2,23]:
 note(s,48,1,.48,0,'kick');note(s,0,1.4,.19,.18,'burst')
 for i in range(23):note(s+rng.uniform(.05,.8),0,.09,.045,rng.uniform(-.9,.9),'hat')
for i,f in enumerate([698,880,1047,1568]):note(24+i*.09,f,.83,.115)
m[-12000:]*=n.linspace(1,0,12000)[:,None]
write('mix.wav',r,(n.tanh(m*1.55)*26500).astype('int16'))
