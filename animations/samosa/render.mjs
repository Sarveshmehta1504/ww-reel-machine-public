import {chromium} from 'playwright-core'
import {build} from 'esbuild'
import fs from 'node:fs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const test=process.argv.length>2, W=Number(process.env.WIDTH||(test?432:1080))
const code=(await build({entryPoints:['film.js'],bundle:true,write:false,format:'iife',loader:{".woff2":"dataurl"}})).outputFiles[0].text
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-timer-throttling']})
fs.mkdirSync('proof',{recursive:true})
try{
 const p=await browser.newPage()
 p.on('pageerror',e=>console.error(e))
 p.on('console',m=>{if(m.type()!=='warning'||!m.text().includes('ReadPixels'))console.log(m.text().slice(0,500))})
 await p.route('http://studio.local/**',r=>{
 const url=new URL(r.request().url()).pathname
 if(url==='/')return r.fulfill({contentType:'text/html',body:'<!doctype html><title>Web Wizard | 100 Samosas</title>'})
 if(/^\/maps\/[\w.-]+$/.test(url))return r.fulfill({path:'.'+url})
 return r.abort()
 })
 await p.goto('http://studio.local/')
 await p.addScriptTag({content:code})
 await p.evaluate(async w=>window.init(w),W)
 async function shot(t){return Buffer.from(await p.evaluate(t=>window.paint(t),t),'base64')}
 if(test){
 for(let t of process.argv.slice(2).map(Number))fs.writeFileSync('proof/'+t+'.jpg',await shot(t))
 }else{
 const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-','-i','mix.wav','-vf','scale=1080:1920:flags=lanczos:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','5','-preset','veryfast','-crf','17','-maxrate','15M','-bufsize','22M','-profile:v','high','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','proof/encode.mp4'],{stdio:['pipe','ignore','inherit']})
 const done=once(ff,'close'),start=Date.now()
 for(let i=0;i<960;i++){
 let jpg=await shot(i/30)
 if(i%30===0){console.log(i,'/ 960',Math.round((Date.now()-start)*.001),'s');fs.writeFileSync('proof/'+(i/30)+'.jpg',jpg)}
 if(!ff.stdin.write(jpg))await once(ff.stdin,'drain')
 }
 ff.stdin.end()
 if((await done)[0])throw Error('FFmpeg failed')
 fs.renameSync('proof/encode.mp4','Samosa.mp4')
 }
}finally{await browser.close()}
