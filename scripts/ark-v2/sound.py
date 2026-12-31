"""Original narration, timed captions, score and foley for Churchill ARK.
Rebuild with python3 sound.py. Only missing dialogue turns use online Edge TTS.
"""
from pathlib import Path
import asyncio, hashlib, json, math, re, subprocess, sys
import numpy as np
from scipy import signal
base = Path(__file__).resolve().parent
takes = base / "takes"
takes.mkdir(exist_ok=True)
voice = 'en-GB-OliverNeural'
# Phrase breaks are authored. Timing comes from word marks in each recording.
lines = [
(.05, 5.33, "You'd think|this driver|missed|the road.|He hit|his mark|exactly."),
(5.54, 10.37, "Italy,|nineteen forty-four.|One ditch|could stop|an entire|column|of tanks."),
(10.51, 14.34, "The first|one in|would just|block the way|for the rest."),
(14.55, 20.88, "So British|engineers|took a|Churchill tank,|lifted off|the turret,|and fitted|ramps|at both ends."),
(21.05, 24.32, "Now imagine|getting|the driving job."),
(24.50, 29.86, "You squeeze|past the others,|line up|with the road,|and drive|right off|the edge."),
(30.04, 33.87, "From up|here,|it looks|like you've|just wrecked|a tank."),
(34.02, 36.74, "But watch|what happens|when you|pull that|lever."),
(36.97, 38.97, "Down come|the ramps."),
(39.08, 42.42, "And here|comes a|Sherman,|right over|your head."),
(42.59, 46.33, "Now try|keeping|a cup|of tea|steady|through that."),
(46.57, 51.36, "One tank|stays put,|so every|tank behind it|can keep|moving."),
(51.62, 54.36, "That was|the job|of the|Churchill|Ark.")
]
def run(*args,data=None):
    return subprocess.run(['ffmpeg','-v','error','-y',*map(str,args)],input=data,capture_output=True,check=True).stdout
sr=48000
N=round(54.6*sr)
def rate(text):
    return "+6%" if text.startswith("Italy") else ("+0%" if text.startswith("But watch") else "-12%")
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
            subs.append([round(l,3),round(r,3),ph.replace('Ark.','ARK.').replace("'",'’').replace("nineteen forty-four.",'1944.')])
    assert all(a<b<=c for (a,b,_),(c,_,_) in zip(subs,subs[1:]))
    (base/'captions.json').write_text(json.dumps(subs,indent=1,ensure_ascii=False)+'\n')
    write('narration.wav',narration)
    return narration
if __name__=='__main__':vocals=dialogue()

# Original chamber score, modelled with drifting oscillators + short room reflections.
rng=np.random.default_rng(1944)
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
def orchestra():
    score=np.zeros((N,2))
    def note(at,n,d,v,kind,pan):
        t=axis(d)
        f=hz(n)
        ph=tau*f*t
        if kind=='pizz':
            out=sum((1-.075*h)*np.sin(ph*h*(1+.00016*h**2))*np.exp(-(4+.72*h)*t/d) for h in [1,2,3,5,6,8])
            out*=ramp(t/.005)
        else:
            out=np.zeros_like(t)
            for c in (-.004,.001,.006):
                p=ph*(1+c)+.12*np.sin(tau*rng.uniform(4.5,5.1)*t+rng.uniform(0,tau))+rng.uniform(0,tau)
                if kind=='horn':
                    out+=np.sin(p)+.56*np.sin(p*2)+.35*np.sin(p*3)+.15*np.sin(p*4)
                else:
                    out+=sum(np.sin(p*h)*h**(-1.21) for h in range(1,8))
            out/=rms(out)
            out*=env(t,min(.28,d*.32),d,min(.32,d*.35))
        add(score,at,out*v,pan)
    # D minor, fourths in the bass. Break for the lever and tea.
    changes=[(0,38),(4,34),(8,36),(12,33),(14.5,38),(18.5,41),(21,34),(24.5,38),(28.5,36),(30,34),(32,33),(34,None),(38.1,38),(40.5,41),(42.5,None),(46.5,34),(48.5,36),(50.5,38),(52.5,38)]
    for (a,n),(b,_) in zip(changes,changes[1:]+[(54.58,None)]):
        if n is None: continue
        d=b-a
        third=3 if n==38 else 4
        g=.62 if 21<=a<24.5 or 30<=a<34 else 1.
        for j,k in enumerate([0,7,12+third]):
            note(a,n+k,d+.24,[.010,.008,.007][j]*g,'bow',[-.37,.32,.21][j])
        for j,at in enumerate(np.arange(a,b-.03,.25)):
            if j%8 in (0,3,4,6) or (j%8==7 and a in [24.5,38.1,46.5,48.5]):
                pitch=[12,19,15,19,12,15,12+third,19][j%8]
                note(at,n+pitch,.54,.014*g,'pizz',.15 if j%2==0 else -.44)
            if j%4==0 and a!=21:
                t=axis(.51)
                add(score,at,.068*np.sin(tau*(59*t-18*t*t-1.8*np.exp(-95*t)))*ramp(t/.005)*np.exp(-9*t))
            if j%8 in [2,6] and a not in (21,30,32,52.5):
                t=axis(.2)
                add(score,at,(.014*noise(t,550,8600)+.019*np.sin(tau*184*t))*np.exp(-23*t)*ramp(t/.004),-.18)
    for at,n,d in [(0,50,2.1),(1.45,57,1.42),(2.53,53,1.52),(5.5,50,2.5),(8,48,2.15),(10,52,1.7),(12,49,2.6),(14.5,50,1.9),(16.1,57,1.64),(17.5,60,1.6),(19,57,2.13),(24.5,50,1.9),(26,57,1.53),(27.4,62,1.46),(28.5,60,1.5),(38.08,50,1.4),(39.2,57,1.49),(40.52,65,1.8),(46.5,53,1.4),(47.5,58,1.4),(48.5,60,2.1),(50.5,57,1.47),(51.5,62,2.95)]:
        note(at,n,d,.009 if at<38 else .013,'horn',-.15)
    return room(score,1.5,.33)
