from voice import *
import voices
for i,t in enumerate(lines):
 f=pathlib.Path(f'm{i}.mp3')
 voices._tts_edge(t,f,'hi-IN-MadhurNeural','hi','+1%')
 print(i,f.stat().st_size,flush=True)
