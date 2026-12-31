from dotenv import dotenv_values
from pathlib import Path
import requests,base64,wave
key=dotenv_values('../../.env')['SARVAM_API_KEY']
lines=[
('rohan','पचास हज़ार के ऐड चलाए... और दुकान खाली!',1.05),
('rohan','इंस्पेक्टर साहब, मेरे ग्राहक चोरी हो गए!',1.04),
('aditya','ग्राहक? कितने थे?',1),
('rohan','सौ लोगों ने ऐड पे क्लिक किया। वेबसाइट पे पहुँचे सिर्फ़ चालीस!',1.07),
('aditya','अच्छा? ज़रा अपनी दुकान खोलिए।',1.06),
('rohan','सर, चाबी तो घर पे है।',1.04),
('aditya','अरे भई, फ़ोन पे! वेबसाइट खोलिए।',1.07),
('rohan','ये लीजिए।',1.02),
('aditya','चाय आ गई। आपकी वेबसाइट अभी तक नहीं आई!',1.03),
('rohan','अरे! मैं तो यहीं से वापस चला जाता।',1.03),
('aditya','तो ग्राहक क्यों रुकेंगे? क्लिक तो गिन लिया। पन्ना खुलने से पहले ही वो निकल गए!',1.12),
('rohan','अरे, अब क्या करूँ सर? ऐड का बजट बढ़ा दूँ?',1.06),
('aditya','पहले वेब विज़र्ड से साइट तेज़ करवाइए। फिर अपना ऐड चलाइए।',1.09),
('rohan','अरे वाह! इस बार तो चाय से पहले ऑर्डर आ गया!',1.08),
('aditya','अब चाय के पैसे आप देंगे!',1.04),
('rohan','वेब विज़र्ड की तरफ़ से, हैप्पी न्यू ईयर, दो हज़ार सत्ताईस!',1.02)]
for i,(v,t,pace) in enumerate(lines):
 p=Path(f'audio/{i}.wav')
 if not p.exists():
  r=requests.post('https://api.sarvam.ai/text-to-speech',headers={'api-subscription-key':key},json=dict(text=t,target_language_code='hi-IN',speaker=v,model='bulbul:v3',pace=pace,speech_sample_rate=48000),timeout=45)
  if not r.ok:print(r.status_code,r.text[:220] if r.status_code==400 else 'unavailable');break
  p.write_bytes(base64.b64decode(r.json()['audios'][0]))
 with wave.open(str(p)) as f:print(i,round(f.getnframes()/f.getframerate(),2),flush=True)
