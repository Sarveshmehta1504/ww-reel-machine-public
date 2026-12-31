"""Align the known dialogue against local Whisper words. Compose an original score per episode."""
from voice import *
import json, numpy as np, re,math
from difflib import SequenceMatcher
sr=24000
def ff(*args,**kw):
    return subprocess.run(['ffmpeg','-y','-loglevel','error',*map(str,args)],check=True,capture_output=True,**kw).stdout
def decode(mp3,rate):
    return np.frombuffer(ff('-i',mp3,'-ar',rate,'-ac',1,'-f','f32le','-'),'<f4')
def norm(t):return re.sub(r'[^\u0900-\u0963a-z0-9]','',t.lower())
def align(lines,words,d):
    # Dynamic programming over 7 consecutive segments, with a soft length prior.
    wants=[norm(l[0]) for l in lines]
    dp={0:(0,[])}
    for i,w in enumerate(wants):
        nxt={}
        for a,(cost,hist) in dp.items():
            for b in range(a+1,min(a+23,len(words))+1):
                if i==6 and b!=len(words):continue
                t=words[b][1] if b<len(words) else d
                start=0 if a==0 else words[a][1]
                if t-start<.65:continue
                actual=norm(''.join(z[0] for z in words[a:b]))
                score=1-SequenceMatcher(None,w,actual,autojunk=False).ratio()
                c=cost+score+.08*abs((t-start)-d*len(w)/sum(map(len,wants)))
                if b not in nxt or c<nxt[b][0]:nxt[b]=c,hist+[(round(start,3),round(score,3))]
        dp=nxt
    return dp[len(words)][1]
def music(i,times,d):
    rng=np.random.default_rng(i)
    x=np.zeros(round(sr*d)); minor=i in [3,5,9,10,13]
    beat=60/(76+i%3*5 if minor else 98+i%5*6)
    root=[55,58,50,57,52,53,55][i%7]
    def hit(at,n,length,gain,kind='note'):
        a=int(sr*at); y=x[a:a+int(length*sr)]
        t=np.arange(len(y))/sr
        phase=2*np.pi*440*2**((n-69)/12)*t
        if kind=='tap':v=rng.normal(size=len(t))
        elif kind=='drop':v=np.sin(phase+10*(1-np.exp(-42*t)))
        else:v=np.sin(phase)+.29*np.sin(2.003*phase)+.105*np.sin(3*phase)
        y+=v*gain*np.exp(-4*t/length)*np.minimum(1,t*240)
    for k in range(math.ceil(d/beat)):
        b=k*beat; n=root+([0,-4,-2,-5] if minor else [0,5,9,7])[(k//4+i)%4]
        hit(b,n-12,beat*2,.064)
        hit(b,32,.28,.073,'drop')
        hit(b+.5*beat,63,.09,.018,'tap')
        if k%2:hit(b,70,.14,.022,'tap')
        if k%4 in (0,2,3):
            hit(b,n+[0,7,12,15 if minor else 16,19][(k+i)%5],beat*1.7,.041)
    for j,t in enumerate(times):
        hit(t,42,.24,.105,'drop')
        hit(t,72+i%6+(j%3)*4,.28,.047)
        if j in (2,6):hit(t+.11,80+i%6,.43,.037)
        if j>0:hit(max(0,t-.06),85,.13,.037,'tap')
    return x*np.clip((d-np.arange(len(x))/sr)*2,0,1)
def phrases(lines,audio):
    # Match clauses to naturally occurring pauses, minimizing deviation from
    # spoken syllable length. Consonant clusters and punctuation vary by take.
    levels=np.mean(audio[:len(audio)//240*240].reshape(-1,240)**2,axis=1)**.5
    quiet=levels<max(.006,np.quantile(levels,.92)*.11)
    runs=np.diff(np.r_[0,quiet.astype(int),0])
    pauses=[(0,0)]+[(a/100,b/100) for a,b in zip(np.where(runs==1)[0],np.where(runs==-1)[0]) if b-a>=9 and a>25 and b<len(levels)-28]+[(len(audio)/sr,)*2]
    chunks=[]; starts=[]
    for l in lines:
        starts.append(len(chunks))
        chunks.extend(re.findall(r'[^।?!]+[।?!]?',l[0]))
    costs=[len(norm(q))**.83+.8 for q in chunks]
    rate=(len(audio)/sr-sum(b-a for a,b in pauses))/sum(costs)
    dp={0:(0,[])}
    for n,w in enumerate(costs):
        nxt={}
        for a,(v,seq) in dp.items():
            for b in range(a+1,len(pauses)):
                if n==len(costs)-1 and b!=len(pauses)-1:continue
                diff=pauses[b][0]-pauses[a][1]-w*rate
                val=v+diff**2/(.35+rate*w)+max(0,.32-(pauses[b][1]-pauses[b][0]))*.95
                if b not in nxt or val<nxt[b][0]:nxt[b]=val,seq+[round((pauses[a][0]+pauses[a][1])*.5,3)]
        dp=nxt
    if not dp:
        if len(chunks)>7:return phrases([[re.sub('[।?!]',' ',l[0])] for l in lines],audio)
        return [(round(len(audio)/sr*sum(costs[:j])/sum(costs),3),None) for j in range(7)]
    err,seq=dp[len(pauses)-1]
    return [(seq[j],round(err/len(seq),4)) for j in starts]

if __name__=='__main__':
    model=None
    for i,title,lines,text,path,mp3 in read():
        if not mp3.exists() or (sys.argv[1:] and str(i) not in sys.argv):continue
        audio=decode(mp3,sr)
        wordsfile=mp3.with_suffix('.json')
        dur=len(audio)/sr
        aligned=phrases(lines,audio)
        if os.getenv('TRANSCRIBE'):
            if not wordsfile.exists():
                if model is None:
                    from faster_whisper import WhisperModel
                    model=WhisperModel("base",device="cpu",compute_type="int8",local_files_only=True,cpu_threads=3)
                words=[(w.word,w.start,w.end) for seg in model.transcribe(decode(mp3,16000),word_timestamps=True,beam_size=3,language='hi',initial_prompt='नमस्ते, आज की कहानी। ये रहा मेरा एक छोटा सा किस्सा।')[0] for w in seg.words]
                wordsfile.write_text(json.dumps(words,ensure_ascii=False))
            words=json.loads(wordsfile.read_text())
            dur=len(audio)/sr
            aligned=align(lines,words,dur)
        times=[0,2.4,5.48,7.14,9.38,10.65,13.72] if i==1 else [v[0] for v in aligned]
        d=math.ceil((dur+.44)*24)/24
        print(i,round(d,2),times,'mismatch',round(np.mean([v[1] or 0 for v in aligned]),2),flush=True)
        x=music(i,times,d)
        x[:len(audio)]+=audio*.135/max(.001,np.mean(audio**2)**.5)
        env=[round(float(np.mean(q*q)**.5),4) for q in np.array_split(audio,math.ceil(dur*24))]
        ff('-f','f32le','-ar',sr,'-ac',1,'-i','-','-af','loudnorm=I=-16:TP=-2:LRA=8','-ar',48000,path/'mix.wav',input=x.astype('<f4').tobytes())
        (path/'edit.json').write_text(json.dumps(dict(i=i,title=title,voice=mp3.name,lines=lines,times=times,mismatch=[v[1] for v in aligned],env=env,d=d),ensure_ascii=False))
