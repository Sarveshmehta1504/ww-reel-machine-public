from pathlib import Path
import os,json,zipfile
os.chdir(Path(__file__).resolve().parent)
files="""README.md Shot-sheet.jpg Cover.jpg One-More.blend One-More.en.srt One-More.hi.srt Dialogue-hi.wav
screen.template checks.json scene-check.json studio.py party.py optics.py cast.py haveli.py shots.py
build.py shoot.py route.py takes.py grade.py deliver.py verify.py inspect_scene.py
story.py review.py mix.py mix.wav ambience.wav sound/daughter.mp3 Post.txt Research.md""".split()
files.extend(str(p) for p in Path('sound').glob('music-*.wav'))
files.extend('review/%02d.jpg'%i for i in range(1,14))
cfg=json.loads(Path('../../config/scene_routes.json').read_text())
cfg['routes']=[r for r in cfg['routes'] if r['id']=='R13-one-more']
assert len(cfg['routes'])==1
with zipfile.ZipFile('One-More-Source.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 z.writestr('One-More/config/scene_routes.json',json.dumps(cfg,indent=2))
 z.write('../scene_routes.py','One-More/scripts/scene_routes.py')
 for f in files:
  assert not Path(f).is_symlink() and Path(f).stat().st_size>0
  z.write(f,'One-More/scripts/one-more/'+f)
with zipfile.ZipFile('One-More-Source.zip') as z:
 assert z.testzip() is None and len(set(z.namelist()))==len(files)+2
 print('Archive verified',len(z.namelist()),'files')
