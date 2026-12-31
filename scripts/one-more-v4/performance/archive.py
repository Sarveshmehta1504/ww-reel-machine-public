from pathlib import Path
import json,zipfile,os
os.chdir(Path(__file__).resolve().parent)
root='One-More-V4/'
files='''One-More-V4.blend Memory.blend Albums.blend Wedding.blend Wedding-pickups.blend
lines.py timings.py mix.py finish.py grade.py edit.py route.py verify.py assembly.py check_blend.py
lens.py render.py studio.py desk.py Family.png ATTRIBUTION.md MediaPipe-LICENSE.txt
review.py screen.template
Mira.wav Score-FX.wav Hindi.wav One-More-V4.en.srt One-More-V4.hi.srt
README.md Post.txt Faces.jpg Cover.jpg Shot-sheet.jpg checks.json blender-check.json check_motion.py motion-check.json'''.split()
files += ['sound/voice%d.%s'%(q,ext) for q in range(5) for ext in ['mp3','json']]
files += [str(p) for p in Path('sound').glob('music-*.wav')]
cfg=json.loads(Path('../../../config/scene_routes.json').read_text())
cfg['routes']=[v for v in cfg['routes'] if v['id']=='R13-one-more-v4']
assert len(cfg['routes'])==1
with zipfile.ZipFile('One-More-V4-Source.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 z.writestr(root+'config/scene_routes.json',json.dumps(cfg,indent=2))
 z.write('../../scene_routes.py',root+'scripts/scene_routes.py')
 for f in files:
  assert not Path(f).is_symlink() and Path(f).stat().st_size>0
  z.write(f,root+'scripts/one-more-v4/performance/'+f)
with zipfile.ZipFile('One-More-V4-Source.zip') as z:
 assert z.testzip() is None and len(z.namelist())==len(files)+2
 print('Verified',len(z.namelist()),'project files')
