from dotenv import dotenv_values
from pathlib import Path
import requests,base64,wave
key=dotenv_values('../../.env')['SARVAM_API_KEY']
lines=[
('rohan','इंस्पेक्टर साहब! मेरा पचास हज़ार का ऑर्डर गायब हो गया!',1.05),
('rohan','चोरी हो गई सर, रिपोर्ट लिखिए!',1.04),
('aditya','एक मिनट। आख़िरी बार कहाँ देखा था?',1.08),
('rohan','व्हाट्सऐप पर, सर! बस पाँच मिनट पहले।',1.09),
('aditya','अच्छा, तो जवाब कब दिया?',1.03),
('rohan','अरे सर, कल सुबह दे दूँगा।',1.01),
('aditya','कल सुबह? अरे भाई, तब तक तो अगला साल आ जाएगा!',1.07),
('aditya','ये देखो। वेब विज़र्ड का ए आई चैटबॉट। ग्राहक ने पूछा, और ये गया जवाब!',1.1),
('rohan','अरे वाह सर! ऑर्डर कन्फर्म हो गया!',1.05),
('aditya','तो फिर... केस बंद!',.99),
('rohan','वेब विज़र्ड की तरफ़ से, हैप्पी न्यू ईयर, दो हज़ार सत्ताईस!',1.02)]
for i in [0,1,3,5,8,10]:
 v,t,pace=lines[i];pace=0.96
 p=Path(f'audio/b{i}.wav')
 if not p.exists():
  r=requests.post('https://api.sarvam.ai/text-to-speech',headers={'api-subscription-key':key},json=dict(text=t,target_language_code='hi-IN',speaker=v,model='bulbul:v3',pace=pace,speech_sample_rate=48000),timeout=45)
  if not r.ok:print(r.status_code,r.text[:220] if r.status_code==400 else 'unavailable');break
  p.write_bytes(base64.b64decode(r.json()['audios'][0]))
 with wave.open(str(p)) as f:print(i,round(f.getnframes()/f.getframerate(),2),flush=True)
