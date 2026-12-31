from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
def read(d):
 r,x=wavfile.read(next(Path('.').glob('music-%ss-*.wav'%d)))
 assert r==48000
 return x.astype(float)/32768
music,foley,skid,crowd=map(read,[16,13,10,5])
rate=48000
def idx(t):return round(rate*t)
mix=np.zeros((idx(16),2))
t=np.arange(len(mix))/rate
def env(p):return np.interp(t,*zip(*p))[:,None]
mix+=music*env([(0,.85),(1,.79),(2.9,.93),(3.17,.56),(4.3,.84),(7.45,.79),(8.28,.56),(8.41,.12),(9.6,.07),(10.6,.22),(11.26,.43),(11.54,.19),(12.4,.38),(12.76,.84),(13.83,1.13),(15,0)])
def cue(x,a,b,start,level,pan=0,speed=100,attack=.02,release=.1):
 y=x[idx(a):idx(b)]
 if speed!=100:y=resample_poly(y,100,speed)
 y=y[:len(mix)-idx(start)]
 tt=np.arange(len(y))/rate
 trim=np.minimum(1,np.minimum(tt/attack,(len(y)/rate-tt)/release)).clip(0,1)
 db=10**(level/20)
 p=np.interp(tt,[0,tt[-1]],pan if type(pan)==list else [pan,pan])
 mix[idx(start):idx(start)+len(y)]+=y*(db/np.std(y))*trim[:,None]*np.sqrt(np.c_[1-p,1+p])
cue(foley,.6,3.78,0,-21,[-.63,.32],121,.012,.35)
cue(skid,6.77,8.51,.03,-21,[.67,-.54],89,.04,.35)
cue(foley,.17,3.56,1.27,-24,[.38,-.26],110,.18,.2)
cue(skid,6.82,8.59,2.84,-20,[-.54,.78],128,.01,.25)
cue(foley,.88,3.8,4.01,-25,[-.44,.6],91,.12,.29)
cue(skid,6.98,8.54,4.71,-22,[.47,-.74],98,.11,.32)
cue(foley,1.31,3.62,6.26,-23,[.04,-.62],145,.07,.15)
cue(skid,6.55,10,6.97,-19,[-.22,.27],110,.16,.34)
cue(skid,8.45,9.9,8.92,-23,[.39,-.61],97,.025,.33)
cue(foley,5.38,6.87,11.38,-21,.04,104,.043,.12)
cue(crowd,.03,3.67,12.98,-26,[.16,-.1],110,.108,.57)
cue(foley,8.45,9.72,14.19,-21,-.047,113,.035,.187)
mix*=env([(0,0),(.012,1),(15.65,1),(15.995,0)])
wavfile.write('mix.wav',rate,(np.tanh(mix*1.19)*27900).astype('<i2'))
