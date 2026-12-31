from pathlib import Path
from run import cut,starts
import json,cv2
from PIL import ImageDraw,Image,ImageFont
template=Path('screen.template')
pairs=[
(51,'Open on the front corner of number seven.','A headlight and a rev introduce the driver before we see the grid. The reference uses twin pools of light. Here a single lamp identifies the hero car.'),
(18,'Move along the door to identify the orange car.','The racing number is the driver’s introduction. The reference uses a character card.'),
(25,'Show everyone’s position before the lights go out.','The reference puts two rivals side by side. The vertical shot stacks three cars in depth.'),
(41,'Count the lights and listen for the change of pitch.','The signal comes from the gantry instead of a starter’s hand.'),
(46,'Stay close to the exhausts through the launch.','Red light spills onto the road while the green signal recedes.'),
(49,'Let all three cars separate before the first chase.','A higher camera makes the gaps between the cars visible.'),
(50,'Skim the wet surface beside the leading wheel.','The low angle makes the neon reflections sweep past the camera.'),
(68,'Pivot at the kerb as the field flies past.','Compare how the direction of the sound changes at the pass.'),
(9,'Track the first curve from above.','A view of the actual turn takes the place of the distance graphic.'),
(27,'Ride behind the hood as the space opens on the right.','Both views let the viewer judge the space from the driver’s position.'),
(74,'Show blue and orange in the same plane.','The split is between two cars. There is no dialogue between the drivers.'),
(67,'Wait until the blue nose drops behind the orange tail.','The overhead view resolves the overtake.'),
(99,'Pick up the orange car from low on the opposite side.','City lights travel along the paint as the camera pulls forward.'),
(100,'Turn the overhead lamps into a measure of speed.','The straight uses light and shadow to mark acceleration.'),
(21,'Hold on the rival’s number.','Both opponents are identified before the last contest.'),
(76,'Keep the narrowing gap visible.','The second car fills more of the vertical frame as the gap closes.'),
(49,'Cut down to the front wheel on the bridge.','The reference films between two wheels. The orange fender frames a single spinning rim.'),
(79,'Tuck the lens in behind number seven.','Watch the lane marks and the changing distance between the two spoilers.'),
(112,'Face the two cars as they approach the braking zone.','The cars almost line up in the lens. The next angle pulls them apart.'),
(113,'Look for the stronger red lights under braking.','The decision is heard on the radio and seen on the car.'),
(60,'Show the price of braking early.','A sudden loss of distance and a pause in the score signal doubt.'),
(67,'Follow eleven from the apex to the outside wall.','The high angle keeps both racing lines visible.'),
(74,'Let the outside car lose speed.','Number seven stays tight on the inside and accelerates sooner.'),
(51,'Follow the cars head on until their noses align.','The lead changes in a shared frame.'),
(50,'Ride beside seven during the sprint.','The radio goes quiet so the engine carries the last straight.'),
(25,'Watch eleven draw level again.','A rising camera makes the changing gap legible.'),
(101,'Read the noses against the checker stripe.','The picture slows so the winning margin is visible. Use frame stepping at 44 seconds.'),
(57,'Let the spectators answer the engines.','The grandstand is a wide crowd with simpler faces and a shared cheer.'),
(123,'Follow seven alone under the title.','The original ends wide. Here the final portrait belongs to the winning car.')]
beats=[(a+1,1+(a+b)//2,t,title,idea,gap) for a,b,(_,title),(t,idea,gap) in zip(starts,starts[1:],cut,pairs)]
def viewer():
 src=Path('../../references/r12/DhfuerFRobq.mp4')
 page=template.read_text().replace('/*BEATS*/',json.dumps(beats,ensure_ascii=False)).replace('/*SOURCE*/',json.dumps(str(src) if src.is_file() else ''))
 Path('Compare.html').write_text(page)
def sheet():
 from finish import din,ivory,orange,label,bold,logo
 page=Image.new('RGBA',(1650,3300),'#081019')
 label(page,(62,90),'LAST TURN',din(95),ivory,'lm')
 label(page,(1584,78),'MONSOON GP     /     MUMBAI     +     48 SEC',bold(23),orange,'rm')
 ImageDraw.Draw(page).line((64,149,1585,149),fill=orange,width=3)
 for j,(a,f,t,name,_,__) in enumerate(beats):
  pic=Image.open('review/%02d.jpg'%j).resize((276,491),Image.Resampling.LANCZOS)
  x=63+307*(j%5);y=185+519*(j//5)
  page.paste(pic,(x,y));label(page,(x,y+495),('%02d   '%(j+1))+name,din(22),ivory,'lt')
 logo_card=Image.new('RGBA',(276,490));logo(logo_card,203,236);page.alpha_composite(logo_card,(1291,2780))
 page.convert('RGB').save('Shot-sheet.jpg',quality=95)
if __name__=='__main__':
 viewer()
 if Path('review/28.jpg').exists():sheet()
