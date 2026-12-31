"""Mix the original engine take with granular impacts and rushing air."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
rate, raw = wavfile.read(next(Path('.').glob('music-10s-*.wav')))
assert len(raw)==rate*10 and raw.dtype==np.int16
engine=raw.astype(float)/32768
t=np.arange(len(raw))/rate
random=np.random.default_rng(41)
def filt(signal,freq):
    return sosfilt(butter(2,freq,btype='bandpass',fs=rate,output='sos'),signal)
def grit():
    wind=filt(random.normal(size=t.size),[100,1050])*.081
    grains=np.zeros_like(t)
    i=random.integers(0,t.size,35500)
    grains[i]=random.normal(size=i.size)**3
    return wind+filt(grains,[1400,9800])*.015
near=np.interp(t,[0,2.6,3.59,3.67,6.35,6.45,7.25,9.95],[.95,.54,.6,.45,.45,1,.83,.09])
mix=engine*1.73+np.stack([grit(),grit()],axis=1)*near[:,None]
mix*=np.minimum(1,np.minimum(t/.035,(10-t)/.29))[:,None]
mix*=.85/abs(mix).max()
wavfile.write('mix.wav',rate,(mix*32767).astype(np.int16))
