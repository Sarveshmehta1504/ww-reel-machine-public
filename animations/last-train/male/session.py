import sys,time,re,pathlib
sys.path.insert(0,'../../..')
import eleven_web as web
from pathlib import Path
def status():
 b=p.locator('body').inner_text(timeout=90000)
 print([x[:90] for x in b.splitlines() if re.search(r'credit|generate speech|Ayush|Adii|Vikram|Multilingual|Eleven v|voice settings|unusual activity',x,re.I) and '@' not in x][:25])
 print(p.locator('[data-testid="tts-voice-selector"]:visible').all_inner_texts())
def shot():
 p.screenshot(path='ui.jpg',quality=60,timeout=90000)
try:
 s=web.get_session(account=int(sys.argv[1]))
 p=s.page
 p.set_default_timeout(90000)
 p.set_viewport_size({'width':1400,'height':920})
 p.wait_for_timeout(5000)
 s.open_editor()
 status()
 print("loaded")
 while True:
  cmd=input('ready>')
  if cmd=='end':break
  try:exec(cmd)
  except Exception as e:print(type(e).__name__,str(e)[:250])
except Exception as e:print(type(e).__name__,str(e)[:120])
finally:web.close_session()
