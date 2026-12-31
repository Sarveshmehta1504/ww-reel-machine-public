"""Re-cut the local ElevenLabs masters, never send text to an alternate TTS engine."""
from pathlib import Path
import json,shutil,numpy as np,subprocess,math
base=Path(__file__).resolve().parent
out=base/'output';out.mkdir(exist_ok=True)
# Pace, pause before reveal, musical colour, reference and camera direction.
specs=[
(1,.49,0,'Kitchen sitcom','A padlock, two flatmates and one long look. Hold a wide two-shot after the coffee cut.'),
(.94,.35,1,'Night shift','Faceted developer under a boom mic. Float a brass assistant across the reverse angle.'),
(1.1,.35,2,'Last bus','Ink outlines, moving cel backgrounds, a POV ticket flip and a duplicate outside.'),
(.94,.62,3,'Lane eleven','Stadium crowd, racing bibs, torn paper and a ground-level lace insert.'),
(.88,.62,2,'Down','Lift console and phone inserts with a graphic-novel reaction. Freeze the choice, keep the light moving.'),
(1.12,.18,4,'Rush hour','Daylight clay kitchen, recipe bot, over-the-counter shot and rapid order demonstration.'),
(.89,.58,3,'The orchard','White-edged paper figures. Track the fruit into the soil and change seasons.'),
(1.03,.44,0,'Half day','Office caricatures, a swivel to an empty office, clock cutaway and reverse on the boss.'),
(.86,.7,1,'Tomorrow','Travel from a date dial into a flat schoolyard, then split the two generations.'),
(.95,.52,2,'The envelope','Wedding close-ups, flashback and an unanswered call.'),
(1.12,.31,4,'On credit','Street kiosk and hand-drawn ledger. Move three cups away before the answer.'),
(1.08,.28,1,'Calendar zero','Hard-cut between a pixel-faced assistant, a faceted engineer and the calendar.'),
(.9,.9,2,'The beacon','Snowfield in depth. Move from a distant light to a torch, a ridge and a mirror.'),
(1.02,.53,0,'A little box','Romantic staging and tight reaction shots give way to a floor-level ensemble gag.'),
(.91,.4,4,'Return policy','A tiny tea shop. Build a wall of cups, flip one to expose the mark, pause for a vote.')]
def ff(*args,data=None):
 return subprocess.run(['ffmpeg','-v','error','-y',*map(str,args)],input=data,capture_output=True,check=True).stdout
sr=24000
for i,(speed,hold,style,title,note) in enumerate(specs,1):
 key=f'{i:02}';src=base/'input'/key;dest=out/key;dest.mkdir(exist_ok=True)
 if not (src/'edit.json').exists():
  old=base.parents[1]/'runs/afterhours'/key;src.mkdir(parents=True,exist_ok=True)
  shutil.copy(old/'edit.json',src)
  shutil.copy(old/json.loads((src/'edit.json').read_text())['voice'],src)
 a=json.loads((src/'edit.json').read_text())
 rate=['-ar',sr,'-ac',1,'-f','f32le']
 raw=np.frombuffer(ff('-i',src/a['voice'],*rate,'-'),np.float32)
 y=np.frombuffer(ff(*rate,'-i','-','-af',f'atempo={speed}',*rate,'-',data=raw.tobytes()),np.float32)
 t=np.array(a['times'])/speed
 # Find a nearby quiet point for the held reaction.
 k=round(t[6]*sr)
 k=min(range(k-3400,k+3400,120),key=lambda n:np.mean(y[n-200:n+200]**2)+.00001*abs(n-k)/3400)
 t[6]=k/sr+hold
 y=np.r_[y[:k],np.zeros(round(sr*hold)),y[k:],np.zeros(round(sr*(.47+hold*.7)))]
 frames=math.ceil(len(y)*24/sr);y=np.pad(y,(0,frames*1000-len(y)))
 env=np.sqrt((y.reshape(-1,1000)**2).mean(axis=1))
 bed=np.zeros_like(y);rng=np.random.default_rng(i)
 def tone(at,hz,d,vol,noisy=False,slide=0):
  start=max(0,int(at*sr));s=bed[start:start+int(d*sr)]
  u=np.arange(len(s))/sr
  ph=2*np.pi*(hz*u+slide*u*u)
  wave=rng.normal(0,.42,len(u)) if noisy else np.sin(ph)+.19*np.sin(ph*2.004)
  s+=wave*vol*np.exp(-4*u/d)*np.minimum(u*210,1)
 bpm=[86,103,69,96,128][style]+i%4*3
 step=60/bpm
 for n,at in enumerate(np.arange(0,len(y)/sr,step)):
  bass=[98,110,73.42,130.8,123.47][style]*2**(([0,-5,3,-2] if style==2 else [0,5,-3,7])[(n//4)%4]/12)
  tone(at,bass,step*2.1,.028 if style!=2 else .049)
  if style!=2:
   tone(at+.5*step,bass*2**([12,16,19,24,26][(n+i)%5]/12),.43,.013)
   if style in [1,4]:tone(at,60,.2,.065,slide=-56);tone(at+.5*step,0,.09,.026,True)
  else:tone(at,bass*1.498,3,.016)
 for j,at in enumerate(t):
  if style in [1,4]:tone(at,690+j*17,.162,.034);tone(at+.09,1050,.16,.023)
  if style==3:tone(at,0,.28,.06,True)
  if style==2:tone(at,89,.77,.077,slide=-25)
  if i in [1,14,8] and j==6:
   for h in [377,560,832,1200]:tone(at,h,.4,.047)
 if i==13:bed+=rng.normal(0,.004,len(y))
 mix=y*.123/max(.001,np.mean(y*y)**.5)+bed*np.clip((len(y)-np.arange(len(y)))/11000,0,1)
 ff(*rate,'-i','-','-af','loudnorm=I=-16:TP=-2:LRA=9','-ar',48000,dest/'mix.wav',data=mix.astype('f').tobytes())
 a.update(title=title,note=note,times=t.round(3).tolist(),env=env.round(4).tolist(),frames=frames,d=frames/24)
 (dest/'edit.json').write_text(json.dumps(a,ensure_ascii=False))
 print(key,title,frames)
