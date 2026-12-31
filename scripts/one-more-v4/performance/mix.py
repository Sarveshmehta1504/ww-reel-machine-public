from pathlib import Path
import os,subprocess as sp,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
from timings import sections
from lines import lines
os.chdir(Path(__file__).resolve().parent)
sr=48000
def i(t):return int(round(t*sr))
def stem(n):
 r,x=wavfile.read(next(Path('sound').glob('music-'+str(n)+'s-*.wav')))
 assert r==sr
 return x/32768.
sec=np.arange(i(50))/sr
def gain(pts):return np.interp(sec,*zip(*pts))[:,None]
def put(bus,x,t,level,pan=0,attack=.007,release=.025):
 x=x[:len(bus)-i(t)]
 n=len(x);p=np.arange(n)/sr
 env=np.minimum(p/attack,(n/sr-p)/release).clip(0,1)
 bus[i(t):i(t)+n]+=x*(10**(level/20)/max(.0001,x.std()))*env[:,None]*np.sqrt([1-pan,1+pan])
score,clicks,guests=[stem(n) for n in [50,6,9]]
env=gain([(0,.6),(.32,.74),(1.13,1.25),(4.37,1.44),(6.12,1.19),(11,1.36),(16,1.23),(20,1.22),(25,1.24),(28,1.17),(31,.91),(33,.54),(36,.63),(38,.7),(39.71,.88),(40.8,.62),(43,.53),(45,1.35),(49.73,1.2),(49.99,0)])
bed=score/score.std()*.092*env
for t,start,pan,db,rate in [(0,2.56,-.06,-26,1.04),(1.003,4.01,.22,-27,.91),(2.276,5.111,.04,-25,1.06),(4.88,.238,-.24,-26,.942),(13.32,5.11,-.05,-31,1.11),(19.876,2.54,0,-22,1.1),(26.01,.235,.22,-26,.92),(27.005,2.56,-.22,-24,1.01),(28.556,4.01,.08,-28,1.06),(36.988,5.111,.08,-28,1.05),(44.256,2.54,0,-19,1.1)]:
 x=clicks[i(start):i(start+.486)]
 put(bed,resample_poly(x,int(100*rate),100),t,db,pan)
guests=sosfilt(butter(2,[150,4350],fs=sr,btype='bandpass',output='sos'),guests,axis=0)
put(bed,guests[:i(4.61)],.07,-32,-.22,.25,.91)
put(bed,guests[:i(5.23)],26.03,-35,.23,.28,.59)
put(bed,guests[i(1.18):i(5.47)],38.037,-27,.06,.324,.91)
# graphite, paper, the small ringing sound as the cup moves and focus confirmation
rng=np.random.default_rng(1976)
for n in range(24):
 d=rng.uniform(.038,.157);p=np.arange(i(d))/sr
 z=sosfilt(butter(2,[940,7800],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(p)))*np.sin(p*np.pi/d)**2
 put(bed,np.c_[z,z],20.84+n*.17,rng.uniform(-39,-32),-.32+.016*n)
for t,h,d,db in [(7.58,1650,.44,-34),(7.66,3120,.32,-38),(9.23,1810,.38,-36),(19.56,920,.081,-34),(26.8,1150,.053,-32),(37.35,1270,.102,-29),(37.52,1270,.08,-30),(37.72,1270,.08,-29),(38.01,1750,.14,-28),(44.092,1250,.08,-30)]:
 z=np.arange(i(d))/sr;b=np.sin(z*h*np.pi*2)*np.exp(-z*11)
 put(bed,np.c_[b,b],t,db,.1)
raw={}
for k in range(5):
 x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f'sound/voice{k}.mp3','-f','f32le','-ac','1','-ar','48000','-']),dtype='<f4')
 raw[k]=sosfilt(butter(2,[79,14300],fs=sr,btype='bandpass',output='sos'),x)
vo=np.zeros_like(bed);duck=np.ones(len(sec))
starts=[.133,2.435,5.21,7.69,10.783,13.983,16.159,18.56,20.611,22.934,26.021,28.543,31.78,33.256,35.106,37.55,40.31,42.431,45.19,46.859]
for j,k,a,b,l,r,x,y in sections():
 piece=raw[k][i(l):i(r)]
 active=np.flatnonzero(abs(piece)>.009)
 piece=piece[max(0,active[0]-i(.047)):active[-1]+i(.077)]
 at=starts[j]
 speed=[.95,1.04,.91,.935,.965,.98,.91,.91,.986,.925,.98,1.067,.91,.96,1.047,.97,.95,.96,.91,.91][j]
 speed=max(speed,len(piece)/sr/((starts+[49.872])[j+1]-at-.029))
 x=np.frombuffer(sp.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af',f'atempo={speed}','-f','f32le','-'],input=piece.astype('f').tobytes(),stdout=sp.PIPE,check=True).stdout,'f')
 x=np.tanh(.334*x/x.std())
 print(j,round(at,2),round(at+len(x)/sr,2),round(speed,2))
 put(vo,np.c_[x,x],at,-17.49 if j not in [1,12,15] else -17.25)
 for q in range(1,7):put(vo,np.c_[x,x],at+.031*q,-36-3*q,(-1)**q*.48)
 end=at+len(x)/sr
 duck=np.minimum(duck,np.interp(sec,[at-.12,at,end-.018,end+.29],[1,.507,.507,1]))
# Keep soft distant wedding sounds and room tone under the two quiet sections of the music-only print.
international=bed.copy()
for start,duration in [(11.75,5.29),(45.27,4.73)]:
 room=sosfilt(butter(2,[90,1630],fs=sr,btype='bandpass',output='sos'),rng.normal(size=(i(duration),2)),axis=0)
 room[:,1]=.68*room[:,0]+.32*room[:,1]
 put(international,room,start,-44.5,0,.58,.44)
put(international,guests[i(.1):i(4.66)],45.41,-36.4,-.04,1.03,.62)
put(international,clicks[i(.11):i(.64)],14.809,-35,.16)
for name,data in [('Hindi',bed*duck[:,None]+vo),('Score-FX',international),('Mira',vo)]:
 wavfile.write(name+'.wav',sr,(np.tanh(data*1.36)*28970).astype('<i2'))
