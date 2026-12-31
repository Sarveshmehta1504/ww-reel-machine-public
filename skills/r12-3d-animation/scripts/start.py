"""Create a separate editable R12 episode in the calling workspace."""
import argparse
import re
import shutil
from pathlib import Path

source = Path(__file__).resolve().parents[1] / 'assets' / 'window-seat'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('slug',help='new episode name, lowercase letters, digits and hyphens')
parser.add_argument('--parent',type=Path,default=Path('animations'),help='parent path, default ./animations')
args = parser.parse_args()
if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*',args.slug):
    parser.error('Choose a lowercase slug such as how-a-lock-works')
target = args.parent.resolve() / args.slug
if target.exists() or target.is_symlink():
    parser.error(f'Already exists, no files changed: {target}')
files = sorted(p for p in source.rglob('*') if p.is_file())
if not files or not (source/'film.js').is_file():
    parser.error('Missing bundled R12 template')
for p in files:
    rel = p.relative_to(source)
    if p.is_symlink() or any(part.startswith('.') or 'session' in part.lower() for part in rel.parts):
        parser.error(f'Unexpected private or linked file in template: {rel}')
target.mkdir(parents=True,exist_ok=False)
title = args.slug.replace('-', ' ').title()
for p in files:
    dest = target / p.relative_to(source)
    dest.parent.mkdir(exist_ok=True)
    if p.name in ('render.mjs','deliver.py','viewer.html','viewer.mjs','test-viewer.mjs'):
        text = p.read_text().replace('Window-Seat.',args.slug+'.').replace('Window-Viewer.html',args.slug+'-viewer.html')
        dest.write_text(text.replace('Window Seat', title))
    else:
        shutil.copyfile(p,dest)
(target/'.gitignore').write_text('node_modules/\nproof/\n__pycache__/\n*.mp4\n*.wav\n*-viewer.html\n')
print(target)
