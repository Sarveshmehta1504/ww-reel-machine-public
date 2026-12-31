"""Package only the known project files. Keep browser state and reference media outside."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re,os
os.chdir(Path(__file__).resolve().parent)
items='README.md wheel.sculta wheel.mjs wheel.js armor.js water.js cabin.js valley.js crew.js film.js render.mjs viewer.mjs viewer.html test-viewer.mjs ARK-Viewer.html package.json package-lock.json sound.py fetch.py orchard.py deliver.py sheet.py archive.py captions.json mix.wav narration.wav Three-LICENSE.txt Churchill-ARK-v2.srt Storyboard.jpg Cover.jpg checks.json'.split()
items+=['maps/'+name for name in ['orchard.glb','orchard.blend','inter-800.woff2','Inter-LICENSE.txt']]
items+=['maps/'+k+s+'.jpg' for k in ['cliff','field','road','hay'] for s in ['', 'N']]
items+=[str(p) for p in sorted(Path('takes').iterdir()) if re.fullmatch('[0-9a-f]{12}\\.(jsonl|mp3)',p.name)]
assert len([x for x in items if x.endswith('.mp3')])==13
name='Churchill-ARK-v2-Source.zip'
with ZipFile(name,'w',ZIP_DEFLATED,compresslevel=5) as z:
    for f in items:
        assert not Path(f).is_symlink()
        z.write(f,'Churchill-ARK/'+f)
with ZipFile(name) as z:
    assert z.testzip() is None and len(z.namelist())==len(items)
    print('Verified',len(items),'files in',name)
