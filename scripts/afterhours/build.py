"""Build all cached takes, verify each mux and retain a reproducible audit."""
from voice import *
import json,time
from reelmachine import quality
from reelmachine.config import load_settings
from PIL import Image
def run(*args):subprocess.run(args,cwd=here,check=True)
def verify(path):
    vid=path/'final.mp4'
    # These are comedy shorts. Use the renderer-specific short form range.
    report=quality.run_gate(vid,load_settings(),dict(min_duration_sec=10,max_duration_sec=55,end_card_sec=0))
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(vid)]))['streams']
    diff=abs(float(streams[0]['duration'])-float(streams[1]['duration']))
    report['checks']['av_duration']={'ok':diff<.1,'detail':round(diff,4)}
    if diff>=.1:report['failed'].append('av_duration')
    if report['failed']==['loudness']:
        quality.fix_loudness(vid,path/'adjusted.mp4')
        os.replace(path/'adjusted.mp4',vid)
        report=quality.run_gate(vid,load_settings(),dict(min_duration_sec=10,max_duration_sec=55,end_card_sec=0))
    report['approved_ready']=report['pass']=not report['failed']
    (path/'check.json').write_text(json.dumps(report,indent=2))
    print(path.name,quality.explain(report),flush=True)
if __name__=='__main__':
    for i,title,lines,text,path,mp3 in read():
        if sys.argv[1:] and str(i) not in sys.argv:continue
        if os.getenv('WAIT_TAKES'):
            until=time.time()+600
            while not mp3.exists() and time.time()<until:time.sleep(4)
        if not mp3.exists():print('Awaiting ElevenLabs take',i); continue
        if not (path/'edit.json').exists() or json.loads((path/'edit.json').read_text())['voice']!=mp3.name:
            run(sys.executable,'audio.py',str(i))
        if not (path/'final.mp4').exists() or (path/'edit.json').stat().st_mtime>(path/'final.mp4').stat().st_mtime:
            run('node','render.cjs',str(i))
        verify(path)
