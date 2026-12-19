#!/usr/bin/env python3
"""The edit: stills -> a 1080x1920 dark-history reel. Everything that moves is code.

  python3 build.py runs/x/plan.json                  # video.mp4 + cover.jpg + timeline.json + mix.wav
  python3 build.py runs/x/plan.json --frames 2,9,20  # just those seconds as PNGs in runs/x/check/ (fast look)
  python3 build.py runs/x/plan.json --workers 8      # parallel render (default: CPU count - 1)

What it does:
- timing: the hook shot lasts as long as the spoken hook (+0.5 s). Every other caption stays on screen
  0.7 s + 0.25 s a word (1.8-3.2 s). A shot lasts as long as its captions (+ the title card on the card shot).
- camera: each still gets a slow move (push, pull, pan_up, pan_down, pan_left, pan_right, drift) + a tiny handheld sway;
  "shake": true shakes the start of the shot, "shake_at": n shakes at caption n.
- life in the still: "fx" = fog, fog_low, fog_heavy, mist, rays, dust, fireflies, bubbles, bubbles_small, spray, flicker,
  birds; "tears": [[x, y], ...] (eye corners, 0-1 of the still) = drops rolling down the cheeks; a "blink" twin
  (shots/<id>_blink.png) swapped in for 4 frames every ~3 s.
- cuts: 0.3 s dissolves; "cut": "flash" = a hard cut with a white flash (the big moment).
- captions: Inter Bold 68 px, white, *word* = the accent color, on a soft dark band at 70% height, 2 lines max. The hook
  appears word by word on the voice; the rest appear phrase by phrase.
- title card ("card": true shot): PLACE letters type in, then the YEAR in big gold serif. "stamp": "2001" = a small gold
  year at the top of a shot. End card: the title in gold serif between two gold rules.
- finish: vignette, film grain, music + effects (sound.py) under the voice.
"""
import argparse, json, math, os, re, subprocess, sys, shutil, tempfile
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'assets', 'fonts')
sys.path.insert(0, HERE)
import sound  # noqa

W, H, FPS = 1080, 1920, 30
CAP_Y = 0.70          # caption center, share of height
CAP_SIZE = 68
VO_OFFSET = 0.25
XFADE = 0.30


def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- timing

def cap_seconds(text):
    n = len(re.sub(r'\*', '', text).split())
    return max(1.8, min(3.2, 0.7 + 0.25 * n))


def hook_chunks(words, keys):
    """Group the spoken words into caption chunks of up to 2 lines (~20 chars a line), breaking after commas/periods."""
    lines, cur = [], []
    for w in words:
        if cur and len(' '.join(x['w'] for x in cur + [w])) > 26:
            lines.append(cur); cur = []
        cur.append(w)
        if w['w'][-1] in ',.!?':
            lines.append(cur); cur = []
    if cur:
        lines.append(cur)
    chunks, i = [], 0
    while i < len(lines):
        two = lines[i:i + 2]
        if len(two) == 2 and two[0][-1]['w'][-1] in '.!?':
            two = two[:1]
        chunks.append(two)
        i += len(two)
    out = []
    for ch in chunks:
        out.append([[dict(w=x['w'], start=x['start'] + VO_OFFSET, key=x['w'].strip('.,!?') in [k.strip('.,!?') for k in keys]) for x in ln] for ln in ch])
    return out


