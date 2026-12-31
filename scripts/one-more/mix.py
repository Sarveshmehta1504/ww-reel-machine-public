import os,numpy as np,subprocess as sp
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import sosfilt,butter,resample_poly
os.chdir(Path(__file__).resolve().parent)
sr=48000
def i(t):return int(round(t*sr))
def stem(n):
 r,x=wavfile.read(next(Path('sound').glob('music-'+str(n)+'s-*.wav')))
 assert r==sr
 return x/32768.
sec=np.arange(i(16))/sr
def gain(pts):return np.interp(sec,*zip(*pts))[:,None]
def put(bus,x,t,level,pan=0,attack=.007,release=.025):
 x=x[:len(bus)-i(t)]
 n=len(x);p=np.arange(n)/sr
 env=np.minimum(p/attack,(n/sr-p)/release).clip(0,1)
 bus[i(t):i(t)+n]+=x*(10**(level/20)/max(.0001,x.std()))*env[:,None]*np.sqrt([1-pan,1+pan])
score,clicks,guests=[stem(n) for n in [16,6,9]]
bed=score/score.std()*.088*gain([(0,.8),(2.31,1.06),(4.74,.84),(6.37,.55),(6.81,.33),(7.57,.43),(9.23,.72),(10.76,1.18),(11.13,.57),(11.79,.77),(13.34,1.15),(14.8,.82),(15.42,1.26),(15.96,0)])
for t,start,pan,db,rate in [(0,2.56,-.06,-24,1.04),(.946,4.01,.22,-27,.91),(2.019,5.111,.04,-25,1.06),(3.539,.238,-.24,-27,.942),(15.134,2.54,0,-22,1.1)]:
 x=clicks[i(start):i(start+.486)]
 put(bed,resample_poly(x,int(100*rate),100),t,db,pan)
guests=sosfilt(butter(2,[190,4200],fs=sr,btype='bandpass',output='sos'),guests,axis=0)
put(bed,guests[i(.08):i(4.31)],2.07,-36,-.26,.78,.591)
put(bed,guests[i(1.67):i(4.56)],10.843,-29,.08,.493,.369)
# Soft focus confirmation and timer beeps, distinct from the instrumental track.
for t,h,d in [(2.738,1050,.056),(10.94,1370,.085),(11.132,1370,.082),(11.357,1370,.069),(11.55,1650,.123),(15.017,1470,.068)]:
 z=np.arange(i(d))/sr
 b=np.sin(z*h*np.pi*2)*np.exp(-z*11)
 put(bed,np.c_[b,b],t,-32,.08)
raw=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','sound/daughter.mp3','-f','f32le','-ac','1','-ar','48000','-']),dtype='<f4')
raw=sosfilt(butter(2,[93,14600],fs=sr,btype='bandpass',output='sos'),raw)
vo=np.zeros_like(bed);duck=np.ones(len(sec))
for a,b,t,stretch,db in [(0,3.721,.113,104,-17.7),(3.76,5.618,3.727,106,-18.1),(5.65,7.089,5.48,109,-17.7),(7.221,8.018,6.85,108,-17.4),(8.098,9.216,7.99,114,-17.2),(9.247,10.88,13.726,104,-18.1)]:
 x=resample_poly(raw[i(a):i(b)],stretch,100)
 x=np.tanh(.354*x/x.std())
 put(vo,np.c_[x,x],t,db)
 for j in range(1,7):put(vo,np.c_[x,x],t+.039*j,db-18-3*j,(-1)**j*.48)
 end=t+len(x)/sr
 duck=np.minimum(duck,np.interp(sec,[t-.07,t,end-.07,end+.174],[1,.57,.57,1]))
for name,data in [('mix',bed*duck[:,None]+vo),('ambience',bed),('Dialogue-hi',vo)]:
 wavfile.write(name+'.wav',sr,(np.tanh(data*1.31)*28620).astype('<i2'))
