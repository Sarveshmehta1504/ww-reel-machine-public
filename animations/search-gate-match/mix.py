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
 if arg=='--time': continue
 i=int(arg)
 if i==3: continue # retained master with timed dialogue
 S=scripts[i-1];D=lengths[i-1];N=s(D)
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
   import re
   indices=[ix[j]+1+v.start() for v in re.finditer(r'\S+',l['t'])]
   times=np.array([m['character_start_times_seconds'][p] for p in indices])-cuts[j]/sr
   x=l.pop('x')
   step=s(.005)
   env=np.sqrt(np.mean(x[:len(x)//step*step].reshape(-1,step)**2,axis=1))
   hot=np.where(env>max(.0035,np.quantile(env,.9)*.039))[0]
   # Keep attack, trailing consonants and breath. Shorten long empty gaps at the centre.
   lo=max(0,(hot[0]-7)*step);hi=min(len(x),(hot[-1]+12)*step)
   times-=lo/sr
   x=x[lo:hi]
   for a,b in reversed(list(zip(hot[:-1],hot[1:]))):
    if b-a<49:continue
    a,b=(a+20)*step-lo,(b-18)*step-lo
    times-=np.clip(times-a/sr,0,(b-a)/sr)
    x=np.concatenate([x[:a],x[b:]])
   l['x']=x;l['timings']=times
   del l['off'],l['last']
 words=sum(len(l['c'].split()) for l in S)
 # The 30 fps cut list follows the original shot changes. Distribute each interval
 # over performances in proportion to spoken duration, preserving short turn gaps.
 for l in S:
  if l['a'] in 'FG':
   l['take']=l['a']
   l['a']={'F':'A','G':'B'}[l['a']]
 cuts=({1:[('letter',0),('raise',8.45),('rival',14.45),('dad',23.05),('no',29.5),('lean',34.4),('laptop',42.6),('duo',51.2),('split',58.65),('question',64.1),('tease',68.95)],
 2:[('board',0),('wave',4.4),('angry',9.5),('guard',12.25),('knock',17.75),('console',27.7),('inspect',33.15),('live',39.65),('file',44.2),('type',50.6),('all',57.45),('order',69.3),('steps',75.0),('crawl',81.25),('index',86.05),('rank',89.68),('fold',94.85),('fix',100.2),('safe',105.1),('retry',110.28),('joke',115.98),('finale',119.0)]})[i]
 keys=[l['k'] for l in S]
 anchors=[(keys.index(key),s(t)) for key,t in cuts]+[(len(S),N-s(1.42 if i==1 else .14))]
 parts=[];total=[]
 for (j,start),(last,end) in zip(anchors,anchors[1:]):
  pos=start
  group=S[j:last]
  budget=end-start
  duration=sum(len(l['x']) for l in group)
  gap=min(s(.17),max(s(.066),(budget-duration)//len(group)))
  ratio=duration/(budget-gap*len(group))
  print(i,keys[j],round(ratio,2),round(duration/sr,2),round(budget/sr,2),flush=True)
  total.append(ratio)
  if '--time' in sys.argv:continue
  for ix,l in enumerate(group):
   x=l.pop('x');pitch=1.079 if l['a']=='B' else .964
   n=round(len(x)/ratio)
   y=decode(None,1,f'asetrate={round(sr*pitch)},aresample={sr},atempo={ratio/pitch}',x.tobytes())[:n]
   l['start']=pos/sr
   l['speech']=l['start']+.024
   l['stop']=(pos+len(y))/sr-.035
   tm=np.clip(l.pop('timings')*len(y)/len(x),0,len(y)/sr-.045)
   m=len(l['c'].split())
   l['words']=(l['start']+np.interp(np.linspace(0,len(tm)-1,m),np.arange(len(tm)),tm)).round(4).tolist()
   parts.append((pos,fade(norm(y,.108))))
   pos+=n+gap
   if ix==len(group)-1:pos=end
   l['end']=pos/sr
 if '--time' in sys.argv:continue
 S[-1]['end']=N/sr
 print(i,'duration',D,'words/min',round(words*60/D))
 dialogue=np.zeros((N,1))
 for p,y in parts:dialogue[p:p+len(y)]=y
 env=np.sqrt((dialogue.reshape(-1,1600)**2).mean(axis=1))
 Path(f'out/{i}.json').write_text(json.dumps(dict(lines=S,ep=i,frames=round(D*30),env=np.minimum(1,env*7).round(3).tolist()),ensure_ascii=False,indent=1))
 Path(f'out/{i}.srt').write_text('\n'.join(f"{j+1}\n{tc(l['speech'])} --> {tc(min(l['stop']+.09,l['end']-.04))}\n{l['c']}\n" for j,l in enumerate(S)))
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
