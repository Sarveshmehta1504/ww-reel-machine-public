import numpy as np,subprocess as sp,json
from scipy.io.wavfile import read,write
from pathlib import Path
phrases=['Inspector sahab!|Mera ₹50,000 ka|order gayab ho gaya!','Chori ho gayi, sir!|Report likhiye!','Ek minute.|Aakhri baar|kahaan dekha tha?','WhatsApp par, sir.|Bas 5 minute pehle.','Achha, toh|jawaab kab diya?','Arre sir,|kal subah de doonga.','Kal subah?|Arre bhai, tab tak toh|agla saal aa jayega!','Yeh dekho.|Web Wizard ka|AI chatbot.|Grahak ne poochha,|aur yeh gaya jawaab!','Arre waah, sir!|Order confirm ho gaya!','Toh phir…|Case closed!','Web Wizard ki taraf se,|Happy New Year 2027!']
places=[];time=.14;caps=[]
for i,cap in enumerate(phrases):
 v=i in [0,1,3,5,8,10];sr,d=read('audio/'+('b' if v else '')+str(i)+'.wav')
 assert sr==48000
 ix=np.where(abs(d.astype(float))>300)[0];d=d[max(0,ix[0]-2800):ix[-1]+4700]
 write('temp.wav',sr,d)
 sp.run(['ffmpeg','-v','error','-y','-i','temp.wav','-af',f'highpass=f=76,acompressor=threshold=.1:ratio=2:attack=6:release=95,atempo={[1.12,1,1,1.01,1,1.01,1,1.14,1,1,1][i]}',f'dialogue/{i}.wav'],check=True)
 d=read(f'dialogue/{i}.wav')[1];dur=len(d)/sr
 places.append([i,round(time,4),'VIKRAM' if v else 'MEERA'])
 print(i,round(time,2),round(time+dur,2))
 parts=cap.split('|');w=np.array([len(s)**.55 for s in parts]);ts=time+np.r_[0,np.cumsum(w)]/sum(w)*dur
 for j,t in enumerate(parts):caps.append([ts[j],ts[j+1],t])
 time+=dur+(.32 if i in [5,9] else .14)
Path('places.json').write_text(json.dumps(places));Path('caps.json').write_text(json.dumps(caps))
print(time)
