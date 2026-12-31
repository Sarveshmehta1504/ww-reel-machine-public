from pathlib import Path
import sys, subprocess as sp, numpy as np, glob
lines=Path('male/lines.txt').read_text().strip().split('\n\n')
R=48000
def read(f,ch=1,af='anull'):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f,'-vn','-af',af,'-ac',str(ch),'-ar',str(R),'-f','f32le','-']),np.float32).reshape(-1,ch)
def rms(a):return np.sqrt(np.mean(a*a))
N=int(29.5*R); v=np.zeros((N,1));bg=np.zeros((N,2))
def ts(t):
 u=round(t*1000);return f'00:00:{u//1000:02},{u%1000:03}'
subs=[]
for i,(start,end) in enumerate([(.10,4.95),(7.05,12.42),(12.69,17.54),(18.76,22.6),(23.74,29.27)]):
 f=next(Path('male').glob(sys.argv[1]+str(i)+'.*'))
 af='highpass=f=73,equalizer=f=3200:t=q:w=1.3:g=1.7,acompressor=threshold=0.13:ratio=2.2:attack=10:release=100'
 def trim(a):
  ix=np.flatnonzero(abs(a[:,0])>.004)
  return a[max(0,ix[0]-2400):ix[-1]+3600]
 a=trim(read(f,1,af))
 speed=max(1.0,len(a)/R/(end-start-.06))
 if speed<.985 or speed>1:a=trim(read(f,1,af+f',atempo={speed}'))
 j=round(start*R);print(i,start,start+len(a)/R,speed,flush=True)
 v[j:j+len(a)]+=a*.106/rms(a)
 subs.append(f'{i+1}\n{ts(start)} --> {ts(min(end,start+len(a)/R+.2))}\n{lines[i]}\n')
Path('male/Hindi.srt').write_text('\n'.join(subs))
for i in range(2):
 a=read(f'{i}.mp4',2)[:14*R]
 a=a*.027/max(.005,rms(a))
 a[:2400]*=np.linspace(0,1,2400)[:,None];a[-12000:]*=np.linspace(1,0,12000)[:,None]
 bg[14*R*i:14*R*i+len(a)]+=a
m=read(glob.glob('../../scripts/anime/midnight/music*.wav')[0],2,'atempo=0.95')[:N]
bg[:len(m)]+=m*.052/rms(m)
x=np.arange(N)/R
duck=np.interp(x,[0,4.7,5.4,6.8,7.4,12,12.5,13,22.4,22.8,23.35,29.5],[.60,.60,1,1,.64,.64,.84,.56,.55,1,.58,.58])
mix=bg*duck[:,None]+v
mix[-10000:]*=np.linspace(1,0,10000)[:,None]
sp.run('ffmpeg -y -v error -f f32le -ar 48000 -ac 2 -i - -af loudnorm=I=-14:TP=-1.5:LRA=8 -ar 48000 male/mix.wav'.split(),input=mix.astype('float32').tobytes(),check=True)
