from pathlib import Path
import zipfile
files='First-Order.blend README.md First-Order.srt Caption.txt finish.py qc.py render.sh render.py mix.wav score.wav mix.py caption.py scene.py sets.py thumb.py seat.py tm_logo.png mouth.json manifest.json'.split()
with zipfile.ZipFile('First-Order-Edit.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for f in files+[f'takes/{i}.wav' for i in range(1,13)]:z.write(f)
with zipfile.ZipFile('First-Order-Edit.zip') as z:assert z.testzip()==None;print(len(z.namelist()))
