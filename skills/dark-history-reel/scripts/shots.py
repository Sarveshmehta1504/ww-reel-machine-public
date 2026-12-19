#!/usr/bin/env python3
"""Turns plan.json into stills on VidLab (gpt-image-2), in parallel. Every paid call is logged by vl.py to <run>/ledger.jsonl.

  python3 shots.py quote   runs/x/plan.json                 # free: what this plan will cost, nothing spent
  python3 shots.py cast    runs/x/plan.json                 # refs/cast.png: the cast sheet every shot copies ($0.03)
  python3 shots.py crop    runs/x/plan.json --box GIRL=0,300,380,1500 --box MOTHER=...   # one ref per cast member (free)
  python3 shots.py images  runs/x/plan.json [--only s01,s02] [--parallel 10]           # $0.03 a still
  python3 shots.py blink   runs/x/plan.json [--only s01]    # eyes-closed twin of every shot with "blink": true ($0.03 each)
  python3 shots.py receipt runs/x/plan.json                 # cost.json from the ledger

Each shot lists its "cast" (keys of plan["cast"]); only those refs are attached and only those people are allowed in.
Shots with "world": false (an analogy, a diagram, another place) get no refs and no cast rules.
"""
import argparse, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
VL = os.path.join(HERE, 'vl.py')
IMG_USD = {'gpt-image-2': 0.03, 'nano-banana-2': 0.03}


def load(p):
    return json.load(open(p)), os.path.dirname(os.path.abspath(p))


def prompt(plan, s, keys):
    parts, cast, who = [], plan['cast'], s.get('cast', [])
    if keys:
        parts.append('The attached reference images show, in order: ' + ', '.join(keys) + '. Copy only how they look '
                     '(face, hair, skin, clothes, colors, and the drawing style). Do NOT copy their pose, their place or '
                     'the framing. Make a NEW shot with its own camera angle and composition:')
    parts.append(s['image'])
    if who:
        parts.append('In this shot: ' + ' '.join(f'{k}: {cast[k]}' for k in who if k in cast))
    people = [k for k in who if k in plan.get('people', [])]
    if s.get('world', True):
        if not people:
            parts.append('None of the main characters appear in this shot.')
        else:
            parts.append(f'Only {" and ".join(people)} appear{"s" if len(people) == 1 else ""} as main characters, each exactly once.')
    parts.append(plan['style'])
    return '\n\n'.join(parts)


