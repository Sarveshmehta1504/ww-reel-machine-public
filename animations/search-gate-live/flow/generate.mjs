import {api,check} from './connect.mjs'
import path from 'node:path'
import fs from 'node:fs'
let details=[
 [5,0,'On his sofa he smiles with phone at his ear, nods in agreement. He suddenly looks alarmed, grabs his hair with his free hand and looks down at his laptop. Snap push in on face.'],
 [9,[2,3,4],'Fast comedy montage. First 3 seconds extreme close insert tracking the laptop trackpad and fingers moving frantically. Hard cut to the man on his couch before a wall of sticky notes squinting down at the laptop in disbelief. Crane back, he gestures at the whole wall, still on his phone.'],
 [9,[4,5],'Open with him staring incredulously at his phone, raises eyebrows, looks up, camera tilts straight up into bright light. At second 4 hard match cut to impossible wide shot, he is sitting at the very same desk high in the sky floating in enormous moving white clouds. Aerial dolly out as he looks down stunned, leans over the side and pulls his dangling feet back up.'],
 [11,[6,7],'First four seconds, night: he slams his coffee cup down, he types furiously working all night at his computer. Hard cut to morning. Dynamic tracking shot at the design studio, the same man at his desk surrounded by his busy Indian creative team pointing at the computer. He turns and gestures, they nod and celebrate a successful launch. Daylight streams in.'],
 [5,8,'Deadpan close-up. He holds phone beside ear. At first pleased, then smile falls, eyes widen. Slow incredulous look directly into lens, then he closes eyes in exasperation, deep sigh. Tiny push in on expression.']
]
let req=process.argv.slice(2).map(Number)
let jobs=details.map(([duration,ref,action],i)=>{
 let pic=n=>path.resolve('flow/shot'+n+'.png')
 let scene={type:'video',model:'Omni 1.2 Flash',duration,resolution:'720p',aspect_ratio:'16:9',max_credits:40,variants:1,retries:0,download_quality:'original',prompt:action+' Photoreal live-action Mumbai comedy commercial, warm filmic contrast, 35mm camera. Match the exact same fictional Indian designer from the provided image, round spectacles, navy blazer and white shirt, red forehead tilak. Natural animated physical acting, realistic hands. Silent performance. No dialogue, music, subtitles, logos or readable words.',...(Array.isArray(ref)?{reference_images:ref.map(pic)}:{first_frame:pic(ref)})}
 return {scene,n:i+1,dest:'flow/take'+(i+1)+'.mp4'}
}).filter(x=>!fs.existsSync(x.dest)&&(!req.length||req.includes(x.n)))
fs.writeFileSync('flow/direction.json',JSON.stringify(details,null,2))
const safe=e=>String(e).replace(/https?:\S+|[a-zA-Z0-9_-]{30,}/g,'…').slice(0,220)
try{
 const credits=await check()
 const st=await api.status({detailed:false})
 if(!st.flow.url.includes(JSON.parse(fs.readFileSync('proof/created.json')).id))throw Error('project mismatch')
 if(!jobs.length||!(credits>=40*jobs.length))throw Error('check queue or credits')
 let g=await api.generate({project:"WW_LastChange_Live",scenes:jobs.map(j=>j.scene)})
 let job_ids=g.jobs.map(j=>j.id)
 while(true){
  let r=await api.wait({job_ids,timeout_seconds:25})
  console.log(r.jobs.map(j=>j.status+' '+(j.progress||0)).join(', '))
  for(let j of r.jobs){
   let task=jobs[job_ids.indexOf(j.id)]
   if(j.status==='done'&&j.files?.[0]&&!fs.existsSync(task.dest))fs.copyFileSync(j.files[0],task.dest)
   if(j.error&&!task.error){console.log(task.n,safe(j.error));task.error=true}
  }
  if(r.finished)break
 }
 await check()
}catch(e){console.log(safe(e.message));process.exit(1)}
process.exit()
