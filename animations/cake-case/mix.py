"""Mix client's existing original scores with animated foley and optional scene narration."""
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
import subprocess as sp
S=48000
def read(path,channels=2):
    raw=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-f','f32le','-ac',str(channels),'-ar',str(S),'-'])
    return np.frombuffer(raw,'<f4').reshape(-1,channels)
def mix(ep):
    base=Path(__file__).resolve().parent
    folder,seconds=[('samosa',32),('house-lights',38),('house-lights',40)][ep-1]
    track=next((base.parent/folder).glob(f'music-{seconds}s-*.wav'))
    sound=read(track)[:S*30].copy()
    voices=[base/'voice'/f'{ep}-{i}.wav' for i in range(10)]
    narr=all(p.exists() for p in voices)
    if any(p.exists() for p in voices) and not narr: raise ValueError('Incomplete narration')
    sound*= (.044 if narr else .115)/np.sqrt(np.mean(sound**2))
    rng=np.random.default_rng(5)
    def effect(t,d,mode,gain,pan=0):
        x=np.arange(int(S*d))/S
        if mode=='swish':
            y=rng.normal(size=len(x))
            y=np.convolve(y,np.ones(13)/4,'same')*np.sin(np.pi*x/d)**3
        elif mode=='ring':
            y=np.sign(np.sin(2*np.pi*23*x))*(np.sin(2*np.pi*895*x)+.58*np.sin(2*np.pi*1320*x))*np.exp(-x*3)
        elif mode=='click':
            y=(rng.normal(size=len(x))*.57+np.sin(x*7000))*np.exp(-x*105)
        elif mode=='stamp':
            y=np.sin(2*np.pi*(123*x-91*x*x))*np.exp(-x*10)+.53*rng.normal(size=len(x))*np.exp(-x*95)
        else:
            y=np.sin(2*np.pi*(410*x+280*(1-np.exp(-x*24))/24))*np.exp(-x*15)
        y*=gain*np.minimum(1,x*500)*np.minimum(1,(d-x)*100)
        a=int(t*S); sound[a:a+len(x)]+=y[:,None]*np.array([1-pan,1+pan])
    for i in range(10):
        t=3*i
        if i:effect(t-.16,.26,'swish',.052,(-1)**i*.28)
        effect(t+.08,.28,'stamp' if i in [0,9] else 'pop',.165)
        if narr:
            a=read(voices[i],1)
            if not .45*S<len(a)<=2.93*S: raise ValueError(voices[i])
            sound[int(t*S):int(t*S)+len(a)]+=a*.15/max(.001,np.sqrt(np.mean(a*a)))
    if ep==3:
        for t in [0,12,24]: effect(t+.2,.56,'ring',.08)
    if ep==2:
        effect(6.99,.35,'stamp',.37);effect(21.95,.38,'swish',.14)
    for i in ([4,5,8] if ep==1 else [4,5,6,8] if ep==2 else [3,5,6,7]):
        for n in range(5):effect(i*3+.38+.097*n,.064,'click',.13)
    sound[-S:]*=np.linspace(1,0,S)[:,None]
    write(base/'cache'/f'{ep}.wav',S,(np.tanh(sound*1.42)*25800).astype(np.int16))
    return dict(score=track.name,narration=narr)
