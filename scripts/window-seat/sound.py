"""Original narration, timed captions, score and foley for Window Seat.
Rebuild with python3 sound.py. Only missing dialogue turns use online Edge TTS.
"""
from pathlib import Path
import asyncio, hashlib, json, math, subprocess
import numpy as np
from scipy import signal
base = Path(__file__).resolve().parent
takes = base / "takes"
takes.mkdir(exist_ok=True)
voice = 'en-US-AndrewNeural'
# Phrase breaks are authored. Timing comes from word marks in each recording.
lines = [
(.01,2.97,"Why drill|a hole|in an|airplane window?"),
(3.03,6.34,"Wouldn't|cabin air|rush out|at thirty thousand|feet?"),
(6.43,10.24,"Look closer.|You're actually|looking through|three layers."),
(10.43,13.22,"The one|you touch|guards against|scratches."),
(13.33,18.47,"Cabin air|enters this gap|through a tiny|bleed hole,|balancing pressure|across the|middle pane."),
(18.62,22.47,"So the|outer pane|takes the full|pressure difference."),
(22.63,27.39,"And if|that outer pane|fails,|the middle one|can take over."),
(27.63,31.83,"That tiny hole|keeps your backup|off duty|until it's|needed.")
]
def run(*args,data=None):
    return subprocess.run(['ffmpeg','-v','error','-y',*map(str,args)],input=data,capture_output=True,check=True).stdout
sr=48000
N=round(32*sr)
def rate(text):
    return "+4%" if text.startswith("Cabin air") else "-9%"
def filepaths(text):
    p=takes/hashlib.sha256((voice+text+rate(text)).encode()).hexdigest()[:12]
    return p.with_suffix('.mp3'),p.with_suffix('.jsonl')
async def record():
    for a,b,turn in lines:
        text=turn.replace('|',' ')
        mp3,marks=filepaths(text)
        if not (mp3.exists() and marks.exists()):
            import edge_tts
            print("Recording",text,flush=True)
            for attempt in range(3):
                try:
                    job=edge_tts.Communicate(text,voice,rate=rate(text),boundary='WordBoundary')
                    await job.save(str(mp3.with_suffix('.part')),str(marks))
                    mp3.with_suffix('.part').replace(mp3)
                    break
                except Exception as exc:
                    print(type(exc).__name__,flush=True)
                    if attempt==2: raise RuntimeError("Unable to record dialogue") from None
                    await asyncio.sleep(2)
        marks=[json.loads(r) for r in marks.read_text().splitlines()]
        d=(marks[-1]['offset']+marks[-1]['duration'])/1e7
        print(a, round(d,2), round(d/(b-a),3), ' '.join(m['text'] for m in marks),flush=True)
if __name__=='__main__':asyncio.run(record())
def rms(x):return max(.0000001,np.mean(x*x)**.5)
def s(t):return round(t*sr)
def ramp(x):return np.clip(x,0,1)
def env(t,a,d,r):return ramp(t/a)*ramp((d-t)/r)
def add(track,at,wav,pan=0):
    k=s(at)
    if k>=N:return
    n=min(len(wav),N-k)
    track[k:k+n,0]+=wav[:n]*math.sqrt(1-pan)
    track[k:k+n,1]+=wav[:n]*math.sqrt(1+pan)
def write(name,samples):
    run('-ar',sr,'-ac',2,'-f','f32le','-i','-','-c:a','pcm_s16le',base/name,data=samples.astype('f').tobytes())
def dialogue():
    narration=np.zeros((N,2))
    subs=[]
    for a,b,turn in lines:
        text=turn.replace('|',' ')
        mp3,marks=filepaths(text)
        words=[json.loads(r) for r in marks.read_text().splitlines()]
        length=(words[-1]['offset']+words[-1]['duration'])/1e7+.09
        speed=max(.965,length/(b-a+.04))
        audio=np.frombuffer(run('-i',mp3,'-af',f'highpass=f=68,equalizer=f=2700:width_type=q:w=1:g=1.4,atempo={speed:.6f}','-ar',sr,'-ac',1,'-f','f32le','-'),np.float32)
        audio=audio[:s(length/speed+.195)]
        # Move the take to make the first sound coincide with the left cut.
        pos=max(0,a-.14)
        norm=.108/rms(audio)
        add(narration,pos,.74*np.tanh(audio*norm/.74))
        phrases=turn.split("|")
        times=[]
        k=0
        for ph in phrases:
            times.append(max(a,pos+words[k]['offset']/1e7/speed+.044))
            k+=len(ph.split())
        assert k==len(words),text
        times.append(min(b,pos+length/speed+.29))
        for ph,l,r in zip(phrases,times,times[1:]):
            subs.append([round(l,3),round(r,3),ph.replace("'",'’').replace('at thirty thousand', 'at 30,000')])
    assert all(a<b<=c for (a,b,_),(c,_,_) in zip(subs,subs[1:]))
    (base/'captions.json').write_text(json.dumps(subs,indent=1,ensure_ascii=False)+'\n')
    write('narration.wav',narration)
    return narration
