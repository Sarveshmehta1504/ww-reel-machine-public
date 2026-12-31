"""Local scene renders. Only the explicitly selected episode is run."""
import argparse, json, shutil, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
catalog = root / 'config' / 'scene_routes.json'
routes = {r['id']:r for r in json.loads(catalog.read_text())['routes']}

def run(r, op, times):
    folder = root / r.get('parent', 'scripts') / r['folder']
    def cmd(*args):
        subprocess.run(args, cwd=folder, check=True)
    if op == 'doctor':
        if (root/'reelmachine'/'routes.py').is_file():
            sys.path.insert(0,str(root))
            from reelmachine.routes import check_route
            result=check_route(r)
            if result['status']!='available':
                raise SystemExit(result['reason'])
        spec=r['check']
        for name in spec['required_files']:
            if not (root/name).is_file():raise SystemExit(f'Missing {name}')
        for name in spec['required_bins']:
            if not shutil.which(name):raise SystemExit(f'Missing {name}')
        if r.get('engine') in ('blender_eevee', 'anime_cels', 'blender_metal'):
            return cmd(sys.executable, 'route.py', op)
        cmd('node','--input-type=module','-e',"""import {chromium} from 'playwright-core'
import {build} from 'esbuild'
await build({entryPoints:['film.js'],bundle:true,write:false})
const b=await chromium.launch({channel:'chrome'})
try {const p=await b.newPage()
if(!await p.evaluate(()=>!!document.createElement('canvas').getContext('webgl2')))throw Error('WebGL 2 required')
}finally{await b.close()}""")
        print(r['id'], 'ready, Chrome WebGL 2 and bundle tested')
    elif r.get('engine') in ('blender_eevee', 'anime_cels', 'blender_metal'):
        if not all(0 <= t < r['duration'] for t in times):
            raise SystemExit('Proof time outside the film')
        return cmd(sys.executable, 'route.py', op, *map(str, times or (r['samples'] if op == 'proof' else [])))
    elif op=='proof':
        frames=times or r['samples']
        if not all(0<=x<r['duration'] for x in frames):
            raise SystemExit('Proof time outside the film')
        cmd('node','render.mjs',*map(str,frames))
    elif op=='viewer':
        cmd('node','viewer.mjs')
        cmd('node','test-viewer.mjs')
    else:
        if op=='render':cmd('node','render.mjs')
        cmd(sys.executable,'deliver.py')
        print(folder/r['movie'])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('route',choices=list(routes))
    parser.add_argument('action',choices=['doctor','proof','render','check','viewer'])
    parser.add_argument('seconds',nargs='*',type=float)
    args=parser.parse_args()
    if args.seconds and args.action!='proof':parser.error('Use seconds only with proof')
    run(routes[args.route],args.action,args.seconds)
