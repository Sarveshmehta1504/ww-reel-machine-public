"""Set detail vs reference (no opinions). usage: python detail.py <dir>...
edges %      : pixels whose luma gradient > 0.08 (any visible edge: object outlines, texture lines, small parts)
flat area %  : 16x16 blocks with luma std < 0.015 and chroma std < 0.015 (empty plain surfaces)
regions/kpx  : colour regions >= 20 px after 12-level quantisation, per 1000 px (how many separate things/patches)
fine detail  : mean |luma - blur3| x 1000 (small texture: grain, print, bolts, labels)
gradient spread: std of block mean luma inside non-edge blocks x 100 (shading/gradients across surfaces vs flat paint)
complexity   : zlib bytes of the edge map per edge pixel x1000 (regular repeats compress well; many one-off parts do not)
repeated %   : edge 16x16 blocks with a near-identical twin elsewhere in the frame (copies: same desk, same screen, tiles)"""
import zlib
import sys, glob, numpy as np
from PIL import Image
from scipy import ndimage as nd
def one(p):
    im = np.asarray(Image.open(p).convert('RGB').resize((270, 480)), dtype=np.float32) / 255
    Y = im @ [0.2126, 0.7152, 0.0722]; C = im.max(-1) - im.min(-1)
    g = np.hypot(nd.sobel(Y, 0), nd.sobel(Y, 1)) / 8; edges = (g > 0.08).mean() * 100
    B = 16; h, w = (480 // B) * B, (270 // B) * B
    blk = lambda a: a[:h, :w].reshape(h // B, B, w // B, B).swapaxes(1, 2).reshape(h // B, w // B, -1)
    ys, cs = blk(Y).std(-1), blk(C).std(-1); flat = ((ys < 0.015) & (cs < 0.015)).mean() * 100
    q = (np.clip(im, 0, 0.999) * 12).astype(int); key = q[..., 0] * 144 + q[..., 1] * 12 + q[..., 2]; n = 0
    for k in np.unique(key):
        lab, m = nd.label(key == k)
        if m: n += (np.bincount(lab.ravel())[1:] >= 20).sum()
    fine = np.abs(Y - nd.uniform_filter(Y, 3)).mean() * 1000
    eb = blk(g).max(-1) < 0.08; grad = blk(Y).mean(-1)[eb].std() * 100 if eb.any() else 0
    e = g[:h, :w] > 0.08; cx = len(zlib.compress(np.packbits(e).tobytes(), 9)) / max(e.mean(), 1e-6) / 1000
    E = blk(e.astype(np.float32)); E = E[E.sum(-1) > 12].reshape(-1, B * B)
    d = np.abs(E[:, None] - E[None]).sum(-1); np.fill_diagonal(d, 1e9); rep = (d.min(1) < 0.12 * E.sum(1)).mean() * 100 if len(E) > 1 else 0
    return [edges, flat, n / (270 * 480 / 1000), fine, grad, cx, rep]
cols = ['edges %', 'flat area %', 'regions/kpx', 'fine detail', 'gradient spread', 'complexity', 'repeated %']
R = {d.rstrip('/').split('/')[-1]: np.median([one(p) for p in sorted(glob.glob(d + '/*.png'))], 0) for d in sys.argv[1:]}
print('| metric | ' + ' | '.join(R) + ' |'); print('|---' * (len(R) + 1) + '|')
for i, c in enumerate(cols): print(f'| {c} | ' + ' | '.join(f'{v[i]:.1f}' for v in R.values()) + ' |')
