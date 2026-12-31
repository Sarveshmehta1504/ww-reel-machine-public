from story import *
import numpy as np, subprocess as sp, json, wave,re
from pathlib import Path
from scipy.signal import butter,sosfilt
sr=48000
def s(t):return round(sr*t)
def read(p,ch=1):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(p),'-ar','48000','-ac',str(ch),'-f','f32le','-']),np.float32).reshape(-1,ch).copy()
def rms(x):return np.sqrt(np.mean(x*x))
def tc(t):return f'00:00:{int(t):02},{round(t*1000)%1000:03}'
def envelope(x,a=.004,b=.016):
 x=x.copy();n=min(len(x),s(a));m=min(len(x),s(b))
 x[:n]*=np.linspace(0,1,n)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None];return x
rng=np.random.default_rng(80)
allcaps=[]
for ep,(ls,d) in enumerate(zip(episodes,lengths),1):
 N=s(d);t=np.arange(N)/sr
 mix=np.zeros((N,2))
 def put(at,x,v,pan=0,fade=.016):
    pos=s(at);x=x.reshape(-1,1) if x.ndim==1 else x
    y=envelope(x[:N-pos],b=fade);mix[pos:pos+len(y)]+=y*(v/rms(y))*np.array([1-pan,1+pan])
 def whoosh(at,d,hz,vol=.016,p=0):
    ts=np.arange(s(d))/sr
    x=sosfilt(butter(2,[hz,hz*2.1],btype='bandpass',fs=sr,output='sos'),rng.standard_normal(len(ts)))
    put(at,x*np.sin(np.pi*ts/d)**2,vol,p)
 def tone(at,d,f,g,v=.03,p=0,k=5):
    q=np.arange(s(d))/sr;put(at,np.sin(2*np.pi*q*(f+.5*(g-f)*q/d))*np.exp(-k*q/d),v,p)
 # Retain the score's tuning and put the string entrance on midnight.
 track=next(Path('.').glob('music-32s-*.wav'))
 def stretch(start,dur,rate):
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-ss',str(start),'-t',str(dur),'-i',str(track),'-af','atempo='+str(rate),'-ac','2','-ar','48000','-f','f32le','-']),np.float32).reshape(-1,2)
 put(0,stretch(0,15.66,.752),.036,fade=.48)
 tail=stretch(15.46,16.5,1.19)
 ti=np.arange(len(tail))/sr
 put(20.73,tail*np.interp(ti,[0,.15,.76,1.36,7.7,9,11.25],[0,1,1,.56,.65,1.12,.8])[:,None],.047,fade=.58)
 # Letter folds, doorbell, dressmaking sounds, footsteps and clock escapement.
 for a in [.03,2.48,6.15,10.7,15.25,16.09,17.39,20.32]:
    whoosh(a,.55,620,.011,-.3);whoosh(a+.1,.43,200,.017,.32)
 for a in [4.4,4.57]:
    for k in (1,2.01,3.25):tone(a,.72,1130*k,1129*k,.008/k,-.26)
 for a in np.arange(8.28,10.65,.22):
    whoosh(a,.068,2210,.009,.35);tone(a,.063,303,143,.006,-.26)
 for a in (11.55,12.24,12.93,13.62,14.31):
    tone(a,.14,155,62,.019);whoosh(a,.09,770,.009)
 for a in (17.93,18.93,19.93):
    whoosh(a,.09,2140,.027);tone(a,.14,1020,970,.021);tone(a,.26,115,55,.047);tone(a+.06,.14,650,541,.013)
 for a in (20.98,22.22,24.6,26.35,28.45,29.82,30.45):
    p=rng.uniform(-.45,.45)
    tone(a,.64,90,31,.027,p);whoosh(a,.25,140,.022,p)
    for k in range(13):whoosh(a+.14+rng.random()*.59,.041,2800,.0038,p)
 v=read('audio/voice1.mp3')
 v=.76*np.tanh(v*.148/rms(v)/.76)
 put(.16,v[:s(17.65)],.133)
 put(21.28,v[s(17.65):],.134)
 a=json.loads(Path('audio/voice1.json').read_text())
 k=0;caps=[]
 for i,(hi,en) in enumerate(ls):
    offset=.16 if i<9 else 3.63
    chunks=en.split('|')
    times=a['character_start_times_seconds']
    start=times[k]+offset;end=a['character_end_times_seconds'][k+len(hi)-1]+offset
    for j,chunk in enumerate(chunks):
        caps.append([round(start+(end-start)*j/len(chunks),3),chunk])
    k+=len(hi)+1
    if i==8:caps.append([17.8,''])
 caps.append([30.83,''])
 allcaps.append(caps)
 Path('Happy-New-Year-2027.srt').write_text(''.join(f'{j+1}\n{tc(x)} --> {tc(y)}\n{line}\n\n' for j,((x,line),(y,_)) in enumerate([(x,y) for x,y in zip(caps,caps[1:]) if x[1]])))
 mix=.86*np.tanh(mix*1.1/.86)
 with wave.open('audio/mix1.wav','wb') as w:
    w.setparams((2,2,sr,0,'NONE','NONE'));w.writeframes((mix*32767).astype('<i2').tobytes())
Path('subs.json').write_text(json.dumps(allcaps,indent=2,ensure_ascii=False))
