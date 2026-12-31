import requests
from pathlib import Path
from dotenv import dotenv_values
h={'xi-api-key':dotenv_values('../../.env')['ELEVEN_API_KEY']}
base='https://api.elevenlabs.io/'
r=requests.get(base+'v2/voices',headers=h,params={'page_size':100},timeout=15)
voice=next(v for v in r.json()['voices'] if v['name'].startswith('Sarah') and v['category']=='premade')
sentences=['तीन सौ शादियाँ। और पापा की एक भी तस्वीर नहीं।','हमेशा कैमरे के पीछे। मेरी शादी में भी।','पापा? आज आप इधर।','बस... एक और।']
def record(script,out):
 p=Path('sound/'+out+'.mp3')
 if p.exists():return
 r=requests.post(base+'v1/text-to-speech/'+voice['voice_id'],headers=h,json={'text':script,'model_id':'eleven_v3','voice_settings':{'stability':.5,'similarity_boost':.81,'style':.34,'use_speaker_boost':True}},timeout=65)
 print(out,r.status_code,flush=True)
 if r.ok:p.write_bytes(r.content)
 else:
  print(r.json().get('detail',{}).get('status'));raise SystemExit(1)
if __name__=='__main__':record('  '.join(sentences),'daughter')
