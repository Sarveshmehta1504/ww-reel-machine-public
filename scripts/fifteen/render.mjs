import {chromium} from 'playwright-core'
import {build} from 'esbuild'
import fs from 'node:fs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
let preview=!!process.env.PROOF
const code=(await build({entryPoints:['film.js'],bundle:true,write:false,format:'iife'})).outputFiles[0].text
let browser=await chromium.launch({channel:'chrome',headless:true})
try{
for(let arg of process.argv.slice(2)){
 let folder='output/'+arg.padStart(2,'0'),d=JSON.parse(fs.readFileSync(folder+'/edit.json')),err
 let page=await browser.newPage()
 page.on('pageerror',e=>{err=e;console.error(e.message)})
 await page.addScriptTag({content:code})
 await page.evaluate(([d,w])=>window.start(d,w),[d,preview?360:720])
 if(err)throw err
 async function shot(f){
 let r=await page.evaluate(f=>window.draw(f),f)
 if(err)throw err
 return Buffer.from(r,'base64')
 }
 if(preview){
 for(let [j,t] of d.times.entries())fs.writeFileSync(folder+'/test'+j+'.jpg',await shot(Math.round((t+.39*((d.times[j+1]||d.d)-t))*24)))
 }else{
 let ff=spawn('ffmpeg',['-y','-loglevel','error','-threads','1','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','-','-i',folder+'/mix.wav','-filter_threads','2','-vf','scale=1080:1920:flags=lanczos:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-c:v','h264_videotoolbox','-b:v','8M','-profile:v','high','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',folder+'/work.mp4'],{stdio:['pipe','ignore','inherit']})
 let done=once(ff,'close')
 for(let f=0;f<d.frames;f++){
 let frame=await shot(f)
 if(f===13)fs.writeFileSync(folder+'/cover.jpg',frame)
 if(!ff.stdin.write(frame))await once(ff.stdin,'drain')
 }
 ff.stdin.end();if((await done)[0])throw Error('encode')
 fs.renameSync(folder+'/work.mp4',folder+'/final.mp4')
 }
 await page.close(); console.log(new Date().toISOString(),d.title)
}
}finally{await browser.close()}
