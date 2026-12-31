import {chromium} from 'playwright-core'
import {build} from 'esbuild'
import fs from 'node:fs'
import http from 'node:http'
const code=(await build({entryPoints:['film.js'],bundle:true,write:false,format:'iife'})).outputFiles[0].text
const server=http.createServer((req,res)=>{
 let f=req.url.slice(1)
 if(['scene.bin','layout.json','animation.bin'].includes(f))fs.createReadStream(f).pipe(res)
 else res.end('<!doctype html><title>By a Whisker</title>')
})
await new Promise(r=>server.listen(0,'127.0.0.1',r))
const wide=!!process.env.WIDE;
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-gpu']})
try{
 const p=await browser.newPage()
 p.on('console',m=>console.log(m.text().slice(0,1500)))
 p.on('pageerror',e=>console.log(e.message))
 await p.goto('http://127.0.0.1:'+server.address().port)
 await p.addScriptTag({content:code})
 await p.evaluate(w=>window.init(w),[+(process.env.W||(wide?1920:1080)),wide])
 const test=process.argv.length>2
 let list=test?process.argv.slice(2).map(Number):Array.from({length:384},(_,i)=>i+1)
 let start=Date.now()
 for(let f of list){
  const path=(wide?(test?'../wideshots/':'../wide/'):(test?'../proof/':'../frames/'))+('00'+f).slice(-3)+'.jpg'
  if(!test&&fs.existsSync(path)&&!process.env.REFRESH)continue
  let data=Buffer.from(await p.evaluate(f=>window.paint(f,.971),f),'base64')
  fs.writeFileSync(path,data)
  if(test||f%12==0)console.log(f,Math.round((Date.now()-start)/100)*.1,data.length)
 }
}finally{await browser.close();server.close()}
