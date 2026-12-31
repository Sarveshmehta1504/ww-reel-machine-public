from pathlib import Path
from story import episodes
import json,requests,os,base64,sys
sys.path.insert(0,'../..')
from reelmachine.util import load_env
load_env()
for ep,lines in enumerate([[('आप क्या डबल बुक करते हैं?', '')],[('आपके स्टॉक का हिसाब कौन रखता है? वेब विज़र्ड को डी एम कीजिए।','')]],4):
    base=Path('audio')/f'voice{ep}'
    text=' '.join(s for s,_ in lines)
    js=base.with_suffix('.json')
    if not js.exists():
        r=requests.post('https://api.elevenlabs.io/v1/text-to-speech/EXAVITQu4vr4xnSDxMaL/with-timestamps',headers={'xi-api-key':os.environ['ELEVEN_API_KEY']},json={'text':text,'language_code':'hi','model_id':'eleven_v3','voice_settings':{'stability':.5,'similarity_boost':.8,'speed':1.03}},timeout=180)
        if r.status_code!=200:
            print(r.status_code,str(r.json().get('detail',{}).get('status','unknown'))[:65]);break
        out=r.json()
        base.with_suffix('.mp3').write_bytes(base64.b64decode(out['audio_base64']))
        js.write_text(json.dumps(out['alignment'],ensure_ascii=False))
    a=json.loads(js.read_text())
    print(ep,len(text),round(a['character_end_times_seconds'][-1],2),text==''.join(a['characters']),flush=True)

