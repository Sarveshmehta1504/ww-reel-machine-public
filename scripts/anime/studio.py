"""Build offline player, storyboard, OpenToonz exposure timings and handoff list."""
import json,subprocess,shutil,csv
from pathlib import Path
from PIL import Image
from film import BASE,CUTS,FPS
def build():
    board=BASE/'boards/Sun-Relay.storyboarder'
    if (BASE.parents[1]/'tools/creative_stack/Storyboarder/src/js/models/scene.js').exists():
        subprocess.run(['node','boards.cjs'],cwd=BASE,check=True)
    shots=json.loads(board.read_text())['boards']
    thumbs=BASE/'thumbs'
    thumbs.mkdir(exist_ok=True)
    with (BASE/'exposures.csv').open('w',newline='') as file:
        w=csv.writer(file)
        w.writerow(['Shot','Action','First frame (1 based)','Last frame','Source'])
        for i,(shot,cut) in enumerate(zip(shots,CUTS,strict=True)):
            t=(shot['time']+shot['duration']/2)/1000
            src=BASE/'proof'/f'{t:.3f}.jpg'
            if not src.is_file():raise RuntimeError('Run R14 proof before viewer')
            w.writerow([shot['uid'],shot['action'],int(shot['time']*FPS/1000)+1,int((shot['time']+shot['duration'])*FPS/1000),cut[1]])
            image=Image.open(src)
            image.resize((900,1600),Image.Resampling.LANCZOS).save(board.parent/'images'/shot['layers']['reference']['url'])
            image.resize((243,432),Image.Resampling.LANCZOS).save(thumbs/f'{i}.jpg',quality=90)
            image.resize((162,288)).save(board.parent/'images'/shot['url'].replace('.png','-thumbnail.png'))
    html=(BASE/'studio.html').read_text().replace('__CUTS__',json.dumps(CUTS))
    (BASE/'Sun-Relay.html').write_text(html)
    print(BASE/'Sun-Relay.html')
if __name__=='__main__':build()
