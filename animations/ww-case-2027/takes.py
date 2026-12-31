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
lines=[
(.13,2.88,'V','बारह बजने वाले हैं! पचास हज़ार गायब!','12 bajne wale hain!|₹50,000 gayab!'),
(3,5.55,'V','मैडम, मेरा ऑर्डर चोरी हो गया!','Madam, mera order|chori ho gaya!'),
(5.75,7.38,'M','आख़िरी बार कहाँ देखा?','Aakhri baar|kahaan dekha?'),
(7.55,8.72,'V','वॉट्सऐप पे।','WhatsApp pe.'),
(8.92,10.44,'M','जवाब कब दिया?','Jawaab kab diya?'),
(10.68,12.54,'V','कल सुबह दूँगा।','Kal subah doonga.'),
(12.78,15.72,'M','अरे! तब तक तो अगला साल आ जाएगा!','Arre! Tab tak toh|agla saal aa jayega!'),
(16.04,19.98,'M','वेब विज़र्ड का ए आई चैटबॉट लगाइए। फ़ौरन जवाब देगा।','Web Wizard ka|AI chatbot lagaiye.|Fauran jawaab dega.'),
(20.26,22.99,'V','अरे वाह! ऑर्डर कन्फ़र्म!','Arre waah!|Order confirm!'),
(23.2,24.5,'M','केस बंद!','Case closed!'),
(25,29.88,'N','वेब विज़र्ड की तरफ़ से, हैप्पी न्यू ईयर, दो हज़ार सत्ताईस!','Web Wizard ki taraf se,|Happy New Year 2027!')]
captions=[]
for i,(a,b,k,speech,cap) in enumerate(lines):
 y,s=engine.create(speech,voice=dict(V='hm_omega',M='hf_alpha',N='hm_psi')[k],speed=1.03,lang='hi',trim=False)
 nz=np.where(np.abs(y)>.008)[0]; y=y[max(0,nz[0]-1000):nz[-1]+2200]
 rate=len(y)/s/(b-a);print(i,rate,flush=True)
 write(folder/f'{i}.wav',s,y)
 sp.run(['ffmpeg','-v','error','-y','-i',str(folder/f'{i}.wav'),'-af',f'atempo={max(rate,.9)},highpass=f=72,acompressor=threshold=0.12:ratio=2.4:attack=8:release=85','-ar','48000',f'dialogue/{i}.wav'],check=True)
 pieces=cap.split('|')
 for j,p in enumerate(pieces):
  x=a+j*(b-a)/len(pieces)
  captions.append(dict(start=x,speech=x,stop=x+(b-a)/len(pieces),c=p))
Path('caps.json').write_text(json.dumps(captions))
Path('places.json').write_text(json.dumps([(i,a,dict(V='VIKRAM',M='MEERA',N='VOICE')[k]) for i,(a,b,k,*_) in enumerate(lines)]))
