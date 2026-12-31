from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import sys, json
def archive(name, files):
    dest=Path(name+'.zip')
    with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=4) as z:
        for p in map(Path,files):
            assert p.is_file() and not p.is_symlink() and not any(v.startswith('.') for v in p.parts)
            z.write(p,compress_type=ZIP_STORED if p.suffix in ('.mp4','.mp3','.jpg','.png','.woff2') else ZIP_DEFLATED)
    with ZipFile(dest) as z:
        assert z.testzip() is None
        print(name,len(z.namelist()),round(dest.stat().st_size/1048576,2),'MiB')
if 'source' in sys.argv:
    files='README.md Posts.txt Three-LICENSE.txt Barlow-license.txt DM-license.txt film.js check_logo.py branding.js brand/web-wizard.png brand/web-wizard-black.png brand/web-wizard.jpg studio.js record.py mix.py remux.py board.py plan.py build.py deliver.py story.py story.txt render.mjs package.json package-lock.json viewer.html test-viewer.mjs office.png bold.woff2 sans.woff2 metrics-template.json archive.py'.split()
    files += sorted(Path('.').glob('music-*.wav'))
    files += ['flow/edit.py','flow/clean.py','flow/verify.py','flow/direction.json','audio/mix3.wav','out/3.json','out/3.srt']
    files += ['flow/edit.mp4','flow/check_corner.py']
    files += sorted(Path('audio').glob('[123][ABCDEFG].mp3'))+sorted(Path('audio').glob('[123][ABCDEFG].json'))
    files += sorted(Path('decisions').glob('[123]/decision.*'))+sorted(Path('decisions').glob('[123]/reference.json'))
    archive('Web-Wizard-Source',files)
else:
    files=['viewer.html','brand/web-wizard.png','Posts.txt','metrics-template.json']
    for i in (1,2,3):
        report=json.loads(Path(f'out/{i}-checks.json').read_text())
        assert report['logo'] and report['pass'] and report['motion']['ok'] and report['lowest_contrast']>6
        files.extend(f'out/{i}'+suffix for suffix in ['.mp4','.srt','-cover.jpg','-checks.json','-shots.jpg'])
    archive('Web-Wizard-Reels',files)
