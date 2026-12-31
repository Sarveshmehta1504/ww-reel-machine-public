import {spring} from 'remotion'
import Matter from 'matter-js'
import {chromium} from 'playwright-core'
import {build} from 'esbuild'
import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
import path from 'node:path'
const {Engine,Bodies,Composite,Body}=Matter
let sim=Engine.create()
const flakes=Array.from({length:28},(_,j)=>{
 let b=Bodies.polygon((j*137)%540,-25-((j*79)%470),3,13+j%7)
 Body.setAngularVelocity(b,Math.sin(j)*.07)
 return b
})
Composite.add(sim.world,flakes)
let frames=Array.from({length:91},(_,frame)=>{
 Engine.update(sim,1000/60);Engine.update(sim,1000/60)
 return {s:spring({fps:30,frame,config:{damping:12,stiffness:160}}),flakes:flakes.map(({position:p,angle})=>[p.x,p.y,angle].map(v=>+v.toFixed(2)))}
})
fs.mkdirSync('poster',{recursive:true})
for(let locale of ['en-GB','en-US','en-IN','en'])fs.copyFileSync('node_modules/p5/translations/en/extracted.json','poster/'+locale+'.json')
for(let [src,file] of [['gsap/dist/gsap.min.js','gsap.min.js'],['p5/lib/p5.min.js','p5.min.js']])
 fs.copyFileSync('node_modules/'+src,'poster/'+file)
const source=fs.readFileSync('film.js','utf8')+'\n'+fs.readFileSync('poster-stage.js','utf8')
await build({stdin:{contents:source,resolveDir:process.cwd()},define:{COVER_KEYS:JSON.stringify(frames)},bundle:true,format:'iife',loader:{'.woff2':'dataurl'},outfile:'poster/stage.js',minify:true})
fs.copyFileSync('poster.html','poster/index.html')
const browser=await chromium.launch({channel:'chrome',headless:true})
try{
 const p=await browser.newPage({viewport:{width:1080,height:1920}})
 p.on('pageerror',e=>console.error(e.message))
 await p.goto(pathToFileURL(path.resolve('poster/index.html')).href,{timeout:120000})
 await p.waitForFunction(()=>window.ready,null,{timeout:90000})
 for(let frame of [8,41,70]){
 let img=await p.evaluate(f=>{window.__timelines.poster.seek(f/30,false);return document.querySelector('#poster canvas').toDataURL('image/jpeg',.975).split(',')[1]},frame)
 fs.writeFileSync(frame===41?'Poster.jpg':'proof/poster'+frame+'.jpg',Buffer.from(img,'base64'))
 }
}finally{await browser.close()}