def layout(plan, run):
    words = json.load(open(os.path.join(run, 'words.json')))['words']
    hook_end = words[-1]['end'] + VO_OFFSET
    shots, caps, t = [], [], 0.0
    markers, sfx = {}, []
    card = None
    for i, s in enumerate(plan['shots']):
        t0 = t
        if s.get('captions') == 'HOOK':
            dur = hook_end + 0.55
            chunks = hook_chunks(words, plan.get('hook_keys', []))
            for j, ch in enumerate(chunks):
                a = ch[0][0]['start']
                b = chunks[j + 1][0][0]['start'] if j + 1 < len(chunks) else t0 + dur
                caps.append(dict(kind='hook', t0=a, t1=b, lines=ch))
            t += dur
        else:
            if s.get('card'):
                cs = plan.get('card', {}).get('seconds', 2.8)
                card = dict(t0=t, t1=t + cs, **plan.get('card', {}))
                markers['card'] = t
                t += cs
            for j, c in enumerate(s['captions']):
                d = cap_seconds(c)
                caps.append(dict(kind='phrase', t0=t, t1=t + d, text=c))
                if s.get('shake_at') == j:
                    s['_shake_t'] = t
                    sfx.append(dict(kind='rumble', t=t))
                t += d
        shots.append(dict(id=s['id'], t0=t0, t1=t, spec=s))
        if s.get('cut') == 'flash' or s.get('shake'):
            sfx.append(dict(kind='boom', t=t0))
        if 'spray' in s.get('fx', []):
            sfx.append(dict(kind='water', t=t0, d=t - t0))
        if any(f.startswith('fog') for f in s.get('fx', [])):
            sfx.append(dict(kind='wind', t=t0, d=t - t0 + 0.5))
        if i > 0:
            sfx.append(dict(kind='whoosh', t=t0))
        for m in ('dark', 'calm', 'kivu'):
            if s.get('marker') == m:
                markers[m] = t0
    end = plan.get('end', {})
    end_s = end.get('seconds', 3.2) if end else 0
    shots[-1]['t1'] += end_s
    total = t + end_s
    markers['end'] = t
    if card is None:
        markers['card'] = shots[1]['t0'] if len(shots) > 1 else 3
    return dict(shots=shots, caps=caps, card=card, end=dict(t0=t, **end) if end else None, total=total,
                markers=markers, sfx=sfx, vo_offset=VO_OFFSET, key=plan.get('music', {}).get('key', 'D'),
                bpm=plan.get('music', {}).get('bpm', 78))


# ---------------------------------------------------------------- drawing helpers

def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def sprite(r, soft=True):
    n = int(r * 2 + 3)
    y, x = np.mgrid[0:n, 0:n] - n / 2 + 0.5
    d = np.sqrt(x * x + y * y) / r
    return np.clip(1 - d, 0, 1) ** (1.6 if soft else 0.5)


def ring(r):
    n = int(r * 2 + 5)
    y, x = np.mgrid[0:n, 0:n] - n / 2 + 0.5
    d = np.sqrt(x * x + y * y)
    a = np.exp(-((d - r) ** 2) / 1.4) * 0.9
    hx, hy = -r * 0.4, -r * 0.4
    a += np.exp(-(((x - hx) ** 2 + (y - hy) ** 2)) / (r * 0.18 + 0.5) ** 2) * 0.8
    a += np.clip(1 - d / r, 0, 1) * 0.12
    return np.clip(a, 0, 1)


def blit(img, spr, cx, cy, color, alpha):
    h, w = spr.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    x1, y1 = x0 + w, y0 + h
    if x1 <= 0 or y1 <= 0 or x0 >= img.shape[1] or y0 >= img.shape[0] or alpha <= 0:
        return
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = w - max(0, x1 - img.shape[1]), h - max(0, y1 - img.shape[0])
    a = spr[sy0:sy1, sx0:sx1, None] * alpha
    reg = img[max(0, y0):min(img.shape[0], y1), max(0, x0):min(img.shape[1], x1)]
    reg += a * (np.array(color, np.float32) - reg * 0.0) * 1.0


def over(img, spr, cx, cy, color, alpha):
    """Alpha-over (not additive) a sprite."""
    h, w = spr.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    x1, y1 = x0 + w, y0 + h
    if x1 <= 0 or y1 <= 0 or x0 >= img.shape[1] or y0 >= img.shape[0] or alpha <= 0:
        return
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = w - max(0, x1 - img.shape[1]), h - max(0, y1 - img.shape[0])
    a = spr[sy0:sy1, sx0:sx1, None] * alpha
    reg = img[max(0, y0):min(img.shape[0], y1), max(0, x0):min(img.shape[1], x1)]
    reg[:] = reg * (1 - a) + a * np.array(color, np.float32)


