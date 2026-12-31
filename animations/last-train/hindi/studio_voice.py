from voice import *
import eleven_web, runpy
pick=runpy.run_path('../../../scripts/ww-2027-blender/voices.py')['pick_voice_v4']
try:
 s=eleven_web.get_session(account=3)
 s.open_editor()
 s.page.set_viewport_size({'width':1450,'height':950})
 s.page.wait_for_timeout(2000)
 eleven_web._human_type=lambda page,loc,txt:(loc.focus(),page.keyboard.insert_text(txt))
 pick(s,'Ayush M')
 print('selected',flush=True)
 for i,t in enumerate(lines):
  f=pathlib.Path(f'ayush{i}.mp3')
  if not f.exists():s.speak(t,str(f),voice='Ayush M')
  print(i,f.stat().st_size,flush=True)
except Exception as e: print(type(e).__name__,str(e)[:90])
finally:eleven_web.close_session()
