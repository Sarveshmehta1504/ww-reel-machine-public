"""Prepare conventional interchange files without invoking any cloud service."""
import json, shutil, sys, subprocess, tempfile
from pathlib import Path
from PIL import Image,ImageOps
import cv2
from film import CUTS,BASE, FPS
stack=BASE.parents[1]/'tools/creative_stack'
out=BASE/'handoff'
def xdts():
    level=out/'OpenToonz'
    level.mkdir(parents=True,exist_ok=True)
    frames=[]
    for i,(t,*_) in enumerate(CUTS):
        source=BASE/'boards/images'/f'board-{i+1}-SUN{i+1:02d}-reference.png'
        target=level/f'Sun.{i+1:04d}.png'
        Image.open(source).resize((450,800),Image.Resampling.LANCZOS).save(target)
        frames.append(dict(frame=round(t*FPS),data=[dict(id=0,values=[str(i+1)])]))
    duration=45*FPS
    frames.append(dict(frame=duration,data=[dict(id=0,values=['SYMBOL_NULL_CELL'])]))
    table=dict(duration=duration,name='Sun Relay',timeTableHeaders=[dict(fieldId=0,names=['Sun'])],
               fields=[dict(fieldId=0,tracks=[dict(trackNo=0,frames=frames)])])
    data=dict(version=5,header=dict(scene='Sun Relay',cut='01'),timeTables=[table])
    (level/'Sun-Relay.xdts').write_text('exchangeDigitalTimeSheet Save Data\n'+json.dumps(data,indent=2))
    print('XDTS',len(frames)-1,'exposures across',duration,'frames')

def gpu():
    sys.path.insert(0,str(stack/'AniDoc'))
    from process_video_to_14frames import process_videos_and_images
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(['ffmpeg','-loglevel','error','-y','-ss','6.25','-i',str(BASE/'Sun-Relay.mp4'),'-an','-t','3.25','-vf','scale=432:768',folder+'/ignition.mp4'],check=True)
        shutil.copy(BASE/'cels/start1.png',folder+'/portrait.png')
        process_videos_and_images(folder,str(out/'AniDoc'))
    clip=cv2.VideoCapture(str(out/'AniDoc/ignition.mp4'))
    assert int(clip.get(cv2.CAP_PROP_FRAME_COUNT))==14
    clip.release()
    pairs=out/'ToonCrafter'
    pairs.mkdir(exist_ok=True)
    for f,i in [(1,0),(3,8)]:
        im=Image.open(BASE/f'cels/bike{i}.png')
        ImageOps.pad(im,(512,320),color='white').save(pairs/f'ignition_frame{f}.png')
    prompt='The black-haired courier in a striped red leather jacket leans forward on the red motorcycle, side profile, wind blows through her short hair, traditional cel animation.'
    (pairs/'prompts.txt').write_text(prompt+'\n')
    shutil.copy(BASE/'proof/10.375.jpg',out/'headlight.jpg')
    (out/'motion.txt').write_text('Low tracking shot of a red motorcycle speeding down a rain-swept coastal road. Spray from the tires catches the yellow headlight. The courier banks into the bend. Hand-inked anime cels.\n')
    print('AniDoc 14-frame clip, ToonCrafter key pair, FramePack and LTX starting shot prepared')
if __name__=='__main__':xdts();gpu()
