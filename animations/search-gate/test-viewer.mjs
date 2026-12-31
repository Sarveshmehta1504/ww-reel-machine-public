import {chromium} from 'playwright-core'
import {once} from 'node:events'
let b=await chromium.launch({headless:true,channel:'chrome'})
try{
let p=await b.newPage({viewport:{width:1300,height:830}})
await p.goto(new URL('./viewer.html',import.meta.url).href)
await p.waitForFunction(()=>document.querySelector('header svg').getBoundingClientRect().height>40)
await p.locator('header svg').screenshot({path:'proof/viewer-logo.png'})
for(let i of [0,1,2]){
 await p.locator('button').nth(i).click()
 await p.waitForFunction(i=>{let v=document.querySelector('video');return v.currentSrc.endsWith((i+1)+'.mp4')&&v.currentTime>.1&&v.videoWidth===(i===2?1920:1080)},i,{timeout:90000})
 await p.locator('video').evaluate(v=>v.pause())
 console.log(await p.title(),i+1,await p.locator('video').evaluate(v=>[v.duration,v.videoWidth,v.videoHeight]))
}
}finally{await b.close()}
