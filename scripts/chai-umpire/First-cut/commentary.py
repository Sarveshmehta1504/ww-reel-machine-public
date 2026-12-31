from pathlib import Path
import subprocess as sp
lines=['आख़िरी गेंद, छह रन चाहिए!','और ये गया छक्का!','चाचा, बचो!','अरे, छलनी में कैच?','आउट!']
for i,line in enumerate(lines):
 p=Path(f'voice-{i}.mp3')
 if not p.exists() or p.stat().st_size<512:
  import sys
  sys.path.insert(0,str(Path('../..').resolve()))
  from reelmachine.tts import tts_edge
  tts_edge(line,p,{'tts':{'edge_voice':'hi-IN-MadhurNeural','edge_rate':'+14%'}})
