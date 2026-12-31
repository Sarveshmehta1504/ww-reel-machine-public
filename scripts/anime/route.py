"""Render or review an original anime short locally. No account or network needed."""
from pathlib import Path
import subprocess as sp
import json, sys, shutil, time
import numpy as np
import cv2 as cv
from film import BASE,CUTS,render,W,H,FPS,art
movie=BASE/'Sun-Relay.mp4'
frames=45*FPS
times=[(row[0]+end)*.5 for row,end in zip(CUTS,[c[0] for c in CUTS[1:]]+[45])]
def doctor():
    for x in ['ffmpeg','ffprobe']:
        if not shutil.which(x):raise SystemExit('Missing '+x)
    for x in ['run','road','city']+[c[1] for c in CUTS if len(c)>3]+[f'bike{i}' for i in range(13)]+['mask'+k for k in ['start1','start3','bridge2','end0','end3']]:
        art(x)
    assert (BASE/'mix.wav').exists()
    assert all(render(t).shape==(H,W,3) for t in times)
    print('18 shots ready with cached cels and stereo mix')
def encode():
    pending=movie.with_suffix('.temp.mp4')
    command=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(BASE/'mix.wav'),'-c:v','libx264','-threads','4','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-af','loudnorm=I=-14:LRA=9:TP=-1.5','-ar','48000','-movflags','+faststart',str(pending)]
    start=time.time()
    with sp.Popen(command,stdin=sp.PIPE) as proc:
        for frame in range(frames):
            if frame%48==0:print(frame,'/',frames,round(time.time()-start,2),'seconds elapsed',flush=True)
            image=render(frame/FPS)
            proc.stdin.write(memoryview(image))
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Encoding failed')
    pending.replace(movie)
def proof(samples):
    out=BASE/'proof'
    out.mkdir(exist_ok=True)
    imgs=[]
    for t in samples:
        im=render(t)
        cv.imwrite(str(out/f'{t:.3f}.jpg'),im,[cv.IMWRITE_JPEG_QUALITY,94])
        imgs.append(cv.resize(im,(189,336),interpolation=cv.INTER_AREA))
    if len(imgs)==18:cv.imwrite(str(BASE/'shots.jpg'),np.vstack([np.hstack(imgs[i:i+6]) for i in range(0,18,6)]))
def check():
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-print_format','json','-show_streams',str(movie)]))
    v,a=probe['streams']
    cap=cv.VideoCapture(str(movie))
    count=0
    motion=[]
    prev=None
    selected=[]
    while True:
        ok,im=cap.read()
        if not ok:break
        if count in [round(t*FPS) for t in times]:selected.append(cv.resize(im,(189,336),interpolation=cv.INTER_AREA))
        reduced=cv.resize(im,(90,160),interpolation=cv.INTER_AREA)
        if prev is not None:motion.append(float(cv.absdiff(prev,reduced).mean()))
        prev=reduced
        count+=1
    cap.release()
    stats={'frames':count,'duration':float(v['duration']),'size':[v['width'],v['height']],'fps':v['avg_frame_rate'],'video':v['codec_name'],'audio':a['codec_name'],'audio_seconds':float(a['duration']),'channels':a['channels'],'identical_neighbors':motion.count(0),'cuts':len(selected)}
    stats['pass']=bool(count==frames and stats['duration']==45 and abs(stats['audio_seconds']-45)<.05 and stats['size']==[W,H] and stats['fps']=='24/1' and stats['audio']=='aac' and stats['video']=='h264' and stats['channels']==2 and len(selected)==18 and motion.count(0)<4)
    (BASE/'checks.json').write_text(json.dumps(stats,indent=2))
    print(stats)
    if not stats['pass']:raise SystemExit(1)
    cv.imwrite(str(BASE/'shots.jpg'),np.vstack([np.hstack(selected[i:i+6]) for i in range(0,18,6)]))
    root=BASE.parents[1]
    if (root/'reelmachine/quality.py').is_file():
        sys.path.insert(0,str(root))
        from reelmachine.quality import run_gate
        from reelmachine.config import load_settings
        report=run_gate(movie,load_settings(),{})
        (BASE/'quality.json').write_text(json.dumps(report,indent=2))
        if not report['pass']:raise SystemExit(report['failed'])
    print(movie)
if __name__=='__main__':
    op=sys.argv[1]
    if op=='render':encode();check()
    elif op=='doctor':doctor()
    elif op=='check':check()
    elif op=='proof':proof(list(map(float,sys.argv[2:])) or times)
    elif op=='viewer':
        from studio import build
        build()
    else:raise SystemExit('Expected doctor, proof, render, check or viewer')