def run_vl(args):
    r = subprocess.run([sys.executable, VL] + args, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print('\n'.join(out[-3:]), flush=True)
    return r.returncode


def cmd_cast(plan, run, a):
    os.makedirs(os.path.join(run, 'refs'), exist_ok=True)
    p = ('Character reference sheet for a 2D animated history short, on a plain warm grey background. ' + plan['cast_sheet'] +
         '\n\n' + ' '.join(f'{k}: {v}' for k, v in plan['cast'].items()) + '\n\n' + plan['style'])
    open(os.path.join(run, 'refs', 'cast.txt'), 'w').write(p)
    run_vl(['image', '--run', run, '--what', 'cast sheet', '--prompt-file', os.path.join(run, 'refs', 'cast.txt'),
            '--out', os.path.join(run, 'refs', 'cast.png'), '--model', a.model] + (['--quote'] if a.quote else []))


def cmd_crop(plan, run, a):
    """Cut one reference per cast member out of the cast sheet: --box GIRL=x0,y0,x1,y1 (pixels of refs/cast.png)."""
    from PIL import Image
    im = Image.open(os.path.join(run, 'refs', 'cast.png')).convert('RGB')
    plan.setdefault('refs', {})
    for b in a.box:
        k, xy = b.split('=')
        box = [int(v) for v in xy.split(',')]
        out = f'refs/{k.lower()}.png'
        im.crop(box).save(os.path.join(run, out))
        plan['refs'][k] = out
        print(f'{k} -> {out} {box[2] - box[0]}x{box[3] - box[1]}')
    json.dump(plan, open(a.plan, 'w'), indent=1)


def picked(s, a):
    return not a.only or s['id'] in a.only.split(',')


def cmd_images(plan, run, a):
    for d in ('shots', 'prompts'):
        os.makedirs(os.path.join(run, d), exist_ok=True)
    refs, jobs = plan.get('refs', {}), []
    for s in plan['shots']:
        if not picked(s, a):
            continue
        keys = [k for k in s.get('cast', []) if k in refs and os.path.exists(os.path.join(run, refs[k]))] if s.get('world', True) else []
        pf = os.path.join(run, 'prompts', s['id'] + '.txt')
        open(pf, 'w').write(prompt(plan, s, keys))
        args = ['image', '--run', run, '--what', f'{s["id"]} still', '--prompt-file', pf,
                '--out', os.path.join(run, 'shots', s['id'] + '.png'), '--model', a.model]
        for k in keys:
            args += ['--ref', os.path.join(run, refs[k])]
        jobs.append(args)
    with ThreadPoolExecutor(a.parallel) as ex:
        list(ex.map(run_vl, jobs))


def cmd_blink(plan, run, a):
    """The same still with the eyes closed. build.py swaps it in for 3 frames every few seconds = a blink."""
    jobs = []
    for s in plan['shots']:
        if not s.get('blink') or not picked(s, a):
            continue
        pf = os.path.join(run, 'prompts', s['id'] + '_blink.txt')
        open(pf, 'w').write('Return this exact same image, pixel for pixel the same framing, colors, light, face, tears and '
                            'background. Change ONE thing only: the eyes are gently closed (a natural blink, eyelids down, '
                            'lashes visible). Nothing else moves or changes. Same drawing style. No text.')
        jobs.append(['image', '--run', run, '--what', f'{s["id"]} blink still', '--prompt-file', pf,
                     '--out', os.path.join(run, 'shots', s['id'] + '_blink.png'), '--model', a.model,
                     '--ref', os.path.join(run, 'shots', s['id'] + '.png')])
    with ThreadPoolExecutor(a.parallel) as ex:
        list(ex.map(run_vl, jobs))


def cmd_quote(plan, run, a):
    n = len(plan['shots'])
    b = sum(1 for s in plan['shots'] if s.get('blink'))
    p = IMG_USD.get(a.model, 0.03)
    base = (n + 1 + b) * p
    print(f'{n} stills + 1 cast sheet + {b} blink twins on {a.model} at ${p:.2f} = ${base:.2f}')
    print(f'ESTIMATE: ${base:.2f} if every still lands first time, ${base + 5 * p:.2f} with 5 redos.')
    print('Voice: only the hook line is spoken (~60 characters on your ElevenLabs plan, or $0 with the Mac voice).')
    print('Music, captions, title cards, camera moves, fog, tears, blinks: made in code, $0.')


def cmd_receipt(plan, run, a):
    rows = [json.loads(l) for l in open(os.path.join(run, 'ledger.jsonl')) if l.strip()]
    vid = [x for x in rows if x.get('bucket', 'video') == 'video']
    out = {'video_usd': round(sum(x['usd'] for x in vid), 2), 'paid_calls': len(vid),
           'stills': sum(1 for x in vid if 'still' in x['what'] or 'cast' in x['what']),
           'research_usd': round(sum(x['usd'] for x in rows if x.get('bucket') == 'research'), 2)}
    json.dump(out, open(os.path.join(run, 'cost.json'), 'w'), indent=2)
    print(f"THIS VIDEO on VidLab: ${out['video_usd']:.2f} ({out['paid_calls']} paid calls)  -> cost.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['quote', 'cast', 'crop', 'images', 'blink', 'receipt'])
    ap.add_argument('plan')
    ap.add_argument('--box', action='append', default=[])
    ap.add_argument('--only')
    ap.add_argument('--model', default='gpt-image-2')
    ap.add_argument('--parallel', type=int, default=10)
    ap.add_argument('--quote', action='store_true')
    a = ap.parse_args()
    plan, run = load(a.plan)
    {'quote': cmd_quote, 'cast': cmd_cast, 'crop': cmd_crop, 'images': cmd_images, 'blink': cmd_blink,
     'receipt': cmd_receipt}[a.cmd](plan, run, a)


if __name__ == '__main__':
    main()
