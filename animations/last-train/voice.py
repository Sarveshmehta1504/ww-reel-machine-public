import sys, pathlib
sys.path.insert(0,'../..')
import voices
lines=["He packed the whole year. Even the parts he'd rather forget.","And missed the door by a mile.","The porter handed him a smaller bag.","What would he keep?","His dad's laugh. That trip with friends. The day she said yes.","The rest could stay behind.","Travel light. Happy twenty twenty-seven, from Web Wizard."]
for i,line in enumerate(lines):
 p=pathlib.Path(f'say{i}.mp3')
 if not p.exists() or not p.stat().st_size:voices._tts_edge(line,p,'en-US-AndrewNeural','en','-6%')
