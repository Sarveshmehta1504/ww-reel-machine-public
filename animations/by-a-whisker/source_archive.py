from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import os
os.chdir(Path(__file__).parent)
files=['By a Whisker.blend','README.md','mix.wav','setup_scene.py','film.py','street.py','cat.py','shots.py','build.py','render.py','pack.py','sound.py','titles.py','poster.py','deliver.py','check_scene.py','verify.py','sheet.py','source_archive.py']
files+=['realtime/'+x for x in ['package.json','package-lock.json','export.py','film.js','render.mjs']]
files.extend(str(f) for f in sorted(Path('.').glob('music-*s-*.wav')))
assert len(files)==28
name='By-a-Whisker-Source.zip'
with ZipFile(name,'w',ZIP_DEFLATED,compresslevel=4) as z:
 for f in files:
  assert Path(f).is_file() and not Path(f).is_symlink()
  z.write(f,'By-a-Whisker/'+f)
with ZipFile(name) as z:
 assert z.testzip() is None and len(z.namelist())==len(files)
 print(name,len(files),'verified')
