"""Colour vs reference (no opinions): colourfulness, saturation spread, chroma + cast (Cb/Cr) per tone band. usage: python colour.py <dir>..."""
import sys, glob, numpy as np
from PIL import Image
def one(p):
    im = np.asarray(Image.open(p).convert('RGB').resize((270, 480)), dtype=np.float32) / 255
    r, g, b = im[..., 0], im[..., 1], im[..., 2]; mx, mn = im.max(-1), im.min(-1); S = (mx - mn) / np.maximum(mx, 1e-6); C = mx - mn
    Y = im @ [0.2126, 0.7152, 0.0722]; cb = (b - Y) / 1.8556 * 100; cr = (r - Y) / 1.5748 * 100
    rg, yb = r - g, 0.5 * (r + g) - b; colf = (np.hypot(rg.std(), yb.std()) + 0.3 * np.hypot(rg.mean(), yb.mean())) * 100
    D, M, B = Y < 0.25, (Y >= 0.25) & (Y < 0.6), Y >= 0.6
    return [colf, np.percentile(S[mx > 0.15], 50) * 100, np.percentile(S[mx > 0.15], 90) * 100, np.median(C[M]) * 100, np.median(C[B]) * 100,
            cb[D].mean(), cr[M].mean(), cr[B].mean()]
cols = ['colourfulness', 'sat p50', 'sat p90', 'chroma mids', 'chroma brights', 'shadow cast Cb (blue +)', 'mid cast Cr (warm +)', 'bright cast Cr (warm +)']
R = {d.rstrip('/').split('/')[-1]: np.median([one(p) for p in sorted(glob.glob(d + '/*.png'))], 0) for d in sys.argv[1:]}
print('| metric | ' + ' | '.join(R) + ' |'); print('|---' * (len(R) + 1) + '|')
for i, c in enumerate(cols): print(f'| {c} | ' + ' | '.join(f'{v[i]:.1f}' for v in R.values()) + ' |')
