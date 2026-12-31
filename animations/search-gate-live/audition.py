from pathlib import Path
import sys,os,requests
sys.path.insert(0,'../..')
from reelmachine.util import load_env
load_env()
for name,id,t in [('Adii','xoIa9hP75TiOUbNcYvrL','पापा! गूगल को चिट्ठी कौन लिखता है?'),('Saanvik','gzaGgOYtfC0DKjc9KCVg','पापा, ज़रा रुको! अपना वाला सोफ़ा देखो, इधर।'),('Bill','pqHfZKP75CvOlQylNhV4','बेटा! गूगल का पता निकाल। आज इसकी शिकायत करूँगा!'),('Liam','TX3LPaxmHKxFdv7VOQHJ','पापा! गूगल को चिट्ठी कौन लिखता है?')]:
 r=requests.post('https://api.elevenlabs.io/v1/text-to-speech/'+id,headers={'xi-api-key':os.environ['ELEVEN_API_KEY']},json=dict(text=t,language_code='hi',model_id='eleven_v3',voice_settings=dict(stability=.5,similarity_boost=.84,speed=1.08)),timeout=90)
 print(name,r.status_code,flush=True)
 if r.ok:Path('proof',name+'.mp3').write_bytes(r.content)
