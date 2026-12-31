import {chromium} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import path from 'node:path'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',headless:true,timeout:120000})
try{
 let page=await browser.newPage({viewport:{width:1320,height:940}})
 page.setDefaultTimeout(90000)
 await page.goto(pathToFileURL(path.resolve('Watch.html')).href)
 await page.evaluate(()=>document.fonts.ready)
 for(let i=0;i<4;i++){
 let btn=page.locator('button').nth(i)
 await btn.click()
 let v=page.locator('video')
 await page.waitForFunction(()=>{let v=document.querySelector('video');return v.readyState>=2&&v.currentTime>.06})
 let state=await v.evaluate(v=>{v.pause();return [v.videoWidth,v.videoHeight,v.duration,v.currentSrc.endsWith(document.querySelector('[aria-pressed=true]').dataset.src)]})
 console.log(i,state)
 assert(state[0]===1080&&state[1]===1920&&Math.abs(state[2]-[109.6,38,39,40][i])<.05&&state[3])
 }
 for(let [width,height] of [[1320,940],[390,844]]){
 await page.setViewportSize({width,height})
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 }
}finally{await browser.close()}