if __name__=='__main__':vocals=dialogue()

# Synthesis and room reflections.
rng=np.random.default_rng(737)
tau=math.tau
def axis(d):return np.arange(s(d))/sr
def hz(n):return 440*2**((n-69)/12)
def noise(t,lo,hi):
    w=signal.sosfilt(signal.butter(2,[lo,hi],'bandpass',fs=sr,output='sos'),rng.normal(size=len(t)))
    return w/rms(w)
def room(track,sec,amount):
    t=axis(sec)
    for ch in (0,1):
        impulse=noise(t,160,6200)*np.exp(-6*t/sec)*ramp((t-.027)/.06)
        impulse*=amount/np.linalg.norm(impulse)
        track[:,ch]+=signal.oaconvolve(track[:,ch],impulse)[:N]
    return track

def score():
    """Twenty bars at 150 BPM, with a cut to half time before the fracture."""
    beat=60/150
    music=np.zeros((N,2))
    def pluck(at,pitch,v,pan):
        t=axis(.42)
        p=tau*hz(pitch)*t
        body=np.sin(p+.9*np.exp(-18*t)*np.sin(2.005*p))+.38*np.sin(p*2.002)+.09*np.sin(p*4.2)
        add(music,at,body*v*env(t,.003,.42,.055)*np.exp(-10*t),pan)
    def bass(at,pitch,d,v):
        t=axis(d)
        x=tau*hz(pitch)*t
        y=np.sin(x)+.47*np.sin(2*x)+.26*np.sin(3*x)+.14*np.sin(5*x)
        add(music,at,np.tanh(y)*v*env(t,.024,d,.061))
    def drum(at,v):
        t=axis(.36)
        body=np.sin(tau*(54*t-.71*np.exp(-171*t)-1.3*np.exp(-39*t)))
        add(music,at,v*(body+.67*noise(t,1400,5100)*np.exp(-350*t))*np.exp(-12*t)*env(t,.001,.36,.04))
    def backbeat(at,v):
        t=axis(.22)
        body=np.sin(tau*(174*t-.95*np.exp(-40*t)))
        clap=(.42+.58*np.cos(np.minimum(.06,t)*tau*50)**4)*noise(t,1040,8350)
        add(music,at,v*(clap+.82*body*np.exp(-24*t))*np.exp(-17*t)*env(t,.002,.22,.04),.13)
    def chord(at,ns,v):
        t=axis(1.83)
        for j,n in enumerate(ns):
            p=tau*hz(n)*t
            y=np.sin(p)+.42*np.sin(1.003*p)+.17*np.sin(2.002*p)
            sidechain=.42+.58*ramp(np.mod(t,.4)*8)
            add(music,at,y*v*env(t,.23,1.83,.51)*sidechain,(j-1)*.36)
    changes=[(30,[54,57,61]),(26,[54,57,62]),(33,[52,57,61]),(28,[52,56,59])]
    for bar,c in enumerate([0,0,1,3,0,1,2,3,0,1,2,3,0,1,3,3,1,2,3,0]):
        at=bar*beat*4
        root,voices=changes[c]
        if bar==14:
            bass(at,root,.32,.047)
            continue
        if bar==15:
            chord(at,[56,59,61],.0041)
            continue
        chord(at,voices,.0058)
        g=.72 if bar in (0,1,6,7) else 1
        for step in ([0,6,10] if bar%4!=3 else [0,7,10,14]):
            bass(at+.1*step,root+(12 if step==14 else 0),.31 if step else .48,.042*g)
        for step in ([0,6,10] if bar%2 else [0,7,10,12]):
            drum(at+.1*step,.086*g)
        for step in [4,12]:
            backbeat(at+.1*step,.027*g)
        for step in [2,6,10,14,15] if bar%4==3 else [2,6,10,14]:
            t=axis(.098)
            add(music,at+.1*step,noise(t,6600,13800)*np.exp(-47*t)*.012*g*ramp(t/.002),-.37)
        for j,idx in enumerate(([0,2,1,2,1] if bar%2 else [2,0,2,1,0])):
            note_at=at+.1*[0,3,6,9,14][j]
            n=voices[idx]+(12 if j in (0,3) else 0)
            pluck(note_at,n,.014*g,-.28)
            pluck(note_at+.3,n,.004*g,.42)
    return room(music,.62,.16)

