"""Rebuild the three original scripts locally. Never posts. A new recording is opt-in."""
from pathlib import Path
import sys, subprocess as sp, argparse, os, json
os.chdir(Path(__file__).resolve().parent)
from story import scripts
p=argparse.ArgumentParser()
p.add_argument('episodes',nargs='*',type=int,help='Episode numbers from 1 to 3. Defaults to all.')
p.add_argument('--record',action='store_true',help='Request missing cast takes through ElevenLabs')
p.add_argument('--proof',action='store_true',help='Preview one still per line without encoding')
a=p.parse_args()
episodes=a.episodes or [1,2,3]
if not all(1<=i<=3 for i in episodes):p.error('Only episodes 1 to 3 exist')
def run(*cmd):sp.run(list(map(str,cmd)),check=True)
Path('out').mkdir(exist_ok=True);Path('audio').mkdir(exist_ok=True)
run(sys.executable,'plan.py')
if a.record:run(sys.executable,'record.py')
for ep in episodes:
    decision=json.loads(Path(f'decisions/{ep}/decision.json').read_text())
    assert decision['voice_choice']['primary_backend']=='elevenlabs'
    assert decision['primary_route']['route_id']==('R17' if ep==3 else 'R12')
    run(sys.executable,'mix.py',ep)
    if a.proof:run('node','render.mjs',ep,'proof')
    else:
        run('node','render.mjs',ep)
        run(sys.executable,'deliver.py',ep)
        run(sys.executable,'check_logo.py',ep)
