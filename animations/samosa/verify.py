"""Verify a completed vertical export in the Web Wizard workspace."""
from pathlib import Path
import json,sys,subprocess as sp,numpy as np,os
os.chdir(Path(__file__).resolve().parent)
sys.path[:0]=['vendor/explainer/harness','vendor/character/skills/stickman/scripts','../..']
from step6_qc_verifier import verify_video_quality
from audio_kit import decode,SR
from reelmachine import config,quality
movie=Path('Web-Wizard-Samosa.mp4')
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=duration,codec_name,nb_frames,width,height,r_frame_rate,sample_rate,channels','-of','json',movie]))['streams']
sync=abs(float(info[0]['duration'])-float(info[1]['duration']))
assert info[0]['nb_frames']=='960' and info[0]['codec_name']=='h264' and info[1]['codec_name']=='aac' and sync<.04
screen=verify_video_quality(movie,32)
print(screen,flush=True)
audio=decode(movie,2)
audio_qc=dict(peak=float(abs(audio).max()),duration=len(audio)/SR,rms=float(np.mean(audio**2)**.5))
assert 31.98<audio_qc['duration']<32.05 and 0<audio_qc['peak']<1
print(audio_qc,flush=True)
# Read all 960 grayscale samples once with the gate's own scaling and format,
# avoiding one new decoder and keyframe seek per timestamp on this machine.
raw=sp.check_output(['ffmpeg','-v','error','-xerror','-i',movie,'-vf','scale=108:192','-an','-f','rawvideo','-pix_fmt','gray','-'])
frames=np.frombuffer(raw,np.uint8).reshape(960,108*192)
orig=quality._gray
def sample(path,t):
    assert Path(path)==movie
    return frames[min(959,round(30*t))]
quality._gray=sample
try:
    qc=quality.run_gate(movie,config.load_settings(),config.load_client('web-wizard'),json.loads(Path('script.json').read_text()))
    qc.update(motion=quality.visual_rubric(movie,32),audio=audio_qc,streams=info,sync_delta_seconds=sync,explainer=screen,min_frame_contrast=float(frames.std(axis=1).min()))
finally:
    quality._gray=orig
Path('final-checks.json').write_text(json.dumps(qc,indent=2))
print(qc,flush=True)
assert qc['approved_ready'] and screen['passed'] and qc['motion']['ok']

