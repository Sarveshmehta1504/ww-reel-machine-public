import {runGeneration} from './fast.mjs'
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
const scenes=JSON.parse(fs.readFileSync('shots.json'))
for(let i=0;i<2;i++){
 if(fs.existsSync(i+'.mp4'))continue
 const params={...scenes[i],retries:0,output_dir:process.cwd(),file_stem:String(i),download_quality:'original'}
 if(i){
 execFileSync('ffmpeg',['-y','-loglevel','error','-sseof','-0.10','-i','0.mp4','-frames:v','1','last.png'])
 params.first_frame=process.cwd()+'/last.png'
 }
 const job={params,id:'ww27dec'+i}
 let timer=setInterval(()=>console.log(i,job.progress,job.note),45000)
 try{console.log(await runGeneration(job))}catch(e){console.error(e.message.slice(0,460));process.exit(1)}finally{clearInterval(timer)}
}
process.exit(0)
