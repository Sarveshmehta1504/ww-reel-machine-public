import {chromium} from 'playwright-core'
import {build} from 'esbuild'
import fs from 'node:fs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const ep=+process.argv[2],d=JSON.parse(fs.readFileSync('out/'+ep+'.json')),frames=d.frames,test=process.argv.length>3, W=Number(process.env.WIDTH||(ep===3?(test?768:1920):(test?360:1080)))
const code=(await build({entryPoints:['film.js'],bundle:true,write:false,format:'iife',loader:{'.woff2':'dataurl','.png':'dataurl'}})).outputFiles[0].text
const browser=await chromium.launch({channel:'chrome',headless:true,timeout:120000,args:['--disable-background-timer-throttling','--disable-renderer-backgrounding']})
fs.mkdirSync('proof',{recursive:true})
try{
 const p=await browser.newPage();p.setDefaultTimeout(120000)
 p.on('pageerror',e=>console.error(e))
 p.on('console',m=>{if(m.type()!=='warning'||!m.text().includes('ReadPixels'))console.log(m.text().slice(0,500))})
 await p.route('http://studio.local/**',r=>{
 const url=new URL(r.request().url()).pathname
 if(url==='/')return r.fulfill({contentType:'text/html',body:'<!doctype html><title>The missing sofa</title>'})
 if(/^\/maps\/[\w.-]+$/.test(url))return r.fulfill({path:'.'+url})
 return r.abort()
 })
 await p.goto('http://studio.local/')
 await p.addScriptTag({content:code})
 await p.evaluate(async ([d,w])=>window.init(d,w),[d,W])
 async function shot(t){return Buffer.from(await p.evaluate(i=>window.paint(i),Math.round(30*t)),'base64')}
 if(test){
 for(let t of [...d.lines.map(l=>+(l.start+.39*(l.end-l.start)).toFixed(2)),...[.004,.04,.12,.24,.38,.53,.67,.78,.89,.966].map(f=>+(f*frames/30).toFixed(2))])fs.writeFileSync('proof/'+ep+'-'+t+(ep===3?'.png':'.jpg'),await shot(t))
 }else{
 // Recut the clean plate to the observed hair grab, wide couch and shift change.
 const cuts=[[0,40,40],[68,89,67],[89,144,144],[144,240,240],[240,334,296],[334,427,427],[427,683,683],[683,810,855],[810,1034,1034],[1034,1226,1226]]
 const shots=cuts.map(([a,b,end],j)=>{
  const n=end-(j?cuts[j-1][2]:0)
  return '[0:v]trim=start_frame='+a+':end_frame='+b+',setpts=(PTS-STARTPTS)*'+n+'/'+(b-a)+',fps=30,tpad=stop_mode=clone:stop_duration=0.2,trim=end_frame='+n+',setpts=N/(30*TB)'+([0,1,3].includes(j)?',hflip':'')+'[part'+j+']'
 })
 const edit=shots.join(';')+';'+shots.map((_,j)=>'[part'+j+']').join('')+'concat=n='+cuts.length+':v=1:a=0,'
 const input=ep===3?['-i','flow/edit.mp4','-f','image2pipe','-framerate','30','-vcodec','png','-i','-','-i','audio/mix3.wav','-filter_complex',edit+'scale=1920:1080:flags=lanczos:out_color_matrix=bt709,setsar=1[film];[film][1:v]overlay=repeatlast=1:format=yuv420[out]','-map','[out]','-map','2:a:0']:['-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-','-i','audio/mix'+ep+'.wav','-vf','scale=1080:1920:flags=lanczos:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p']
 const ff=spawn('ffmpeg',['-loglevel','error','-y','-filter_threads','2','-threads','2',...input,'-t',String(frames/30),'-c:v','h264_videotoolbox','-b:v','11M','-profile:v','high','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','proof/encode'+ep+'.mp4'],{stdio:['pipe','ignore','inherit']})
 const done=once(ff,'close'),start=Date.now()
 const layers=new Map();for(let i=0;i<frames;i++){
 let key=ep===3?(i<144?'hook':i<685?'clear':i<855?null:i<862?'clear':i<904?'web':i<944?'dev':i<1034?'growth':i<1054?'clear':i<1101?'last':i<1154?'change':i<1168?null:'logo'):null
 let jpg=key&&layers.has(key)?layers.get(key):await shot(i/30)
 if(key)layers.set(key,jpg)
 if(i%300===0){console.log(i,'/ '+frames,Math.round((Date.now()-start)*.001),'s');fs.writeFileSync('proof/'+ep+'-'+(i/30)+(ep===3?'.png':'.jpg'),jpg)}
 if(!ff.stdin.write(jpg))await once(ff.stdin,'drain')
 }
 ff.stdin.end()
 if((await done)[0])throw Error('FFmpeg failed')
 fs.renameSync('proof/encode'+ep+'.mp4','out/'+ep+'.mp4')
 }
}finally{await browser.close()}
