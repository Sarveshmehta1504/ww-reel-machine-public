# New duration in frames, original scene, first frame, shot
edit=[
(26,'V',1,'Prakash Optical'),(34,'V',53,'The photographer'),(60,'W',1,'Stop'),
(57,'M',1,'The shop'),(47,'M',58,'First place'),(50,'M',105,'A wish'),(47,'M',155,'One together?'),(59,'M',202,'His laugh'),(47,'M',261,'Who will take it?'),(53,'M',308,'Next time'),
(30,'D',1,'The pencil'),(62,'D',31,'Glasses and a grin'),(52,'D',93,'An improvised portrait'),
(26,'V',27,'Nineteen years later'),(37,'V',89,'The courtyard'),(40,'V',126,'My turn'),(36,'W',61,'Hidden again'),
(29,'V',166,'Papa?'),(34,'V',195,'Come here'),(33,'V',229,'The smile'),(36,'W',97,'A plan'),(16,'V',262,'The timer'),
(25,'V',278,'The cheer'),(33,'V',303,'He steps in'),(30,'V',336,'Shoulder to shoulder'),(45,'W',133,'One more'),(19,'V',366,'Together'),
(52,'D',145,'The new print'),(0,'D',197,'No pencil needed')]
edit[-1]=(1200-sum(q[0] for q in edit),*edit[-1][1:])
def cuts():
 t=1
 for n,src,first,title in edit:
  yield t,n,src,first,title
  t+=n
if __name__=='__main__':
 for t,n,src,first,title in cuts():print(round((t-1)/24,2),n,src,first,title)
