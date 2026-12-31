from pathlib import Path
import zipfile
files='The-Missing-4000-Final.blend README.md ATTRIBUTION.md MediaPipe-LICENSE.txt Web-Wizard-2027.srt Caption.txt finish.py qc.py render.sh render.py caps.json cuts.json mix.wav sound.py places.json motion.json tm_logo.png'.split()
with zipfile.ZipFile('Web-Wizard-2027-Edit.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for f in files+[str(p) for p in Path('dialogue').glob('*.wav')]:z.write(f)
with zipfile.ZipFile('Web-Wizard-2027-Edit.zip') as z:assert z.testzip()==None;print(len(z.namelist()))