def foley():
    track=np.zeros((N,2))
    def chime(at,f,v,pan,d=.35):
        t=axis(d)
        p=tau*f*t
        y=np.sin(p)+.24*np.sin(p*2.21)+.19*np.sin(p*3.4)+.21*noise(t,1400,5800)*np.exp(-97*t)
        add(track,at,y*env(t,.0015,d,.05)*np.exp(-5*t/d)*v,pan)
    def zoom(at,d,v,pan=0):
        t=axis(d)
        k=t/d
        y=noise(t,90,560)*(1-k)+noise(t,710,3100)*k+.47*np.sin(tau*(380*t-153*k*t))
        add(track,at,y*v*np.sin(math.pi*k)**3,pan)
    def knock(at,v,pan):
        t=axis(.18)
        x=noise(t,125,770)+.62*np.sin(tau*242*t)
        add(track,at,x*np.exp(-29*t)*env(t,.001,.18,.06)*v,pan)
    def jet(at,d,v):
        t=axis(d)
        k=t/d
        for side in (-1,1):
            x=noise(t,90,430)+.41*noise(t,570,2400)+.15*noise(t,2000,6800)
            p=tau*(214*t-34*k*t)
            x+=.32*np.sin(p)+.20*np.sin(2.02*p)+.13*np.sin(p*5.04)
            add(track,at,x*np.sin(math.pi*k)**3*v*(1+side*(k-.5)),.57*side)
    # Glint on the vent, soft cabin rumble, pass over the wing.
    t=axis(32)
    add(track,0,noise(t,62,340)*.004+.0016*noise(t,650,2100))
    chime(.08,1109,.033,.15,.44)
    chime(.24,1661,.021,-.15,.41)
    zoom(2.57,.63,.039)
    jet(4.19,2.18,.024)
    # Split, scratch shield and air movement.
    zoom(6.12,.64,.035)
    for i,at in enumerate((6.65,7.06,7.49)):
        p=(i-1)*.52
        zoom(at-.18,.27,.026,p)
        knock(at,.043,p)
        chime(at+.011,[554,659,831][i],.028,p)
    zoom(10.11,.56,.029)
    knock(11.1,.041,-.19)
    knock(11.28,.035,-.19)
    zoom(13.0,.57,.023)
    t=axis(2.21)
    add(track,14.37,(noise(t,410,1600)+.38*noise(t,3700,8100))*.011*env(t,.47,2.21,1.16),.15)
    chime(15.46,932,.023,.26)
    chime(16.94,1109,.019,-.25)
    chime(17.14,1109,.019,.25)
    zoom(18.36,.49,.026)
    for at in (19.05,19.24,19.43):knock(at,.029,.24)
    # Drop the beat, dry crack and short brittle aftershocks.
    zoom(22.07,.56,.023)
    for i,dt in enumerate([0,.009,.022,.043,.086,.099,.141,.22,.242]):
        t=axis(.064)
        x=noise(t,630,10076)+.6*noise(t,220,1280)
        add(track,23.90+dt,x*env(t,.0003,.064,.05)*np.exp(-126*t)*.119*np.exp(-8*dt),.30-dt*2.5)
    chime(23.91,2494,.029,.33,.25)
    chime(23.97,1319,.024,-.15,.23)
    zoom(24.35,.49,.019)
    knock(24.81,.052,-.11)
    for at,f in [(25.32,659),(25.63,988),(26.19,1319)]:chime(at,f,.018,.18,.51)
    zoom(27.24,.61,.03)
    jet(29.24,2.65,.021)
    zoom(31.32,.68,.031)
    return room(track,.42,.13)

def master(narration):
    music=score()
    fx=foley()
    speech=ramp(signal.fftconvolve(abs(narration[:,0]),np.ones(s(.22))/s(.22),'same')*15)
    mix=narration+music*(1.38-.52*speech[:,None])+fx
    mix*=env(axis(32),.009,32,.13)[:,None]
    print('Voice, score, effects RMS',*[round(rms(x),4) for x in (narration,music,fx)])
    run('-ar',sr,'-ac',2,'-f','f32le','-i','-','-af','loudnorm=I=-14:TP=-2:LRA=8,aresample=48000,apad=whole_len='+str(N)+',atrim=end_sample='+str(N),'-c:a','pcm_s16le',base/'master.tmp.wav',data=mix.astype('f').tobytes())
    (base/'master.tmp.wav').replace(base/'mix.wav')
if __name__=='__main__':master(vocals)
