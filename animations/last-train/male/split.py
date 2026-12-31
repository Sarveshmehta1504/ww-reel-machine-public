import numpy as np,subprocess as sp,sys,wave
def save(f,x):
 with wave.open(f,'wb') as w:
  w.setparams((1,2,48000,0,'NONE','NONE'));w.writeframes(x.tobytes())
x=np.frombuffer(sp.check_output('ffmpeg -v error -i narration.mp3 -ac 1 -ar 48000 -f s16le -'.split()),dtype='int16')
print(len(x)/48000)
a=x[:len(x)//480*480].reshape(-1,480).astype(float)
g=np.sqrt(np.mean(a*a,1))<180
e=np.diff(np.r_[0,g,0])
print([(i/100,j/100) for i,j in zip(np.where(e==1)[0],np.where(e==-1)[0]) if j-i>13])
if len(sys.argv)>1:
 ts=[0]+list(map(float,sys.argv[1:]))+[len(x)/48000]
 for i,(s,t) in enumerate(zip(ts,ts[1:])):save(f'take{i}.wav',x[round(s*48000):round(t*48000)])
