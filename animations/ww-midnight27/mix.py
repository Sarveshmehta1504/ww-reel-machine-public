import numpy as np,subprocess as sp,glob,sys
from scipy.signal import butter,sosfilt
R=48000
def read(f,ch=1,rate=1):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f,'-af',f'atempo={rate}','-ac',str(ch),'-ar',str(R),'-f','f32le','-']),np.float32).reshape(-1,ch)
def rms(x):return np.sqrt(np.mean(x*x))
N=R*28
mix=np.zeros((N,2))
m=read(glob.glob('music*.wav')[0],2)
mix[:min(N,len(m))]=m[:N]*.044/rms(m)
def add(t,a):
 j=round(t*R);mix[j:j+len(a)]+=a[:N-j].reshape(-1,1)
for i,(start,end) in enumerate([(0.1,4.87),(5.1,7.55),(7.85,11.45),(11.65,13.9),(14.1,16.45),(20.5,27.8)]):
 f=sys.argv[1]+str(i)+'.mp3';a=read(f);speed=max(1,len(a)/R/(end-start))
 if speed>1:a=read(f,1,speed)
 print(i,len(a)/R,speed)
 add(start,a*.106/rms(a))
rng=np.random.default_rng(71)
def fx(start,d,lo,hi,gain):
 t=np.arange(round(R*d))/R
 a=sosfilt(butter(2,[lo,hi],fs=R,btype='band',output='sos'),rng.normal(size=len(t)))
 add(start,a/rms(a)*gain*np.sin(np.pi*t/d)**2)
for j in range(16):fx(.05+j*.28,.27,68,260,.024)
for s in [5.69,5.8]:
 t=np.arange(R)/R
 add(s,(np.sin(t*7200)+np.sin(t*13100))*.083*np.exp(-t*18))
fx(5.65,.46,41,144,.068)
for j in range(14):fx(5.8+j*.123,.35,900,6200,.005)
for j in [11.94,12.58,13.1]:fx(j,.36,1200,5100,.008)
fx(17.15,1.3,290,2200,.025);fx(19.54,2,75,420,.031)
for j in range(11):fx(19+j*.32,.23,95,380,.019)
mix[-24000:]*=np.linspace(1,0,24000)[:,None]
sp.run('ffmpeg -y -v error -f f32le -ar 48000 -ac 2 -i - -af loudnorm=I=-15:TP=-1.5:LRA=9 -ar 48000 mix.wav'.split(),input=mix.astype('float32').tobytes(),check=True)
