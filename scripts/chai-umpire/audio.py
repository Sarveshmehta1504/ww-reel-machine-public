"""Scene mix from original Sound stems and five dry Hindi calls."""
from pathlib import Path
import os, subprocess as sp, numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
os.chdir(Path(__file__).resolve().parent)
R=48000
def idx(t):return round(R*t)
def stem(seconds):
 r,x=wavfile.read(next(Path('.').glob('music-%ss-*.wav'%seconds)))
 assert r==R
 return x.astype(float)/32768
time=np.arange(idx(12.5))/R
def curve(points):return np.interp(time,*zip(*points))[:,None]
def layer(bus,samples,when,db,attack=.012,fade=.08,pan=(0,0)):
 n=idx(when);s=samples[:len(bus)-n];t=np.arange(len(s))/R
 g=np.minimum(t/attack,(len(s)/R-t)/fade).clip(0,1)
 k=np.linspace(*pan,len(s))
 bus[n:n+len(s)]+=s*g[:,None]*np.sqrt(np.c_[1-k,1+k])*(10**(db/20)/max(.001,s.std()))
def speech(i):
 data=sp.check_output(['ffmpeg','-v','error','-i',f'voice-{i}.mp3','-ac','1','-ar',str(R),'-f','f32le','-'])
 x=np.frombuffer(data,'<f');p=np.where(abs(x)>.008)[0]
 x=x[max(0,p[0]-780):p[-1]+1700]
 if i==4:x=resample_poly(x,118,100)
 if i==2:x=resample_poly(x,96,100)
 x=sosfilt(butter(2,[140,7100],fs=R,output='sos',btype='bandpass'),x)
 x=np.tanh(x/x.std()*.43)
 return np.c_[x,x]
score,field,metal=stem(12.5),stem(10),stem(6)
# Shorten the quiet lead-in on the effects, leave the crowd's claps intact.
bed=score*curve([(0,.75),(.472,.8),(.541,.45),(.86,1.13),(3.74,1.08),(4.12,.59),(5.01,.76),(5.87,1.17),(7.23,1.05),(7.79,.27),(8.29,.13),(8.66,.84),(9.91,.96),(10.1,1.16)])
for start,speed,level,pan in [(0,105,-26,(-.6,.33)),(1.29,82,-25,(.54,-.65)),(2.416,81,-26,(-.4,.51)),(3.221,69,-25,(-.53,.21)),(5.82,85,-30,(.17,-.27)),(6.099,112,-25,(-.73,.07)),(7.673,71,-27,(-.63,0))]:
 layer(bed,resample_poly(metal[idx(.19):idx(.693)],100,speed),start,level,.024,.102,pan)
layer(bed,field[idx(.647):idx(1.092)],.466,-20,.009,.08)
layer(bed,resample_poly(field[idx(2.675):idx(3.11)],124,100),.49,-27,.012,.12)
layer(bed,field[idx(5.3):idx(8.4)],.65,-34,.35,.57)
layer(bed,metal[idx(.69):idx(2.164)],8.235,-22,.01,.18,(-.21,.03))
layer(bed,field[idx(5.055):idx(5.34)],8.239,-21,.014,.07)
layer(bed,field[idx(5.342):],9.976,-23,.29,.417)
calls=np.zeros_like(bed);duck=np.ones(len(time))
for i,(t,level) in enumerate(zip([.035,2.55,4.654,8.666,10.566],[-17.6,-17,-18.3,-17.7,-15])):
 y=speech(i);pan=(.24,.25) if i==2 else (0,0)
 layer(calls,y,t,level,.012,.046,pan)
 for e in range(1,5):layer(calls,y,t+.071*e,level-13-4*e,.01,.087,(-.28*(-1)**e,)*2)
 end=t+len(y)/R
 duck=np.minimum(duck,np.interp(time,[t-.08,t,end,end+.16],[1,.64,.64,1]))
for name,x in [('mix',bed*duck[:,None]+calls),('international',bed)]:
 wavfile.write(name+'.wav',R,(np.tanh(x*1.22)*28300).astype('<i2'))
