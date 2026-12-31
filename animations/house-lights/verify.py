"""Validate a complete upload file. Cache the gate's grayscale samples at exactly 30 fps."""
import sys,os,json,subprocess as sp
from pathlib import Path
import numpy as np
from story import titles,lengths,episodes
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,'../..')
from reelmachine import quality,config
def qc(ep):
    path=Path('Part-%d.mp4'%ep)
    length=lengths[ep-1]
    subtitles=json.load(open('subs.json'))[ep-1]
    beats=[{'vo':hi,'cap':en.replace('|',' ')} for hi,en in episodes[ep-1]]
    if ep==1:beats.append({'vo':'आप क्या डबल बुक करते हैं?', 'cap':subtitles[-2][1]})
    if ep==2:beats.append({'vo':'आपके स्टॉक का हिसाब कौन रखता है? वेब विज़र्ड को डी एम कीजिए।','cap':' '.join(c[1] for c in subtitles[-4:-1])})
    beats[0]['title']=titles[ep-1]
    beats[0]['lines']=[['One night. Two cities.','One light. Booked twice.','Ahmedabad','Surat','Two diaries','16 booked / 12 owned','4 short','Show saved.','Profit gone.','Lock the date','Surat request','Double booking stopped'],['Returned?','Where is 08?','One tick.','All 8 back?','Change the rule','One code each','Check each light','Last scan','Backstage','Wrong case.','Case closed?','Return complete'],['Show in','New entry / Gate 3','4 in store','20 min to show','40 min away','Stage B','2 lights released','Transfer gear','Gate 3 / assigned']][ep-1]
    beats[-1]['lines']=['Web Wizard','Custom software','DM “BUILD”','@web_wizard.in']
    manifest={'beats':beats,'subtitles':subtitles,'duration_sec':length,'fps':30,'client':'web-wizard','fiction':True}
    Path(f'Script-{ep}.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=duration,codec_name,nb_frames,width,height,r_frame_rate,sample_rate,channels','-of','json',path]))['streams']
    assert streams[0]['nb_frames']==str(30*length) and streams[0]['codec_name']=='h264' and streams[1]['codec_name']=='aac'
    assert all(abs(float(s['duration'])-length)<.034 for s in streams)
    # One full decode also produces the final contact sheet.
    raw=sp.check_output(['ffmpeg','-y','-loglevel','error','-xerror','-i',path,'-map','0:v','-vf','scale=108:192','-pix_fmt','gray','-f','rawvideo','-','-map','0:v','-vf',f'fps=20/{length},scale=225:400,tile=5x4','-frames:v','1','-q:v','2',f'Shots-{ep}.jpg'])
    samples=np.frombuffer(raw,np.uint8).reshape(length*30,108*192)
    def frame(p,t):
        assert Path(p)==path
        return samples[round(30*t)]
    old=quality._gray
    try:
        quality._gray=frame
        report=quality.run_gate(path,config.load_settings(),config.load_client('web-wizard'),manifest)
        report['motion']=quality.visual_rubric(path,length)
    finally:quality._gray=old
    report['streams']=streams
    report['frame_count']=len(samples)
    report['lowest_frame_contrast']=float(samples.std(axis=1).min())
    report['av_difference']=abs(float(streams[0]['duration'])-float(streams[1]['duration']))
    report['caption_review']='Romanized Hindi includes intentional reduplication in apni apni, meaning each team’s own diary.' if ep==1 else 'Hinglish'
    Path(f'Checks-{ep}.json').write_text(json.dumps(report,indent=2))
    print(ep,report['checks']['loudness'],quality.explain(report),report['motion'],flush=True)
    assert report['approved_ready'] and report['motion']['ok']
if __name__=='__main__':
    for n in (list(map(int,sys.argv[1:])) or [1,2,3]):qc(n)

