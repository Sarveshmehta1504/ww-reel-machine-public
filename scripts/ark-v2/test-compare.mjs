import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
const b=await chromium.launch({channel:'chrome'})
try{
 const p=await b.newPage({offline:true,viewport:{width:1240,height:890}})
 await p.goto(new URL('Compare.html',import.meta.url).href)
 const read=()=>p.evaluate(()=>Array.from(document.querySelectorAll('video'),a=>[a.readyState,a.videoWidth,a.duration,a.currentTime,a.error?.message]))
 console.log(await read())
 for(let j of [7,9,0]){
  await p.locator('nav button').nth(j).click()
  await p.waitForFunction(()=>Array.from(document.querySelectorAll('video')).every(v=>!v.seeking&&v.readyState>=2))
  let vs=await read();assert(vs.every(v=>v[1]===1080&&Math.abs(v[3]-vs[0][3])<.04))
 }
 await p.click('#play')
 await p.waitForFunction(()=>document.querySelectorAll('video')[2].currentTime>1)
 await p.click('#play');await p.click('#next')
 await p.waitForFunction(()=>Array.from(document.querySelectorAll('video')).every(v=>!v.seeking&&v.readyState>=2))
 console.log(await read())
 await p.screenshot({path:fileURLToPath(new URL('proof/compare.png',import.meta.url))})
}finally{await b.close()}
