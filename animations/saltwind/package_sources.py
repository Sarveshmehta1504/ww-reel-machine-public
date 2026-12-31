"""Make an offline source kit with an explicit file allowlist."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

files = """
README.md Three-LICENSE.txt package.json package-lock.json
film.js truck.js wake.js desert.js sound.py render.mjs deliver.py
viewer.mjs viewer.html test-viewer.mjs package_sources.py mix.wav
""".split()
files.append(next(Path('.').glob('music-10s-*.wav')).name)
destination = 'Saltwind-Source.zip'
with ZipFile(destination, 'w', ZIP_DEFLATED, compresslevel=5) as out:
    for name in files:
        out.write(name, 'saltwind/'+name)
with ZipFile(destination) as out:
    assert out.testzip() is None and len(out.namelist())==len(files)
    for name in files:
        assert out.read('saltwind/'+name)==Path(name).read_bytes()
    print('Verified', len(files),'source files')
