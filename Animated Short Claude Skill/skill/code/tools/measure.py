"""Measure frames (no opinions): brightness, shadow area, highlights, saturation, contrast, ink line width, heads.
usage: python measure.py <dirA> <dirB> [...]   -> one table, one row per folder (frames scaled to 540x960)."""
import sys, glob, numpy as np
from PIL import Image
from scipy import ndimage as nd
def one(p):
    im = np.asarray(Image.open(p).convert('RGB').resize((540, 960)), dtype=np.float32) / 255
    r, g, b = im[..., 0], im[..., 1], im[..., 2]; Y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx, mn = im.max(-1), im.min(-1); S = np.where(mx > 0.15, (mx - mn) / np.maximum(mx, 1e-6), np.nan)
    ink = Y < 0.16                                   # near-black ink
    dt = nd.distance_transform_edt(ink); ridge = ink & (dt == nd.maximum_filter(dt, 3)) & (dt <= 6)
    lw = 2 * np.median(dt[ridge]) if ridge.any() else np.nan
    thin = (nd.median_filter(Y, 7) - Y) > 0.15; thin[600:760] = False   # v3: threshold-free drawn line (darker than its 7x7 surround), caption band excluded
    white = (Y > 0.86) & (np.nan_to_num(S) < 0.14)   # paper-white faces
    lab, n = nd.label(nd.binary_opening(white, np.ones((3, 3)))); heads = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start; a = (lab[sl] == i).sum()
        if a > 1500 and 0.7 < h / w < 1.4 and a / (h * w) > 0.62: heads.append((w / 540 * 100, h / w))
    big = max(heads) if heads else (np.nan, np.nan)
    return [Y.mean() * 100, (Y < 0.35).mean() * 100, (Y > 0.9).mean() * 100, np.nanmean(S) * 100, Y.std() * 100, lw, thin.mean() * 100, big[0], big[1]]
cols = ['brightness', 'shadow %', 'highlight %', 'saturation %', 'contrast', 'ink line px', 'ink lines %', 'head width %', 'head h/w']
rows = {}
for d in sys.argv[1:]:
    M = np.array([one(p) for p in sorted(glob.glob(d + '/*.png'))]); rows[d.rstrip('/').split('/')[-1]] = (np.nanmedian(M, 0), len(M))
print('| metric | ' + ' | '.join(f'{k} (n={v[1]})' for k, v in rows.items()) + ' |'); print('|---' * (len(rows) + 1) + '|')
for j, c in enumerate(cols): print(f'| {c} | ' + ' | '.join(f'{v[0][j]:.1f}' if c != 'head h/w' else f'{v[0][j]:.2f}' for v in rows.values()) + ' |')
