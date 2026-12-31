from pathlib import Path
import json,zipfile,sys
home=Path('Last-Turn')
sub=home/'scripts/monsoon'
files='''Last-Turn.blend README.md Cover.jpg Post.txt Shot-sheet.jpg
Last-Turn.en.srt Last-Turn.hi.srt Atlas.png lines.py timings.py timed.json
Mix.wav Circuit.wav Radio.wav Score.wav International.wav mix.py
mesh.py run.py native.py runner.mm race.metal compile.sh view.py poster.py finish.py
extract_animation.py inspect_scene.py review.py screen.template Compare.html route.py
verify.py racing_line.py scene.json track.json checks.json'''.split()
files+=['sound/voice%d.%s'%(i,ext) for i in range(4) for ext in ['mp3','json']]
files+=list(map(str,Path('sound').glob('music-*s-*.wav')))
cfg=json.loads(Path('../../config/scene_routes.json').read_text())
cfg['routes']=[x for x in cfg['routes'] if x['id']=='R15']
assert len(cfg['routes'])==1
dest='Last-Turn-Source.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for f in files:
  assert Path(f).stat().st_size>0 and not Path(f).is_symlink()
  z.write(f,sub/f)
 for f in ['scripts/scene_routes.py','clients/web-wizard/brand/tm_logo.png']:
  z.write(Path('../..')/f,home/f)
 z.writestr(str(home/'config/scene_routes.json'),json.dumps(cfg,indent=2))
with zipfile.ZipFile(dest) as z:
 assert not any('..' in Path(f).parts or f.endswith(('.dat','.env','.ig_session.json')) for f in z.namelist())
 assert z.testzip() is None
 print(len(z.namelist()),'entries checked')
