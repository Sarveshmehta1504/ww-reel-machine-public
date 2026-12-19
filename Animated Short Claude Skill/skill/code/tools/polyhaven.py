"""Poly Haven (CC0) sizes + download. ALWAYS list sizes first and get the user's OK (filename, source, size) before --get.
  python -I tools/polyhaven.py tex aerial_sand clay_plaster  model ceramic_pot wicker_basket_01          -> sizes only
  python -I tools/polyhaven.py --get tex ... model ...                                                -> download to assets/polyhaven
Textures: 1k Diffuse + nor_gl jpg -> tex/<id>_diff.jpg, tex/<id>_nor.jpg.  Models: 1k glTF + bin + textures -> models/<id>/.
Browse ids: https://api.polyhaven.com/assets?t=textures (or models). Skip anything over ~5 MB (e.g. sand_rocks_small_01 is 24 MB)."""
import json, sys, urllib.request
from pathlib import Path
H = {'User-Agent': 'shorts-studio/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H)).read()
args, dl = [a for a in sys.argv[1:] if a != '--get'], '--get' in sys.argv
OUT = Path('assets/polyhaven'); kind, tot = None, 0
for a in args:
    if a in ('tex', 'model'): kind = a; continue
    f = json.loads(get(f'https://api.polyhaven.com/files/{a}'))
    if kind == 'tex': files = [(f[m]['1k']['jpg'], OUT / 'tex' / f'{a}_{n}.jpg') for m, n in (('Diffuse', 'diff'), ('nor_gl', 'nor'))]
    else:
        g = f['gltf']['1k']['gltf']; d = OUT / 'models' / a
        files = [(g, d / f'{a}.gltf')] + [(v, d / r) for r, v in g.get('include', {}).items() if '..' not in r and not r.startswith('/')]
    s = sum(v['size'] for v, _ in files); tot += s; print(f'{kind:5s} {a:28s} {s / 1e6:6.2f} MB')
    if dl:
        for v, p in files: p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(get(v['url']))
print(f'TOTAL {tot / 1e6:.1f} MB' + ('  (downloaded to assets/polyhaven)' if dl else '  (sizes only)'))
