"""Create a portable Sun Relay project limited to known public production files."""
import json,zipfile
from pathlib import Path
base=Path(__file__).resolve().parent
root=base.parents[1]
files='''README.md setup.py models.py keyframes.py handoff.py adapter.py boards.cjs condition.py verify.cjs
cuts.json film.py route.py repos.json revisions.json models.lock ltx.lock mix.wav
prepare.py sound.py studio.html studio.py natron.py package.py exposures.csv checks.json quality.json
Sun-Relay.html Sun-Relay.mp4 shots.jpg boards/Sun-Relay.storyboarder'''.split()
for pattern in ('assets/*.png','assets/music-45s-*.wav','cels/*.png','proof/*.jpg','thumbs/*.jpg','boards/images/*.png','handoff/**/*.png','handoff/**/*.mp4','handoff/**/*.xdts','handoff/*.txt','handoff/*.jpg','handoff/*.safetensors'):
    files.extend(str(f.relative_to(base)) for f in sorted(base.glob(pattern)))
dest=base/'Sun-Relay-Studio.zip'
catalog=json.loads((root/'config/scene_routes.json').read_text())
catalog['routes']=[r for r in catalog['routes'] if r['id']=='R14']
assert len(catalog['routes'])==1
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
    z.writestr('Sun-Relay/config/scene_routes.json',json.dumps(catalog,indent=2))
    z.write(root/'scripts/scene_routes.py','Sun-Relay/scripts/scene_routes.py')
    for f in files:
        p=base/f
        assert p.resolve().is_relative_to(base) and not p.is_symlink()
        assert not any(q.startswith('.') or 'session' in q.lower() for q in p.relative_to(base).parts)
        z.write(p,'Sun-Relay/scripts/anime/'+f)
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
    assert len(set(z.namelist()))==len(z.namelist())
    print(dest.name,len(z.namelist()),'files validated')
