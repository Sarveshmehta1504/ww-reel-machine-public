from pathlib import Path
import numpy as np,subprocess as sp,glob
R=48000
def read(f,ch=1):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f,'-vn','-ac',str(ch),'-ar',str(R),'-f','f32le','-']),np.float32).reshape(-1,ch)
def rms(x):return np.sqrt(np.mean(x*x))
N=R*28
mix=np.zeros((N,2))
m=read(glob.glob('../../scripts/anime/midnight/music*.wav')[0],2)
mix[:min(N,len(m))]=m[:N]*.046/rms(m)
for i in range(2):
 if not Path(f'{i}.mp4').exists():continue
 a=read(f'{i}.mp4',2)[:14*R]
 a=a*.029/max(.005,rms(a))
 a[:2400]*=np.linspace(0,1,2400)[:,None];a[-7200:]*=np.linspace(1,0,7200)[:,None]
 mix[14*R*i:14*R*i+len(a)]+=a
for i,start in enumerate([.25,4.48,8.02,11.7,13.97,19.45,23.35]):
 a=read('fit.mp3' if i==1 else f'say{i}.mp3')
 j=int(start*R);print(i,start,start+len(a)/R)
 mix[j:j+len(a)]+=a*.107/rms(a)
mix[-24000:]*=np.linspace(1,0,24000)[:,None]
sp.run('ffmpeg -y -v error -f f32le -ar 48000 -ac 2 -i - -af loudnorm=I=-15:TP=-1.5:LRA=9 -ar 48000 mix.wav'.split(),input=mix.astype('float32').tobytes(),check=True)
