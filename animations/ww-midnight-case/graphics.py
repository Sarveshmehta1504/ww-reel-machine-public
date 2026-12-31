from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
P=Path('assets/tex')
def start(size,col):
 global d,im
 im=Image.new('RGB',size,col);d=ImageDraw.Draw(im)
def label(x,y,t,sz,c='#161c27',bold=True):
 f=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+('Arial Bold' if bold else 'Arial')+'.ttf',sz)
 d.text((x,y),t,anchor='mm',fill=c,font=f)
def save(n):im.save(P/(n+'.png'))
start((1400,900),'#935831')
for x,t,y in [(253,'MISSING',455),(715,'NOTICE',369),(1157,'WANTED',511)]:
 d.rectangle((x-201,y-331,x+201,y+331),fill='#f6e5bf')
 label(x,y-233,t,64,'#932119');d.ellipse((x-13,y-319,x+13,y-293),fill='#c72d2c')
 if x==253:
  label(x,y-85,'4,000',111);label(x,y+26,'CUSTOMERS',51);label(x,y+199,'LAST SEEN ONLINE',35)
 else:
  for i in range(16):d.rectangle((x-145,y-140+i*26,x+137-(i%4)*17,y-135+i*26),fill='#715243')
save('cases')
start((550,175),'#f5e4bd');label(275,89,'ADS MANAGER',59);save('manager')
for n in ['sale','wait','book','done']:
 start((650,1340),'#fff7e9')
 d.rectangle((0,0,650,152),fill='#103d39')
 label(325,86,'MEHTA LIVING',62,'white')
 if n!='wait':
  label(325,287,'The Sunday Sofa',65)
  label(325,386,'Handmade in Jaipur',36,'#825134',False)
  for x in (101,530):d.rectangle((x,840,x+25,914),fill='#321b0e')
  for x in (93,327):
   d.rounded_rectangle((x,520,x+231,801),38,fill='#9a361e')
   d.rounded_rectangle((x,535,x+221,765),32,fill='#c64d32')
   d.rounded_rectangle((x,732,x+231,831),30,fill='#e87c55')
  for x in (32,525):d.rounded_rectangle((x,653,x+94,861),30,fill='#a0321f')
  d.rectangle((94,825,556,874),fill='#a0321f')
  label(325,994,'Rs. 18,500',62)
  d.rounded_rectangle((44,1098,606,1240),36,fill='#0c634d')
  label(325,1167,dict(sale='SHOP NOW',book='BOOK SOFA',done='ORDER #27')[n],62,'white')
 else:label(325,822,'Loading...',57)
 save(n)
for n,rows in [('audit',[('Homepage video','24 MB'),('Starts automatically','YES'),('First screen','WAITING')]),('repair',[('Product photo','98 KB'),('Video','ON PLAY'),('First screen','READY')]),('track',[('Ad clicks','2'),('Unique users','1'),('Page views','0')])]:
 start((1440,900),'#f8f6ed');d.rectangle((0,0,1440,182),fill='#123a44')
 label(720,93,'AD REPORT' if n=='track' else 'MOBILE PAGE TEST',78,'white')
 for i,(l,r) in enumerate(rows):
  y=307+i*209
  label(399,y,l,58);label(1100,y,r,69,'#b92a1c' if n!='repair' else '#137458')
  d.line((100,y+102,1340,y+102),fill='#a4adaf',width=3)
 save(n)
