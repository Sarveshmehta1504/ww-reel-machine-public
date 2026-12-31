import sys,pathlib
sys.path.insert(0,'../..')
from voices import _tts_edge
lines=["On the last train of twenty twenty-six, Mira tried to pack a whole year.","The suitcase had other plans.","There, among the scraps, was her first drawing.","She'd always wanted to fly.","So she folded herself a ticket.","From all of us at Web Wizard, Happy New Year. May your dreams take flight in twenty twenty-seven."]
for i,l in enumerate(lines):
 f=pathlib.Path(f't{i}.mp3')
 if not f.exists():_tts_edge(l,f,'en-US-AndrewNeural','en','-6%')
 print(i,f.stat().st_size,flush=True)
