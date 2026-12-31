from pathlib import Path
from edit import cuts
import json,os
from PIL import Image,ImageDraw,ImageFont
os.chdir(Path(__file__).resolve().parent)
notes=[
(93,'Reflections in curved glass open the story. The sound of the shutter introduces the person behind it.','The droplet contains a detailed reflection of the city. The lens reflects small light sources.'),
(20,'The silver hair and gold rims appear before we get a clear view of his eyes.','The driver has a more irregular hairline and deeper skin creases.'),
(38,'A raised palm cuts off the photographer. Mira speaks directly to him.','The gloved fingers have a cleaner silhouette against the blurred background.'),
(6,'The camera floats into a different year. Look for the sign and the stool under Mira’s feet.','The street has more atmospheric depth. The studio is deliberately small.'),
(29,'The first prize fills the frame, then lifts as Mira holds it higher.','The cup is opaque. The glass in the reference adds a layer of refracted light.'),
(43,'The camera pushes past the trophy to show how proud she is.','The eyes use a fitted surface. The reference has more varied eyelid movement.'),
(41,'She tilts her head, making the ribbons swing a beat behind her.','The reference uses the hand to punctuate a word. Here the trophy occupies both hands.'),
(87,'The younger Prakash emerges from behind the same camera. His dark hair signals the time shift.','The reference has subtler skin stretching around the mouth and eyes.'),
(108,'He smiles at a problem he thinks has no answer. His glasses catch the light when he turns.','The reference character has more movement in the brow and beard.'),
(25,'Mira stands alone on the right. The gap is about to become part of the picture.','The race begins with the space filled symmetrically. The portrait leaves the space open.'),
(29,'Follow the point of the pencil down to the glossy print.','The highlights are warmer and the paper scatters more light.'),
(93,'A close lens follows the drawing from the glasses to the arm around her shoulder.','The pencil moves as a storybook device. The drawing hand is outside the shot.'),
(97,'Mira’s invented two-person portrait fills the frame. The pencil pulls away.','The two drivers occupy separate vehicles. This pair shares a paper frame.'),
(25,'The same opening on the left reappears in the bridal portrait.','The crowd has fewer silhouettes and less depth behind the main figures.'),
(6,'A move over the photographer reveals the full wedding party.','The reference establishes the horizon and city beyond the immediate action.'),
(43,'Mira takes a moment before asking her childhood question again.','The soft fill preserves the skin detail. The eyelids use a simpler deformation than the reference.'),
(24,'The camera body takes the place of the driver’s doorway, hiding one face.','The reference character leans farther out from the frame around him.'),
(87,'He looks up as she calls his name.','His head leads the action. The reference adds more movement through the shoulders.'),
(38,'Her open hand now invites him into the photograph. Compare the gesture in shot three.','The reference hand reads against a simpler background.'),
(108,'His gaze drops toward the old camera.','The reference holds a more detailed brow and cheek movement.'),
(111,'The small shutter control hints at the answer.','The dashboard has more functional controls and reflected light.'),
(29,'Three beeps count down through a short insert.','The timer glow echoes the small light on the glass.'),
(59,'Follow the different clap rhythms and the turn of the guest in ivory.','The reference spectators have more distinct silhouettes and individual faces.'),
(34,'He enters on the left where the child had drawn him.','Foot placement and cloth follow-through are still relatively stiff.'),
(97,'Prakash and Mira exchange a glance before facing the lens.','The paired faces occupy more of the portrait frame.'),
(114,'For the first time, he asks for another picture from in front of the lens.','His smile and speech use separate shape keys. The mouth articulation is approximate.'),
(34,'Both faces settle just before the shutter fires.','The reference creates distance between the faces. The portrait closes it.'),
(93,'The flash reveals the print, with the red pencil resting nearby.','Paper catches a broad, soft highlight instead of a pinpoint reflection.'),
(123,'The camera pulls back far enough to read both pictures.','The road ends in a wide horizon. This story ends on the stillness of a desk.')]
beats=[[t,t+n//2,ref,title,why,gap] for (t,n,_,__,title),(ref,why,gap) in zip(cuts(),notes)]
assert len(beats)==29
def viewer():
 ref=Path('../../../references/r12/DhfuerFRobq.mp4')
 page=Path('screen.template').read_text().replace('/*BEATS*/',json.dumps(beats,ensure_ascii=False)).replace('/*SOURCE*/',json.dumps(str(ref) if ref.exists() else ''))
 Path('Compare.html').write_text(page)
def board():
 def font(n,z):return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+n,z)
 gold='#eec58b';cream='#fff4e4';gray='#b4c0c2'
 out=Image.new('RGB',(1792,3580),'#0d181b');d=ImageDraw.Draw(out)
 d.text((66,38),'One More',fill=cream,font=font('Baskerville.ttc',90))
 d.text((70,145),'E K   A U R      /      T H E   R E D   P E N C I L',fill=gold,font=font('Arial Bold.ttf',22))
 d.text((1720,112),'V4     /     29 SHOTS     /     50 SECONDS',font=font('DIN Condensed Bold.ttf',35),fill=gray,anchor='ra')
 d.line((70,204,1720,204),fill=gold,width=2)
 for i,(t,f,ref,title,why,gap) in enumerate(beats):
  pic=Image.open('review/%02d.jpg'%(i+1)).resize((265,472),Image.Resampling.LANCZOS)
  x=70+333*(i%5);y=244+553*(i//5)
  out.paste(pic,(x,y))
  d.text((x,y+483),f'{i+1:02d}   {title}',fill=cream,font=font('DIN Condensed Bold.ttf',27))
  d.text((x+272,y+5),f'{(t-1)/24:.1f}s',fill=gold,font=font('Arial.ttf',14))
 d.text((1420,3190),'Me + Papa',font=font('Bradley Hand Bold.ttf',44),fill=gold)
 d.text((1420,3266),'2007   /   2026',font=font('Arial Bold.ttf',24),fill=cream)
 out.save('Shot-sheet.jpg',quality=96)
if __name__=='__main__':viewer();board()
