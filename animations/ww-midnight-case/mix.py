import numpy as np,json,subprocess as sp
from scipy.io.wavfile import read,write
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
phrases=Path('phrases.txt').read_text().strip().splitlines()
roles=[2,0,1,0,2,1,2,1,0,1,0,2,1,0,3,0,3,1,2,2,0,2,3,0,1,3,1,0,1,0,2]
places=[];time=.12;caps=[];clips=[]
for i,cap in enumerate(phrases):
 v=roles[i];prefix='new' if i in (13,29) else 'alt' if v==0 else ''
 sr,d=read(f'audio/{prefix}{i}.wav')
 assert sr==48000
 ix=np.where(abs(d.astype(float))>270)[0];d=d[max(0,ix[0]-2300):ix[-1]+3500]
 write('temp.wav',sr,d)
 sp.run(['ffmpeg','-v','error','-y','-i','temp.wav','-af','highpass=f=75,acompressor=threshold=.095:ratio=2:attack=5:release=83,atempo=1.045',f'dialogue/{i}.wav'],check=True)
 d=read(f'dialogue/{i}.wav')[1]/32768.;dur=len(d)/sr
 places.append([i,round(time,4),['OWNER','RAO','AGENT','DEV'][v]])
 clips.append((time,d,v))
 print(i,round(time,2),round(time+dur,2))
 parts=cap.split('|');w=np.array([len(s)**.84 for s in parts]);ts=time+np.r_[0,np.cumsum(w)]/sum(w)*dur
 power=gaussian_filter1d((d[:len(d)//480*480].reshape(-1,480)**2).mean(1),3)
 for n,z in enumerate(ts[1:-1]):
  xx=np.arange(len(power))*.01+time
  ts[n+1]=xx[np.argmin(power/(np.percentile(power,70)+1e-7)+((xx-z)/.22)**2)]
 for j,t in enumerate(parts):caps.append([ts[j],ts[j+1],t])
 time+=dur+{7:1.62,8:.37,10:.44,13:.51,19:.25,24:.44,26:.66,28:.24,29:.52}.get(i,.07)
N=int(np.ceil(time+.8)*24);A=np.zeros((4,N,5))
for start,d,j in clips:
 for k in range(int(start*24),int((start+len(d)/sr)*24)):
  pos=round((k/24-start+.039)*sr);buf=d[max(0,pos-1032):pos+1032]
  if len(buf)<350:continue
  spec=abs(np.fft.rfft(buf*np.hanning(len(buf)),4096))**2
  def band(a,b):return np.sqrt(sum(spec[round(a/11.719):round(b/11.719)]))/len(buf)
  lo,mid,hi,air=band(75,345),band(350,1040),band(1250,2950),band(3700,8200)
  A[j,k]=lo,mid,hi,air,np.sqrt((buf**2).mean())
 a=A[j,int(start*24):int((start+len(d)/sr)*24)]
 lo,mid,hi,air,vol=a.T.copy()
 active=np.clip(vol/np.percentile(vol,77)*1.9,0,1)
 jaw=np.clip((mid/np.percentile(mid,87))**.65*1.07,0,1.28)*active**.35
 roundness=np.clip((lo+mid*.3)/(hi+.002)*.17-.17,0,1)*active
 spread=np.clip(hi/(mid+.004)*1.1-.18,0,1)*active
 shut=active*np.clip((lo/(mid+.002)-1.45)*.7,0,1)*(1-spread)
 a[:]=np.stack([jaw*(1-.68*shut),roundness*(1-shut),spread,shut,active],1)
A=gaussian_filter1d(A,.68,axis=1)
Path('motion.json').write_text(json.dumps(dict(frames=N,tracks=A.round(4).tolist(),times=[r[1] for r in places])))
Path('places.json').write_text(json.dumps(places));Path('caps.json').write_text(json.dumps(caps))
print(N)
