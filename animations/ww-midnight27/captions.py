from PIL import Image,ImageFont,ImageDraw
import numpy as np
lines=[
(.1,2.34,"On the last train of 2026,"),
(2.34,4.7,"Mira tried to pack a whole year."),
(5.1,7.39,"The suitcase had other plans."),
(7.85,9.37,"There, among the scraps,"),
(9.37,11.25,"was her first drawing."),
(11.65,13.78,"She’d always wanted to fly."),
(14.1,16.29,"So she folded herself a ticket."),
(20.5,22.28,"From all of us at Web Wizard,"),
(22.28,23.52,"Happy New Year."),
(23.52,26.42,"May your dreams take flight in 2027.")]
def code(s):
 i=round(s*1000)
 return f'00:00:{i//1000:02},{i%1000:03}'
open('English.srt','w').write(''.join(f'{i+1}\n{code(a)} --> {code(b)}\n{s}\n\n' for i,(a,b,s) in enumerate(lines)))
font=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',56,index=2)
def make(s):
 a=Image.new('RGBA',(1560,110))
 d=ImageDraw.Draw(a)
 x=780-font.getlength(s)/2
 for w in s.split():
  d.text((x,56),w,font=font,anchor='lm',stroke_width=4,stroke_fill='#110e1e',fill='#ffda80' if w in ('fly.','ticket.','year.','2026,','drawing.','plans.') else 'white')
  x+=font.getlength(w+' ')
 return np.array(a)
subs=[(a,b,make(s)) for a,b,s in lines[:8]]
