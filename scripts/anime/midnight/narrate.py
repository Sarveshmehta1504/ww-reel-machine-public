import sys,pathlib
p=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
import eleven_web
lines=["On the last train of twenty twenty-six, Mira brought every idea she'd ever crossed out.","Then the lock gave way.","One sketch landed in her hands. Her very first dream.","This time, she didn't cross it out. She gave it wings.","From all of us at Web Wizard, happy New Year. Here's to twenty twenty-seven."]
try:
 for i,t in enumerate(lines):
  f=p/f'v{i}.mp3'
  if not f.exists():eleven_web.tts_elevenlabs_web(t,f,'George',account=3)
except Exception as e:print(type(e).__name__)
finally:eleven_web.close_session()
