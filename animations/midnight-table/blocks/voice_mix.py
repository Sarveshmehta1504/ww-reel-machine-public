"""Mix nine numbered, dry ElevenLabs takes against the locked edit."""
from pathlib import Path
import subprocess as sp
import numpy as np
from scipy.io.wavfile import read,write
r,bed=read('mix.wav')
assert r==48000
cuts=[0,2.25,4.65,7.2,11.4,13.55,16,18.1,20,25]
speech=np.zeros(len(bed))
duck=np.ones(len(bed))
for i,(a,b) in enumerate(zip(cuts,cuts[1:]),1):
 p,=Path('takes').glob(f'{i:02}.*')
 def decode(f):
  return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(p),'-af',f,'-ar',str(r),'-ac','1','-f','f32le','-']),np.float32)
 def trim(x):
  ix=np.where(abs(x)>.009)[0]
  return x[max(0,ix[0]-1200):ix[-1]+1800]
 x=trim(decode('highpass=f=85'))
 rate=len(x)/r/(b-a-.10)
 if rate>1.24:raise ValueError(f'Retake {i} faster')
 if rate>1:x=trim(decode(f'highpass=f=85,atempo={rate+.014}'))
 assert len(x)/r<b-a-.03
 start=int((a+.03)*r);end=start+len(x)
 speech[start:end]=x*(.127/np.sqrt(np.mean(x**2)))
 t=np.arange(len(bed))
 duck=np.minimum(duck,np.clip(np.maximum(start-t,t-end)/10000,0,1))
mix=bed/32768*(.22+.42*duck[:,None])+speech[:,None]
write('dialogue.wav',r,(np.tanh(mix)*29800).astype(np.int16))
sp.run(['ffmpeg','-v','error','-y','-i','Booking-Preview.mp4','-i','dialogue.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-16:TP=-1.8:LRA=9,aresample=48000','-c:a','aac','-b:a','192k','-movflags','+faststart','WebWizard-Booking-2027.mp4'],check=True)
