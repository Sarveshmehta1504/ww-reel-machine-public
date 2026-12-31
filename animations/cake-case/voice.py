"""Local Hindi story narrator. No voice uploads, saved profiles or browser sessions."""
from pathlib import Path
import subprocess as sp,json,sys
import numpy as np
from scipy.io.wavfile import write
import onnxruntime as rt
from kokoro_onnx import Kokoro
base=Path(__file__).resolve().parent
models=Path.home()/'.cache/portrait-voice'
folder=base/'voice';folder.mkdir(exist_ok=True)
opts=rt.SessionOptions()
opts.intra_op_num_threads=2
opts.inter_op_num_threads=1
opts.add_session_config_entry('session.intra_op.allow_spinning','0')
original=rt.InferenceSession
def session(path,**kwargs):
    return original(path,sess_options=opts,**kwargs)
rt.InferenceSession=session
engine=Kokoro(str(models/'kokoro-v1.0.onnx'),str(models/'voices-v1.0.bin'))
rt.InferenceSession=original
beats=json.loads((base/'beats.json').read_text())
for ep in [3,1,2]:
    for i,(line,_,_) in enumerate(beats[ep-1]):
        dest=folder/f'{ep}-{i}.wav'
        if dest.exists() and not sys.argv[1:]: continue
        if sys.argv[1:] and f'{ep}-{i}' not in sys.argv[1:]: continue
        y,s=engine.create(line,voice='hm_omega',speed=1.10,lang='hi',trim=False)
        nz=np.where(np.abs(y)>.008)[0]
        if len(nz)==0:raise ValueError(line)
        y=y[max(0,nz[0]-int(.055*s)):nz[-1]+int(.12*s)]
        dur=len(y)/s
        rate=min(1.78,max(.98,dur/2.77))
        print(dest.name,round(dur,2),round(rate,2),flush=True)
        tmp=base/'cache'/('orig-'+dest.name)
        write(tmp,s,np.clip(y,-1,1).astype('float32'))
        sp.run(['ffmpeg','-v','error','-y','-i',str(tmp),'-af',f'atempo={rate},highpass=f=72,acompressor=threshold=0.12:ratio=2.4:attack=8:release=85','-ar','48000',str(dest)],check=True)
