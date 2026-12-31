"""Pack the finished films and local player with the owner's complete logo kit."""
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
import json,os
os.chdir(Path(__file__).resolve().parent)
ny=Path('midnight-2027')
hl=Path('house-lights')
brand=Path('../clients/web-wizard/brand')
items={'Watch-Web-Wizard.html':Path('Watch-Web-Wizard.html')}
for project in (ny,hl):
    assert (project/'logo.png').read_bytes()==(brand/'tm_logo.png').read_bytes()
    assert all(c['correlation']>.78 for c in json.loads((project/'Logo-checks.json').read_text())['checks'])
    for item in ['Watch.html','logo.png','sans.woff2']:
        path=project/item
        items[str(path)]=path
for project,archive in [(ny,'New-Year-Instagram.zip'),(hl,'House-Lights-Instagram.zip')]:
    with ZipFile(project/archive) as z:
        assert z.testzip() is None
        for entry in z.infolist():
            f=Path(entry.filename)
            assert f.parent==Path('.') and f.suffix in {'.srt','.txt','.jpg','.mp4'} and not f.name.startswith('.')
            path=project/f
            assert (project/f).read_bytes()==z.read(entry)
            items[str(path)]=path
for f in ['House-Lights.mp4','House-Lights.srt','bold.woff2','Barlow-license.txt','DM-license.txt']:
    items[str(hl/f)]=hl/f
items[str(ny/'DM-license.txt')]=ny/'DM-license.txt'
for f in ['tm_logo.png','tm_logo_black.png','tm_logo.jpg','SHA256SUMS','README.md']:
    items['Web-Wizard-Logos/'+f]=brand/f
out='Web-Wizard-2027.zip'
with ZipFile(out,'w',compression=ZIP_STORED) as z:
    for name,f in items.items():
        assert f.is_file() and not f.is_symlink() and f.stat().st_size
        z.write(f,name)
with ZipFile(out) as z:
    assert z.testzip() is None and set(z.namelist())==set(items)
    print(out,len(items),Path(out).stat().st_size)
