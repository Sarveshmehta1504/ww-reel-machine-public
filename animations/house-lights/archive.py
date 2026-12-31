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
required=[]
for j in range(1,4):
    assert json.loads(Path(f'Checks-{j}.json').read_text())['approved_ready']
    required+= [f'Part-{j}.mp4',f'Cover-{j}.jpg',f'Part-{j}.srt']
pack('House-Lights-Instagram.zip',required+['Posts.txt','Covers.jpg'])
source='README.md logo_check.py logo.png brand.js package.json package-lock.json story.py record.py tags.py sound.py render.mjs film.js world.js locations.js screen.js verify.py preview.py cover.js cover.mjs master.py Watch.html test-viewer.mjs archive.py bold.woff2 sans.woff2 Barlow-license.txt DM-license.txt Three-LICENSE.txt subs.json Posts.txt House-Lights.srt Checks-Film.json'.split()
source+=[f'audio/voice{i}.{ext}' for i in range(1,6) for ext in ['mp3','json']]
source+=[str(next(Path('.').glob(f'music-{i}s-*.wav'))) for i in range(38,41)]
source+=[f'{kind}-{i}.{suffix}' for i in range(1,4) for kind,suffix in [('Checks','json'),('Script','json'),('Part','srt'),('Shots','jpg')]]
pack('House-Lights-Source.zip',source)
