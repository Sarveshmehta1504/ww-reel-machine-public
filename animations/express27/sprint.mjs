import {runGeneration} from '../last-train/fast.mjs'
import fs from 'node:fs'
const params={type:'video',model:'Omni 1.2 Flash',aspect_ratio:'16:9',duration:5,resolution:'720p',variants:1,with_audio:true,max_credits:30,first_frame:process.cwd()+'/start.png',prompt:"Fast tracking shot. He spins forward facing RIGHT and immediately SPRINTS to the right pulling the heavy 2026 suitcase behind him by its handle. He runs flat out, long alternating strides, boots kick up snow, red scarf streams, case bounces on wheels. Camera tracks alongside his entire body as the platform rushes left. Keep this exact character and painterly cinematic animation style. Only footsteps and wheels. No dialogue, music or titles.",output_dir:process.env.FLOW_MCP_HOME+'/downloads',file_stem:'WW27-sprint-'+Date.now(),retries:0,download_quality:'original'}
let job={params,id:'wwsprint27'}
try{
const r=await runGeneration(job)
console.log('completed',Object.keys(r))
for(let f of fs.readdirSync(params.output_dir))if(f.startsWith(params.file_stem)&&f.endsWith('.mp4'))fs.copyFileSync(params.output_dir+'/'+f,'sprint.mp4')
process.exit(0)
}catch(e){console.log(e.message.slice(0,175));process.exit(1)}
