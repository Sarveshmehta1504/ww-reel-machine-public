from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json
def pack(name,names):
    assert len(names)==len(set(names))
    with ZipFile(name,'w',compression=ZIP_DEFLATED,compresslevel=2) as z:
        for n in names:
            f=Path(n)
            assert f.is_file() and not f.is_symlink() and f.stat().st_size>0
            assert f.suffix in {'.mp4','.srt','.jpg','.png','.txt','.md','.mp3','.wav','.woff2','.py','.js','.mjs','.html','.json'}
            assert not f.name.startswith('.') and f.resolve().is_relative_to(Path.cwd())
            z.write(f,n)
    with ZipFile(name) as z:
        assert z.testzip() is None
        assert set(z.namelist())==set(names)
        print(name,len(names),Path(name).stat().st_size)
assert json.loads(Path('Checks.json').read_text())['approved_ready']
assert min(o['correlation'] for o in json.loads(Path('Logo-checks.json').read_text())['checks'])>.78
ix='Happy-New-Year-2027.mp4 Happy-New-Year-2027.srt Caption.txt Cover-2027.jpg'.split()
pack('New-Year-Instagram.zip',ix)
files='Watch.html logo.png brand.js README.md package.json package-lock.json story.py record.py sound.py world.js film.js sets.js render.mjs verify.py test-viewer.mjs archive.py logo_check.py Logo-checks.json sans.woff2 DM-license.txt Three-LICENSE.txt subs.json Checks.json Script.json Storyboard.jpg audio/voice1.mp3 audio/voice1.json'.split()
files.append(str(next(Path('.').glob('music-32s-*.wav'))))
pack('New-Year-Project.zip',ix+files)
