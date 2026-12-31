from pathlib import Path
import json, sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from reelmachine import routes, decide
specs=[
("DhkAMzjj4MC",74.27,"9:16","Recurring toy cast, shop confrontation, reaction close-ups, sequel tease","3D comedy skit about a baker who loses his own birthday cake order"),
("Dhkk58QoUu5",122.73,"9:16","Return to the shop, physical metaphor for the technical problem, highlighted Hindi subtitles","3D comedy skit revealing an accidental noindex directive in a bakery"),
("Dhj7XX0u6_0",40.75,"16:9","Live-action phone hook, large service headlines in the set, humorous agency reveal","Agency product montage showing a post become a cake ordering flow")]
board=routes.check_all_routes()['routes']
for n,(code,seconds,ratio,pattern,concept) in enumerate(specs,1):
    tag='cake-case-3d' if n<3 else 'cake-case-studio'
    dest=here/'decisions'/str(n)
    d=decide.decide(concept,client='web-wizard',routes_list=board,ref_dna=[tag,pattern],out_dir=dest)
    ref=dict(url=f'https://www.instagram.com/p/{code}/',duration=seconds,aspect=ratio,observation='Public browser player and caption, sampled frames only',pattern=pattern,adaptation=concept,output_seconds=30)
    (dest/'reference.json').write_text(json.dumps(ref,indent=2))
    print(n,d['primary_route'],flush=True)
    if d['primary_route']['route_id']!=('R15' if n<3 else 'R16'):
        raise SystemExit('Review changed route availability before building')
