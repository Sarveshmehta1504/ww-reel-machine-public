"""Package the editable film and a single-route runner from a fixed allowlist."""
import os,json,zipfile
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
files='''README.md Third-Umpire.blend Third-Umpire.en.srt post.txt Cover.jpg Shot-sheet.jpg
checks.json scene-check.json mix.wav international.wav
cinematography.py crowd.py portrait.py service.py studio.py bazaar.py enrich.py lens.py shop.py umpire.py finish.py assemble.py pack.py validate_scene.py
shoot.py close.py lean.py route.py grade.py deliver.py audio.py preview.py verify.py viewer.py archive.py'''.split()
files.extend('voice-%d.mp3'%i for i in range(5))
for duration in ['12.5','6','10']:
 files.append(next(base.glob('music-'+duration+'s-*.wav')).name)
cfg=json.loads(Path('../../config/scene_routes.json').read_text())
cfg['routes']=[r for r in cfg['routes'] if r['id']=='R13']
assert len(cfg['routes'])==1
out=Path('Third-Umpire-Source.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 z.writestr('Third-Umpire/config/scene_routes.json',json.dumps(cfg,indent=2))
 z.write('../scene_routes.py','Third-Umpire/scripts/scene_routes.py')
 for name in files:
  assert not Path(name).is_symlink() and Path(name).stat().st_size>0
  z.write(name,'Third-Umpire/scripts/chai-umpire/'+name)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and len(set(z.namelist()))==len(files)+2
 print(out,'verified',len(z.namelist()),'files')