class Assets:
    """Everything precomputed once per worker."""

    def __init__(self, plan, run, tl, scale=1.0):
        self.plan, self.run, self.tl = plan, run, tl
        self.accent = hexrgb(plan.get('accent', '#F2B33D'))
        self.imgs, self.blinks, self.tints = {}, {}, {}
        for s in tl['shots']:
            p = os.path.join(run, 'shots', s['id'] + '.png')
            if not os.path.exists(p):
                p = p[:-4] + '.jpg'
            im = Image.open(p).convert('RGB')
            self.imgs[s['id']] = im
            a = np.asarray(im.resize((32, 56))).reshape(-1, 3).mean(0) / 255
            self.tints[s['id']] = np.clip(a * 0.55 + 0.45, 0, 1).astype(np.float32)
            b = os.path.join(run, 'shots', s['id'] + '_blink.png')
            if not os.path.exists(b):
                b = b[:-4] + '.jpg'
            if s['spec'].get('blink') and os.path.exists(b):
                self.blinks[s['id']] = Image.open(b).convert('RGB').resize(im.size)
        rng = np.random.default_rng(3)
        # fog textures: soft noise, 3 widths wide so it can drift
        def noise_tex(w, h, cells, seed):
            r = np.random.default_rng(seed)
            small = (r.random((cells[1], cells[0])) * 255).astype(np.uint8)
            return np.asarray(Image.fromarray(small).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)), np.float32) / 255
        self.fog1 = noise_tex(W * 2, H, (16, 14), 1)
        self.fog2 = noise_tex(W * 2, H, (9, 8), 2)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        self.prof = {
            'fog': np.clip((yy - 0.25) / 0.5, 0, 1) * 0.30,
            'fog_low': np.clip((yy - 0.55) / 0.3, 0, 1) ** 1.2 * 0.55,
            'fog_heavy': (np.clip((yy - 0.15) / 0.45, 0, 1) * 0.55),
            'mist': np.full_like(yy, 0.16),
        }
        # light rays from the top left
        Y, X = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
        ang = np.arctan2(Y + 0.35 * H, X + 0.25 * W)
        rays = (0.5 + 0.5 * np.sin(ang * 38)) ** 6 + 0.6 * (0.5 + 0.5 * np.sin(ang * 17 + 1.3)) ** 8
        fall = np.clip(1 - np.sqrt((X / W) ** 2 + (Y / H) ** 2) / 1.1, 0, 1)
        r_img = Image.fromarray((np.clip(rays * fall, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
        self.rays = np.asarray(r_img, np.float32)[:, :, None] / 255
        # vignette + caption band + grain
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((X - W / 2) / (W * 0.62)) ** 2 + ((Y - H * 0.45) / (H * 0.62)) ** 2)
        self.vig = (1 - np.clip(d - 0.55, 0, 1) ** 1.6 * 0.75)[:, :, None].astype(np.float32)
        cy = CAP_Y * H
        self.band = (np.exp(-((yy[:, 0] * H - cy) / 150) ** 2) * 0.45)[:, None, None].astype(np.float32)
        self.grain = []
        for k in range(6):
            g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
            g = np.asarray(Image.fromarray(((g * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255 - 0.5
            self.grain.append(g[:, :, None] * 0.07)
        self.dot_s = [sprite(r) for r in (2, 3, 4, 6)]
        self.ff = sprite(11)
        self.ring = [ring(r) for r in (5, 8, 12, 16)]
        self.tear = self._tear_sprite()
        self.tear_s = np.asarray(Image.fromarray((self.tear * 255).astype(np.uint8)).resize((26, 39), Image.BICUBIC), np.float32) / 255
        self.f_cap = font('Inter.ttf', CAP_SIZE, 'Bold')
        self.cache = {}

    def _tear_sprite(self):
        im = Image.new('L', (40, 60), 0)
        d = ImageDraw.Draw(im)
        d.ellipse((8, 22, 32, 50), fill=255)
        d.polygon([(20, 2), (9, 32), (31, 32)], fill=255)
        im = im.filter(ImageFilter.GaussianBlur(1.5))
        return np.asarray(im, np.float32) / 255


# ---------------------------------------------------------------- camera

MOVES = {
    'push': ((1.00, 0.0, 0.0), (1.10, 0.0, 0.0)),
    'pull': ((1.11, 0.0, 0.0), (1.01, 0.0, 0.0)),
    'pan_down': ((1.12, 0.0, -0.035), (1.12, 0.0, 0.035)),
    'pan_up': ((1.12, 0.0, 0.035), (1.12, 0.0, -0.035)),
    'pan_right': ((1.13, -0.04, 0.0), (1.13, 0.04, 0.0)),
    'pan_left': ((1.13, 0.04, 0.0), (1.13, -0.04, 0.0)),
    'drift': ((1.05, -0.012, 0.01), (1.09, 0.012, -0.01)),
}


def camera(spec, u, t_abs, shake_t=None):
    a, b = MOVES.get(spec.get('move', 'push'), MOVES['push'])
    e = ease(u) * 0.85 + u * 0.15
    s = a[0] + (b[0] - a[0]) * e
    ox = a[1] + (b[1] - a[1]) * e + 0.0025 * math.sin(t_abs * 0.9 + 1)
    oy = a[2] + (b[2] - a[2]) * e + 0.0025 * math.sin(t_abs * 0.7)
    fx, fy = spec.get('focus', [0.5, 0.45])
    sh = 0.0
    if shake_t is not None and 0 <= t_abs - shake_t < 1.0:
        k = 1 - (t_abs - shake_t)
        sh = k * k * 0.012
        ox += sh * math.sin(t_abs * 71)
        oy += sh * math.cos(t_abs * 53)
    return s, fx + ox, fy + oy


def render_base(im, s, cx, cy):
    iw, ih = im.size
    vw, vh = iw / s, ih / s
    cxp = min(max(cx * iw, vw / 2), iw - vw / 2)
    cyp = min(max(cy * ih, vh / 2), ih - vh / 2)
    a = vw / W
    e = vh / H
    data = (a, 0, cxp - vw / 2, 0, e, cyp - vh / 2)
    out = im.transform((W, H), Image.AFFINE, data, resample=Image.BICUBIC)
    return out, data


# ---------------------------------------------------------------- effects

def fx_layer(A, sid, spec, f, lt, dur, data):
    fxs = spec.get('fx', [])
    rng = np.random.default_rng(abs(hash(sid)) % 2 ** 32)
    tint = A.tints[sid]
    for k in ('fog', 'fog_low', 'fog_heavy', 'mist'):
        if k in fxs:
            sp = 18 if k != 'fog_heavy' else 34
            o1 = int((lt * sp) % W)
            o2 = int((lt * sp * 0.55 + 300) % W)
            n = (A.fog1[:, o1:o1 + W] * 0.6 + A.fog2[:, W - o2:2 * W - o2] * 0.6)
            n = np.clip((n - 0.25) * 1.6, 0, 1)
            al = (A.prof[k] * n)[:, :, None]
            f[:] = f * (1 - al) + al * (tint * 1.05)
    if 'rays' in fxs:
        a = 0.10 + 0.05 * math.sin(lt * 1.3)
        f += A.rays * a * np.array([1.0, 0.92, 0.75], np.float32)
    if 'flicker' in fxs:
        k = 1 + 0.035 * math.sin(lt * 13) * math.sin(lt * 7.3 + 1) + 0.015 * math.sin(lt * 31)
        f *= np.array([k, k * 0.99, k * 0.97], np.float32)
    if 'dust' in fxs:
        P = rng.random((60, 5))
        for p in P:
            x = (p[0] * W + lt * (p[2] - 0.5) * 30) % W
            y = (p[1] * H - lt * (8 + p[3] * 14)) % H
            al = (0.25 + 0.35 * p[4]) * (0.6 + 0.4 * math.sin(lt * 2 + p[0] * 9))
            blit(f, A.dot_s[int(p[3] * 3)], x, y, (1.0, 0.95, 0.85), al * 0.5)
    if 'fireflies' in fxs:
        P = rng.random((22, 5))
        for p in P:
            x = p[0] * W + 40 * math.sin(lt * (0.5 + p[2]) + p[3] * 6)
            y = H * (0.35 + 0.6 * p[1]) + 30 * math.cos(lt * (0.4 + p[3]) + p[2] * 6)
            al = max(0, math.sin(lt * (1.2 + p[4]) + p[0] * 20)) ** 2
            blit(f, A.ff, x, y, (1.0, 0.85, 0.4), al * 0.55)
            blit(f, A.dot_s[1], x, y, (1.0, 0.95, 0.7), al * 0.9)
    if 'bubbles' in fxs or 'bubbles_small' in fxs:
        small = 'bubbles_small' in fxs
        box = spec.get('bubbles_box', [0.28, 0.35, 0.72, 0.8] if small else [0.15, 0.40, 0.85, 0.80])
        P = rng.random((45 if small else 40, 5))
        for p in P:
            span = (box[3] - box[1]) * H
            prog = (p[1] + lt * (0.12 + 0.2 * p[2])) % 1.0
            y = box[3] * H - prog * span
            x = (box[0] + (box[2] - box[0]) * p[0]) * W + 8 * math.sin(lt * 3 + p[3] * 9)
            al = min(1, prog * 5) * min(1, (1 - prog) * 4) * 0.55
            over(f, A.ring[int(p[3] * (2 if small else 4)) % 4], x, y, (0.85, 0.95, 1.0), al)
    if 'spray' in fxs:
        P = rng.random((70, 5))
        for p in P:
            life = (p[0] + lt * (0.35 + 0.3 * p[1])) % 1.0
            x = W * (0.3 + 0.4 * p[2]) + (p[3] - 0.5) * 500 * life
            y = H * (0.15 + 0.15 * p[4]) + 900 * life * life - 200 * life
            blit(f, A.dot_s[int(p[3] * 3)], x, y, (0.9, 0.95, 1.0), (1 - life) * 0.6)
    if 'birds' in fxs:
        im = Image.new('L', (W, H // 3), 0)
        d = ImageDraw.Draw(im)
        for k in range(5):
            x = (W * 0.1 + k * 70 + lt * 55) % (W + 200) - 100
            y = 160 + k * 28 + 10 * math.sin(lt * 1.5 + k)
            wing = 10 * (0.5 + 0.5 * math.sin(lt * 9 + k * 2))
            sz = 14 - k
            d.line([(x - sz, y - wing), (x, y), (x + sz, y - wing)], fill=200, width=3)
        a = np.asarray(im, np.float32)[:, :, None] / 255 * 0.8
        f[:H // 3] = f[:H // 3] * (1 - a) + a * 0.08
    # tears: drops roll from each eye point down the cheek
    for j, (ex, ey) in enumerate(spec.get('tears', [])):
        # still coords -> frame coords through the camera affine
        a_, b_, c_, d_, e_, f_ = data
        iw, ih = A.imgs[sid].size
        fxp = (ex * iw - c_) / a_
        fyp = (ey * ih - f_) / e_
        zoom = 1 / a_ * (iw / 1152)
        length = spec.get('tear_len', 0.075) * ih / e_
        for k in range(2):
            ph = (lt / 2.1 + j * 0.37 + k * 0.5) % 1.0
            yy = fyp + length * ph ** 1.6
            xx = fxp + (spec.get('tear_dx', 0.0) * W) * ph
            al = min(1, ph * 6) * (1 - max(0, ph - 0.7) / 0.3)
            spr = A.tear if zoom > 1.6 else A.tear_s
            over(f, spr, xx, yy, (0.72, 0.84, 0.98), al * 0.55)
            blit(f, A.dot_s[0], xx - 3, yy + 3, (1, 1, 1), al * 0.7)
        # the wet streak
        for q in range(16):
            yy = fyp + length * (q / 16)
            blit(f, A.dot_s[0], fxp + spec.get('tear_dx', 0.0) * W * q / 16, yy, (0.8, 0.9, 1.0), 0.12)
    return f


def shot_frame(A, k, t):
    sh = A.tl['shots'][k]
    spec, sid = sh['spec'], sh['id']
    dur = sh['t1'] - sh['t0']
    lt = t - sh['t0']
    u = min(1, max(0, lt / dur))
    shake_t = sh['t0'] if spec.get('shake') else spec.get('_shake_t')
    s, cx, cy = camera(spec, u, t, shake_t)
    im = A.imgs[sid]
    if sid in A.blinks:
        period = spec.get('blink_every', 3.1)
        ph = (lt - 1.1) % period
        if lt > 1.0 and ph < 4 / FPS:
            im = A.blinks[sid]
    base, data = render_base(im, s, cx, cy)
    f = np.asarray(base, np.float32) / 255
    f = np.array(f)
    f = fx_layer(A, sid, spec, f, lt, dur, data)
    if spec.get('cut') == 'flash' and 0 <= lt < 0.35:
        f += (1 - lt / 0.35) ** 2 * 0.9
    return f


# ---------------------------------------------------------------- text

def parse_marked(text):
    out = []
    for tok in text.split():
        key = tok.startswith('*') or tok.endswith('*') or tok.rstrip('.,!?:;').endswith('*')
        out.append(dict(w=tok.replace('*', ''), key=key))
    # spans *two words*: everything between an opening * and a closing *
    on = False
    for o, tok in zip(out, text.split()):
        if tok.startswith('*'):
            on = True
        o['key'] = o['key'] or on
        if tok.replace('.', '').replace(',', '').replace('!', '').replace('?', '').replace(':', '').endswith('*'):
            on = False
    return out


def wrap(words, fnt, maxw=800):
    """1 line if it fits, else the 2-line split with the most even lines (the top line a little longer)."""
    W_ = lambda ws: fnt.getlength(' '.join(x['w'] for x in ws))
    if W_(words) <= maxw or len(words) < 2:
        return [words]
    best = None
    for i in range(1, len(words)):
        a, b = W_(words[:i]), W_(words[i:])
        score = max(a, b) + (40 if b > a else 0)
        if best is None or score < best[0]:
            best = (score, i)
    i = best[1]
    lines = [words[:i], words[i:]]
    if max(W_(l) for l in lines) > maxw + 120:   # too long for 2 lines: greedy, more lines (shorten the caption!)
        lines, cur = [], []
        for w in words:
            if cur and W_(cur + [w]) > maxw:
                lines.append(cur); cur = [w]
            else:
                cur.append(w)
        lines.append(cur)
    return lines


def draw_lines(A, lines, alphas=None, size=CAP_SIZE):
    """RGBA caption block, full width, centered on CAP_Y. alphas[i][j] = per-word alpha (hook)."""
    fnt = A.f_cap
    lh = int(size * 1.22)
    hgt = lh * len(lines) + 60
    img = Image.new('RGBA', (W, hgt), (0, 0, 0, 0))
    sh = Image.new('L', (W, hgt), 0)
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(sh)
    sp = fnt.getlength(' ')
    for i, ln in enumerate(lines):
        tw = sum(fnt.getlength(w['w']) for w in ln) + sp * (len(ln) - 1)
        x = (W - tw) / 2
        y = 30 + i * lh
        for j, w in enumerate(ln):
            a = 1.0 if alphas is None else alphas[i][j]
            if a > 0:
                col = A.accent if w.get('key') else (255, 255, 255)
                d.text((x, y), w['w'], font=fnt, fill=col + (int(255 * a),))
                ds.text((x, y + 3), w['w'], font=fnt, fill=int(220 * a))
            x += fnt.getlength(w['w']) + sp
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    out = Image.new('RGBA', (W, hgt), (0, 0, 0, 0))
    out.paste((0, 0, 0, 255), (0, 0), sh)
    out.alpha_composite(img)
    return out, int(CAP_Y * H - hgt / 2)


def comp(f, rgba, y, alpha=1.0, x=0):
    a = np.asarray(rgba, np.float32) / 255
    h, w = a.shape[:2]
    y0, y1 = max(0, y), min(H, y + h)
    x0, x1 = max(0, x), min(W, x + w)
    if y1 <= y0 or x1 <= x0:
        return
    al = a[y0 - y:y1 - y, x0 - x:x1 - x, 3:4] * alpha
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - al) + a[y0 - y:y1 - y, x0 - x:x1 - x, :3] * al


def captions(A, f, t):
    band = 0.0
    for c in A.tl['caps']:
        if not (c['t0'] - 0.01 <= t < c['t1']):
            continue
        if c['kind'] == 'hook':
            lines = c['lines']
            alphas = [[min(1, max(0, (t - w['start'] + 0.02) / 0.10)) for w in ln] for ln in lines]
            key = ('hook', id(c), tuple(round(a, 1) for ln in alphas for a in ln))
            if key not in A.cache:
                A.cache[key] = draw_lines(A, lines, alphas)
            img, y = A.cache[key]
            band = max(band, 1.0)
            comp(f, img, y, 1.0)
        else:
            key = ('cap', c['text'])
            if key not in A.cache:
                A.cache[key] = draw_lines(A, wrap(parse_marked(c['text']), A.f_cap))
            img, y = A.cache[key]
            a_in = min(1, (t - c['t0']) / 0.18)
            a_out = min(1, (c['t1'] - t) / 0.12)
            al = max(0, min(a_in, a_out))
            dy = int((1 - ease(a_in)) * 14)
            band = max(band, al)
            comp(f, img, y + dy, al)
    return band


def gold_text(text, fnt, spacing=0, shadow=True):
    """Gold-gradient serif text as RGBA."""
    widths = [fnt.getlength(ch) for ch in text]
    tw = int(sum(widths) + spacing * (len(text) - 1)) + 40
    asc, desc = fnt.getmetrics()
    th = asc + desc + 40
    mask = Image.new('L', (tw, th), 0)
    d = ImageDraw.Draw(mask)
    x = 20
    for ch, w in zip(text, widths):
        d.text((x, 20), ch, font=fnt, fill=255)
        x += w + spacing
    g = np.linspace(0, 1, th)[:, None]
    top, bot = np.array([252, 228, 160]), np.array([196, 140, 52])
    col = (top * (1 - g[..., None]) + bot * g[..., None]) * np.ones((th, tw, 1))
    rgba = np.dstack([col, np.asarray(mask, np.float64)]).astype(np.uint8)
    img = Image.fromarray(rgba, 'RGBA')
    if shadow:
        sh = mask.filter(ImageFilter.GaussianBlur(8))
        out = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        out.paste((0, 0, 0, 255), (0, 6), sh.point(lambda v: int(v * 0.85)))
        out.alpha_composite(img)
        return out
    return img


def spaced(text, fnt, spacing, fill=(255, 255, 255)):
    widths = [fnt.getlength(ch) for ch in text]
    tw = int(sum(widths) + spacing * (len(text) - 1)) + 40
    asc, desc = fnt.getmetrics()
    img = Image.new('RGBA', (tw, asc + desc + 30), (0, 0, 0, 0))
    sh = Image.new('L', img.size, 0)
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(sh)
    x, xs = 20, []
    for ch, w in zip(text, widths):
        d.text((x, 15), ch, font=fnt, fill=fill + (255,))
        ds.text((x, 18), ch, font=fnt, fill=230)
        xs.append((x, w))
        x += w + spacing
    out = Image.new('RGBA', img.size, (0, 0, 0, 0))
    out.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(5)))
    out.alpha_composite(img)
    return out, xs


def title_card(A, f, t):
    c = A.tl.get('card')
    if not c or not (c['t0'] <= t < c['t1'] + 0.4):
        return
    lt = t - c['t0']
    out_a = min(1, max(0, (c['t1'] + 0.4 - t) / 0.4))
    key = ('card',)
    if key not in A.cache:
        place, xs = spaced(c.get('place', ''), font('Inter.ttf', 40, 'Bold'), 9)
        year = gold_text(c.get('year', ''), font('Cinzel.ttf', 190, 'Bold'), 6)
        A.cache[key] = (place, xs, year)
    place, xs, year = A.cache[key]
    # place: letters appear one by one over 0.7 s (masked by x)
    n = len(xs)
    shown = int(min(n, lt / 0.7 * n + 1))
    if shown > 0:
        cut = xs[min(shown, n) - 1][0] + xs[min(shown, n) - 1][1] + 2
        p = place.crop((0, 0, int(cut), place.size[1]))
        comp(f, p, int(H * 0.165), out_a, x=(W - place.size[0]) // 2)
    ya = ease((lt - 0.45) / 0.6) * out_a
    if ya > 0:
        comp(f, year, int(H * 0.20 + (1 - ease((lt - 0.45) / 0.6)) * 20), ya, x=(W - year.size[0]) // 2)


def stamp(A, f, k, t):
    sh = A.tl['shots'][k]
    st = sh['spec'].get('stamp')
    if not st:
        return
    lt = t - sh['t0']
    key = ('stamp', st)
    if key not in A.cache:
        A.cache[key] = gold_text(st, font('Cinzel.ttf', 92, 'Bold'), 3)
    img = A.cache[key]
    a = ease(lt / 0.5) * min(1, max(0, (sh['t1'] - t) / 0.3))
    comp(f, img, int(H * 0.09), a, x=(W - img.size[0]) // 2)


def end_card(A, f, t):
    e = A.tl.get('end')
    if not e or t < e['t0']:
        return f
    lt = t - e['t0']
    dark = ease(lt / 0.8)
    f *= (1 - 0.72 * dark)
    key = ('end',)
    if key not in A.cache:
        words = e.get('title', '').split()
        # two lines if long: THE SILENT / LAKE
        if len(' '.join(words)) > 12 and len(words) > 1:
            mid = (len(words) + 1) // 2
            lines = [' '.join(words[:mid]), ' '.join(words[mid:])]
        else:
            lines = [' '.join(words)]
        fnt = font('Cinzel.ttf', 118, 'Bold')
        imgs = [gold_text(l, fnt, 4) for l in lines]
        sub, _ = spaced(e.get('sub', ''), font('Inter.ttf', 34, 'SemiBold'), 7, (235, 225, 205))
        A.cache[key] = (imgs, sub)
    imgs, sub = A.cache[key]
    a = ease((lt - 0.3) / 0.8)
    total_h = sum(i.size[1] - 30 for i in imgs)
    y = int(H * 0.42 - total_h / 2)
    # gold rules
    ra = a
    if ra > 0:
        for yy in (y - 6, y + total_h + 22):
            w = int(560 * ease((lt - 0.2) / 0.9))
            f[yy:yy + 3, W // 2 - w // 2:W // 2 + w // 2] = f[yy:yy + 3, W // 2 - w // 2:W // 2 + w // 2] * (1 - ra) + np.array([0.86, 0.68, 0.32]) * ra
    for im in imgs:
        comp(f, im, y - 14, a, x=(W - im.size[0]) // 2)
        y += im.size[1] - 30
    comp(f, sub, y + 52, ease((lt - 0.9) / 0.6), x=(W - sub.size[0]) // 2)
    if t > A.tl['total'] - 0.45:
        f *= max(0, (A.tl['total'] - t) / 0.45)
    return f


# ---------------------------------------------------------------- frame

def frame(A, t):
    shots = A.tl['shots']
    k = max(i for i, s in enumerate(shots) if s['t0'] <= t + 1e-6) if t >= 0 else 0
    f = shot_frame(A, k, t)
    # dissolve into the next shot
    if k + 1 < len(shots) and shots[k + 1]['spec'].get('cut') != 'flash':
        nt0 = shots[k + 1]['t0']
        if t > nt0 - XFADE / 2:
            g = shot_frame(A, k + 1, max(t, nt0))
            a = ease((t - (nt0 - XFADE / 2)) / XFADE)
            f = f * (1 - a) + g * a
    if k > 0 and shots[k]['spec'].get('cut') != 'flash':
        t0 = shots[k]['t0']
        if t < t0 + XFADE / 2:
            g = shot_frame(A, k - 1, t)
            a = ease((t - (t0 - XFADE / 2)) / XFADE)
            f = g * (1 - a) + f * a
    f *= A.vig
    title_card(A, f, t)
    stamp(A, f, k, t)
    f = end_card(A, f, t)
    in_end = A.tl.get('end') and t >= A.tl['end']['t0']
    if not in_end:
        # caption band then captions
        cap_now = any(c['t0'] <= t < c['t1'] for c in A.tl['caps'])
        if cap_now:
            f *= (1 - A.band * 1.0)
        captions(A, f, t)
    f += A.grain[int(t * FPS) % len(A.grain)]
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)


# ---------------------------------------------------------------- render

_A = None


def _init(plan_path, tl_path):
    global _A
    plan = json.load(open(plan_path))
    tl = json.load(open(tl_path))
    _A = Assets(plan, os.path.dirname(os.path.abspath(plan_path)), tl)


def _render_range(args):
    i0, i1, out = args
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(frame(_A, i / FPS).tobytes())
    p.stdin.close()
    p.wait()
    return out


def cover(A, run):
    """Cover: the hook shot with the place/year card and the hook line."""
    s0 = A.tl['shots'][0]
    f = shot_frame(A, 0, s0['t0'] + 0.8)
    f *= A.vig
    c = A.tl.get('card')
    if c:
        place, _ = spaced(c.get('place', ''), font('Inter.ttf', 40, 'Bold'), 9)
        year = gold_text(c.get('year', ''), font('Cinzel.ttf', 190, 'Bold'), 6)
        comp(f, place, int(H * 0.165), 1, x=(W - place.size[0]) // 2)
        comp(f, year, int(H * 0.20), 1, x=(W - year.size[0]) // 2)
    hook = A.plan.get('cover_line') or A.plan['hook']
    keys = [k.strip('.,!?') for k in A.plan.get('hook_keys', [])]
    words = [dict(w=w, key=w.strip('.,!?') in keys) for w in hook.split()]
    img, y = draw_lines(A, wrap(words, A.f_cap, 820))
    f *= (1 - A.band)
    comp(f, img, y, 1)
    Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).save(os.path.join(run, 'cover.jpg'), quality=92)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plan')
    ap.add_argument('--frames', help='comma list of seconds to save as PNG (no video)')
    ap.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 4) - 1))
    ap.add_argument('--out', default='video.mp4')
    a = ap.parse_args()
    run = os.path.dirname(os.path.abspath(a.plan))
    plan = json.load(open(a.plan))
    tl = layout(plan, run)
    tl_path = os.path.join(run, 'timeline.json')
    json.dump(tl, open(tl_path, 'w'), indent=1)
    print(f"{len(tl['shots'])} shots, {len(tl['caps'])} captions, {tl['total']:.1f} s")
    if a.frames:
        _init(a.plan, tl_path)
        os.makedirs(os.path.join(run, 'check'), exist_ok=True)
        for s in a.frames.split(','):
            t = float(s)
            Image.fromarray(frame(_A, t)).save(os.path.join(run, 'check', f't{t:05.1f}.png'))
        print('frames ->', os.path.join(run, 'check'))
        return
    n = int(tl['total'] * FPS)
    tmp = tempfile.mkdtemp(prefix='dhr_')
    k = a.workers
    step = math.ceil(n / k)
    jobs = [(i, min(n, i + step), os.path.join(tmp, f'part{j:02d}.mp4')) for j, i in enumerate(range(0, n, step))]
    with Pool(k, initializer=_init, initargs=(a.plan, tl_path)) as pool:
        parts = pool.map(_render_range, jobs)
    lst = os.path.join(tmp, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    silent = os.path.join(tmp, 'silent.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', silent], check=True)
    mix = sound.make_mix(tl, run)
    out = os.path.join(run, a.out)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', mix, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', '-movflags', '+faststart', out], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    _init(a.plan, tl_path)
    cover(_A, run)
    print('wrote', out, 'and cover.jpg')


if __name__ == '__main__':
    main()
