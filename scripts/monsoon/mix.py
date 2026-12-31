from pathlib import Path
import numpy as np,subprocess as sp,json
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
from timings import sections
from lines import lines
r=48000
def i(t):return round(r*t)
def stem(n):
 rate,a=wavfile.read(next(Path('sound').glob('music-%ds-*.wav'%n)));assert rate==r
 return a.astype('f')/32768
def eq(x,lo=54,hi=14000):return sosfilt(butter(2,(lo,hi),fs=r,btype='bandpass',output='sos'),x,axis=0)
def norm(x,db):return x*10**(db/20)/max(.00002,np.std(x))
def put(bus,x,t,db,pan=0,attack=.023,release=.087):
 j=i(t);x=x[:len(bus)-j];n=len(x);u=np.arange(n)/r
 if x.ndim==1:x=np.c_[x,x]
 shape=np.minimum(1,np.minimum(u/attack,u[::-1]/release))
 if callable(pan):pan=pan(u)
 bus[j:j+n]+=norm(x,db)*shape[:,None]*np.sqrt(np.array([1-pan,1+pan]).T)
def gain(a):return np.interp(sec,*zip(*a))[:,None]
def warp(x,f):return resample_poly(x,100,round(100*f))
sec=np.arange(i(48))/r
voice=np.zeros((len(sec),2),'f');world=voice.copy();score=world.copy()
duck=np.ones_like(sec)
def pcm(f):return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(f),'-ar','48000','-ac','1','-f','f32le','-']),np.float32)
timed=[]
for j,k,start,end,l,h,ta,tb in sections():
 x=pcm('sound/voice%d.mp3'%k)[i(l):i(h)]
 ids=np.flatnonzero(abs(x)>.007);x=x[max(0,ids[0]-i(.034)):ids[-1]+i(.064)]
 f=max(len(x)/r/(end-start+.016),[.91,.975,.94,.94,.993,.966,.945,.946,.91,1][j])
 y=np.frombuffer(sp.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af',f'atempo={f}','-f','f32le','-'],input=x.tobytes(),stdout=sp.PIPE,check=True).stdout,'f')
 y=eq(y,87,14300);y=np.tanh(norm(y,-10))
 put(voice,y,start,-17.2,0,.006,.024)
 for n in range(1,5):put(voice,y,start+n*.039,-35.9-n*3.22,.32*(-1)**n)
 to=start+len(y)/r
 duck=np.minimum(duck,np.interp(sec,[start-.11,start+.03,to-.045,to+.295],[1,.432,.432,1]))
 timed.append([start,min(47.91,max(to+.1,end-.14)),lines[j][2],lines[j][3]])
 print(j,round(start,2),round(to,2),flush=True)
Path('timed.json').write_text(json.dumps(timed,ensure_ascii=False,indent=2))
music=stem(48);motor=eq(stem(16),42);passby=eq(stem(11),71);slip=stem(6);win=stem(7)
# A three-second break in the beat for the braking decision.
put(score,music[:i(31.65)],0,-21.55,0,.04,.45)
put(score,music[i(30.97):],34.76,-21.32,0,.39,.49)
put(score,music[i(2):i(5.88)],31.016,-27,0,.61,.44)
put(world,win[0:i(4)],.05,-34,0,.61,.56)
put(world,motor[:i(2.88)],0,-19.3,.22,.009,.32)
put(world,motor[i(1.5):i(8.42)],2.15,-19.55,-.07,.37,.25)
for start,q in [(7.57,.97),(11.93,.79),(15.32,1.13),(18.07,1.16),(22,.874),(25.5,1.035),(28.51,1.21),(34.95,.97),(38.175,1.127),(41.37,1.294)]:
 put(world,warp(motor[i(4.4):i(8.67)],q),start,-23.52,.23*np.cos(start),.37,.21)
for tm,pan,pitch in [(10.81,.85,1.16),(16.96,-.65,1.375),(22.14,.42,.91),(26.53,.72,1.23),(36.4,-.74,.77),(39.3,-.71,1.14),(44.18,.66,1.247)]:
 peak=1.38/pitch
 put(world,warp(passby[i(8.07):],pitch),tm-peak,-20.31 if tm!=10.81 else -16.54,lambda x:pan*np.tanh((x-peak)*4),.28,.23)
for t,q in [(4.57,1.19),(11.41,.938),(23.22,1.21),(30.13,1.1),(34.1,.93)]:
 put(world,warp(slip[i(1.5):i(4.6)],q),t,-23 if t==34.1 else -27.34,-.33,.14,.45)
# Engine harmonics track the animated speeds, gear changes and throttle cuts.
from run import speed
speed0=speed(sec)
random=np.random.default_rng(330)
air=eq(random.normal(size=voice.shape),163,4218)
world+=norm(air,-35.4)*np.clip(speed0[:,None]/50,.05,1)
shifts=[6.74,8.6,10.42,15.38,17.2,19.35,26.1,28.35,30.14,37.53,39.61,41.31]
rate=np.interp(sec,[0,3,4.71,4.94,6.7,9,11,13,14,18,21,24,28,31,32.6,34.32,38,41,42.5,44.18,45,48],[39,66,86,66,107,115,122,87,84,116,128,94,115,127,80,56,104,125,112,49,91,61])
level=np.ones_like(rate)
for s in shifts:
 rate-=np.interp(sec,[s-.28,s,s+.064,s+1.26],[0,0,26,0]);level-=np.interp(sec,[s-.02,s+.029,s+.15],[0,.78,0])
 put(world,eq(random.normal(size=i(.124)),61,846),s,-23,.06,.003,.105)
phase=np.cumsum((rate+np.sin(37*sec)*.62)*2*np.pi/r)
harm=sum(w*np.sin(n*phase+np.sin(sec*n)*.38) for n,w in [(1,.27),(1.5,.06),(2,.18),(3,.161),(4,.369),(6,.072),(8,.168),(10,.09),(12,.077),(16,.029)])
harm=(np.tanh(harm*2)+.18*np.sin(2*phase))*level
world+=norm(np.c_[harm,np.roll(harm,8)],-28.34)*gain([(0,.25),(4,1),(14,.88),(31,1),(32,.26),(35,.4),(37,1),(42.7,.96),(44.2,.16),(45.06,.69),(48,0)])
for j in range(6):
 t=2.88+.42*j if j<5 else 4.8;u=np.arange(i(.126 if j<5 else .41))/r
 put(world,np.sin(u*2*np.pi*(741 if j<5 else 1482)),t,-22.6,0,.006,.073)
for t in [4.81,17.12,31.56,39.11,44.33]:
 u=np.arange(i(.65))/r;put(world,np.sin(2*np.pi*(41*u-3.3*np.exp(-28*u)))*np.exp(-5*u),t,-21,0,.006,.37)
put(world,win,43.91,-19.56,0,.071,.78)
world*=gain([(0,1),(31.53,1),(32.44,.31),(33.92,.25),(34.75,1),(42.39,1),(43.5,.61),(44.27,1),(47.39,.78),(48,0)])
for f,x in [('Radio',voice),('Circuit',world),('Score',score),('Mix',(world+score)*duck[:,None]+voice),('International',world+score)]:
 y=np.tanh(x*1.33)*.807;wavfile.write(f+'.wav',r,(y*32767).astype('<i2'))
