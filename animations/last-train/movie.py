from studio import *
import time,shutil
look="""Premium hand-animated theatrical anime short film, exquisite painterly cel-shaded character animation, detailed dimensional lighting, expressive comedic acting, smooth continuous full body movement on every beat, rich midnight indigo and golden amber. Snowy 1890s iron and glass alpine train station. Navy steam train lined in brass, glowing amber windows. Our hero is an original slim young adult Indian man with tousled short black hair, clean shaven, big brown eyes, dark navy wool overcoat and burgundy scarf, tan boots. No music, no voices, only cinematic synchronized foley. No captions logos or typography except the specified physical year number. Full bleed widescreen."""
one=""" 0-4 seconds: Low angle tracking alongside the hero as he strains to drag an enormously oversized battered brown leather suitcase twice his height, with brass buckles and gold numerals 2026 on its side. His boots slide on ice, he leans almost horizontal pulling the handle with both hands, scarf flies. 4-7: he pushes hard trying to squeeze this impossibly huge case through the tiny passenger train door. Cut tight on his gritted teeth, the brass clasp snaps open with a POP, papers explode out, he tumbles backwards onto a bench. 7-10: fluttering pages settle. A kind elderly station porter with a white moustache in a blue uniform and peaked cap steps up and offers him a tiny tan leather satchel. He looks up surprised and accepts it. 10-14: he kneels at the open giant suitcase, lifts the lid higher, amber light illuminates his hopeful face. Close in as glowing golden miniature family photographs float up around him. End with our hero clearly visible holding small tan satchel beside the giant open trunk."""
two=""" Continue immediately in fluid full motion. 0-3s: the young man smiles, carefully plucks a glowing golden family snapshot from the air, tucks it into the little tan shoulder bag and snaps it shut. 3-6s: low tracking shot of him bounding up the lit steps of the navy train carrying only his small satchel, leaving the huge brown trunk behind on the platform. 6-9s: cut inside to a moving tracking shot along a beautifully lit vintage rail carriage with burgundy velvet seats, he drops happily into a window seat, exhales and smiles watching snowy scenery streak by. 9-11s: cut outside, dramatic head-on shot of the black steam locomotive bursting from a mountain tunnel billowing white steam, brass numerals 2027 on engine. 11-14s: magnificent aerial crane away from speeding steam train crossing a huge arched stone viaduct in snowy Alps towards a luminous peach golden sunrise. Sky blooms soft ivory at the end."""
scenes=[dict(type='video',model='Omni 1.2 Flash',aspect_ratio='16:9',duration=14,resolution='720p',variants=1,max_credits=60,prompt=look+x,chain_previous=bool(i),on_screen_text=True) for i,x in enumerate([one,two])]
if not Path('ids.json').exists():
 r=api(2,'generate',project='WW-Last-Train-27',scenes=scenes)
 print(list(r),flush=True)
 ids=r.get('job_ids') or [j['id'] for j in r['jobs']]
 Path('ids.json').write_text(json.dumps(ids))
ids=json.loads(Path('ids.json').read_text())
for _ in range(40):
 r=api(2,'wait',job_ids=ids,timeout_seconds=30)
 jobs=[j for j in r.get('jobs',[]) if j['id'] in ids]
 for j in jobs:
  print(j['status'],j.get('credits'),str(j.get('error') or '')[:200],flush=True)
  if j['status']=='done' and j['files']:
   dst=Path(str(ids.index(j['id']))+'.mp4')
   if not dst.exists():shutil.copy(j['files'][0],dst)
 if jobs and all(j['status'] in ['failed','done','cancelled'] for j in jobs):break
 time.sleep(3)