def foley():
    out=np.zeros((N,2))
    def clang(at,f,v,pan,d=.46):
        t=axis(d)
        y=sum(g*np.sin(tau*f*k*t)*np.exp(-(5+k*.25)*t/d) for k,g in [(1,1),(1.574,.46),(2.68,.39),(4.17,.32),(6.3,.17)])
        y+=noise(t,460,6700)*.84*np.exp(-95*t)
        add(out,at,v*y*ramp(t/.0015),pan)
    def thud(at,v,pan):
        t=axis(1.23)
        y=np.sin(tau*(55*t-1.84*np.exp(-55*t)))*np.exp(-7*t)
        y+=noise(t,56,450)*.77*np.exp(-5*t)+noise(t,440,7200)*.43*np.exp(-19*t)
        add(out,at,v*y*ramp(t/.0025),pan)
        for x in np.cumsum(rng.uniform(.03,.11,8)):
            clang(at+x,rng.uniform(220,950),v*.14*np.exp(-x*3),pan,d=.14)
    def motor(at,d,v,pan):
        t=axis(d)
        revs=27+6*np.sin(t*1.6)+4*t/d+np.sin(17*t)*.65
        phase=tau*np.cumsum(revs)/sr
        blocks=np.sin(phase*2)+.8*np.sin(phase*4)+.5*np.sin(phase*6)+.22*np.sin(phase*8)
        y=noise(t,45,375)*(.58+.26*np.sin(phase))+.22*noise(t,280,2160)*(.55+.37*np.cos(phase*.5))
        y+=blocks*.54
        level=(.7+.3*np.sin(math.pi*t/d))*env(t,.21,d,.37)
        add(out,at,v*y*level,pan)
        for i,x in enumerate(np.arange(.08,d-.08,.104)):
            clang(at+x+rng.uniform(-.01,.01),rng.uniform(188,260),level[s(x)]*v*(.98 if i%4==0 else .64),pan,.089)
    def sweep(at,d,v):
        t=axis(d)
        add(out,at,v*(noise(t,112,1600)+.23*noise(t,1800,5100))*np.sin(math.pi*t/d)**3)
    motor(0,4.16,.036,-.18)
    thud(3.8,.134,.05)
    motor(5.53,4.92,.016,.3)
    motor(24.31,5.90,.035,-.15)
    motor(38.84,4.16,.032,.19)
    motor(42.42,3.6,.020,-.19)
    motor(46.48,5.1,.019,.23)
    for a in [5.49,10.46,14.48,20.96,24.48,29.96,33.95,38.95,42.47,46.45,51.47]:
        sweep(a-.31,.57,.023)
    for a in [15.92,16.21,16.57,18.23,19.6,21.54,21.77,22.12]:
        clang(a,rng.uniform(386,492),.032,-.32)
    # Latch, hinge friction, twin impacts.
    clang(35.47,740,.063,.25)
    clang(35.59,315,.073,.21)
    for a,p in [(36.90,-.41),(38.1,.41)]:
        sweep(a-.57,.69,.038)
        thud(a,.11,p)
        clang(a+.012,139,.096,p,.89)
        clang(a+.11,208,.046,p,.53)
    thud(39.96,.055,.18)
    # Truck rumble through the cabin, rattling china, camera shutter.
    for a in [23.7,42.81,43.22,43.85,44.88,45.20]:
        clang(a,1468,.022,.28,.32)
        clang(a+.082,1775,.018,.33,.16)
    for a in [43.85,44.88,45.20]:
        t=axis(.15)
        add(out,a,.009*noise(t,710,6800)*env(t,.017,.15,.11),.21)
        for j in range(9):
            u=axis(.05)
            f=rng.uniform(426,1930)
            drop=.011*np.exp(-94*u)*ramp(u/.002)*np.sin(tau*f*u*(1+6.3*u))
            add(out,a+.036+rng.uniform(0,.12),drop,rng.uniform(-.33,.26))
    clang(47,322,.039,.26,.08)
    clang(47.1,497,.029,.17,.056)
    thud(51.5,.074,0)
    return room(out,.78,.22)
def master(vocals):
    score=orchestra()
    effects=foley()
    speech=np.minimum(1,signal.fftconvolve(abs(vocals[:,0]),np.ones(s(.23))/s(.23),'same')*14.5)
    bed=score*(1.46-.42*speech[:,None])+effects
    mix=vocals+bed
    mix*=env(np.arange(N)/sr,.025,N/sr,.48)[:,None]
    print('Dialogue, music, effects RMS',*[round(rms(x),4) for x in [vocals,score,effects]],flush=True)
    run('-ar',sr,'-ac',2,'-f','f32le','-i','-','-af','loudnorm=I=-15:TP=-2:LRA=8,aresample=48000,apad=whole_len='+str(N)+',atrim=end_sample='+str(N),'-c:a','pcm_s16le',base/'master.tmp.wav',data=mix.astype('f').tobytes())
    (base/'master.tmp.wav').replace(base/'mix.wav')
if __name__=='__main__':master(vocals)
