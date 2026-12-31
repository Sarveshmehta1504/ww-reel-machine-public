from story import *
import sys
sys.path.insert(0,'../..')
from reelmachine import routes,decide
refs=[
 ('DhkAMzjj4MC',74.388041,'Shop dialogue comedy about a missing sofa and a letter to Google','complaint_letter','Counter confrontation, object evidence, two-person reactions, change to a purple cutaway, cliffhanger.'),
 ('Dhkk58QoUu5',122.733333,'Shop dialogue comedy explaining robots.txt with a guard and crawler','gatekeeper_reveal','Return to the same cast, a physical metaphor, phone demonstration, comparison and direct question.'),
 ('Dhj7XX0u6_0',40.873375,'Website product montage for an agency on a frantic overnight call','client_request','Widescreen phone call, surreal sight gag, service headlines over office scenes, short agency reveal.')]
# Resolve the production paths in this R12 / R17 project before health checks.
profiles=routes.load_routes()
for r in profiles:
 if r.get('requires_tag')=='midnight-fitting':
  r['entrypoint']='animations/search-gate/README.md'
  r['requires_tag']='search-gate'
  r['check']['required_files']=[k.replace('midnight-fitting','search-gate').replace('cafe.png','office.png') for k in r['check']['required_files']]
  r['check']['required_files']+=['animations/search-gate/'+name for name in ['deliver.py','check_logo.py','render.mjs']]
checked=[routes.check_route(r,timeout=60) for r in profiles]
board=dict(total=len(profiles),routes=checked,unavailable=[r['id'] for r in checked if r['status']=='unavailable'])
print('Checked',board['total'],'routes. Unavailable:',board['unavailable'],flush=True)
data=[]
for i,(code,d,concept,hook,details) in enumerate(refs,1):
 ref=dict(url=f'https://www.instagram.com/p/{code}/',duration_sec=d,aspect='16:9' if i==3 else '9:16',medium='photo_motion' if i==3 else 'toy_3d',hook_formula=hook,observation=details,source_method='Ten sampled browser frames, no source audio or video in the export',source_medium='live action' if i==3 else '3D',cast={a:ids[a] for a in sorted(set(l['a'] for l in scripts[i-1]))})
 ref['sample_seconds']=[round(f*d,3) for f in [.004,.04,.12,.24,.38,.53,.67,.78,.89,.966]]
 ref['beats']=[
 ['complaint pad','pen detail','raised hand','rival shop','laptop response','search reaction','two-shot','split guard reveal','question','gate silhouette'],
 ['return to showroom','yellow hoodie','gate silhouette','URL inspection','type rule','guard and robot','crawl and index','shop payoff','file check','robot with clipboard'],
 ['phone call','hair grab','computer insert','sticky note wall','reaction','cloud desk','late shift','agency team','close-up and words','logo on black']][i-1]
 dest=Path(f'decisions/{i}')
 decision=decide.decide(concept,ref_dna=['search-gate'],reference=ref,client='web-wizard',routes_list=board['routes'],out_dir=dest,goal='views' if i==1 else 'authority' if i==2 else 'leads')
 (dest/'reference.json').write_text(json.dumps(ref,indent=2))
 r=decision['primary_route']['route_id']
 print(i,r,decision['voice_choice']['primary_backend'],decision['hook_review']['next_test'])
 if r!=('R17' if i==3 else 'R12') or decision['reference']['target_frames_30fps']!=round(lengths[i-1]*30):raise ValueError('Rebuild storyboard for changed route or length')
 data.append(dict(episode=i,route_id=r,format=decision['classification']['format'],duration_sec=lengths[i-1],hook_formula=hook,post_id=None,status='draft',age_hours=None,views=None,starts=None,held_3s=None,completions=None,saves=None,shares=None,dms=None))
Path('metrics-template.json').write_text(json.dumps(data,indent=2))
