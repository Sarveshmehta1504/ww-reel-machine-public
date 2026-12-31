from pathlib import Path
import json
from lines import lines
def sections():
 for i,(a,b) in enumerate([(0,2),(2,8),(8,12),(12,18),(18,20)]):
  d=json.load(open(f'sound/voice{i}.json'))
  txt=''.join(d['characters'])
  for j in range(a,b):
   start,end,l,eng=lines[j];t=txt.index(l);z=t+len(l)-1
   aa=d["character_start_times_seconds"];bb=d['character_end_times_seconds']
   left=0 if j==a else (bb[t-3]+aa[t])*.5
   right=bb[-1] if j==b-1 else (bb[z]+aa[z+3])*.5
   yield (j,i,start,end,left,right,aa[t],bb[z])
if __name__=='__main__':
 for j,i,a,b,l,r,x,y in sections():print(j,round(b-a,2),l,r,round(r-l,3),x,y)
