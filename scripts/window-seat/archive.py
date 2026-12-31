"""Package only the known project files. Keep browser state and reference media outside."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re,os
os.chdir(Path(__file__).resolve().parent)
items='README.md jet.js passenger.js sky.js port.js film.js render.mjs viewer.mjs viewer.html test-viewer.mjs Window-Viewer.html package.json package-lock.json sound.py deliver.py sheet.py archive.py captions.json mix.wav narration.wav Three-LICENSE.txt Window-Seat.srt Storyboard.jpg Cover.jpg checks.json review.sh'.split()
items+=['maps/inter-800.woff2','maps/Inter-LICENSE.txt']
items+=[str(p) for p in sorted(Path('takes').iterdir()) if re.fullmatch('[0-9a-f]{12}\\.(jsonl|mp3)',p.name)]
assert len([x for x in items if x.endswith('.mp3')])==8
name='Window-Seat-Source.zip'
with ZipFile(name,'w',ZIP_DEFLATED,compresslevel=5) as z:
    for f in items:
        assert not Path(f).is_symlink()
        z.write(f,'Window-Seat/'+f)
with ZipFile(name) as z:
    assert z.testzip() is None and len(z.namelist())==len(items)
    print('Verified',len(items),'files in',name)
