"""Package only generated films and an explicit allowlist of source files."""
import json,zipfile,shutil,subprocess,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
root=base.parents[1]
deliver=root/'runs/fifteen'
deliver.mkdir(parents=True,exist_ok=True)
refs=json.loads((root/'research/watchlist.json').read_text())['accounts']
ids='DgwBx20PW6Q Dfmp-V4hDF1 Dg3ev3utCD5 Dg4XDBON4hd Df-JfjhNdm4 Dg5EqpSwauS DgO9cqhzb3e Dgwur_As5wL DgcnEhApuy- Dg2ozHMN3n- Dgwm3DLTNQg DfH96xeqX-9 Dgch5IpzxWh DgLSXazqi2- DgSpCbZzqoi'.split()
looks=['Roommate comedy','Low-poly studio','Night bus · cel animation','Sports poster','Noir thriller','Clay kitchen','Paper cutouts','Office comedy','Flat time travel','Wedding drama','Illustrated ledger','Faceted workspace','Mountain cinema','Romantic comedy','Tea-shop cartoon']
picks=[3.57,4.2,1.1,1.4,1.1,4.3,1,1.52,1.6,1,1,2,1.07,1.53,2.98]
outcomes=[];html=[];photos=Image.new('RGB',(1200,1392),'#131419')
font=ImageFont.truetype(str(Path.home()/'Library/Fonts/Inter-Bold.otf'),17)
draw=ImageDraw.Draw(photos)
for i,(ref,code,look,pick) in enumerate(zip(refs,ids,looks,picks,strict=True),1):
 key=f'{i:02d}'; path=base/'output'/key; handle=ref['handle']
 q=json.loads((path/'qc.json').read_text())
 if not q['pass'] or (path/'qc.json').stat().st_mtime<(path/'final.mp4').stat().st_mtime:raise ValueError(key)
 d=json.loads((path/'edit.json').read_text())
 old=root/'runs/afterhours'/key
 voice=base/'input'/key/d['voice']
 assert voice.read_bytes()==(old/d['voice']).read_bytes()
 name=key+'_'+handle.replace('.','_')
 folder=deliver/name;folder.mkdir(exist_ok=True)
 for f in ['final.mp4','shots.jpg','qc.json']:shutil.copyfile(path/f,folder/f)
 subprocess.run(['ffmpeg','-y','-v','error','-ss',str(pick),'-threads','1','-i',str(path/'final.mp4'),'-frames:v','1','-vf','scale=540:960','-q:v','2',str(folder/'poster.jpg')],check=True)
 art=Image.open(folder/'poster.jpg').resize((234,416),Image.Resampling.LANCZOS)
 x=240*((i-1)%5);y=464*((i-1)//5)
 photos.paste(art,(x+3,y+2));draw.text((x+10,y+429),key+'   '+handle,font=font,fill='white')
 refurl='https://www.instagram.com/'+handle+'/reel/'+code+'/'
 medium='3D' if i in [1,2,6,8,12,13,14] else '2D'
 outcomes.append(dict(title=d['title'],reference=refurl,medium=medium,look=look,film=name+'/final.mp4',seconds=q['duration_sec'],frames=d['frames'],voice='ElevenLabs · Ayush M',verified=q['pass'],direction=d['note']))
 html.append(f"""<article data-type="{medium}"><div class="player"><video controls preload="none" playsinline poster="{name}/poster.jpg" src="{name}/final.mp4"></video></div>
 <div class="meta"><em>{key} &nbsp; {medium} &nbsp; / &nbsp; {q['duration_sec']:.1f}s</em><h2>{d['title']}</h2>
 <span>{look}</span><p>{d['note']}</p></div>
 <div class="actions"><a href="{name}/final.mp4">MP4 ↗</a> <a href="{name}/shots.jpg">7 shots</a></div>
 <a class="ref" href="{refurl}">@{handle} ↗</a></article>""")
photos.save(deliver/'preview.jpg',quality=95)
(deliver/'films.json').write_text(json.dumps(outcomes,ensure_ascii=False,indent=2))
(deliver/'index.html').write_text("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Fifteen • Short films</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:1520px;padding:4vw;background:#111113;color:#eeeae0;font:16px/1.45 -apple-system,BlinkMacSystemFont,Arial,sans-serif}header{display:flex;align-items:end;justify-content:space-between;gap:30px;border-bottom:1px solid #696660;padding-bottom:30px}h1,h2{letter-spacing:-.055em;line-height:.97;margin:0}h1{font-size:clamp(55px,10vw,148px)}header p{max-width:456px;color:#c9c7bf;margin:0}em,span,nav{font:600 12px/1.35 monospace;letter-spacing:.03em;text-transform:uppercase}em{color:#ffe57f}nav{display:flex;gap:13px;margin:22px 0}button{font:inherit;background:none;border:1px solid #888;color:inherit;cursor:pointer;padding:10px 18px;border-radius:28px}button[aria-pressed=true]{background:#ffe57f;color:#1a1713;border-color:#ffe57f}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(265px,100%),1fr));gap:46px 20px}article{display:flex;flex-direction:column}article[hidden]{display:none}video{width:100%;display:block;aspect-ratio:9/16;background:black;border-radius:9px}.meta{flex:1;margin-top:15px}h2{font-size:31px;margin:9px 0}.meta p{font-size:15px;color:#c6c3bc}a{color:inherit;text-decoration:none}a:hover{text-decoration:underline}.actions{display:flex;gap:21px;color:#ffe57f;border-top:1px solid #464442;padding:11px 0;font-size:14px}.ref{color:#b9b8b2;font-size:14px}@media(max-width:760px){header{display:block}header p{margin-top:16px}}
</style><header><div><em>Hindi &nbsp; / &nbsp; ElevenLabs &nbsp; / &nbsp; 24 FPS</em><h1>Fifteen</h1></div><p>Seven 3D scenes and eight illustrated shorts. Each film uses the original Hindi take with a new edit, score and cast. The account links open the sampled references. The live-action stories are interpreted in animation.</p></header>
<nav><button aria-pressed="true">All</button><button>3D</button><button>2D</button><a href="openings.mp4" style="align-self:center">Watch the openings ↗</a></nav><main>"""+''.join(html)+"""</main><script>
const all=s=>[...document.querySelectorAll(s)]
document.addEventListener('play',e=>all('video').forEach(v=>{if(v!==e.target)v.pause()}),true)
all('button').forEach(b=>b.onclick=()=>{all('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));all('article').forEach(a=>{a.hidden=b.textContent!=='All'&&b.textContent!==a.dataset.type;if(a.hidden)a.querySelector('video').pause()})})
</script></html>""")
with zipfile.ZipFile(deliver/'Fifteen.zip','w') as z:
 for f in ['index.html','films.json','preview.jpg','openings.mp4']:z.write(deliver/f,f)
 for m in outcomes:
  folder=(deliver/m['film']).parent
  for f in ['final.mp4','shots.jpg','qc.json','poster.jpg']:z.write(folder/f,folder.name+'/'+f)
 for f in ['README.md','prepare.py','check.py','film.js','studio.js','cel.js','render.mjs','package.json','package-lock.json','sheet.py']:z.write(base/f,'source/'+f)
 for i in range(1,16):
  prefix=f'input/{i:02d}/'
  for f in ['edit.json',json.loads((base/prefix/'edit.json').read_text())['voice']]:z.write(base/prefix/f,'source/'+prefix+f)
with zipfile.ZipFile(deliver/'Fifteen.zip') as z:
 assert z.testzip() is None and sum(n.endswith('final.mp4') for n in z.namelist())==15
 assert not any('session' in n or '.env' in n for n in z.namelist())
print('Verified',len(outcomes),round(sum(m['seconds'] for m in outcomes),2),'s',round((deliver/'Fifteen.zip').stat().st_size/1e6),'MB')
