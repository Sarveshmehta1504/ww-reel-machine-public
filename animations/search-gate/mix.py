from story import *
import subprocess as sp, numpy as np, wave, sys, math
from scipy.signal import butter,sosfilt
sr=48000
def s(t):return round(t*sr)
def decode(p,ch=1,filter='anull',raw=None):
 cmd=['ffmpeg','-v','error']+(['-ar',str(sr),'-ac','1','-f','f32le','-i','-'] if raw is not None else ['-i',str(p)])+['-af',filter,'-ar',str(sr),'-ac',str(ch),'-f','f32le','-']
 return np.frombuffer(sp.check_output(cmd,input=raw),np.float32).reshape(-1,ch).copy()
def norm(x,v):return x*v/max(.0001,np.sqrt((x**2).mean()))
def tc(t):
 n=round(1000*t);return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
def fade(x,n=420):
 n=min(len(x)//2,n)
 if n:x[:n]*=np.linspace(0,1,n)[:,None];x[-n:]*=np.linspace(1,0,n)[:,None]
 return x
for arg in sys.argv[1:]:
 i=int(arg);S=scripts[i-1];D=lengths[i-1];N=s(D)
 for a in set(l['a'] for l in S):
  base=Path(f'audio/{i}{a}');X=decode(base.with_suffix('.mp3'));m=json.loads(base.with_suffix('.json').read_text())
  ls=[l for l in S if l['a']==a]
  assert '\n'.join(l['t'] for l in ls)==''.join(m['characters'])
  ix=[-1]+[j for j,c in enumerate(m['characters']) if c=='\n']+[len(m['characters'])]
  cuts=[0]
  for j in ix[1:-1]:
   low,high=m['character_start_times_seconds'][j],m['character_end_times_seconds'][j]
   mid=(low+high)/2
   candidates=np.arange(mid-max(.046,(high-low)*.36),mid+max(.046,(high-low)*.36),.005)
   cuts.append(s(min(candidates,key=lambda z:np.mean(X[s(z-.018):s(z+.018)]**2)+.0005*(mid-z)**2)))
  cuts.append(len(X))
  for j,l in enumerate(ls):
   l['x']=fade(X[cuts[j]:cuts[j+1]].copy())
   l['off']=max(0,m['character_start_times_seconds'][ix[j]+1]-cuts[j]/sr)
   l['last']=m['character_end_times_seconds'][ix[j+1]-1]-cuts[j]/sr
 # Editorial anchors from the reference player in seconds.
 groups={1:[(0,0),(5,16.15),(8,26.2),(13,46.35),(16,60.1),(19,D)],
         2:[(0,0),(3,13.7),(6,26),(10,44.3),(13,59.9),(15,71.1),(19,91.85),(21,104.8),(23,117.0),(24,D)],
         3:[(0,0),(2,4.8),(5,14.25),(6,18.84),(7,22.65),(8,26.95),(10,34.45),(11,37.6),(12,D)]}[i]
 dialogue=np.zeros((N,1))
 for (a,start),(b,finish) in zip(groups,groups[1:]):
  arr=S[a:b];duration=finish-start
  raw=sum(len(l['x'])/sr for l in arr)
  speed=max(.84,raw/(duration-.14*len(arr)))
  for l in arr:
   l['x']=decode(None,1,f'atempo={speed}',l['x'].tobytes())
  spare=duration-sum(len(l['x'])/sr for l in arr)
  print(i,a,round(speed,2),round(spare,2),flush=True)
  assert spare>0
  pos=start
  for l in arr:
   x=l.pop('x');delay=min(.17,spare/len(arr)*.25)
   l['start']=pos;l['speech']=pos+delay+l.pop('off')/speed
   l['stop']=min(pos+delay+len(x)/sr,pos+delay+l.pop('last')/speed)
   dialogue[s(pos+delay):s(pos+delay)+len(x)]=fade(norm(x,.105))
   pos+=len(x)/sr+spare/len(arr);l['end']=pos
  arr[-1]['end']=finish
 env=np.sqrt((dialogue.reshape(-1,1600)**2).mean(axis=1))
 Path(f'out/{i}.json').write_text(json.dumps(dict(lines=S,ep=i,frames=round(D*30),env=np.minimum(1,env*7).round(3).tolist()),ensure_ascii=False,indent=1))
 Path(f'out/{i}.srt').write_text('\n'.join(f"{j+1}\n{tc(l['speech'])} --> {tc(l['end']-.04)}\n{l['c']}\n" for j,l in enumerate(S)))
 mix=np.zeros((N,2))
 music=decode(sorted(Path('.').glob('music-*.wav'))[i-1],2)
 for o in range(0,N,len(music)-s(.75)):
  y=music[:N-o].copy();mix[o:o+len(y)]+=fade(norm(y,.019),s(.75))
 rng=np.random.default_rng(2)
 def put(at,d,f,g,vol,noise=False):
  q=np.arange(s(d))/sr
  x=np.sin(2*np.pi*q*(f+.5*(g-f)*q/d))*np.exp(-6*q/d) if not noise else sosfilt(butter(2,[f,g],btype='bandpass',fs=sr,output='sos'),rng.standard_normal(len(q)))*np.sin(np.pi*q/d)**2
  y=fade(norm(x[:,None],vol),145);p=s(at)
  mix[p:p+len(y)]+=y[:N-p]
 for j,l in enumerate(S):
  k=l['k'];t=l['start']
  if j==0 or k in ('angry','tease','question','night','hair','shock','type','deny','name'):put(t,.41,146,33,.033)
  if k in ('knock','inspect','retry','desk','phone','call','laptop','sign','index','steps','finale'):
   put(t,.17,795,795,.01);put(t+.11,.28,1120,1120,.008)
  if k in ('file','type','console','laptop','office','letter','pen','fix','blocked'):
   for b in range(6):put(t+.115*b,.045,1400,3500,.011,True)
  if k in ('split','rival','deny','tease','design','guard','clouds','fold','callback','rank','shock'):put(max(0,t-.14),.34,280,1190,.019,True)
  if k=='clouds':put(t,l['end']-t,175,595,.012,True)
  if k in ('knock','notice','guard'):put(t+.23,.15,546,46,.022)
  if l['end']-l['stop']>.42:put(l['stop']+.12,.38,370,960,.013,True)
 # Offset the music before the crossfade so the original score's tail never cuts to silence.
 for a in np.arange(.12,D-.2,.22):
  if np.abs(mix[s(a):s(a+.18)]).max()<.028 and np.abs(dialogue[s(a):s(a+.18)]).max()<.025:
   put(a,.34,165,590,.008,True)
 mix[-s(.75):]*=np.linspace(1,0,s(.75))[:,None]
 y=np.tanh(mix+dialogue)
 sp.run(['ffmpeg','-y','-v','error','-ar','48000','-ac','2','-f','f32le','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=8','-ar','48000',f'audio/mix{i}.wav'],input=y.astype('float32').tobytes(),check=True)
