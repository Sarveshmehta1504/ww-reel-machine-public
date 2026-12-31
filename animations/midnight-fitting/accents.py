"""Spot effects for changes of setting. Run once on each fresh mix."""
import sys,wave,numpy as np
from pathlib import Path
def accent(i):
    f=Path(f'audio/mix{i}.wav')
    with wave.open(str(f),'rb') as w:
        params=w.getparams();x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2).copy().astype(float)
    for start,hz,end in {1:[(35.45,978,972),(35.57,1385,1368),(73.84,490,66)],2:[(36.69,475,70),(39.53,220,86),(105.05,1640,1590)]}.get(i,[]):
        n=round(start*48000);t=np.arange(15840)/48000
        signal=np.sin(2*np.pi*t*(hz+(end-hz)*t/.66))*np.exp(-17*t)*np.minimum(1,t*500)
        x[n:n+len(t)]+=2980*signal[:,None]
    with wave.open(str(f),'wb') as w:
        w.setparams(params);w.writeframes(np.clip(x,-30150,30150).astype('<i2').tobytes())
if __name__=='__main__':
    for arg in sys.argv[1:]:accent(int(arg))
