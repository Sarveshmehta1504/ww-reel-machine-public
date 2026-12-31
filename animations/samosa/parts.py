from pathlib import Path
import subprocess as sp,json
Path('parts').mkdir(exist_ok=True)
clips=['01-Missed-Call','02-WhatsApp-Setup','03-Order']
bounds=[0,357,517,960]
for i,name in enumerate(clips):
    a,b=bounds[i:i+2]
    pre=4 if a else 0
    post=4 if i<2 else 0
    duration=(b-a)/30
    dst='parts/'+name+'.mp4'
    vf=f'trim=start_frame={pre}:end_frame={b-a-post},setpts=PTS-STARTPTS,tpad=start={pre}:stop={post}:start_mode=clone:stop_mode=clone'
    af=f'atrim=duration={duration},asetpts=PTS-STARTPTS,afade=t=in:d=0.018,afade=t=out:st={duration-.04}:d=.04'.replace('d=.04','d=0.04')
    sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-ss',str(a/30),'-t',str(duration),'-i','Web-Wizard-Samosa.mp4','-vf',vf,'-af',af,'-c:v','h264_videotoolbox','-b:v','10M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',dst],check=True)
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=duration,codec_name,nb_frames,width,height','-of','json',dst]))['streams']
    print(dst,streams,flush=True)
    assert int(streams[0]['nb_frames'])==b-a and abs(float(streams[1]['duration'])-duration)<.04
