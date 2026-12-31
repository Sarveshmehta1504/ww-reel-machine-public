from pathlib import Path
import json,os
from PIL import Image,ImageDraw,ImageFont
from story import beats
os.chdir(Path(__file__).resolve().parent)
ref=Path('../../references/r12/DhfuerFRobq.mp4')
if not Path('One-More.mp4').is_file():raise SystemExit('Render the movie first')
def create():
 page=Path('screen.template').read_text()
 page=page.replace('/*BEATS*/',json.dumps(beats,ensure_ascii=False)).replace('/*SOURCE*/',json.dumps(str(ref) if ref.is_file() else ''))
 Path('Compare.html').write_text(page)
def board():
 root='/System/Library/Fonts/Supplemental/'
 def ft(n,z):return ImageFont.truetype(root+n,z)
 gold='#eeca8b';cream='#fff4dd';fg='#b4c0c2'
 p=Image.new('RGB',(1728,2340),'#0b1519');d=ImageDraw.Draw(p)
 d.text((77,47),'One More',font=ft('Baskerville.ttc',103),fill=cream)
 d.text((81,182),'E K   A U R      /      A   W E D D I N G   S T O R Y',font=ft('Arial Bold.ttf',22),fill=gold)
 d.text((1647,136),'13 SHOTS     /     16 SECONDS',font=ft('DIN Condensed Bold.ttf',35),fill=fg,anchor='ra')
 d.line((80,255,1648,255),fill='#806244',width=2)
 for i,(a,f,t,n,desc,_) in enumerate(beats):
  j=i%5;k=i//5;x=80+317*j;y=302+660*k
  pic=Image.open('review/%02d.jpg'%(i+1)).resize((297,528),Image.Resampling.LANCZOS)
  p.paste(pic,(x,y))
  d.text((x,y+550),f'{i+1:02d}   {n}',font=ft('DIN Condensed Bold.ttf',32),fill=cream)
  d.text((x,y+594),f'F {f:03d}     /     {(f-1)/24:.2f} s',font=ft('Arial.ttf',19),fill=fg)
 d.text((1124,1745),'300 weddings.',font=ft('Baskerville.ttc',64),fill=gold)
 d.text((1124,1824),'One photo',font=ft('Baskerville.ttc',64),fill=cream)
 d.text((1124,1901),'with Papa.',font=ft('Baskerville.ttc',64),fill=cream)
 d.text((1126,2085),'P R A K A S H    P H O T O    W O R K S',font=ft('Arial Bold.ttf',18),fill=gold)
 p.save('Shot-sheet.jpg',quality=96)
create();board()
