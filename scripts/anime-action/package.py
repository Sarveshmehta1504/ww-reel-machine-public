"""Create a portable Sun Relay project limited to known public production files."""
import json,zipfile
from pathlib import Path
base=Path(__file__).resolve().parent
root=base.parents[1]
files='''README.md setup.py models.py boards.cjs verify.cjs courier.cjs ink.cjs machine.cjs film.cjs
cuts.json route.py repos.json revisions.json models.lock ltx.lock mix.wav package.json package-lock.json
sound.py studio.html studio.py natron.py package.py exposures.csv checks.json quality.json
weather.cpp weather.sh passes.py draw.py identity.py plates.py preview.sh
Sun-Relay-Action.html Sun-Relay-Action.mp4 shots.jpg boards/Action.storyboarder
studio/reference.json studio/atmosphere.raw poster.jpg preview.gif'''.split()
for pattern in ('assets/music-45s-*.wav','art/*.png','studio/*.jpg','studio/*.png','studio/control/lift/*.png','thumbs/*.jpg','boards/images/*.png'):
    files.extend(str(f.relative_to(base)) for f in sorted(base.glob(pattern)))
dest=base/'Sun-Relay-Action-Studio.zip'
catalog=json.loads((root/'config/scene_routes.json').read_text())
catalog['routes']=[r for r in catalog['routes'] if r['id']=='R14-action']
assert len(catalog['routes'])==1
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
    z.write(base/'README.md','Sun-Relay-Action/README.md')
    z.writestr('Sun-Relay-Action/config/scene_routes.json',json.dumps(catalog,indent=2))
    z.write(root/'scripts/scene_routes.py','Sun-Relay-Action/scripts/scene_routes.py')
    for f in files:
        p=base/f
        assert p.resolve().is_relative_to(base) and not p.is_symlink()
        assert not any(q.startswith('.') or 'session' in q.lower() for q in p.relative_to(base).parts)
        z.write(p,'Sun-Relay-Action/scripts/anime-action/'+f)
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
    assert len(set(z.namelist()))==len(z.namelist())
    print(dest.name,len(z.namelist()),'files validated')
