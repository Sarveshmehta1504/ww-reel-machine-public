import {chromium} from 'playwright-core'
import {pathToFileURL,fileURLToPath} from 'node:url'
import path from 'node:path'
import assert from 'node:assert/strict'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const b=await chromium.launch({channel:'chrome',headless:true})
try{
 const p=await b.newPage()
 await p.goto(pathToFileURL(path.resolve('../../runs/fifteen/index.html')).href)
 const count=()=>p.locator('article:visible').count()
 for(const [label,n] of [['3D',7],['2D',8],['All',15]]){
 await p.getByRole('button',{name:label,exact:true}).click()
 assert.equal(await count(),n)
 }
 const durations=await p.evaluate(async()=>{let durations=[]
 for(let v of document.querySelectorAll('video')){
 v.muted=true
 await v.play()
 v.pause()
 durations.push(v.duration)
 }
 return durations})
 console.log(durations.length,'videos played',durations.reduce((a,b)=>a+b))
 for(let width of [390,1366]){await p.setViewportSize({width,height:870});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))}
}finally{await b.close()}
