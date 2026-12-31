from story import *
import sys,os,requests,base64,hashlib
sys.path.insert(0,'../..')
from reelmachine.util import load_env
load_env()
for i,S in enumerate(scripts,1):
 for a in sorted({l['a'] for l in S}):
  lines=[l['t'] for l in S if l['a']==a]
  t='\n'.join(lines)
  base=Path(f'audio/{i}{a}')
  info=base.with_suffix('.json')
  if not info.exists():
   r=requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{ids[a]}/with-timestamps',headers={'xi-api-key':os.environ['ELEVEN_API_KEY']},json={'text':t,'language_code':'hi','model_id':'eleven_v3','voice_settings':{'stability':.5,'similarity_boost':.8,'speed':1.08 if i<3 else 1.0}},timeout=180)
   if r.status_code!=200:sys.exit('ElevenLabs HTTP '+str(r.status_code))
   obj=r.json()
   base.with_suffix('.mp3').write_bytes(base64.b64decode(obj['audio_base64']))
   info.write_text(json.dumps(obj['alignment'],ensure_ascii=False))
  x=json.loads(info.read_text())
  print(i,a,len(t),x['character_end_times_seconds'][-1],t==''.join(x['characters']),flush=True)
