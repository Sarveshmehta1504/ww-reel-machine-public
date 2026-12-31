from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from edit import cuts
shots=[(92,'The invitation',.512,.436),(288,'Mira, age eight',.476,.471),(408,'Papa in 2007',.585,.413),(712,'Mira, today',.51,.512),(849,'Papa, today',.498,.46),(994,'The portrait',.513,.47)]
root=Path('/System/Library/Fonts/Supplemental')
def font(name,size):return ImageFont.truetype(str(root/name),size)
canvas=Image.new('RGB',(1920,1790),'#0d181b');d=ImageDraw.Draw(canvas)
d.text((66,38),'One More',font=font('Baskerville.ttc',83),fill='#fff4e4')
d.text((70,151),'T H E   R E D   P E N C I L     /     C H A R A C T E R   S T U D Y',font=font('Arial Bold.ttf',19),fill='#edc787')
d.text((1845,120),'FIRST CUT     /     FINAL PERFORMANCE',font=font('DIN Condensed Bold.ttf',36),anchor='ra',fill='#b4c0c2')
for i,(f,name,x,y) in enumerate(shots):
 X=63+911*(i%2);Y=231+510*(i//2)
 d.text((X,Y),name,font=font('Baskerville.ttc',39),fill='#ffebcc')
 d.text((X+828,Y+31),f'{(f-1)/24:.2f} s',anchor='ra',font=font('Arial.ttf',21),fill='#9eaeb5')
 for j,path in enumerate([Path('..'),Path('.')]):
  pic=Image.open(path/'conform/clean'/('%04d.jpg'%f))
  top=max(0,min(923,round(y*1920-472)))
  pic=pic.crop((0,top,1080,top+970)).resize((411,369),Image.Resampling.LANCZOS)
  canvas.paste(pic,(X+420*j,Y+58))
  d.text((X+420*j,Y+441),['FIRST CUT','REVISED'][j],font=font('Arial Bold.ttf',17),fill=['#b4c0c2','#edc787'][j])
canvas.save('Faces.jpg',quality=96)
