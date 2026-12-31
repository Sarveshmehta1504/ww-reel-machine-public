from voice import *
import voices
voices.load_dotenv()
try:
 for i,t in enumerate(lines):
  f=pathlib.Path(f'h{i}.wav')
  voices._tts_sarvam(t,f,lang='hi')
  print(i,f.stat().st_size,flush=True)
except Exception as e:print(type(e).__name__,str(e)[:20])
