"""Join the 15 opening beats, labelled only for comparison."""
from pathlib import Path
import json,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
dest=base.parents[1]/'runs/fifteen'
refs=json.loads((base.parents[1]/'research/watchlist.json').read_text())['accounts']
font=ImageFont.truetype(str(Path.home()/'Library/Fonts/Inter-Bold.otf'),24)
with tempfile.TemporaryDirectory() as tmp:
 listing=[]
 for i,r in enumerate(refs,1):
  src=base/'output'/f'{i:02d}'
  edit=json.loads((src/'edit.json').read_text())
  sec=edit['times'][1]
  img=Image.new('RGBA',(720,110))
  pen=ImageDraw.Draw(img)
  name=f'{i:02d}     /     @{r["handle"]}'
  pen.rounded_rectangle((335-pen.textlength(name,font)/2,22,385+pen.textlength(name,font)/2,77),26,fill='#111017ed')
  pen.text((360,49),name,font=font,fill='#ffe69a',anchor='mm')
  label=Path(tmp)/'label.png';img.save(label)
  file=Path(tmp)/f'{i}.mp4'
  subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-i',str(src/'final.mp4'),'-i',str(label),'-filter_complex_threads','1','-filter_complex',f'[0:v]scale=720:1280[v];[v][1:v]overlay=0:10[film];[0:a]afade=t=out:st={sec-.08}:d=0.08[a]','-map','[film]','-map','[a]','-t',str(sec),'-c:v','h264_videotoolbox','-b:v','4M','-pix_fmt','yuv420p','-c:a','aac','-ar','48000',str(file)],check=True)
  listing.append("file '"+str(file)+"'")
 f=Path(tmp)/'list.txt';f.write_text('\n'.join(listing))
 subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(f),'-c','copy','-movflags','+faststart',str(dest/'openings.mp4')],check=True)

