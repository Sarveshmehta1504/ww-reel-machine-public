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
 def hit(a):
    tone(a,.48,104,27,.043);whoosh(a,.095,1100,.018);tone(a,.16,180,57,.022)
 def beep(a,good=True):
    tone(a,.12,890 if good else 195,890 if good else 160,.014,-.16)
    tone(a+.084,.23,1335 if good else 188,1335 if good else 122,.014,.16)
 def crowd(a,d):
    for h in [230,480,1020]:
        whoosh(a,d,h,.009 if ep!=3 else .014,.19 if h==480 else -.19)
    for i in range(12):
        tone(a+.18+rng.random()*d*.63,.32+rng.random()*.55,590+rng.random()*360,800+rng.random()*650,.0025,rng.uniform(-.6,.6),1)
 score=read(next(Path('.').glob(f'music-{d}s*.wav')),2)[:N]
 if ep==3:
    # Move the final resounding guitar accent to the entrance and let it breathe.
    j=s(30.26);tail=score[s(36.81):].copy();score[:j]=envelope(score[:j],b=.66);score[j:]=0
    score[j:j+len(tail)]=envelope(tail,b=.71)
    score[s(32.5):]=envelope(read(next(Path('.').glob('music-40s*.wav')),2)[s(15):s(22.5)],.48,.86)*.76
 put(0,score,.034,fade=.55)
 for at in [[0,1.86,8.85,17.99,20.84,22.3,32.31,35.45],[.1,2.46,10.12,14.61,20.4,26.55,31.65,34.01],[0,3.4,7.5,12.17,15,19,25.66,27.61,30.29,36.5]][ep-1]:hit(at)
 for at in [[4.97,6.76,10.14,12,13.82,17.84,22,25.36,30.27,35.22],[2.2,5.23,7,9.86,14.3,18.11,22.73,25.1,28.54,31.51],[3,5.6,7.19,10.22,14.71,18.32,21.66,24.15,27.25,30,34.17]][ep-1]:
    whoosh(at,.36,680,.013);whoosh(at+.035,.32,181,.02,.25)
 if ep==1:
    crowd(.1,3.8);crowd(6.75,2.4);crowd(19,2.4)
    for a in [14.1,15.22,16.58]:
        whoosh(a,.28,2600,.012);whoosh(a+.18,.16,1410,.02)
    for a in [12.42,20.98,32.81]:beep(a,False)
    for a in [26.1,28.25]:beep(a)
 if ep==2:
    for a in [1.3,10.8,18.96,20.43,20.79,21.15,21.51,21.87,22.23,22.59,31.96]:beep(a)
    for a in [3,12.5,23.1]:beep(a,False)
    for a in [7.3,26.35,26.65,27.05,30.06]:
        whoosh(a,.13,460,.035);tone(a+.04,.23,1800,1390,.009)
    whoosh(7.15,2.91,68,.022)
 if ep==3:
    crowd(.2,3);crowd(4.26,3.6);crowd(29.74,6.5)
    for a in [1,2,3,4,5,11,12,13,14,27,28,29]:tone(a,.17,700,500,.007)
    for a in [21.97,23.38,24.27,25.14]:beep(a)
    for a in [30.17,30.43]:whoosh(a,.24,1610,.027);hit(a)
 at=.14
 if ep==3:at=.15
 for i,offset in [(ep,at)]+([(ep+3,35.76 if ep==1 else 34.08)] if ep!=3 else []):
    voice=read(f'audio/voice{i}.mp3')
    voice=sosfilt(butter(2,78,fs=sr,btype='highpass',output='sos'),voice,axis=0)
    voice=.78*np.tanh(voice*(.15/rms(voice))/.78)
    put(offset,voice,.135)
 a=json.loads(Path(f'audio/voice{ep}.json').read_text())
 k=0;caps=[]
 for hi,en in ls:
    chunks=en.split('|');parts=[len(p.split()) for p in chunks]
    starts=[m.start() for m in re.finditer(r'\S+',hi)]
    for j,chunk in enumerate(chunks):
        ind=round(sum(parts[:j])*len(starts)/sum(parts))
        caps.append([round(at+a['character_start_times_seconds'][k+starts[ind]],3),chunk])
    k+=len(hi)+1
 if ep==1:caps.append([35.76,'Aap kya double book karte hain?'])
 if ep==2:caps.extend([[34.08,'Aapke stock ka hisaab'],[35.43,'kaun rakhta hai?'],[36.49,'Web Wizard ko DM kijiye.']])
 caps.append([[37.48,38.54,36.64][ep-1],''])
 allcaps.append(caps)
 Path(f'Part-{ep}.srt').write_text(''.join(f'{j+1}\n{tc(x)} --> {tc(y)}\n{line}\n\n' for j,((x,line),(y,_)) in enumerate(zip(caps,caps[1:]))))
 mix=.86*np.tanh(mix*1.1/.86)
 with wave.open(f'audio/mix{ep}.wav','wb') as w:
    w.setparams((2,2,sr,0,'NONE','NONE'));w.writeframes((mix*32767).astype('<i2').tobytes())
 print(ep,rms(mix),mix.max(),flush=True)
Path('subs.json').write_text(json.dumps(allcaps,indent=2,ensure_ascii=False))
