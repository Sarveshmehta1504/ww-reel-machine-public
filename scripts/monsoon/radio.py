import requests
from pathlib import Path
from dotenv import dotenv_values
h={'xi-api-key':dotenv_values('../../.env')['ELEVEN_API_KEY']}
base='https://api.elevenlabs.io/'
r=requests.get(base+'v2/voices',headers=h,params={'page_size':100},timeout=15)
voice=next(v for v in r.json()['voices'] if v['name'].startswith('Sarah') and v['category']=='premade')
from lines import lines
for i,(start,end,label,en) in enumerate(lines):
 pass
for i,(a,b) in enumerate([(0,2),(2,4),(4,7),(7,10)]):
 p=Path('sound/voice%d.mp3'%i)
 if p.is_file():continue
 script=['[determined] ','[excited] ','[serious] ','[excited] '][i]+'  '.join(q[2] for q in lines[a:b])
 r=requests.post(base+'v1/text-to-speech/'+voice['voice_id']+'/with-timestamps',headers=h,json={'text':script,'model_id':'eleven_v3','voice_settings':{'stability':.5,'similarity_boost':.81,'style':.34,'use_speaker_boost':True}},timeout=90)
 print(i,r.status_code,flush=True)
 if not r.ok:print(r.json().get('detail',{}).get('status'));raise SystemExit(1)
 import base64,json
 data=r.json()
 p.write_bytes(base64.b64decode(data['audio_base64']))
 p.with_suffix('.json').write_text(json.dumps(data['alignment'],ensure_ascii=False))
