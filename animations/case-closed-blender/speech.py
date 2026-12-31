from dotenv import dotenv_values
from pathlib import Path
import requests,base64,wave
key=dotenv_values('../../.env')['SARVAM_API_KEY']
lines=[
('shubh','सर! पचास हज़ार का ऑर्डर था... गायब हो गया!',1.05),
('shubh','चोरी हो गई सर, रिपोर्ट लिखिए!',1.04),
('aditya','एक मिनट। आख़िरी बार कहाँ देखा था?',1.08),
('shubh','वॉट्सऐप पे। रात के ग्यारह बजकर पचपन मिनट पर।',1.09),
('aditya','अच्छा, तो जवाब कब दिया?',1.03),
('shubh','अरे सर, कल सुबह दे दूँगा।',1.01),
('aditya','कल सुबह? अरे भाई, तब तक तो अगला साल आ जाएगा!',1.07),
('aditya','ये देखो। वेब विज़र्ड का ए आई चैटबॉट। ग्राहक ने पूछा, और ये गया जवाब!',1.1),
('shubh','अरे वाह सर! ऑर्डर कन्फर्म हो गया!',1.05),
('aditya','तो फिर... केस बंद!',.99),
('shubh','वेब विज़र्ड की तरफ़ से, हैप्पी न्यू ईयर, दो हज़ार सत्ताईस!',1.02)]
for i,(v,t,pace) in enumerate(lines):
 p=Path(f'audio/{i}.wav')
 if not p.exists():
  r=requests.post('https://api.sarvam.ai/text-to-speech',headers={'api-subscription-key':key},json=dict(text=t,target_language_code='hi-IN',speaker=v,model='bulbul:v3',pace=pace,speech_sample_rate=48000),timeout=45)
  if not r.ok:print(r.status_code,r.text[:220] if r.status_code==400 else 'unavailable');break
  p.write_bytes(base64.b64decode(r.json()['audios'][0]))
 with wave.open(str(p)) as f:print(i,round(f.getnframes()/f.getframerate(),2),flush=True)
