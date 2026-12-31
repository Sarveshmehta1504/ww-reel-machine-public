"""Edit two original stereo stems and synthesize synchronized foley."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample
from pathlib import Path
A=Path(__file__).resolve().parent/'assets'
sr=48000
def stem(id):
    rate,x=wavfile.read(A/f'music-45s-{id}.wav')
    assert rate==sr and len(x)==45*sr
    return x.astype('float32')/32768
def mix():
    music=stem('ab5ae0f5b52c')
    fx=stem('fcdb45050e79')
    rng=np.random.default_rng(34)
    def put(t,x,vol,fade=.03):
        i=round(t*sr)
        x=x[:len(music)-i]
        a=np.minimum(1,np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])/(sr*fade))
        music[i:i+len(x)]+=(vol*a[:,None])*(x if x.ndim==2 else x[:,None])
    def sample(t,start,duration,vol,rate=1,fade=.1):
        x=fx[round(start*sr):round((start+duration)*sr)]
        put(t,x if rate==1 else resample(x,int(len(x)/rate)),vol,fade)
    sample(0,0,3.6,7)
    sample(5.2,7.25,4.4,.41)
    sample(9.07,7.3,4.2,.3,1.28)
    sample(12.1,7.3,3.5,.27,1.15)
    sample(13.65,16,6,.47)
    sample(15.55,7.5,3.1,.39,1.35)
    sample(20.3,16,4,.6,1.32)
    sample(23.85,4.1,3.6,5,1.06)
    sample(31.95,16,6,.54,.85)
    sample(33,24,11.9,6,.94,1.1)
    for t,d,v,f in [(0,27.65,.017,3100),(6.1,1.3,.055,700),(9.38,1.4,.09,930),
                    (13.5,.64,.077,1800),(16.66,3.5,.09,880),(20.5,1.32,.084,3700),
                    (27.48,.62,.047,370),(29.7,3.48,.081,1700),(32.78,4,.08,3600)]:
        n=int(sr*d)
        x=sosfilt(butter(2,f,fs=sr,output='sos'),rng.normal(size=(n,2)),axis=0)
        if t>0:x*=np.sin(np.pi*np.arange(n)/n)[:,None]**(4 if t!=29.7 else 1)
        put(t,x,v/x.std()*.43,min(.6,d/3))
    for t in [0,.72,1.55,5.95,13.8,16.7,20.59,29.87,32.93]:
        s=np.arange(sr)/sr
        put(t,np.sin(2*np.pi*(49*s-10*s*s-2*np.exp(-40*s)))*np.exp(-5*s),.22,.005)
    music[-sr*2:]*=np.linspace(1,0,sr*2)[:,None]
    wavfile.write(A.parent/'mix.wav',sr,(np.tanh(music*2.1)*31000).astype('int16'))
if __name__=='__main__': mix()
