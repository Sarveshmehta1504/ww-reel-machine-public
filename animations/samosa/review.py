import json,sys,subprocess as sp
from pathlib import Path
sys.path.insert(0,str(Path.cwd().parents[1]))
from reelmachine import quality,config
from reelmachine.util import probe
movie='Samosa.mp4'
caps=json.load(open('caps.json'))
beats=[{'vo':line} for line in Path('voice.txt').read_text().splitlines()]
beats[0]['lines']=[x[1] for x in caps]+['1 MISSED CALL','100 SAMOSE GAYE!','RAJU SAMOSA','ORDER DE DIYA','BAGAL WAALE KO!','WEB WIZARD','AUTO-REPLY','Pickup at 2 PM','WhatsApp automation','DM “AUTO”','@web_wizard.in']
story={'beats':beats,'captions':caps,'duration':32}
Path('script.json').write_text(json.dumps(story,indent=2,ensure_ascii=False))
check=quality.run_gate(movie,config.load_settings(),config.load_client('web-wizard'),script=story)
check['motion']=quality.visual_rubric(movie,check['duration_sec'])
streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=duration,codec_name,nb_frames,width,height,r_frame_rate,sample_rate,channels','-of','json',movie]))['streams']
check['streams']=streams
check['sync_delta_seconds']=abs(float(streams[0]['duration'])-float(streams[1]['duration']))
Path('checks.json').write_text(json.dumps(check,indent=2))
print(check)
sp.run(['ffmpeg','-loglevel','error','-y','-ss','1.97','-i',movie,'-frames:v','1','-q:v','1','Cover.jpg'],check=True)
quality.build_contact_sheet(movie,'Shots.png',1.6)
sp.run(['ffmpeg','-v','error','-xerror','-i',movie,'-f','null','-'],check=True)
assert check['approved_ready'] and check['motion']['ok'] and check['sync_delta_seconds']<.04
assert streams[0]['nb_frames']=='960'

